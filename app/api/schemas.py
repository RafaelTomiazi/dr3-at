from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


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
    match_id: int
    resumo: str


class Narracao(BaseModel):
    match_id: int
    estilo: Estilo
    narracao: str


class Erro(BaseModel):
    detail: str
