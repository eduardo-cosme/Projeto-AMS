# Correlação e causalidade no AMS

**A correlação.** No AI4I 2020 completo (10.000 registros, `data/raw/ai4i2020.csv`), **rotação e torque andam em sentido oposto**:
r = **−0,875** (IC 95% por reamostragem, semente 20261126: [−0,879; −0,870]). Quando a rotação sobe, o torque cai, e vice-versa.
A relação aparece igual nos três tipos de produto (L −0,873; M −0,877; H −0,878) e igual entre registros com falha (−0,880) e sem falha (−0,889).
Gráfico: `correlacao-rotacao-torque.png`; cálculo no notebook `notebooks/03-estatistica.ipynb`, seção 4.

**Por que importa para o agente.** Torque alto também anda junto com falha: a taxa de falha é 11,5% no quintil superior de torque e entre 0,4% e 2,3% nos
demais. Seria tentador ler "rotação baixa → falha" ou "alto torque causa falha" e escrever uma regra a partir disso. A correlação sozinha não autoriza nenhuma
das duas leituras.

## Duas explicações não causais

**1. Confundimento: o regime de potência constante (uma causa comum aos dois).**
Potência = torque × velocidade angular. Se o processo é operado para entregar uma potência aproximadamente fixa, qualquer ponto de operação "paga" alta rotação com
baixo torque e baixa rotação com alto torque, **sem que uma variável cause a outra**: ambas são consequência do setpoint de potência. O dado é coerente com isso: a
potência calculada tem coeficiente de variação de 0,17 (média ≈ 6.280 W), menor que o do torque sozinho (0,25) — a combinação é mais estável do que cada parte.
O produto (L/M/H) não é o confundidor: a correlação é a mesma em cada tipo. O teste que distinguiria: comparar registros com a **mesma potência demandada** — se a
correlação residual sumir, era o regime.

**2. Causalidade reversa: a carga puxa a rotação, não o contrário.**
Num motor/fuso real, **aumentar a carga (torque resistente) faz a rotação cair** até o controle compensar. A seta física vai de torque → rotação, e não de rotação → torque.
Quem lesse "reduzir a rotação reduz o torque" (ou o inverso) estaria invertendo o sentido. Para o AMS isso muda a ação: em vez de mexer na rotação para "baixar o torque",
a causa a investigar é a carga (ferramenta desgastada, material mais duro).

*(Uma terceira leitura, menor, é viés de seleção: o AI4I é um conjunto sintético de pontos de operação previstos pelo gerador, não uma amostra aleatória de uma fábrica,
então a força da relação pode ser em parte um traço da simulação.)*

## O que o AMS faz com isso
- A regra da linha de base usa vibração, temperatura e histórico de falhas da família — **não** usa rotação nem torque, então esta correlação não contamina a decisão.
- Se uma variante futura usar torque ou rotação como entrada, deve tratá-las como **um sinal só** (são quase redundantes) e testar por intervenção ou por estratificação
  por potência, não só por correlação.
- A correlação entre torque alto e falha (11,5% no quintil superior) é compatível com desgaste e sobrecarga causando ambos; só um experimento ou um desenho que controle a
  carga separa "torque causa falha" de "carga elevada causa as duas coisas".
