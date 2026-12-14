import pandas as pd

from app.core.dados import carregar_partida


def estatisticas_partida(eventos):
    # mesma funcao do AT do bloco passado, so tirei a disputa de penaltis
    eventos = eventos[eventos["period"] < 5]
    passes = eventos[eventos["type"] == "Pass"]
    chutes = eventos[eventos["type"] == "Shot"]
    # detalhe do StatsBomb, quando o passe da certo o pass_outcome fica vazio
    passes_certos = passes[passes["pass_outcome"].isna()]
    gols = chutes[chutes["shot_outcome"] == "Goal"]
    return {
        "passes": len(passes),
        "passes_certos": len(passes_certos),
        "chutes": len(chutes),
        "gols": len(gols),
    }


def minuto_texto(minuto, periodo):
    # a StatsBomb conta o minuto corrido, entao o minuto 52 do 1o tempo e na verdade 45+7
    minuto = int(minuto) + 1
    if periodo == 5:
        return "disputa de pênaltis"
    fim_periodo = {1: 45, 2: 90, 3: 105, 4: 120}[periodo]
    if minuto > fim_periodo:
        return f"{fim_periodo}+{minuto - fim_periodo}'"
    return f"{minuto}'"


def lista_gols(eventos):
    jogo = eventos[eventos["period"] < 5]
    gols = []
    for _, chute in jogo[jogo["shot_outcome"] == "Goal"].iterrows():
        # a assistencia e o passe que tem o mesmo id do shot_key_pass_id
        assistencia = None
        passe = eventos[eventos["id"] == chute["shot_key_pass_id"]]
        if len(passe) > 0 and passe["pass_goal_assist"].iloc[0] == True:
            assistencia = passe["player"].iloc[0]
        gols.append({
            "minuto": int(chute["minute"]) + 1,
            "minuto_texto": minuto_texto(chute["minute"], chute["period"]),
            "time": chute["team"],
            "jogador": chute["player"],
            "assistencia": assistencia,
            "penalti": chute["shot_type"] == "Penalty",
        })
    # gol contra aparece como outro tipo de evento
    for _, gc in jogo[jogo["type"] == "Own Goal For"].iterrows():
        gols.append({"minuto": int(gc["minute"]) + 1,
                     "minuto_texto": minuto_texto(gc["minute"], gc["period"]), "time": gc["team"],
                     "jogador": "gol contra", "assistencia": None, "penalti": False})
    return sorted(gols, key=lambda g: g["minuto"])


def lista_cartoes(eventos):
    cartoes = []
    for col in ["foul_committed_card", "bad_behaviour_card"]:
        com_cartao = eventos.dropna(subset=[col])
        for _, ev in com_cartao.iterrows():
            cartoes.append({"minuto": int(ev["minute"]) + 1,
                            "minuto_texto": minuto_texto(ev["minute"], ev["period"]), "time": ev["team"],
                            "jogador": ev["player"], "cartao": ev[col]})
    return sorted(cartoes, key=lambda c: c["minuto"])


def lista_substituicoes(eventos):
    subs = eventos[eventos["type"] == "Substitution"]
    return [{"minuto": int(s["minute"]) + 1, "minuto_texto": minuto_texto(s["minute"], s["period"]),
             "time": s["team"], "saiu": s["player"],
             "entrou": s["substitution_replacement"]} for _, s in subs.iterrows()]


def disputa_penaltis(eventos):
    # so existe se o jogo foi pros penaltis (periodo 5)
    cobrancas = eventos[(eventos["period"] == 5) & (eventos["type"] == "Shot")]
    if len(cobrancas) == 0:
        return None
    return cobrancas[cobrancas["shot_outcome"] == "Goal"].groupby("team").size().to_dict()


def eventos_principais(match_id, eventos=None):
    if eventos is None:
        eventos = carregar_partida(match_id)
    times = eventos["team"].dropna().unique().tolist()
    gols = lista_gols(eventos)
    placar = {t: len([g for g in gols if g["time"] == t]) for t in times}
    return {
        "placar": placar,
        "gols": gols,
        "cartoes": lista_cartoes(eventos),
        "substituicoes": lista_substituicoes(eventos),
        "penaltis": disputa_penaltis(eventos),
    }


# usado na aba Eventos do Streamlit
tipos_tabela = {
    "Gols": "gol",
    "Finalizações": "Shot",
    "Cartões": "cartao",
    "Substituições": "Substitution",
    "Faltas": "Foul Committed",
    "Dribles": "Dribble",
}
nomes_tempos = {1: "1º tempo", 2: "2º tempo", 3: "Prorrogação (1º)", 4: "Prorrogação (2º)", 5: "Pênaltis"}


def tabela_eventos(eventos, tipos, times=None, tempos=None):
    """Monta uma tabela simples com os eventos filtrados por tipo, time e tempo (período)."""
    partes = []
    for tipo in tipos:
        codigo = tipos_tabela[tipo]
        if codigo == "gol":
            df = eventos[(eventos["shot_outcome"] == "Goal") & (eventos["period"] < 5)]
        elif codigo == "cartao":
            df = eventos[eventos["foul_committed_card"].notna() | eventos["bad_behaviour_card"].notna()]
        else:
            df = eventos[eventos["type"] == codigo]
        df = df.copy()
        df["tipo"] = tipo
        partes.append(df)
    if not partes:
        return None

    df = pd.concat(partes)
    if times:
        df = df[df["team"].isin(times)]
    if tempos:
        df = df[df["period"].isin(tempos)]
    df = df.sort_values(["period", "minute", "second"])

    tabela = df[["tipo", "team", "player"]].copy()
    tabela.insert(0, "minuto", [minuto_texto(m, p) for m, p in zip(df["minute"], df["period"])])
    tabela.insert(1, "tempo", df["period"].map(nomes_tempos))
    tabela["detalhe"] = [detalhe_evento(ev) for _, ev in df.iterrows()]
    tabela.columns = ["Minuto", "Tempo", "Tipo", "Time", "Jogador", "Detalhe"]
    return tabela.reset_index(drop=True)


def detalhe_evento(ev):
    if ev["type"] == "Shot":
        return ev["shot_outcome"]
    if ev["type"] == "Substitution":
        return "entrou " + str(ev["substitution_replacement"])
    if isinstance(ev.get("foul_committed_card"), str):
        return ev["foul_committed_card"]
    if isinstance(ev.get("bad_behaviour_card"), str):
        return ev["bad_behaviour_card"]
    if ev["type"] == "Dribble":
        return ev["dribble_outcome"] if isinstance(ev["dribble_outcome"], str) else "Incompleto"
    return ""
