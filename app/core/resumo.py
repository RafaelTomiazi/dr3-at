from app.core.dados import carregar_apelidos, carregar_partida
from app.core.eventos import eventos_principais
from app.core.llm import perguntar_llm


# a StatsBomb vem em ingles, traduzo o que vai pro texto (time que nao estiver aqui fica como veio)
nomes_times = {"France": "França", "Argentina": "Argentina", "Brazil": "Brasil", "Croatia": "Croácia",
               "Morocco": "Marrocos", "England": "Inglaterra", "Netherlands": "Holanda",
               "Portugal": "Portugal", "Spain": "Espanha", "Germany": "Alemanha"}
nomes_cartoes = {"Yellow Card": "cartão amarelo", "Second Yellow": "segundo amarelo (expulsão)",
                 "Red Card": "cartão vermelho"}


def traduzir_time(time):
    return nomes_times.get(time, time)


def fatos_da_partida(principais, apelidos=None):
    # transformo o dicionario em linhas simples, pra mandar pro LLM so o que importa
    apelidos = apelidos or {}
    nome = lambda j: apelidos.get(j, j)
    times = list(principais["placar"].keys())
    linhas = [f"Placar: {traduzir_time(times[0])} {principais['placar'][times[0]]} x "
              f"{principais['placar'][times[1]]} {traduzir_time(times[1])}"]
    for g in principais["gols"]:
        extra = " (pênalti)" if g["penalti"] else ""
        assist = f", assistência de {nome(g['assistencia'])}" if g["assistencia"] else ", sem assistência"
        linhas.append(f"Gol: {g['minuto_texto']} {nome(g['jogador'])} ({traduzir_time(g['time'])}){extra}{assist}")
    for c in principais["cartoes"]:
        linhas.append(f"Cartão: {c['minuto_texto']} {nome(c['jogador'])} ({traduzir_time(c['time'])}) - "
                      f"{nomes_cartoes.get(c['cartao'], c['cartao'])}")
    if principais["penaltis"]:
        p = principais["penaltis"]
        linhas.append("Disputa de pênaltis: " + " x ".join(f"{traduzir_time(t)} {n}" for t, n in p.items()))
    return "\n".join(linhas)


prompt_resumo = """Você é um jornalista esportivo que escreve resumos curtos de partidas de futebol.

Regras:
- Use apenas os fatos da lista abaixo. Não invente jogadores, minutos, lances ou placar.
- Se a partida foi para os pênaltis, diga quem venceu na disputa.
- Escreva um único parágrafo em português, claro e amigável, com no máximo 5 frases.
- Pode usar só o sobrenome ou o nome mais conhecido do jogador.

Exemplo de estilo:
"O time A venceu o time B por 3 a 1. Os destaques foram os gols de João e Lucas, além de uma assistência de Ana."

Fatos da partida:
{fatos}

Resumo:"""


def resumir_partida(match_id, eventos=None):
    if eventos is None:
        eventos = carregar_partida(match_id)
    fatos = fatos_da_partida(eventos_principais(match_id, eventos), carregar_apelidos(match_id))
    return perguntar_llm(prompt_resumo.format(fatos=fatos), temperatura=0.2)
