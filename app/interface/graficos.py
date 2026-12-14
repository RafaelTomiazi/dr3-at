# graficos que eu ja tinha feito no AT do bloco passado (mapa de passes e de calor)
# mais os graficos de barra do perfil e da comparacao
import plotly.express as px
from mplsoccer import Pitch


def mapa_passes(passes, figsize=(7, 4.5)):
    campo = Pitch(pitch_type="statsbomb", line_color="black")
    fig, ax = campo.draw(figsize=figsize)
    for _, p in passes.iterrows():
        if isinstance(p["location"], list) and isinstance(p["pass_end_location"], list):
            # se pass_outcome tem texto o passe deu errado, senao deu certo
            cor = "red" if isinstance(p["pass_outcome"], str) else "blue"
            campo.arrows(p["location"][0], p["location"][1],
                         p["pass_end_location"][0], p["pass_end_location"][1],
                         ax=ax, color=cor, width=1, headwidth=4, alpha=0.5)
    return fig


def mapa_calor(acoes):
    # tinha feito com kdeplot do seaborn num grafico comum, mas o heatmap do
    # mplsoccer (tirei da galeria deles) ja desenha o campo por baixo e fica mais claro
    campo = Pitch(pitch_type="statsbomb", line_zorder=2, line_color="black")
    fig, ax = campo.draw(figsize=(7, 4.5))
    stats = campo.bin_statistic(acoes["x"], acoes["y"], statistic="count", bins=(6, 5))
    campo.heatmap(stats, ax=ax, cmap="Reds", edgecolors="white")
    campo.label_heatmap(stats, ax=ax, color="black", fontsize=10, ha="center", va="center",
                        str_format="{:.0f}")
    return fig


def barras_perfil(perfil):
    campos = ["passes", "passes_certos", "finalizacoes", "gols", "desarmes", "dribles"]
    fig = px.bar(x=campos, y=[perfil[c] for c in campos], text=[perfil[c] for c in campos],
                 labels={"x": "", "y": "quantidade"})
    fig.update_layout(height=350)
    return fig


def barras_comparacao(perfil_a, perfil_b, nome_a, nome_b):
    campos = ["passes", "passes_certos", "finalizacoes", "gols", "desarmes", "dribles"]
    linhas = []
    for nome, perfil in [(nome_a, perfil_a), (nome_b, perfil_b)]:
        for c in campos:
            linhas.append({"jogador": nome, "estatistica": c, "valor": perfil[c]})
    fig = px.bar(linhas, x="estatistica", y="valor", color="jogador", barmode="group", text="valor")
    fig.update_layout(height=380, xaxis_title="", yaxis_title="quantidade")
    return fig
