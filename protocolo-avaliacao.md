# Protocolo de avaliação do projeto

**Projeto:** AMS, Assistente de Manutenção Segura (gestão de ordens de serviço de manutenção) · **Autor:** Eduardo Boaventura

Este documento estabelece os critérios normativos de avaliação do projeto, orientando a análise da entrega final da D3, a definição do Contrato de Entrada da D4 e as decisões de aprimoramento das disciplinas subsequentes. A primeira comparação (seções 7 e 8) foi realizada previamente à sua elaboração; portanto, os critérios aqui definidos deverão ser aplicados às próximas avaliações.

## 1. Métrica primária

<!-- Definição operacional exata. As três perguntas: COMO se calcula
(a fórmula ou o procedimento, sem ambiguidade), SOBRE QUAL conjunto,
e O QUE conta como sucesso. "Dar boas respostas" não é métrica. -->

**Acerto da decisão.**

**O que é avaliado:** verifica se o agente tomou a decisão correta em cada caso analisado, comparando a decisão gerada com o rótulo esperado (acao_correta).
**Como é calculado:** divide-se o número de casos em que a decisão do agente corresponde exatamente à ação esperada pelo total de casos avaliados. São consideradas três decisões possíveis: seguir_operando, inspecionar_antes_de_operar e parar_para_manutencao.
**Base de avaliação:** os 60 casos registrados no arquivo ao1/casos-ams-60.csv (seção 4), respeitando a ordem cronológica das datas.
**Critério para aprovação:** o agente deverá atingir, no mínimo, 90% de acerto nas decisões, além de apresentar recall de falhas igual ou superior a 85% (seção 2). Ambos os critérios devem ser atendidos simultaneamente.
**Resultado da linha de base:** atualmente, o desempenho é de 47 acertos em 60 casos, equivalente a 78,33%, com intervalo de confiança de 95% entre 68,33% e 88,33%.

**Revisão em relação ao `agent-spec.md` (D2).**
A seção 4 da especificação tem como métrica primária o recall de falhas reais no AI4I 2020.
Este protocolo passa a usar o acerto da decisão para comparar versões, porque o AI4I não traz a
ação correta rotulada e a linha de base decide entre três ações. O recall não é abandonado:
ele vira a métrica de qualidade do domínio e continua sendo condição
de sucesso e de troca de versão.

## 2. Métricas secundárias

<!-- CUSTO por caso (o que entra na conta: tokens? chamadas de
ferramenta? horas de máquina? — declare a unidade e como se mede),
LATÊNCIA por percentis (p50 e p95 — como medida, sobre quantas
invocações), e UMA métrica de qualidade específica do seu domínio.
A D4 usa exatamente estas definições dela: definição vaga aqui produz
comparação inútil lá. -->

### Custo por caso
**Unidade:** US$ por ordem de serviço (um caso), convertido para R$ conforme câmbio e data registrados no relatório.
**Fórmula:** (tokens_entrada / 1.000.000 × 0,10) + (tokens_saida / 1.000.000 × 0,40), considerando todas as chamadas ao modelo, inclusive repetições por erro. Preços de referência em src/ams/llm.py.
**Ferramentas:** consultas a sensores, histórico e normas são contabilizadas pelo custo por chamada (atualmente zero, por serem locais).
**Fora da conta:** horas de máquina, declaradas separadamente em R$/hora caso o modelo rode localmente (D4).
**Hoje:** linha de base sem modelo de IA, com consumo de tokens e custo de API iguais a zero.
**Limite:** R$ 0,05 por ordem (agent-spec.md, seção 5). Exceções por ambiguidade ou alto risco devem ser reportadas separadamente.

### Latência (p50 e p95)
**Como se mede:** tempo entre a entrada do caso e a decisão final, incluindo rede e novas tentativas
quando houver modelo, com execuções sequenciais.
**Amostra:** 60 casos repetidos 200 vezes, totalizando 12.000 invocações, desconsiderando
o aquecimento (ao1/03-estatistica.ipynb).
**Hoje (linha de base):** p50 = 4,9 µs e p95 = 8,5 µs. Variante B: p50 = 3,7 µs e p95 = 7,4 µs.
Diferenças consideradas ruído do sistema operacional.
**Limite (p95, agent-spec.md):** até 60 s para risco alto, 5 min para risco médio e 15 min para risco baixo.

Observação: a média não é utilizada como critério de avaliação.

### Qualidade do domínio: recall de falhas

**Recall de falhas:** percentual de casos com falhou_depois = 1 em que o agente não recomendou seguir operando.
Meta: ≥ 0,85. Hoje: 16/20 = 0,80 nas duas variantes. Falhas liberadas por engano: C07, C08, C39 e C51.

**Acompanhamento, falsos alarmes**: percentual de casos sem falha em que o agente recomendou parar ou inspecionar.
  Meta: ≤ 0,15.
  Hoje: 10/40 = 0,25 nas duas variantes.

## 3. Unidade experimental e não determinismo — SEÇÃO OBRIGATÓRIA

<!-- Este protocolo adota a escolha declarada da disciplina. As três
declarações abaixo FICAM no documento — o que você preenche é a
resposta de cada pergunta, depois de cada declaração. -->

- **A unidade experimental é o caso de teste.** Repetições da mesma
  entrada são combinadas numa métrica por caso antes de qualquer teste.
- **Como as repetições são combinadas** — média ou maioria — e quantas
  execuções por caso, com temperatura e semente declaradas.
- **Pseudorreplicação é falha fatal**: declarar 60 casos × 5 execuções
  como 300 observações infla os graus de liberdade e valida melhorias
  que são ruído.

Perguntas a responder: o que é um caso no SEU projeto, e por que os
casos são independentes entre si (ou onde deixam de ser — casos sobre o
mesmo documento não são independentes)? Quantas execuções por caso, com
qual temperatura e qual semente? Por média ou por maioria, e por quê?

**O que é um caso.** Uma leitura de uma máquina que gerou ordem de serviço, com
a ação correta rotulada.

**Independência**: Os casos não são totalmente independentes, pois a decisão considera falhas recentes de máquinas da mesma família. Por isso, os testes são realizados em ordem cronológica, e os resultados são aproximados.

**Execuções, temperatura e semente**: As duas variantes atuais são determinísticas, exigindo apenas uma execução por caso. A semente 20260901 é utilizada na reamostragem. Para modelos de linguagem, serão usadas três execuções por caso, com temperatura 0 e semente 20260901.

**Combinação**: Será utilizada a maioria das três decisões. Se todas forem diferentes, o caso será considerado erro.

**Unidade de observação**: A avaliação considera 60 casos, independentemente do número de execuções realizadas.

## 4. Conjunto de avaliação

<!-- Quantos casos hoje, como foram construídos (de onde vieram as
entradas, quem rotulou, o que conta como rótulo correto), como será
ampliado na D7. QUAL arquivo é o conjunto de espera — o que só se olha
no fim — e como você evita vazamento (nenhum ajuste de variante
olhando o conjunto de teste). -->

**Tamanho:** 60 casos, registrados em ao1/casos-ams-60.csv. Os acertos estão em ao1/acertos.csv.

**Origem:** C01–C30 vieram da reserva D2; C31–C60 foram adicionados na AO1. São casos sintéticos fornecidos pela coordenação.

**Rótulo correto:** definido pela coluna acao_correta. A coluna falhou_depois registra o resultado posterior e alimenta o histórico e o cálculo de recall.

**Composição:** 33 casos de seguir operando, 14 de parar para manutenção e 13 de inspecionar antes de operar. Uma resposta sempre igual a “seguir” teria 55% de acerto.

**Ampliação (D7):** incluir casos de fronteira, como vibração entre 6,5 e 8 mm/s e falhas intermitentes, conforme o tamanho exigido na seção 6. Os rótulos devem ser definidos antes dos testes.

**Conjunto de espera:** ainda não existe. Será criado na D7 com casos novos, antes de qualquer ajuste, e utilizado uma única vez para avaliar a variante escolhida.

**Vazamento:** a variante B foi desenvolvida considerando erros deste conjunto. Portanto, os 60 casos são de desenvolvimento, não de teste independente. O conjunto de espera não deve ser usado para ajustes.

## 5. Procedimento de comparação

<!-- Qual teste estatístico você usa para comparar duas versões. Pareado
(as duas versões sobre os MESMOS casos — o padrão da disciplina) ou não.
Nível de significância. Como reporta o tamanho de efeito (a diferença em
pontos percentuais) e o intervalo de confiança (por reamostragem, com a
semente). Lembre: com menos de 25 pares discordantes, o teste pareado é
o binomial exato. -->

**Desenho:** comparação pareada, aplicando as duas versões aos mesmos 60 casos e na mesma ordem.
**Teste:** McNemar, que compara os resultados diferentes entre as versões A e B.
**Significância:** nível de 5%, com teste bilateral.
**Efeito:** diferença de acertos entre B e A, apresentada em pontos percentuais e quantidade de casos.
**Intervalo:** intervalo de confiança de 95% da diferença, calculado por 10.000 reamostragens, com semente 20260901.
**Secundárias:** métricas adicionais serão apresentadas apenas como informações complementares, sem testes estatísticos próprios.
**Execução:** análise realizada no arquivo ao1/03-estatistica.ipynb, seção 5.

## 6. Tamanho de amostra necessário

<!-- Qual é a melhoria MÍNIMA de interesse do projeto (em pontos
percentuais), e quantos casos ela exige com poder de 80% e significância
de 5% — com o kit da disciplina (`comum/amostra.py`, função
`casos_para_diferenca`), nos dois desenhos. A implicação: o que esta
conta diz sobre as afirmações que o tamanho atual do seu conjunto
sustenta. -->

**Melhoria mínima de interesse:** +5 pontos percentuais. Poder 80%,
significância 5%, taxa de base 0,7833.

| Cenário | Pareado | Não pareado (por versão) |
|---|---:|---:|
| +5 pontos, correlação 0,70 (padrão do kit) | 300 casos | 972 casos |
| +5 pontos, correlação 0,57 (observada) | 425 casos | 972 casos |
| +6,67 pontos (diferença observada), correlação 0,70 | 167 casos | 528 casos |

**Implicação.** Com 60 casos o poder para +5 pontos é de cerca de 24%. O conjunto
atual só tem chance razoável de detectar ganhos da ordem de 10 pontos (70% de
poder). Para ganhos menores a resposta é "não sei ainda". Para decidir +5 pontos
são necessários de 300 a 425 casos pareados.

## 7. Critério de decisão

<!-- A FRASE que define quando uma versão nova substitui a anterior. No
formato da frase de conclusão: (1) a diferença observada, com a unidade;
(2) o intervalo, com o nível de confiança; (3) sobre quantos casos, e
como foram obtidos; (4) o que isso permite ou não permite decidir. O
desfecho "o intervalo inclui o zero" tem ação própria no seu critério:
não trocar — e decidir se vale ampliar o conjunto. -->

**Regra.** A versão nova substitui a atual somente se **todas** as condições valerem:

1. A nova versão deve apresentar uma diferença positiva de acertos, com intervalo de confiança de 95% totalmente acima de zero e teste estatístico com p < 0,05. Se os resultados forem divergentes, a versão atual será mantida.
2. O recall de falhas deve ser mantido ou melhorado, sem apresentar redução em relação à versão anterior.
3. O custo por caso e o p95 de latência devem permanecer dentro dos limites estabelecidos na seção 2.

Se o intervalo incluir o zero: **não trocar**, e decidir se vale ampliar o
conjunto. Se ficar todo abaixo de zero: descartar a variante.

**Aplicação à primeira comparação.**
A variante B (faixa de atenção) obteve 51 acertos, contra 47 da versão A, representando 4 acertos a mais e uma diferença de +6,67 pontos percentuais.
Entretanto, o intervalo de confiança de 95% foi de −1,67 a +16,67 pontos percentuais, incluindo zero. O teste binomial exato, aplicado aos 8 pares discordantes, apresentou p = 0,2891.
A comparação foi realizada sobre 60 casos pareados e sintéticos, sendo 30 da reserva D2 e 30 da ampliação AO1, com intervalo calculado por 10.000 reamostragens.

Conclusão: apesar da melhora observada na variante B, não há evidência estatística suficiente para confirmar que ela seja superior à versão A. Portanto, a versão atual será mantida, sem substituição neste momento.

## 8. Riscos de medição conhecidos

<!-- O que pode fazer o SEU número mentir. Os que a disciplina ensinou:
variantes tímidas (diferença real menor que o ruído), vazamento de
conjunto de teste (ajustar olhando o teste invalida a medição),
comparações múltiplas (testar 20 variantes e escolher a melhor fabrica
um vencedor por acaso), pseudorreplicação, latência reportada por média.
Quais valem para o seu projeto, e o que você faz a respeito de cada um. -->

| Risco | No AMS | O que faço |
|---|---|---|
| Vazamento | B foi desenhada a partir de erros como C11 e C22, que estão no conjunto | Declarar o ganho como otimista; confirmar num conjunto de espera na D7 |
| Variante tímida | B muda a decisão em 8 de 60 casos | Tratar "não sei ainda" como desfecho; ampliar com casos de fronteira |
| Dados sintéticos | Casos da coordenação, sem rotulagem minha | O número vale para o método, não como afirmação sobre uma fábrica real |
| Erros com pesos diferentes | O acerto trata C35 e C49 (falharam, B só mandou inspecionar) como uma parada desnecessária | Reportar ao lado: B zera as paradas desnecessárias (6 para 0), mas rebaixa a ação em 2 falhas reais |
| Recall insensível à severidade | Trocar parar por inspecionar não muda o recall | Listar os casos rebaixados e revisá-los antes de trocar |
| Dependência entre casos | O histórico da família liga os casos | Avaliar sempre em ordem de data; ler o intervalo como aproximado |
| Comparações múltiplas | Uma comparação (A contra B) até agora | Registrar toda variante testada; corrigir o limiar (Bonferroni) se passar de uma |
| Pseudorreplicação | Repetições futuras com modelo | O n é o número de casos |
| Latência por média | Há picos de milissegundos numa operação de microssegundos | Usar p50 e p95 |
| Latência e custo ainda não representativos | A medição atual é de uma regra local | Medir de novo, com as mesmas definições, quando houver modelo |
| Critério escrito depois do resultado | A primeira comparação precede este protocolo | Critério fixado a partir de agora e mudanças registradas |
