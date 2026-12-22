# A imagem do meu projeto — Laboratório 01 (D4-E1, slides 32 e 33).
#
# A estrutura abaixo é a do slide 27 (construção em dois estágios). As linhas
# marcadas com ┌ PREENCHER ┐ são as que faltam; nada mais muda.
#
# Duas regras antes de começar:
#   1. O arquivo de exclusões (.dockerignore) se escreve ANTES da primeira
#      construção (slide 32, item 3).
#   2. Complete os dois blocos do primeiro estágio na ordem em que eles estão —
#      a ordem é parte do exercício, e a folha de observação pede a conta.

# ┌ PREENCHER 1 ┐ A imagem base do estágio de construção, com o nome dele
# (a que o pacote de abertura mandou baixar na véspera):
FROM python:3.12 AS construcao

WORKDIR /app

# AO1 (D4): folga para o pip numa rede lenta ou instável. Sem isto, o primeiro
# `up --build` desta máquina falhou duas vezes, sem relação com o código: uma com
# `ReadTimeoutError` em files.pythonhosted.org e outra com "Could not find a
# version that satisfies the requirement pydantic-core (from versions: none)".
# Só vale neste estágio; a imagem final não carrega estas variáveis.
ENV PIP_DEFAULT_TIMEOUT=120     PIP_RETRIES=10

# ┌ PREENCHER 2 ┐ DUAS linhas, nesta ordem: copiar o arquivo de dependências
# e, numa instrução RUN só, criar a pasta /instalado e instalar as dependências
# nela com --prefix=/instalado (crie a pasta MESMO se o arquivo estiver vazio):
COPY requirements.txt .
RUN mkdir -p /instalado && pip install --no-cache-dir --prefix=/instalado -r requirements.txt

# ┌ PREENCHER 3 ┐ A imagem base do estágio final (a enxuta):
FROM python:3.12-slim

WORKDIR /app

# Este COPY já está pronto — ele traz as bibliotecas E os programas de linha
# de comando que o pip instalou no primeiro estágio:
COPY --from=construcao /instalado /usr/local

# ┌ PREENCHER 4 ┐ Copiar o seu código (uma linha):
COPY src/ src/
# Laboratório 04 (D4): a camada de API (FastAPI) viaja ao lado do código.
COPY api/ ./api/
# Laboratório 06 (D4): o ponto de entrada de publicação, que lê a PORTA do ambiente.
COPY servidor.py .

# AO1 (D4): o verificador viaja na imagem porque ele PRECISA rodar de dentro do
# conjunto (`exec api python scripts/verifica_stack.py`): é lá que o python e as
# dependências do projeto estão instalados. Só ele — o resto de scripts/ é do
# ambiente de desenvolvimento e não tem o que fazer na imagem.
COPY scripts/verifica_stack.py scripts/verifica_stack.py

# ┌ PREENCHER 5 ┐ Dizer ao Python onde o seu código está (o WORKDIR é /app,
# o código está em /app/src — uma linha ENV):
# PYTHONUNBUFFERED: os registros aparecem na tela do provedor assim que acontecem —
# o registro de saída é o único instrumento de diagnóstico de quem publica.
ENV PYTHONPATH=/app/src \
    PYTHONUNBUFFERED=1

# ┌ PREENCHER 6 ┐ O comando que executa a demonstração do módulo — a que
# imprime a linha começando com "resultado:" (veja o enunciado, seção 0):
# Laboratório 06: o comando final é o servidor.py (0.0.0.0 e PORT do ambiente,
# com reserva 8000 — a mesma porta do docker-compose.completo.yml). Substitui o
# uvicorn direto do laboratório 04.
EXPOSE 8000
CMD ["python", "servidor.py"]