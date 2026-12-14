from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------- entradas ----------

class ConsultaPartida(BaseModel):
    match_id: int = Field(gt=0, description="ID da partida na StatsBomb", examples=[3869685])


class ConsultaJogador(ConsultaPartida):
    player_name: str = Field(min_length=2, description="Nome ou parte do nome do jogador", examples=["Messi"])


class Estilo(str, Enum):
    formal = "formal"
    humoristico = "humoristico"
    tecnico = "tecnico"


class ConsultaNarracao(ConsultaPartida):
    estilo: Estilo = Field(description="Estilo da narração", examples=["humoristico"])


# ---------- saidas ----------

class Jogador(BaseModel):
    nome: str
    time: str


class ListaJogadores(BaseModel):
    match_id: int
    jogadores: list[Jogador]


class PerfilJogador(BaseModel):
    # exemplo que aparece no /docs (dados reais do Messi na final de 2022)
    model_config = ConfigDict(json_schema_extra={"examples": [{
        "nome": "Lionel Andrés Messi Cuccittini", "time": "Argentina", "minutos_jogados": 124,
        "passes": 60, "passes_certos": 49, "finalizacoes": 5, "gols": 2, "desarmes": 2,
        "dribles": 3, "dribles_certos": 0, "cartoes": []}]})

    nome: str
    time: Optional[str]
    minutos_jogados: int
    passes: int
    passes_certos: int
    finalizacoes: int
    gols: int
    desarmes: int
    dribles: int
    dribles_certos: int
    cartoes: list[str]


class Gol(BaseModel):
    minuto: int
    minuto_texto: str
    time: str
    jogador: str
    assistencia: Optional[str]
    penalti: bool


class Cartao(BaseModel):
    minuto: int
    minuto_texto: str
    time: str
    jogador: str
    cartao: str


class Substituicao(BaseModel):
    minuto: int
    minuto_texto: str
    time: str
    saiu: str
    entrou: str


class EventosPrincipais(BaseModel):
    match_id: int
    placar: dict[str, int]
    gols: list[Gol]
    cartoes: list[Cartao]
    substituicoes: list[Substituicao]
    penaltis: Optional[dict[str, int]] = Field(None, description="Gols na disputa de pênaltis, se teve")


class ResumoPartida(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{
        "match_id": 3869685,
        "resumo": "Argentina e França empataram em 3 a 3, e a seleção argentina venceu por 4 a 2 na "
                  "disputa de pênaltis. Pela Argentina, Messi marcou dois gols..."}]})

    match_id: int
    resumo: str


class Narracao(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{
        "match_id": 3869685, "estilo": "formal",
        "narracao": "A seleção argentina abriu o placar aos 23' com gol de pênalti de Lionel Messi..."}]})

    match_id: int
    estilo: Estilo
    narracao: str


class Erro(BaseModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{
        "detail": "Jogador 'Mesi' não encontrado nessa partida. Você quis dizer: Lionel Andrés Messi Cuccittini?"}]})

    detail: str
