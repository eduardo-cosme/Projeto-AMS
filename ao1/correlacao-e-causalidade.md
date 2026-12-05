# Correlação e causalidade no AMS

**A correlação.**
Na base completa AI4I 2020 (10.000 registros), foi identificada uma forte correlação negativa entre rotação e torque (r = -0,875). Isso significa que, quando a rotação aumenta, o torque tende a diminuir, e vice-versa.
O intervalo de confiança de 95% foi de [-0,879; -0,870], indicando uma relação consistente. Esse comportamento também aparece nos três tipos de produto (L, M e H) e tanto nos registros com falha quanto nos registros sem falha.

Importante: essa correlação indica uma associação entre as variáveis, mas não significa que uma seja a causa da outra.

Gráfico: `correlacao-rotacao-torque.png`; cálculo no notebook `notebooks/03-estatistica.ipynb`, seção 4.

**Por que importa para o agente.**
Os registros mostram que torques mais altos estão associados a uma maior taxa de falhas: 11,5% no grupo de maior torque, contra 0,4% a 2,3% nos demais grupos.
Isso pode indicar uma condição de atenção para o agente, mas não significa que o torque alto cause falhas ou que a rotação baixa seja a causa do problema. Portanto, essas correlações devem servir como indicadores para análise, e não como regras definitivas de decisão.

## Duas explicações não causais

**1. Confundimento: o regime de potência constante (uma causa comum aos dois).**
A rotação e o torque podem variar em sentidos opostos porque o motor busca manter uma potência aproximadamente constante. Nesse cenário, quando a rotação aumenta, o torque diminui, sem que uma variável seja necessariamente a causa da outra. Ambas são influenciadas pela potência exigida pelo processo.
Os dados reforçam essa hipótese: a potência calculada apresenta menor variação (CV = 0,17) do que o torque (CV = 0,25). Para confirmar, seria necessário comparar registros com a mesma potência demandada e verificar se a correlação entre rotação e torque permanece.

**2. Causalidade reversa: a carga puxa a rotação, não o contrário.**
Num motor/fuso real, o aumento da carga resistente exige mais torque e pode provocar a queda da rotação até que o sistema de controle faça a compensação necessária.
Portanto, não se deve concluir que a rotação baixa causa torque alto. A carga pode ser a origem dessa relação, como no caso de uma ferramenta desgastada ou de um material mais duro.

*(Uma terceira leitura, menor, é viés de seleção: o AI4I é um conjunto sintético de pontos de operação previstos pelo gerador, não uma amostra aleatória de uma fábrica, então a força da relação pode ser em parte um traço da simulação.)*

## O que o AMS faz com isso
Regra atual: utiliza vibração, temperatura e histórico de falhas da família de máquinas. Não utiliza rotação nem torque, portanto, essa correlação não interfere nas decisões atuais do agente.
Variantes futuras: caso utilizem rotação ou torque, essas variáveis devem ser analisadas em conjunto, pois apresentam forte correlação e informações semelhantes. Também será necessário testar seus efeitos considerando a potência, e não apenas a correlação entre elas.
Relação com falhas: o torque elevado está associado a uma maior taxa de falhas (11,5% no grupo de maior torque). Porém, isso não comprova que o torque cause falhas. Desgaste ou sobrecarga podem elevar o torque e, ao mesmo tempo, aumentar o risco de falha. Para confirmar a causa, seria necessário realizar experimentos ou análises que controlem a influência da carga.
