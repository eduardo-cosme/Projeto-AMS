# Anotações — Laboratório 05, o intervalo do meu número

Origem: ../../../ao1/acertos.csv · semente 20260901 · nível 0.95 — o passo 5
do slide 20, registrado sem ninguém copiar nada à mão.

| variante | casos | taxa | intervalo 95% | largura |
|---|---:|---:|---|---:|
| linha_de_base | 60 | 0.7833 | [0.6833; 0.8833] | 0.2000 |
| linha_de_base (metade) | 30 | 0.7667 | [0.6000; 0.9000] | 0.3000 |
| variante_b | 60 | 0.8500 | [0.7500; 0.9333] | 0.1833 |
| variante_b (metade) | 30 | 0.8000 | [0.6667; 0.9333] | 0.2667 |

A largura com metade dos casos cresceu, para cada variante; a razão média foi ×1.48, perto de raiz de dois (1.4142) — e não perto do dobro: é o erro padrão encolhendo com a raiz de n (slide 15). A razão de CADA variante oscila em volta do valor previsto, porque percentil de reamostragem em dados de 0 e 1 anda em degraus.

## As quatro perguntas do slide 21

**1. Qual a largura do intervalo da sua métrica principal?**

R: A métrica principal é a taxa de acerto da variante_b: 0,8500, com intervalo de 95% [0,7500; 0,9333] e largura 0,1833 (a linha de base: 0,7833, [0,6833; 0,8833], largura 0,2000). Semente 20260901.

**2. Os intervalos das duas variantes se sobrepõem?**

R: Sim, se sobrepõem: [0,7500; 0,9333] da variante_b contra [0,6833; 0,8833] da linha de base — a faixa de 0,75 a 0,88 é comum. Sobreposição não decide nada (slide 17); a comparação que decide é a da diferença pareada, que é o lab-06.

**3. Com metade dos casos, quanto a largura cresceu?**

R: Com metade dos casos (30), a largura da linha de base foi de 0,2000 para 0,3000 (×1,50) e a da variante_b de 0,1833 para 0,2667 (×1,45); razão média ×1,48, perto de raiz de dois (1,41) e não do dobro, porque o erro padrão encolhe com a raiz de n.

**4. O que essa largura permite afirmar ao seu cliente?**

R: Com 60 casos, a taxa de cada variante só é conhecida dentro de cerca de ±10 pontos percentuais; dá para dizer que a variante_b acerta algo entre 75% e 93% dos casos, mas não que ela é melhor que a linha de base, pois os intervalos se sobrepõem e a diferença de 6,7 pontos cabe na incerteza — para afirmar isso é preciso o teste da diferença ou mais casos.
