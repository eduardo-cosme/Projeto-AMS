# Folha de observação — Laboratório 01

**As quatro perguntas do slide 33, cada uma com o número que a sustenta.**
Respontidas por escrito, fazem parte da entrega.

**1. Quanto tempo levou a primeira construção? E a segunda?**

Primeira: 1317,8 s · Segunda: 157,7 s

A diferença entre as duas é um conceito, não sorte. Qual?

O **cache de camadas**. Cada instrução do Dockerfile gera uma camada, e ela é
reaproveitada enquanto a instrução, os arquivos que ela usa e as camadas
anteriores não mudam. Na segunda construção todos os passos mostraram
`Using cache`, inclusive o `pip install`. Foi cerca de 8 vezes mais rápida.
As imagens base já tinham sido baixadas antes da primeira.

**2. Qual o tamanho final da imagem, em megabytes?**

(`docker images lab01`)

1250 MB (`podman images lab01` mostrou 1.25 GB)

É grande porque o `requirements.txt` inclui bibliotecas de análise e notebooks
(pandas, scipy, scikit-learn, jupyterlab e outras).

**3. O que aconteceu quando você alterou uma linha do código?**

Altere uma linha em `src/`, construa de novo e anote o tempo: 117,6 s.
O que NÃO foi refeito nessa construção?

O primeiro estágio inteiro, com a instalação das dependências, e a cópia de
`/instalado` para a imagem final: todos vieram do cache. Foram refeitos só
`COPY src/ src/` e os passos depois dele (`ENV` e `CMD`).

**4. E quando alterou o arquivo de dependências?**

Acrescente uma linha em `requirements.txt` (pode ser `rich`), construa de novo
e anote o tempo: 482,6 s.
O que essa construção refez que a anterior não refez?

A cópia do `requirements.txt` e o `pip install` de **todas** as dependências
(não só do `rich`), além da cópia de `/instalado` para a imagem final. Como a
camada das dependências mudou, tudo o que vem depois dela foi refeito. Por isso
o `requirements.txt` é copiado antes do código.

---

**E, se você usou uma das camadas de apoio** (o esqueleto ou a solução), ou a
rota gravada da pasta `gravado/`, registre aqui qual — sem penalidade nenhuma;
é informação para o professor, não nota:

Usei o esqueleto do pacote e um assistente de IA (Claude Code), que preencheu
o Dockerfile e o `.dockerignore`, executou as construções e o teste, mediu os
tempos e redigiu estas respostas.

Ambiente: Windows 10, 8 GB de memória (quase toda ocupada durante as medições),
Podman 5.8.11 no lugar do Docker. Para o teste, que chama `docker`, usei uma
cópia temporária do `podman.exe` com o nome `docker.exe`.
