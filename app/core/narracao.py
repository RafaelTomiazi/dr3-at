from app.core.dados import carregar_apelidos, carregar_partida
from app.core.eventos import eventos_principais
from app.core.llm import perguntar_llm
from app.core.resumo import fatos_da_partida, traduzir_time

estilos = ["formal", "humoristico", "tecnico"]


def numeros_dos_times(eventos):
    # finalizacoes, passes e posse calculados no pandas pro estilo tecnico
    jogo = eventos[eventos["period"] < 5]
    linhas = []
    passes_total = (jogo["type"] == "Pass").sum()
    for time in jogo["team"].dropna().unique():
        do_time = jogo[jogo["team"] == time]
        passes = do_time[do_time["type"] == "Pass"]
        chutes = do_time[do_time["type"] == "Shot"]
        # uso a porcentagem de passes como aproximacao da posse de bola
        posse = len(passes) / passes_total * 100
        no_alvo = chutes["shot_outcome"].isin(["Goal", "Saved", "Saved To Post"]).sum()
        xg = chutes["shot_statsbomb_xg"].sum()
        linhas.append(f"{traduzir_time(time)}: {len(chutes)} finalizações ({no_alvo} no alvo), xG {xg:.2f}, "
                      f"{len(passes)} passes ({passes['pass_outcome'].isna().sum()} certos), "
                      f"posse aproximada {posse:.0f}%")
    return "\n".join(linhas)


regras = """Regras:
- Use apenas os fatos enviados. Não invente jogadores, minutos, lances ou placar.
- Escreva os minutos do jeito que estão na lista, inclusive os acréscimos (ex: 45+7').
- Escreva em português, em 2 ou 3 parágrafos curtos.
- Pode usar só o sobrenome ou o nome mais conhecido do jogador."""

prompts = {
    "formal": """Você é um narrador esportivo de um telejornal. Conte como foi a partida em tom formal,
técnico e objetivo, em ordem cronológica, sem gírias e sem exageros.

{regras}

Fatos da partida:
{fatos}

Narração:""",

    "humoristico": """Você é um narrador de futebol bem-humorado, daqueles que fazem piada com tudo.
Conte a partida de um jeito descontraído e criativo, com comparações engraçadas.
O humor está no jeito de contar: os lances, os minutos e o placar têm que ser os reais.
Não invente falas, reações ou lances que não estão na lista.

{regras}

Fatos da partida:
{fatos}

Narração:""",

    "tecnico": """Você é um analista tático de futebol. Faça uma análise detalhada da partida:
como o placar evoluiu, o que os números de cada time mostram (finalizações, xG, passes e posse)
e quais momentos decidiram o jogo. Comente os números, não só repita.
Não cite números que não estão na lista.

{regras}

Fatos da partida:
{fatos}

Números de cada time:
{numeros}

Análise:""",
}

# o humoristico fica com a temperatura um pouco mais alta pra ser mais criativo
temperaturas = {"formal": 0.2, "humoristico": 0.8, "tecnico": 0.3}


def narrar_partida(match_id, estilo, eventos=None):
    if estilo not in estilos:
        raise ValueError(f"Estilo inválido. Use um destes: {', '.join(estilos)}")
    if eventos is None:
        eventos = carregar_partida(match_id)
    fatos = fatos_da_partida(eventos_principais(match_id, eventos), carregar_apelidos(match_id))
    prompt = prompts[estilo].format(regras=regras, fatos=fatos, numeros=numeros_dos_times(eventos))
    return perguntar_llm(prompt, temperatura=temperaturas[estilo])
