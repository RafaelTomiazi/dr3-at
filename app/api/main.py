import difflib
from typing import Annotated

import requests
from fastapi import FastAPI, HTTPException, Query

from app.api.schemas import (ConsultaJogador, ConsultaPartida, Erro, EventosPrincipais,
                             ListaJogadores, PerfilJogador)
from app.core.dados import carregar_partida
from app.core.eventos import eventos_principais
from app.core.jogadores import lista_jogadores, perfil_jogador, sem_acento

app = FastAPI(
    title="API de análise de partidas (StatsBomb)",
    description="API do AT de Data-Driven Apps. Usa os dados abertos da StatsBomb para mostrar "
                "os eventos principais, o perfil dos jogadores, o resumo e a narração de uma partida. "
                "Partida de exemplo: final da Copa de 2022, match_id 3869685.",
)

# a StatsBomb demora uns segundos pra baixar uma partida, entao guardo aqui o que ja baixei
eventos_cache = {}

erro_partida = {404: {"model": Erro, "description": "Partida não encontrada"}}


def pegar_eventos(match_id):
    if match_id in eventos_cache:
        return eventos_cache[match_id]
    try:
        eventos = carregar_partida(match_id)
    except requests.exceptions.HTTPError:
        raise HTTPException(404, f"Partida {match_id} não encontrada nos dados abertos da StatsBomb.")
    eventos_cache[match_id] = eventos
    return eventos


def nomes_parecidos(nome, nomes):
    # comparo com cada palavra do nome, porque o nome da StatsBomb e enorme
    parecidos = []
    for n in nomes:
        palavras = sem_acento(n).split()
        if difflib.get_close_matches(sem_acento(nome), palavras, n=1, cutoff=0.6):
            parecidos.append(n)
    return parecidos[:5]


@app.get("/players", response_model=ListaJogadores, responses=erro_partida,
         summary="Lista os jogadores da partida")
def jogadores(consulta: Annotated[ConsultaPartida, Query()]):
    """Devolve todos os jogadores que tiveram algum evento na partida, com o time."""
    eventos = pegar_eventos(consulta.match_id)
    lista = lista_jogadores(consulta.match_id, eventos)
    return {"match_id": consulta.match_id,
            "jogadores": [{"nome": j["player"], "time": j["team"]} for j in lista]}


@app.get("/player_profile", response_model=PerfilJogador,
         responses={404: {"model": Erro, "description": "Partida ou jogador não encontrado"}},
         summary="Perfil de um jogador na partida")
def perfil(consulta: Annotated[ConsultaJogador, Query()]):
    """Estatísticas do jogador na partida, sem LLM: minutos jogados, passes, finalizações,
    gols, desarmes, dribles e cartões. Aceita parte do nome e sem acento (ex: Messi, Mbappe)."""
    eventos = pegar_eventos(consulta.match_id)
    resultado = perfil_jogador(consulta.match_id, consulta.player_name, eventos)
    if resultado is None:
        nomes = eventos["player"].dropna().unique()
        sugestoes = nomes_parecidos(consulta.player_name, nomes)
        msg = f"Jogador '{consulta.player_name}' não encontrado nessa partida."
        if sugestoes:
            msg += " Você quis dizer: " + ", ".join(sugestoes) + "?"
        raise HTTPException(404, msg)
    return resultado


@app.get("/events", response_model=EventosPrincipais, responses=erro_partida,
         summary="Eventos principais da partida")
def eventos(consulta: Annotated[ConsultaPartida, Query()]):
    """Placar, gols (com minuto e assistência), cartões, substituições e disputa de pênaltis."""
    dados = pegar_eventos(consulta.match_id)
    return {"match_id": consulta.match_id, **eventos_principais(consulta.match_id, dados)}
