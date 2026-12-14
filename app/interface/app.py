import os
import sys

# o streamlit roda o arquivo de dentro de app/interface, entao coloco a raiz do projeto no path
# pra conseguir importar o app.core (insert no comeco, senao o proprio app.py e achado no lugar da pasta app)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import streamlit as st

from app.agente.agente import criar_agente, perguntar
from app.core import dados
from app.core.eventos import eventos_principais, nomes_tempos, tabela_eventos, tipos_tabela
from app.core.jogadores import lista_jogadores, perfil_jogador
from app.core.llm import ErroLLM
from app.core.narracao import narrar_partida
from app.core.resumo import resumir_partida
from app.interface import graficos

st.set_page_config(page_title="Análise de partidas", layout="wide")


# ---------- cache (so aqui na interface, o app/core nao sabe do streamlit) ----------

@st.cache_data(ttl=3600)
def carregar_competicoes():
    return dados.listar_competicoes()


@st.cache_data(ttl=3600)
def carregar_partidas(competition_id, season_id):
    return dados.listar_partidas(competition_id, season_id)


# os eventos sao a parte pesada (uns 4 mil por jogo), por isso o cache aqui ajuda bastante
@st.cache_data(ttl=3600)
def carregar_eventos(match_id):
    eventos = dados.carregar_partida(match_id)
    # location vem como lista [x, y], separo em duas colunas pros graficos
    eventos["x"] = eventos["location"].apply(lambda v: v[0] if isinstance(v, list) else None)
    eventos["y"] = eventos["location"].apply(lambda v: v[1] if isinstance(v, list) else None)
    return eventos


@st.cache_data(ttl=3600)
def carregar_apelidos(match_id):
    return dados.carregar_apelidos(match_id)


# a cota gratis do Gemini e pequena, entao o texto gerado fica guardado por partida
# (o _ na frente faz o streamlit nao tentar usar o DataFrame como chave do cache)
@st.cache_data(ttl=3600 * 12, show_spinner=False)
def gerar_resumo(match_id, _eventos):
    return resumir_partida(match_id, _eventos)


@st.cache_data(ttl=3600 * 12, show_spinner=False)
def gerar_narracao(match_id, estilo, _eventos):
    return narrar_partida(match_id, estilo, _eventos)


# ---------- barra lateral (veio da pagina Partida do AT passado) ----------

def indice_salvo(opcoes, chave):
    # quando voltava pra essa pagina o selectbox voltava pro primeiro item
    # entao guardo a escolha no session_state e uso ela como index
    salvo = st.session_state.get(chave)
    return opcoes.index(salvo) if salvo in opcoes else 0


def barra_lateral():
    st.sidebar.header("Escolha a partida")

    competicoes = carregar_competicoes().copy()
    competicoes["nome"] = competicoes["competition_name"] + " - " + competicoes["season_name"]
    nomes = competicoes["nome"].tolist()
    # deixo a Copa de 2022 como padrao, porque e a partida que usei nos testes
    if "comp_nome" not in st.session_state and "FIFA World Cup - 2022" in nomes:
        st.session_state["comp_nome"] = "FIFA World Cup - 2022"
    nome_comp = st.sidebar.selectbox("Campeonato e temporada", nomes, index=indice_salvo(nomes, "comp_nome"))
    st.session_state["comp_nome"] = nome_comp
    linha_comp = competicoes[competicoes["nome"] == nome_comp].iloc[0]

    partidas = carregar_partidas(int(linha_comp["competition_id"]), int(linha_comp["season_id"])).copy()
    partidas["confronto"] = (
        partidas["home_team"] + " x " + partidas["away_team"]
        + " (" + partidas["home_score"].astype(str) + "-" + partidas["away_score"].astype(str) + ")"
        + " - " + partidas["match_date"].astype(str)
    )
    confrontos = partidas["confronto"].tolist()[::-1]  # mais recentes primeiro
    confronto = st.sidebar.selectbox("Partida", confrontos, index=indice_salvo(confrontos, "confronto"))
    st.session_state["confronto"] = confronto
    match_id = int(partidas[partidas["confronto"] == confronto]["match_id"].iloc[0])

    # tambem da pra digitar o match_id direto
    digitado = st.sidebar.text_input("Ou digite o match_id", "")
    if digitado.strip():
        if digitado.strip().isdigit():
            match_id = int(digitado.strip())
        else:
            st.sidebar.error("O match_id tem que ser um número.")
    st.sidebar.caption(f"match_id em uso: {match_id}")
    return match_id


# ---------- abas ----------

def aba_resumo(match_id, eventos, apelidos):
    principais = eventos_principais(match_id, eventos)
    times = list(principais["placar"].keys())
    c1, c2, c3 = st.columns(3)
    c1.metric(times[0], principais["placar"][times[0]], border=True)
    c2.metric(times[1], principais["placar"][times[1]], border=True)
    if principais["penaltis"]:
        p = principais["penaltis"]
        c3.metric("Pênaltis", f"{p.get(times[0], 0)} x {p.get(times[1], 0)}", border=True)

    st.subheader("Gols")
    if not principais["gols"]:
        st.write("Nenhum gol na partida.")
    for g in principais["gols"]:
        texto = f"{g['minuto_texto']} - {apelidos.get(g['jogador'], g['jogador'])} ({g['time']})"
        if g["penalti"]:
            texto += ", de pênalti"
        if g["assistencia"]:
            texto += f", assistência de {apelidos.get(g['assistencia'], g['assistencia'])}"
        st.write(texto)

    st.subheader("Resumo em texto")
    st.caption("O resumo é gerado pelo Gemini só com os eventos principais (placar, gols, cartões e pênaltis).")
    if st.button("Gerar resumo"):
        with st.spinner("Escrevendo o resumo..."):
            try:
                st.success(gerar_resumo(match_id, eventos))
            except ErroLLM as erro:
                st.error(str(erro))


def aba_narracao(match_id, eventos):
    estilos = {"Formal": "formal", "Humorístico": "humoristico", "Técnico": "tecnico"}
    escolha = st.radio("Estilo da narração", list(estilos.keys()), horizontal=True)
    st.caption("Formal: técnico e objetivo. Humorístico: descontraído e criativo. "
               "Técnico: análise com finalizações, xG, passes e posse.")
    if st.button("Narrar partida"):
        with st.spinner("Narrando..."):
            try:
                st.write(gerar_narracao(match_id, estilos[escolha], eventos))
            except ErroLLM as erro:
                st.error(str(erro))


def aba_eventos(eventos):
    # pensei em filtrar direto mas preferi form pra nao recarregar a tabela a cada clique
    with st.form("filtros"):
        c1, c2, c3 = st.columns(3)
        tipos = c1.multiselect("Tipo de evento", list(tipos_tabela.keys()), default=["Gols", "Cartões"], placeholder="Escolha")
        times = c2.multiselect("Time", eventos["team"].dropna().unique().tolist(), placeholder="Todos")
        periodos = sorted(eventos["period"].unique())
        tempos = c3.multiselect("Tempo", periodos, format_func=lambda p: nomes_tempos.get(p, str(p)), placeholder="Todos")
        st.form_submit_button("Aplicar filtros")

    if not tipos:
        st.info("Escolha pelo menos um tipo de evento.")
        return
    tabela = tabela_eventos(eventos, tipos, times, tempos)
    st.write(f"{len(tabela)} eventos encontrados.")
    # altura pra caber umas 20 linhas sem precisar rolar
    st.dataframe(tabela, hide_index=True, height=min(35 * (len(tabela) + 1) + 3, 740))
    st.download_button("Baixar em CSV", tabela.to_csv(index=False).encode("utf-8"),
                       "eventos_filtrados.csv", "text/csv")


def mostrar_perfil(perfil):
    st.table({
        "Estatística": ["Time", "Minutos jogados", "Passes", "Passes certos", "Finalizações", "Gols",
                        "Desarmes", "Dribles", "Dribles certos", "Cartões"],
        # tudo como texto, senao o streamlit reclama de misturar numero com texto na mesma coluna
        "Valor": [str(v) for v in [perfil["time"], perfil["minutos_jogados"], perfil["passes"],
                                   perfil["passes_certos"], perfil["finalizacoes"], perfil["gols"],
                                   perfil["desarmes"], perfil["dribles"], perfil["dribles_certos"],
                                   ", ".join(perfil["cartoes"]) or "nenhum"]],
    })


def aba_jogador(match_id, eventos, nomes, apelidos):
    jogador = st.selectbox("Jogador", nomes, format_func=lambda n: apelidos.get(n, n),
                           index=indice_salvo(nomes, "jogador"))
    st.session_state["jogador"] = jogador
    perfil = perfil_jogador(match_id, jogador, eventos)

    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.subheader(apelidos.get(jogador, jogador))
        mostrar_perfil(perfil)
        with st.expander("Ver em JSON"):
            st.json(perfil)
    with col_b:
        st.plotly_chart(graficos.barras_perfil(perfil))

    do_jogador = eventos[(eventos["player"] == jogador) & (eventos["period"] < 5)]
    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("**Mapa de passes**")
        st.pyplot(graficos.mapa_passes(do_jogador[do_jogador["type"] == "Pass"]))
        st.caption("Azul = passe certo, vermelho = passe errado.")
    with col_d:
        st.markdown("**Onde ele atuou no campo**")
        com_posicao = do_jogador.dropna(subset=["x", "y"])
        if len(com_posicao) > 2:
            st.pyplot(graficos.mapa_calor(com_posicao))
            st.caption("Número de ações em cada parte do campo (ataque pra direita).")
        else:
            st.info("Poucas ações desse jogador pra desenhar o mapa de calor.")


def aba_comparacao(match_id, eventos, nomes, apelidos):
    c1, c2 = st.columns(2)
    padrao_a = next((i for i, n in enumerate(nomes) if "Messi" in n), 0)
    padrao_b = next((i for i, n in enumerate(nomes) if "Mbapp" in n), 1 if len(nomes) > 1 else 0)
    a = c1.selectbox("Jogador 1", nomes, index=padrao_a, format_func=lambda n: apelidos.get(n, n))
    b = c2.selectbox("Jogador 2", nomes, index=padrao_b, format_func=lambda n: apelidos.get(n, n))

    perfil_a = perfil_jogador(match_id, a, eventos)
    perfil_b = perfil_jogador(match_id, b, eventos)
    nome_a, nome_b = apelidos.get(a, a), apelidos.get(b, b)

    campos = ["time", "minutos_jogados", "passes", "passes_certos", "finalizacoes", "gols",
              "desarmes", "dribles", "dribles_certos"]
    st.dataframe({"estatística": campos, nome_a: [str(perfil_a[c]) for c in campos],
                  nome_b: [str(perfil_b[c]) for c in campos]}, hide_index=True)
    st.plotly_chart(graficos.barras_comparacao(perfil_a, perfil_b, nome_a, nome_b))


def aba_agente(match_id, eventos):
    st.caption("Faça perguntas sobre a partida. O agente escolhe as ferramentas (consultar eventos, "
               "ranking de estatística e comparar jogadores), que fazem as contas em pandas.")
    st.caption("Exemplos: Quem deu mais passes na partida? Qual jogador teve mais finalizações no primeiro tempo?")

    chave = f"conversa_{match_id}"
    if chave not in st.session_state:
        st.session_state[chave] = []
    for msg in st.session_state[chave]:
        with st.chat_message(msg["papel"]):
            st.write(msg["texto"])
            for passo in msg.get("passos", []):
                with st.expander(f"Ferramenta usada: {passo['ferramenta']}"):
                    st.write(passo["argumentos"])
                    st.code(passo.get("resultado", ""))

    pergunta = st.chat_input("Sua pergunta")
    if pergunta:
        st.session_state[chave].append({"papel": "user", "texto": pergunta})
        with st.spinner("Pensando..."):
            try:
                resposta, passos = perguntar(criar_agente(match_id, eventos), pergunta)
            except ErroLLM as erro:
                resposta, passos = str(erro), []
        st.session_state[chave].append({"papel": "assistant", "texto": resposta, "passos": passos})
        st.rerun()


# ---------- pagina ----------

st.title("Análise de partidas de futebol")
match_id = barra_lateral()

try:
    with st.spinner("Baixando eventos da partida..."):
        eventos = carregar_eventos(match_id)
        apelidos = carregar_apelidos(match_id)
except Exception:
    st.error(f"Não consegui carregar a partida {match_id}. Confira se o match_id existe nos dados abertos da StatsBomb.")
    st.stop()

nomes = [j["player"] for j in lista_jogadores(match_id, eventos)]

abas = st.tabs(["Resumo", "Narração", "Eventos", "Jogador", "Comparação", "Agente"])
with abas[0]:
    aba_resumo(match_id, eventos, apelidos)
with abas[1]:
    aba_narracao(match_id, eventos)
with abas[2]:
    aba_eventos(eventos)
with abas[3]:
    aba_jogador(match_id, eventos, nomes, apelidos)
with abas[4]:
    aba_comparacao(match_id, eventos, nomes, apelidos)
with abas[5]:
    aba_agente(match_id, eventos)
