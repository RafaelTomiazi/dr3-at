from langchain_core.tools import tool

from app.core.dados import carregar_apelidos, carregar_partida
from app.core.eventos import minuto_texto
from app.core.jogadores import achar_jogador, perfil_jogador, resumo_jogadores

# as ferramentas trabalham sempre em cima da partida escolhida aqui
partida = {"match_id": None, "eventos": None, "apelidos": {}}

periodos = {
    "primeiro tempo": [1],
    "segundo tempo": [2],
    "prorrogacao": [3, 4],
    "jogo todo": [1, 2, 3, 4],  # a disputa de penaltis (periodo 5) fica de fora
}

tipos_evento = {
    "gols": "Shot",
    "finalizacoes": "Shot",
    "passes": "Pass",
    "dribles": "Dribble",
    "desarmes": "Duel",
    "faltas": "Foul Committed",
    "substituicoes": "Substitution",
}


def escolher_partida(match_id, eventos=None):
    if eventos is None:
        eventos = carregar_partida(match_id)
    partida["match_id"] = match_id
    partida["eventos"] = eventos
    partida["apelidos"] = carregar_apelidos(match_id)


def nome_curto(jogador):
    return partida["apelidos"].get(jogador, jogador)


def filtrar_tempo(tempo):
    tempo = tempo.lower().replace("ç", "c").replace("ã", "a").strip()
    if tempo not in periodos:
        return None
    eventos = partida["eventos"]
    return eventos[eventos["period"].isin(periodos[tempo])]


@tool
def consultar_eventos(tipo: str, jogador: str = "", tempo: str = "jogo todo") -> str:
    """Lista eventos da partida de um tipo, podendo filtrar por jogador e por tempo.
    tipo: gols, finalizacoes, passes, dribles, desarmes, faltas, cartoes ou substituicoes.
    jogador: nome ou parte do nome (deixe vazio para todos).
    tempo: primeiro tempo, segundo tempo, prorrogacao ou jogo todo."""
    eventos = filtrar_tempo(tempo)
    if eventos is None:
        return "Tempo inválido. Use: primeiro tempo, segundo tempo, prorrogacao ou jogo todo."

    tipo = tipo.lower().replace("ç", "c").replace("õ", "o").replace("ã", "a")
    if tipo == "cartoes":
        filtrado = eventos[eventos["foul_committed_card"].notna() | eventos["bad_behaviour_card"].notna()]
    elif tipo in tipos_evento:
        filtrado = eventos[eventos["type"] == tipos_evento[tipo]]
        if tipo == "gols":
            filtrado = filtrado[filtrado["shot_outcome"] == "Goal"]
        if tipo == "desarmes":
            filtrado = filtrado[filtrado["duel_type"] == "Tackle"]
    else:
        return "Tipo inválido. Use: gols, finalizacoes, passes, dribles, desarmes, faltas, cartoes ou substituicoes."

    if jogador:
        nome = achar_jogador(partida["eventos"], jogador)
        if nome is None:
            return f"Não achei o jogador '{jogador}' nessa partida."
        filtrado = filtrado[filtrado["player"] == nome]

    linhas = [f"{len(filtrado)} eventos de {tipo} ({tempo})."]
    # mostro so os 25 primeiros pra resposta nao ficar gigante
    for _, ev in filtrado.head(25).iterrows():
        detalhe = ""
        if ev["type"] == "Shot":
            detalhe = f" - resultado: {ev['shot_outcome']}"
        if ev["type"] == "Substitution":
            detalhe = f" - entrou {nome_curto(ev['substitution_replacement'])}"
        if tipo == "cartoes":
            detalhe = f" - {ev['foul_committed_card'] if isinstance(ev['foul_committed_card'], str) else ev['bad_behaviour_card']}"
        linhas.append(f"{minuto_texto(ev['minute'], ev['period'])} {nome_curto(ev['player'])} ({ev['team']}){detalhe}")
    return "\n".join(linhas)


@tool
def ranking_estatistica(estatistica: str, tempo: str = "jogo todo") -> str:
    """Mostra os 5 jogadores com mais de uma estatística na partida.
    estatistica: passes, passes_certos, finalizacoes, gols, desarmes ou dribles
    (em dribles conto só os que deram certo).
    tempo: primeiro tempo, segundo tempo, prorrogacao ou jogo todo."""
    eventos = filtrar_tempo(tempo)
    if eventos is None:
        return "Tempo inválido. Use: primeiro tempo, segundo tempo, prorrogacao ou jogo todo."

    resumo = resumo_jogadores(eventos).rename(columns={"chutes": "finalizacoes"})
    estatistica = estatistica.lower().replace("ç", "c").replace("õ", "o")
    if estatistica not in ["passes", "passes_certos", "finalizacoes", "gols", "desarmes", "dribles"]:
        return "Estatística inválida. Use: passes, passes_certos, finalizacoes, gols, desarmes ou dribles."

    top = resumo.sort_values(estatistica, ascending=False).head(5)
    linhas = [f"Ranking de {estatistica} ({tempo}):"]
    for i, (_, j) in enumerate(top.iterrows(), start=1):
        linhas.append(f"{i}. {nome_curto(j['player'])} ({j['team']}): {j[estatistica]}")
    return "\n".join(linhas)


@tool
def comparar_jogadores(jogador1: str, jogador2: str) -> str:
    """Compara as estatísticas de dois jogadores na partida inteira (sem a disputa de pênaltis):
    minutos, passes, passes certos, finalizações, gols, desarmes, dribles e cartões.
    Aceita parte do nome, por exemplo Messi ou Mbappe."""
    perfis = []
    for nome in [jogador1, jogador2]:
        perfil = perfil_jogador(partida["match_id"], nome, partida["eventos"])
        if perfil is None:
            return f"Não achei o jogador '{nome}' nessa partida."
        perfis.append(perfil)

    a, b = perfis
    linhas = [f"{nome_curto(a['nome'])} x {nome_curto(b['nome'])}"]
    for campo in ["time", "minutos_jogados", "passes", "passes_certos", "finalizacoes",
                  "gols", "desarmes", "dribles", "dribles_certos", "cartoes"]:
        linhas.append(f"{campo}: {a[campo]} x {b[campo]}")
    return "\n".join(linhas)


ferramentas = [consultar_eventos, ranking_estatistica, comparar_jogadores]
