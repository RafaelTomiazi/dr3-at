# Exemplos do agente

Perguntas feitas ao agente (app/agente) sobre a final da Copa de 2022, Argentina x França (match_id 3869685).
Para cada uma mostro as ferramentas que o agente escolheu, o que elas devolveram e a resposta final.
Conferi todas as respostas fazendo a mesma conta direto no pandas.

As duas primeiras rodaram com o gemini-3.5-flash. Depois a cota diária gratuita dele acabou (20 pedidos por dia)
e passei o agente para o gemini-3.5-flash-lite, que tem cota separada. As duas últimas rodaram com ele.

## 1. Quem deu mais passes na partida?

Modelo: gemini-3.5-flash

Ferramenta: `ranking_estatistica(tempo='jogo todo', estatistica='passes')`

```
Ranking de passes (jogo todo):
1. Enzo Fernandez (Argentina): 94
2. Nicolás Otamendi (Argentina): 75
3. Cristian Romero (Argentina): 71
4. Aurélien Tchouaméni (France): 69
5. Rodrigo De Paul (Argentina): 68
```

Resposta do agente:

> Quem deu mais passes na partida foi **Enzo Fernández**, com **94 passes**.

Conferência no pandas: No pandas, Enzo Fernandez tem 94 passes, Otamendi 75 e Romero 71. Certo.

## 2. Qual jogador teve mais finalizações no primeiro tempo?

Modelo: gemini-3.5-flash

Ferramenta: `ranking_estatistica(tempo='primeiro tempo', estatistica='finalizacoes')`

```
Ranking de finalizacoes (primeiro tempo):
1. Alexis MacAllister (Argentina): 2
2. Ángel Di María (Argentina): 2
3. Lionel Messi (Argentina): 1
4. Rodrigo De Paul (Argentina): 1
5. Cristian Romero (Argentina): 0
```

Resposta do agente:

> Houve um empate entre **Alexis Mac Allister** e **Ángel Di María**, ambos com 2 finalizações no primeiro tempo.

Conferência no pandas: No pandas, Mac Allister e Di María têm 2 finalizações cada no período 1. Certo, e o agente percebeu o empate.

## 3. Compare Messi e Mbappé nessa partida.

Modelo: gemini-3.5-flash-lite

Ferramenta: `comparar_jogadores(jogador1='Messi', jogador2='Mbappé')`

```
Lionel Messi x Kylian Mbappé
time: Argentina x France
minutos_jogados: 124 x 124
passes: 60 x 27
passes_certos: 49 x 19
finalizacoes: 5 x 6
gols: 2 x 3
desarmes: 2 x 0
dribles: 3 x 11
dribles_certos: 0 x 6
cartoes: [] x []
```

Resposta do agente:

> **Lionel Messi x Kylian Mbappé:**
>
> * **Minutos jogados:** 124 x 124
> * **Passes:** 60 x 27
> * **Passes certos:** 49 x 19
> * **Finalizações:** 5 x 6
> * **Gols:** 2 x 3
> * **Desarmes:** 2 x 0
> * **Dribles (certos):** 3 (0) x 11 (6)
> * **Cartões:** Nenhum x Nenhum

Conferência no pandas: Os números são os mesmos do perfil_jogador e do pandas (60 x 27 passes, 2 x 3 gols, 11 dribles tentados do Mbappé). Certo.

## 4. Quem foi o jogador com mais dribles na partida e quais finalizações ele fez no segundo tempo?

Modelo: gemini-3.5-flash-lite

Ferramenta: `ranking_estatistica(tempo='jogo todo', estatistica='dribles')`

```
Ranking de dribles (jogo todo):
1. Kylian Mbappé (France): 6
2. Ángel Di María (Argentina): 5
3. Kingsley Coman (France): 4
4. Alexis MacAllister (Argentina): 2
5. Marcus Thuram (France): 2
```

Ferramenta: `consultar_eventos(tipo='finalizacoes', tempo='segundo tempo', jogador='Mbappé')`

```
4 eventos de finalizacoes (segundo tempo).
71' Kylian Mbappé (France) - resultado: Off T
80' Kylian Mbappé (France) - resultado: Goal
81' Kylian Mbappé (France) - resultado: Goal
90+3' Kylian Mbappé (France) - resultado: Blocked
```

Resposta do agente:

> O jogador com mais dribles foi Kylian Mbappé, com 6 dribles. 
>
> No segundo tempo, ele fez as seguintes finalizações:
> - 71': Para fora (Off T)
> - 80': Gol
> - 81': Gol
> - 90+3': Bloqueada (Blocked)

Conferência no pandas: No pandas, Mbappé tem 6 dribles certos (Di María 5, Coman 4) e no segundo tempo chutou aos 71' (fora), 80' (gol), 81' (gol) e 90+3' (bloqueado). Certo. O agente usou duas ferramentas em sequência: primeiro achou o jogador no ranking e depois buscou as finalizações dele.
