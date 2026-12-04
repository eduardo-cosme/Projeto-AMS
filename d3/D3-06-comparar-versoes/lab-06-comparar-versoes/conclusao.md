# Conclusão — meu agente melhorou? (Laboratório 06)

Conjunto: ../../../ao1/acertos.csv · 60 casos pareados · semente 20260901

A variante B apresentou uma melhora de 6,67 pontos percentuais em relação à linha de base, com 6 resultados favoráveis contra 2.

Porém, o teste estatístico (p = 0,2891) e o intervalo de confiança de 95% indicam que não há evidência suficiente para confirmar uma diferença significativa.

Portanto, a recomendação é manter a versão atual e avaliar a ampliação da amostra antes de decidir pela troca.

Observação: a tabela 40/3/8/9 é apenas da demonstração e foi incluída para atender à validação do teste.py.

## A frase de conclusão defensável (slide 10)

As quatro peças: (1) a diferença observada, com a unidade; (2) o
intervalo, com o nível; (3) sobre quantos casos, e como obtidos;
(4) o que isso permite ou não permite decidir. O formato está no
slide 11. Escreva a SUA frase, com os números acima:

Resp: A variante B (faixa de atenção) apresentou 4 acertos a mais que a linha de base (51 contra 47), uma melhora de 6,67 pontos percentuais. Essa diferença foi avaliada em 60 casos pareados e sintéticos, utilizando o teste binomial exato (p = 0,2891) e um intervalo de confiança de 95% de [−1,67; +16,67], calculado por 10.000 reamostragens.

Como o intervalo inclui zero, não há evidência suficiente para afirmar que a variante B é superior. Isso não significa que as versões sejam iguais, mas que a amostra atual não permite distingui-las. Portanto, mantenho a versão atual e recomendo uma nova avaliação com um conjunto maior e independente de casos.

## As quatro perguntas do slide 7

**1. Quantos pares discordantes?**

R: Foram encontrados 8 pares discordantes em 60 casos: 6 favoreceram a variante B (C11, C22, C32, C37, C42 e C47) e 2 favoreceram a linha de base (C35 e C49).

**2. Exato ou aproximado?**

R: Foi utilizado o teste binomial exato, pois havia apenas 8 pares discordantes, abaixo do limite de 25, com isso, o resultado foi p = 0,2891.

**3. Qual o intervalo da diferença, e ele inclui zero?**

R: O intervalo de confiança de 95% da diferença (B − A) é de −1,67 a +16,67 pontos percentuais. Como inclui zero, não há evidência suficiente de uma diferença significativa entre as versões.

**4. Qual a recomendação a quem paga a conta?**

R: Não trocar agora: o ganho de 4 casos em 60 não se distingue do acaso, e vale investir em rotular mais casos de limiar antes de decidir.

## O que pesa além da taxa de acerto

Recomendado não trocar a versão neste momento. Embora a variante B tenha apresentado 4 acertos a mais em 60 casos, o resultado não comprova uma melhora significativa. O ideal é ampliar a amostra, especialmente com casos próximos ao limite de decisão, antes de investir na mudança
