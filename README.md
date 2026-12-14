# Análise de partidas de futebol com StatsBomb, FastAPI, Streamlit e LangChain

Repositório: https://github.com/RafaelTomiazi/dr3-at

Este é o meu Assessment da disciplina Desenvolvimento de Data-Driven Apps com Python (Infnet).

## Objetivo

Fiz uma aplicação que analisa partidas de futebol usando os dados abertos da StatsBomb. Ela tem duas versões
independentes que cobrem as mesmas funcionalidades:

- uma API em FastAPI, com os endpoints de perfil de jogador, eventos, resumo e narração da partida;
- uma interface em Streamlit, onde dá para escolher a partida, filtrar eventos, ver o perfil e comparar jogadores,
  gerar o resumo e a narração e conversar com um agente ReAct feito com LangChain.

As funcionalidades principais são:

- perfil de um jogador na partida (minutos, passes, finalizações, gols, desarmes, dribles e cartões), sem LLM;
- resumo da partida em texto, gerado pelo Gemini a partir dos eventos principais;
- narração da partida em três estilos: formal, humorístico e técnico;
- agente que responde perguntas como "Quem deu mais passes na partida?" usando ferramentas que fazem as contas em pandas.

Usei como exemplo a final da Copa do Mundo de 2022, Argentina 3 x 3 França (4 x 2 nos pênaltis), match_id 3869685.

## Estrutura das pastas

```
app/
  core/         dados e LLM (não depende de FastAPI nem de Streamlit)
    dados.py        carrega eventos, escalação, competições e partidas da StatsBomb
    eventos.py      eventos principais (placar, gols, cartões, substituições, pênaltis) e tabela de eventos
    jogadores.py    perfil do jogador, lista de jogadores e resumo por jogador
    llm.py          cliente do Gemini com tratamento de erro
    resumo.py       resumo da partida (prompt do resumo)
    narracao.py     narração nos três estilos (um prompt para cada)
  api/          FastAPI
    main.py         endpoints
    schemas.py      modelos do Pydantic para entrada e saída
  interface/    Streamlit
    app.py          aplicação com as abas
    graficos.py     mapas de passes e de calor e gráficos de barras
  agente/       LangChain
    ferramentas.py  ferramentas do agente
    agente.py       agente ReAct
docs/
  exemplos_api.md     respostas reais da API
  exemplos_llm.md     resumo e narrações geradas
  exemplos_agente.md  perguntas ao agente com as ferramentas usadas
  prints/             prints da interface e do /docs da API
requirements.txt
.env.example
```

## Como configurar

Usei Python 3.13 (precisa ser 3.10 ou mais novo).

```
python -m venv venv
venv\Scripts\activate          (no Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
```

Depois copie o `.env.example` para `.env` e coloque a sua chave do Gemini (dá para criar uma grátis no Google AI Studio):

```
GOOGLE_API_KEY=sua_chave
MODELO_GEMINI=gemini-3.5-flash
MODELO_AGENTE=gemini-3.5-flash-lite
```

As duas linhas de modelo são opcionais. Se não estiverem no `.env`, o código usa esses mesmos valores.
Os dados da StatsBomb são abertos, então não precisa de login.

## Como rodar

Todos os comandos são rodados na pasta raiz do projeto.

API:

```
uvicorn app.api.main:app --reload
```

A documentação fica em http://127.0.0.1:8000/docs, com a descrição e um exemplo de cada endpoint.

Streamlit:

```
streamlit run app/interface/app.py
```

A interface abre em http://localhost:8501. Na barra lateral eu escolho o campeonato e a partida (ou digito o match_id) e
as abas são Resumo, Narração, Eventos, Jogador, Comparação e Agente.

## Exemplos de entrada e saída

Todos os exemplos abaixo são reais, tirados da final de 2022. As respostas completas estão na pasta `docs`.

### Carregar a partida (etapa 1)

```python
from app.core.dados import carregar_partida
eventos = carregar_partida(3869685)
print(len(eventos))   # 4407
```

### Perfil do jogador (sem LLM)

Entrada: `GET /player_profile?match_id=3869685&player_name=Messi`
(ou `perfil_jogador(3869685, "Messi")` no Python)

```json
{
  "nome": "Lionel Andrés Messi Cuccittini",
  "time": "Argentina",
  "minutos_jogados": 124,
  "passes": 60,
  "passes_certos": 49,
  "finalizacoes": 5,
  "gols": 2,
  "desarmes": 2,
  "dribles": 3,
  "dribles_certos": 0,
  "cartoes": []
}
```

O nome pode ser só uma parte e sem acento ("Mbappe" acha o Kylian Mbappé Lottin). Se o nome não existir, a API devolve
404 com uma sugestão:

```json
{"detail": "Jogador 'Mesi' não encontrado nessa partida. Você quis dizer: Lionel Andrés Messi Cuccittini?"}
```

### Eventos principais

Entrada: `GET /events?match_id=3869685` (ou `eventos_principais(3869685)`)

```json
{
  "match_id": 3869685,
  "placar": {"Argentina": 3, "France": 3},
  "gols": [
    {"minuto": 23, "minuto_texto": "23'", "time": "Argentina", "jogador": "Lionel Andrés Messi Cuccittini",
     "assistencia": null, "penalti": true},
    {"minuto": 36, "minuto_texto": "36'", "time": "Argentina", "jogador": "Ángel Fabián Di María Hernández",
     "assistencia": "Alexis Mac Allister", "penalti": false},
    "..."
  ],
  "cartoes": ["..."],
  "substituicoes": ["..."],
  "penaltis": {"Argentina": 4, "France": 2}
}
```

### Resumo da partida (LLM)

Entrada: `GET /match_summary?match_id=3869685` (ou `resumir_partida(3869685)`)

```json
{
  "match_id": 3869685,
  "resumo": "Argentina e França empataram em 3 a 3 no tempo regulamentar e na prorrogação. Os gols argentinos foram marcados por Lionel Messi, que balançou as redes duas vezes, e Ángel Di María, com assistência de Alexis MacAllister. A França respondeu com três gols de Kylian Mbappé, contando com passe de Marcus Thuram em um dos lances. Na disputa de pênaltis, a Argentina venceu por 4 a 2."
}
```

### Narração (LLM)

Entrada: `GET /narration?match_id=3869685&estilo=humoristico` (ou `narrar_partida(3869685, "humoristico")`).
O estilo pode ser `formal`, `humoristico` ou `tecnico`. Qualquer outro valor dá erro 422.

Trecho da resposta:

> Meus amigos, que loucura de jogo! A Argentina começou parecendo carro zero na subida: aos 23', Messi guardou de
> pênalti mais frio que picolé de chuchu. Aos 36', MacAllister deu a assistência e Di María mandou pra rede. [...]
> Mas quando a poeira baixou, deu Argentina 4 x 2 França nos pênaltis!

As três narrações completas estão em `docs/exemplos_api.md`.

### Agente

Pergunta: "Qual jogador teve mais finalizações no primeiro tempo?"

Ferramenta escolhida: `ranking_estatistica(estatistica="finalizacoes", tempo="primeiro tempo")`

Resposta: "Houve um empate entre Alexis Mac Allister e Ángel Di María, ambos com 2 finalizações no primeiro tempo."

As ferramentas do agente são:

- `consultar_eventos(tipo, jogador, tempo)`: lista gols, finalizações, passes, cartões etc., filtrando por jogador e tempo;
- `ranking_estatistica(estatistica, tempo)`: os 5 jogadores com mais passes, finalizações, gols, desarmes ou dribles;
- `comparar_jogadores(jogador1, jogador2)`: as estatísticas dos dois lado a lado.

O tempo pode ser primeiro tempo, segundo tempo, prorrogação ou jogo todo. As ferramentas buscam os dados na API da
StatsBomb (pela biblioteca statsbombpy) e fazem as contas em pandas, e o modelo só decide qual ferramenta usar e explica
o resultado. O agente não passa pela minha FastAPI: a FastAPI expõe as mesmas funções do app/core por outra via, e as
duas versões (API e Streamlit com o agente) são independentes, como o enunciado pede. As 4 perguntas que testei (incluindo uma comparação Messi x Mbappé e
uma pergunta que precisa de duas ferramentas) estão em `docs/exemplos_agente.md`, e conferi todas com o pandas.

### Erros da API

- partida que não existe: 404 ("Partida 999999 não encontrada nos dados abertos da StatsBomb.");
- jogador que não existe: 404, com sugestão de nomes parecidos;
- entrada inválida (match_id negativo, estilo errado): 422, pela validação do Pydantic;
- problema no Gemini (sem chave, cota estourada, demora ou sobrecarga): 503 com uma mensagem clara.

## Telas

Aba Resumo, com o placar, os gols e o resumo gerado pelo Gemini:

![Resumo](docs/prints/01_resumo.png)

Aba Narração (no dia do print o Google respondeu que o Gemini estava sobrecarregado e depois a cota grátis do dia acabou, então aparece a mensagem de erro tratada; os textos das narrações estão em docs/exemplos_api.md):

![Narração](docs/prints/02_narracao.png)

Aba Eventos, com os filtros por tipo, time e tempo:

![Eventos](docs/prints/03_eventos.png)

Aba Jogador, com o perfil e os gráficos:

![Jogador](docs/prints/04_jogador.png)

Aba Comparação entre dois jogadores:

![Comparação](docs/prints/05_comparacao.png)

Aba Agente respondendo uma pergunta:

![Agente](docs/prints/06_agente.png)

Documentação da API no /docs e a resposta do /player_profile:

![API docs](docs/prints/07_api_docs.png)

![Perfil pela API](docs/prints/08_api_player_profile.png)

## Como fiz os prompts

Mando para o modelo só os eventos principais em texto (placar, gols com minuto e assistência, cartões e disputa de
pênaltis), e não os mais de 4 mil eventos da partida. Os nomes vão pelo apelido da escalação (Messi, Di María, Mbappé)
e os times e cartões vão traduzidos.

O que usei nos prompts:

- papel: no resumo o modelo é um jornalista esportivo; na narração é um narrador de telejornal (formal), um narrador
  bem-humorado (humorístico) ou um analista tático (técnico);
- regras contra inventar: usar só os fatos enviados e não inventar jogadores, minutos, lances ou placar. No humorístico
  acrescentei "não invente falas, reações ou lances que não estão na lista" e no técnico "não cite números que não estão
  na lista";
- exemplo de estilo: o resumo leva o exemplo do enunciado ("O time A venceu o time B por 3 a 1...");
- formato: um parágrafo no resumo e 2 ou 3 parágrafos curtos na narração;
- um prompt e uma temperatura para cada estilo: formal 0.2, humorístico 0.8 e técnico 0.3 (o resumo usa 0.2);
- o estilo técnico recebe também números que eu calculo em pandas (finalizações, chutes no alvo, xG, passes e posse
  aproximada pela porcentagem de passes).

Conferi todos os textos contra os eventos. Na primeira rodada a narração formal escreveu "aos 47 minutos dos acréscimos"
para um cartão que foi aos 45+7'. Corrigi de dois jeitos: passei a mandar os minutos de acréscimo já no formato 45+7'
(a StatsBomb conta o minuto corrido, então esse cartão vem como minuto 52) e acrescentei a regra "escreva os minutos do
jeito que estão na lista, inclusive os acréscimos". Depois disso os três estilos saíram com os minutos certos.

## Observações

- Os minutos jogados de quem jogou a partida inteira saem 124 e não 120, porque a StatsBomb conta os acréscimos no
  minuto. A prorrogação da final terminou no minuto 124 dos dados. Calculo os minutos pela escalação inicial, pelas
  substituições e pelas expulsões.
- A disputa de pênaltis (período 5 na StatsBomb) não entra nas estatísticas dos jogadores nem no placar, só aparece
  separada como "pênaltis".
- O plano grátis do Gemini tem limite de 5 pedidos por minuto e 20 por dia no gemini-3.5-flash. Por isso a API guarda
  em memória os eventos e os textos já gerados (por partida e estilo), e o Streamlit usa `st.cache_data` e só chama o
  modelo quando clico no botão.
- O agente usa o gemini-3.5-flash-lite, que tem uma cota separada. Fiz essa troca quando a cota diária do flash acabou
  durante os testes do agente. Esse modelo ignora o parâmetro de temperatura (a biblioteca avisa isso), mas para o agente
  não faz diferença, porque as contas são feitas pelas ferramentas.
- O Google às vezes devolve erro 503 dizendo que o modelo está sobrecarregado. Nesse caso a API e o Streamlit mostram a
  mensagem e é só tentar de novo depois de alguns minutos.
- Reaproveitei do meu AT do bloco passado a barra lateral de escolha da partida, os mapas de passes e de calor e as
  funções de resumo por jogador.
