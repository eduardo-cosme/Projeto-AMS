# Folha de observação — Laboratório 03

**As quatro perguntas do slide 42, cada uma com a saída da consulta que a
sustenta.** Respondidas por escrito, fazem parte da entrega.

**1. Os cinco mais próximos fazem sentido para um humano?**

Consulta: vizinhos de `brutos/os-003.txt` ("O carro do cliente não pega de manhã,
só depois que esquenta. Já trocou bateria e continua.") por `<=>`.

| # | Registro | Distância | Trecho | Faz sentido? |
|---|---|---|---|---|
| 1 | os-003 | 0,000 | É o próprio registro de referência | (X) faz (trivial) |
| 2 | os-038 | 0,349 | Marcha lenta oscilando e carro morrendo no semáforo. Corpo de borboleta com sujeira acumulada. | (X) faz, em parte: falha de motor, mas não de partida |
| 3 | os-025 | 0,382 | Amortecedores dianteiros com óleo vazando. | (X) não faz |
| 4 | os-048 | 0,399 | Rodas dianteiras arrastam em manobra fechada. | (X) não faz |
| 5 | os-010 | 0,400 | Suspensão traseira batendo em lombada com barulho oco. | (X) não faz |

Como a consulta não exclui o registro de referência, são quatro vizinhos de fato.

O trecho que eu esperava ver e não veio: **os-004** ("Dificuldade de partida a
frio; motor exige várias tentativas pela manhã antes de entrar em funcionamento.").

**Com o filtro por data** (`criado_em >= '2026-01-01'`), na mesma consulta:

| # | Registro | Distância |
|---|---|---|
| 1 | os-038 | 0,349 |
| 2 | os-025 | 0,382 |
| 3 | os-048 | 0,399 |
| 4 | os-015 | 0,410 |
| 5 | os-021 | 0,414 |

Saíram os-003 (2025-10) e os-010 (2025-11). Entraram os-015 (bateria
descarregando) e os-021 (bicos injetores, falhas em marcha lenta).

**2. Algum resultado óbvio ficou de fora? Por quê?**

Sim. O os-004 diz a mesma coisa que o os-003 e ficou na **41ª posição de 50**,
com distância **0,648**, contra 0,349 a 0,400 dos quatro vizinhos.

Por quê (hipótese, não testada): os dois textos quase não têm palavras em comum
("não pega" × "dificuldade de partida"; "só depois que esquenta" × "a frio"), e o
modelo usado, `all-MiniLM-L6-v2`, foi treinado principalmente em inglês. Em
português ele tende a captar mal a equivalência entre o jeito informal e o
técnico. Para confirmar, seria preciso gerar os vetores com um modelo
multilíngue e comparar a posição do os-004.

**3. O que muda na ordem quando você troca a medida de distância?**

**Nada.** A ordem dos 50 registros com `<->` é idêntica à com `<=>`. Mudam só os
valores:

| Registro | `<=>` (cosseno) | `<->` (euclidiana) |
|---|---|---|
| os-038 | 0,3494 | 0,8359 |
| os-025 | 0,3819 | 0,8739 |
| os-048 | 0,3994 | 0,8938 |
| os-010 | 0,3997 | 0,8940 |
| os-004 (41º) | 0,6482 | 1,1386 |

Os vetores têm norma 1 (medido: de 0,9999995 a 1,0000006). Com norma 1,
`euclidiana² = 2 × distância de cosseno`, e uma cresce sempre que a outra cresce.
Sem normalização, o tamanho do vetor pesaria na distância euclidiana e a ordem
poderia mudar. O índice criado é de cosseno (`vector_cosine_ops`), então a
consulta com `<->` não o usaria.

**4. Quanto tempo a consulta leva com e sem índice?**

Sem índice: **0,18 ms** · Com índice: **0,24 ms**
(mediana do `Execution Time` do `EXPLAIN ANALYZE`, 10 execuções após descartar a
primeira, com `jit = off`)

| Caso | Como foi obtido | Plano | Mediana (mín. a máx.) |
|---|---|---|---|
| Padrão (índice existe) | nenhum ajuste | `Seq Scan` + `Sort` | 0,28 ms (0,16 a 0,38) |
| Sem índice | `enable_indexscan = off`, `enable_bitmapscan = off` | `Seq Scan` + `Sort` | 0,18 ms (0,14 a 0,38) |
| Com índice | `enable_seqscan = off`, `enable_sort = off` | `Index Scan using documentos_vetor_hnsw` | 0,24 ms (0,22 a 0,50) |

O número decepciona, como o enunciado avisou. Com 50 linhas, o banco **nem usa o
índice** por conta própria: ler a tabela inteira é mais barato. As diferenças
estão dentro da variação entre execuções.

Cuidado na medição: forçando o índice com o JIT ligado, o tempo saltou para
cerca de 230 ms. Quase tudo era compilação JIT, disparada pelo custo artificial
do `enable_seqscan = off`, e não busca. Por isso as medidas usam `jit = off`.

---

## Dois resultados que surpreenderam

1. **os-004 em 41º de 50.** É a mesma queixa do os-003 em linguagem técnica.
2. **Amortecedor e pneu mais próximos que bateria.** os-025 (0,382) e os-048
   (0,399) vieram antes de os-015 (0,410), que ao menos trata do sistema elétrico
   citado na queixa. Hipótese: o modelo se apoia na forma da frase e no assunto
   geral "problema no carro" mais do que no defeito.

## Procedência dos vetores

| origem | quantidade | modelo de vetor | dimensão | normalização | quando |
|---|---|---|---|---|---|
| queixas de oficina escritas para o curso (pacote) | 50 | `sentence-transformers/all-MiniLM-L6-v2`, rota local | 384 | sim (norma 1) | 09/2026 |

Usei os vetores do pacote; não gerei vetores de textos do meu domínio.

---

**E, se você usou uma das camadas de apoio**, ou a rota gravada da pasta
`gravado/`, registre aqui qual — sem penalidade nenhuma:

Nenhuma. Executado no perfil **completo**, com o banco em container (Podman,
`pgvector/pgvector:0.8.6-pg16`, o mesmo do laboratório 02).

Diferenças em relação ao enunciado:

- A porta publicada é `127.0.0.1:5433`, e não 5432, porque um PostgreSQL
  instalado no Windows já usa a 5432.
- Subi só o serviço `banco` (`up -d banco`, sem `--build`).
