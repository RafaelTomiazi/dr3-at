import unicodedata

from app.core.dados import carregar_partida


def sem_acento(texto):
    # pra achar "Mbappe" mesmo que o nome venha "Mbappé" da StatsBomb
    texto = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def tempo_normal(eventos):
    # o periodo 5 e a disputa de penaltis, que nao conta nas estatisticas da partida
    return eventos[eventos["period"] < 5]


def lista_jogadores(match_id, eventos=None):
    if eventos is None:
        eventos = carregar_partida(match_id)
    jogadores = eventos.dropna(subset=["player"])[["player", "team"]].drop_duplicates()
    return jogadores.sort_values(["team", "player"]).to_dict(orient="records")


def achar_jogador(eventos, nome):
    # aceito parte do nome, porque a StatsBomb usa o nome completo (ex: Lionel Andrés Messi Cuccittini)
    nomes = eventos["player"].dropna().unique()
    for n in nomes:
        if sem_acento(nome) in sem_acento(n):
            return n
    return None


def minutos_jogados(eventos, jogador):
    # o minuto da StatsBomb ja conta os acrescimos, entao o fim do jogo e o ultimo
    # minuto da prorrogacao (ou do 2o tempo), e nao 90 ou 120 cravado
    jogo = tempo_normal(eventos)
    fim = int(jogo["minute"].max())

    titulares = []
    for tatica in eventos[eventos["type"] == "Starting XI"]["tactics"]:
        titulares += [j["player"]["name"] for j in tatica["lineup"]]

    subs = eventos[eventos["type"] == "Substitution"]
    entrou = subs[subs["substitution_replacement"] == jogador]
    saiu = subs[subs["player"] == jogador]

    if jogador in titulares:
        inicio = 0
    elif len(entrou) > 0:
        inicio = int(entrou["minute"].iloc[0])
    else:
        return 0

    if len(saiu) > 0:
        fim = int(saiu["minute"].iloc[0])

    # expulsao tambem tira o jogador do jogo
    vermelho = ["Red Card", "Second Yellow"]
    expulso = jogo[(jogo["player"] == jogador) & (
        jogo["foul_committed_card"].isin(vermelho) | jogo["bad_behaviour_card"].isin(vermelho))]
    if len(expulso) > 0:
        fim = int(expulso["minute"].iloc[0])
    return fim - inicio


def cartoes(acoes):
    lista = []
    for col in ["foul_committed_card", "bad_behaviour_card"]:
        if col in acoes.columns:
            lista += acoes[col].dropna().tolist()
    return lista


def resumo_jogadores(eventos):
    # parti do resumo que fiz no AT do bloco passado e coloquei mais colunas
    df = tempo_normal(eventos).dropna(subset=["player"])
    resumo = df.groupby(["player", "team"]).agg(
        passes=("type", lambda t: (t == "Pass").sum()),
        chutes=("type", lambda t: (t == "Shot").sum()),
    ).reset_index()
    # detalhe do StatsBomb, quando o passe da certo o pass_outcome fica vazio
    certos = df[(df["type"] == "Pass") & df["pass_outcome"].isna()].groupby("player").size()
    gols = df[df["shot_outcome"] == "Goal"].groupby("player").size()
    desarmes = df[df["duel_type"] == "Tackle"].groupby("player").size()
    dribles = df[(df["type"] == "Dribble") & (df["dribble_outcome"] == "Complete")].groupby("player").size()
    resumo["passes_certos"] = resumo["player"].map(certos).fillna(0).astype(int)
    resumo["gols"] = resumo["player"].map(gols).fillna(0).astype(int)
    resumo["desarmes"] = resumo["player"].map(desarmes).fillna(0).astype(int)
    resumo["dribles"] = resumo["player"].map(dribles).fillna(0).astype(int)
    return resumo


def perfil_jogador(match_id, nome, eventos=None):
    if eventos is None:
        eventos = carregar_partida(match_id)
    jogador = achar_jogador(eventos, nome)
    if jogador is None:
        return None

    acoes = tempo_normal(eventos)
    acoes = acoes[acoes["player"] == jogador]
    passes = acoes[acoes["type"] == "Pass"]
    chutes = acoes[acoes["type"] == "Shot"]
    dribles = acoes[acoes["type"] == "Dribble"]

    return {
        "nome": jogador,
        "time": acoes["team"].iloc[0] if len(acoes) > 0 else None,
        "minutos_jogados": minutos_jogados(eventos, jogador),
        "passes": len(passes),
        "passes_certos": int(passes["pass_outcome"].isna().sum()),
        "finalizacoes": len(chutes),
        "gols": int((chutes["shot_outcome"] == "Goal").sum()),
        "desarmes": int((acoes["duel_type"] == "Tackle").sum()),
        "dribles": len(dribles),
        "dribles_certos": int((dribles["dribble_outcome"] == "Complete").sum()),
        "cartoes": cartoes(acoes),
    }
