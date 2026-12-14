# Exemplos da API

Respostas reais da API rodando na minha máquina com `uvicorn app.api.main:app`.
A partida usada é a final da Copa de 2022, Argentina x França (match_id 3869685).
Em algumas listas grandes eu cortei o resultado e deixei "..." no lugar.
O teste do erro 503 foi feito subindo a API sem a GOOGLE_API_KEY.

## Lista de jogadores (cortei a lista)

`GET /players?match_id=3869685`

Status 200

```json
{
  "match_id": 3869685,
  "jogadores": [
    {
      "nome": "Alexis Mac Allister",
      "time": "Argentina"
    },
    {
      "nome": "Cristian Gabriel Romero",
      "time": "Argentina"
    },
    {
      "nome": "Damián Emiliano Martínez",
      "time": "Argentina"
    },
    {
      "nome": "Enzo Fernandez",
      "time": "Argentina"
    },
    "..."
  ]
}
```

## Perfil do jogador

`GET /player_profile?match_id=3869685&player_name=Messi`

Status 200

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

## Perfil sem acento

`GET /player_profile?match_id=3869685&player_name=Mbappe`

Status 200

```json
{
  "nome": "Kylian Mbappé Lottin",
  "time": "France",
  "minutos_jogados": 124,
  "passes": 27,
  "passes_certos": 19,
  "finalizacoes": 6,
  "gols": 3,
  "desarmes": 0,
  "dribles": 11,
  "dribles_certos": 6,
  "cartoes": []
}
```

## Jogador com nome errado (404 com sugestão)

`GET /player_profile?match_id=3869685&player_name=Mesi`

Status 404

```json
{
  "detail": "Jogador 'Mesi' não encontrado nessa partida. Você quis dizer: Lionel Andrés Messi Cuccittini?"
}
```

## Eventos principais

`GET /events?match_id=3869685`

Status 200

```json
{
  "match_id": 3869685,
  "placar": {
    "Argentina": 3,
    "France": 3
  },
  "gols": [
    {
      "minuto": 23,
      "minuto_texto": "23'",
      "time": "Argentina",
      "jogador": "Lionel Andrés Messi Cuccittini",
      "assistencia": null,
      "penalti": true
    },
    {
      "minuto": 36,
      "minuto_texto": "36'",
      "time": "Argentina",
      "jogador": "Ángel Fabián Di María Hernández",
      "assistencia": "Alexis Mac Allister",
      "penalti": false
    },
    {
      "minuto": 80,
      "minuto_texto": "80'",
      "time": "France",
      "jogador": "Kylian Mbappé Lottin",
      "assistencia": null,
      "penalti": true
    },
    {
      "minuto": 81,
      "minuto_texto": "81'",
      "time": "France",
      "jogador": "Kylian Mbappé Lottin",
      "assistencia": "Marcus Thuram",
      "penalti": false
    },
    {
      "minuto": 108,
      "minuto_texto": "108'",
      "time": "Argentina",
      "jogador": "Lionel Andrés Messi Cuccittini",
      "assistencia": null,
      "penalti": false
    },
    {
      "minuto": 118,
      "minuto_texto": "118'",
      "time": "France",
      "jogador": "Kylian Mbappé Lottin",
      "assistencia": null,
      "penalti": true
    }
  ],
  "cartoes": [
    {
      "minuto": 52,
      "minuto_texto": "45+7'",
      "time": "Argentina",
      "jogador": "Enzo Fernandez",
      "cartao": "Yellow Card"
    },
    {
      "minuto": 55,
      "minuto_texto": "55'",
      "time": "France",
      "jogador": "Adrien Rabiot",
      "cartao": "Yellow Card"
    },
    "..."
  ],
  "substituicoes": [
    {
      "minuto": 41,
      "minuto_texto": "41'",
      "time": "France",
      "saiu": "Ousmane Dembélé",
      "entrou": "Randal Kolo Muani"
    },
    {
      "minuto": 42,
      "minuto_texto": "42'",
      "time": "France",
      "saiu": "Olivier Giroud",
      "entrou": "Marcus Thuram"
    },
    "..."
  ],
  "penaltis": {
    "Argentina": 4,
    "France": 2
  }
}
```

## Partida que não existe (404)

`GET /events?match_id=999999`

Status 404

```json
{
  "detail": "Partida 999999 não encontrada nos dados abertos da StatsBomb."
}
```

## Resumo da partida

`GET /match_summary?match_id=3869685`

Status 200 (28.3 s)

```json
{
  "match_id": 3869685,
  "resumo": "Argentina e França empataram em 3 a 3 no tempo regulamentar e na prorrogação. Os gols argentinos foram marcados por Lionel Messi, que balançou as redes duas vezes, e Ángel Di María, com assistência de Alexis MacAllister. A França respondeu com três gols de Kylian Mbappé, contando com passe de Marcus Thuram em um dos lances. Na disputa de pênaltis, a Argentina venceu por 4 a 2."
}
```

## Resumo de novo (vem da memória, sem chamar o Gemini)

`GET /match_summary?match_id=3869685`

Status 200 (0.0 s)

```json
{
  "match_id": 3869685,
  "resumo": "Argentina e França empataram em 3 a 3 no tempo regulamentar e na prorrogação. Os gols argentinos foram marcados por Lionel Messi, que balançou as redes duas vezes, e Ángel Di María, com assistência de Alexis MacAllister. A França respondeu com três gols de Kylian Mbappé, contando com passe de Marcus Thuram em um dos lances. Na disputa de pênaltis, a Argentina venceu por 4 a 2."
}
```

## Narração formal

`GET /narration?match_id=3869685&estilo=formal`

Status 200 (10.6 s)

```json
{
  "match_id": 3869685,
  "estilo": "formal",
  "narracao": "A seleção argentina abriu o placar aos 23' com gol de pênalti de Lionel Messi. Aos 36', Ángel Di María ampliou a vantagem argentina após receber assistência de Alexis MacAllister. No encerramento da primeira etapa, aos 45+7', Enzo Fernandez foi advertido com cartão amarelo. No segundo tempo, Adrien Rabiot recebeu cartão amarelo aos 55'. A França reagiu com dois gols de Kylian Mbappé: o primeiro em cobrança de pênalti aos 80' e o segundo aos 81', com assistência de Marcus Thuram.\n\nAinda no tempo regulamentar, três cartões amarelos foram aplicados: Marcus Thuram aos 87', Olivier Giroud aos 90+5' e Marcos Acuña aos 90+8'. Na prorrogação, Lionel Messi marcou aos 108' para a Argentina. Em seguida, novos cartões amarelos foram mostrados para Leandro Paredes, aos 114', e Gonzalo Montiel, aos 116'. Aos 118', Kylian Mbappé empatou novamente a partida em cobrança de pênalti, selando o placar de 3 a 3.\n\nCom o empate, a decisão foi para a disputa de pênaltis. Durante a série de cobranças, Emiliano Martínez recebeu cartão amarelo. A Argentina venceu a disputa por 4 a 2 contra a França."
}
```

## Narração humorística

`GET /narration?match_id=3869685&estilo=humoristico`

Status 200 (10.3 s)

```json
{
  "match_id": 3869685,
  "estilo": "humoristico",
  "narracao": "Meus amigos, que loucura de jogo! A Argentina começou parecendo carro zero na subida: aos 23', Messi guardou de pênalti mais frio que picolé de chuchu. Aos 36', MacAllister deu a assistência e Di María mandou pra rede. Pra fechar o primeiro tempo num clima mais quente que pastel de feira, Enzo Fernandez levou cartão amarelo aos 45+7'. \n\nNa etapa final, Rabiot levou amarelo aos 55' e a França resolveu ligar o turbo! Aos 80', Mbappé guardou o dele de pênalti e, já aos 81', aproveitou o passe de Thuram pra empatar num piscar de olhos. Aí o juiz distribuiu amarelo mais rápido que panfleteiro no centro: Thuram aos 87', Giroud aos 90+5' e Acuña aos 90+8'. Na prorrogação, Messi fez outro gol aos 108', mas Paredes aos 114' e Montiel aos 116' foram amarelados. Pra fechar o nó tático, aos 118', Mbappé guardou mais um de pênalti, cravando o inacreditável Argentina 3 x 3 França!\n\nNa disputa de pênaltis, sobrou cartão amarelo até pro goleiro Martínez não ficar de fora da festa. Mas quando a poeira baixou, deu Argentina 4 x 2 França nos pênaltis!"
}
```

## Narração técnica

`GET /narration?match_id=3869685&estilo=tecnico`

Status 200 (12.6 s)

```json
{
  "match_id": 3869685,
  "estilo": "tecnico",
  "narracao": "A partida teve uma evolução dramática no placar e momentos decisivos marcados pelo protagonismo de Messi e Mbappé. A Argentina dominou o início e abriu vantagem com gol de pênalti de Messi aos 23' e de Di María aos 36', após assistência de MacAllister. A França reagiu na reta final do tempo regulamentar: Mbappé marcou de pênalti aos 80' e empatou o jogo logo em seguida, aos 81', com assistência de Thuram. Na prorrogação, Messi recolocou a Argentina em vantagem aos 108', mas Mbappé empatou novamente aos 118' em outra cobrança de pênalti. O confronto tenso se estendeu até a disputa de pênaltis, na qual a Argentina venceu por 4 x 2.\n\nOs números do jogo explicam a dinâmica em campo. A Argentina manteve um controle maior das ações com posse aproximada de 55% e 693 passes (560 certos), conseguindo criar o dobro de finalizações da rival: foram 20 finalizações (10 no alvo), o que gerou um xG de 2.76 e refletiu seu volume ofensivo superior. Por outro lado, a França, mesmo com menor posse (45%) e 570 passes (434 certos), mostrou alta eficiência e letalidade ao produzir um xG de 2.27 com apenas 10 finalizações (5 no alvo). O clima tenso do jogo se traduziu nos cartões amarelos para Enzo Fernandez aos 45+7', Rabiot aos 55', Thuram aos 87', Giroud aos 90+5', Acuña aos 90+8', Paredes aos 114', Montiel aos 116' e Emiliano Martínez na disputa de pênaltis."
}
```

## Estilo inválido (422)

`GET /narration?match_id=3869685&estilo=poetico`

Status 422 (0.0 s)

```json
{
  "detail": [
    {
      "type": "enum",
      "loc": [
        "query",
        "estilo"
      ],
      "msg": "Input should be 'formal', 'humoristico' or 'tecnico'",
      "input": "poetico",
      "ctx": {
        "expected": "'formal', 'humoristico' or 'tecnico'"
      }
    }
  ]
}
```

## Sem chave do Gemini (503)

`GET /match_summary?match_id=3869685`

Status 503 (1.3 s)

```json
{
  "detail": "Não encontrei a GOOGLE_API_KEY. Coloque a chave no arquivo .env (veja o .env.example)."
}
```
