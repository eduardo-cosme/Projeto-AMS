# Tamanho de amostra — o que os 60 casos do AMS compram

Cálculo: `d3/ao1/comum/amostra.py` (`casos_para_diferenca`, `poder_para`). Executado no notebook `notebooks/03-estatistica.ipynb`, seção 3.

**Taxa de base declarada:** acerto da variante A (linha de base) = **47/60 = 0,7833**. Poder 80%, significância 5% (bilateral), correlação 0,70 (padrão do kit).

| Desenho | Casos para detectar +5 pp |
|---|---|
| **Pareado** (mesmos casos nas duas versões, McNemar) | **300 casos** (≈ 29 discordantes esperados) |
| **Não pareado** (grupos diferentes) | **972 casos por versão = 1.944 avaliações** |

Pareamento economiza **85%** das invocações. A correlação **observada** entre os acertos de A e B nos meus 60 casos é **0,57**, menor que 0,70; com ela, o pareado exige
**≈ 425 casos**. O número honesto é "entre 300 e 425".

## O que os 60 casos compram (pareado, taxa de base 0,7833)

| Melhoria a detectar | Poder com 60 casos | Casos p/ 80% (pareado) |
|---|---|---|
| 3 pp | 11% | 850 |
| 5 pp | 24% | 300 |
| 8 pp | 52% | 116 |
| 10 pp | 70% | 77 |
| 12 pp | 78% | 63 |
| 15 pp | 87% | 50 |

## Implicação para o projeto
- Com 60 casos só dá para procurar com honestidade **melhorias de 10–12 pontos ou mais**. Para ganhos de 3–5 pp a resposta correta é "não sei ainda".
- A variante B (faixa de atenção) deu +6,7 pp (47 → 51 acertos; 6 casos só B acerta, 2 só A acerta; McNemar exato p ≈ 0,29; IC95% da diferença [−1,7; +16,7] pp, contém zero).
  Está abaixo do que o conjunto distingue de acaso — e a faixa foi desenhada olhando os erros do mesmo conjunto, o que ainda infla o resultado.
- O que faria valer a pena ampliar: (1) **≈ 300–425 casos**, concentrados na **região de fronteira** (vibração 6,5–8 mm/s, falhas intermitentes) onde as variantes discordam — casos
  fáceis aumentam o n sem aumentar os discordantes; (2) um conjunto de **teste separado** do que inspirou a regra; (3) só ampliar se a decisão depender de ganhos pequenos — se só
  interessa ganho ≥ 10 pp, os 60 casos já bastam.
