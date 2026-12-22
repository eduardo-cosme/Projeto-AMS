"""
ams.stack — Centraliza as dependências externas do AMS, incluindo verificações
de disponibilidade, preparação da inicialização e regras para variáveis vazias.

Este módulo é separado do api.py para garantir que a rota /health e o script
scripts/verifica_stack.py utilizem as mesmas funções de verificação, evitando
divergências nos resultados. Como não depende do FastAPI nem do modelo de IA,
pode ser utilizado pelo script sem carregar toda a API.

No perfil leve, o AMS utiliza:
- Banco de dados PostgreSQL com pgvector, hospedado no Neon.
- Armazenamento de objetos compatível com S3, hospedado no Supabase.
- Modelo de IA acessado pela API do Gemini, como serviço externo.

Automação e rastreamento ainda são apenas declarações, sem integração efetiva
com n8n ou envio de rastros pelo AMS. Consulte infra/README.md para detalhes.
"""

from __future__ import annotations

import os
import sys

import httpx
import psycopg

from ams import objetos
from ams.objetos import ambiente

# ── as regras de rota, num lugar só ──────────────────────────────────────────


def rota_automacao() -> str:
    """A URL da automação. Vazia conta como o serviço `automacao` do Compose —
    mas quem decide o que vazio significa é o verifica_stack: no perfil leve
    vazio é a rota do fluxo em Python, e não uma URL quebrada."""
    return ambiente("AUTOMACAO_URL", "http://automacao:5678")


def automacao_configurada() -> bool:
    """Falso quando AUTOMACAO_URL ficou vazia de propósito (perfil leve)."""
    return bool(os.environ.get("AUTOMACAO_URL", "").strip())


def rota_rastros() -> str:
    """Qual rota de observabilidade está DECLARADA em RASTROS_DESTINO:
    "hospedada", "local" ou "nenhuma". "nenhuma" é falha; as outras duas não.

    A rota é declarada, e não deduzida de quais variáveis estão preenchidas:
    deduzir aqui e declarar em outro lugar faria esta função afirmar um destino
    enquanto o rastro vai para o outro.
    """
    destino = ambiente("RASTROS_DESTINO")
    if destino == "hospedado":
        return "hospedada"
    return "local" if destino == "local" else "nenhuma"


# ── sondas — cada dependência em uma função que SOBE exceção se estiver fora ─


def _sonda_banco() -> None:
    with psycopg.connect(os.environ["BANCO_URL"], connect_timeout=3) as conexao:
        conexao.execute("SELECT 1")


def _sonda_objetos() -> None:
    objetos.cliente().head_bucket(Bucket=objetos.bucket())


def _sonda_automacao() -> None:
    if not automacao_configurada():
        # AUTOMACAO_URL vazia: o fluxo é feito em Python. Escolha documentada,
        # não serviço caído.
        return
    resposta = httpx.get(f"{rota_automacao()}/healthz", timeout=3.0)
    resposta.raise_for_status()


def _sonda_rastros() -> None:
    """Aceita as duas rotas (hospedada ou local), sem preferir nenhuma."""
    rota = rota_rastros()
    if rota == "hospedada":
        # A presença da configuração já conta: bater na nuvem a cada /health
        # gastaria cota à toa.
        return
    if rota == "nenhuma":
        raise RuntimeError(
            "nenhuma rota de rastros configurada — RASTROS_DESTINO está "
            "vazia; use 'local' ou 'hospedado'"
        )
    resposta = httpx.get(ambiente("RASTROS_URL"), timeout=3.0)
    resposta.raise_for_status()


DEPENDENCIAS = {
    "banco": _sonda_banco,
    "objetos": _sonda_objetos,
    "automacao": _sonda_automacao,
    "rastros": _sonda_rastros,
}


# ── preparação idempotente na subida ─────────────────────────────────────────


def preparar_banco() -> None:
    """Extensão de vetores e a tabela `documentos` — se já existem, não toca.

    O `caminho` é a ponte entre o armazenamento de objetos e o banco: o
    conteúdo mora lá, a tabela guarda o endereço. O índice vetorial NÃO é
    criado aqui: criá-lo é o trabalho do laboratório 03 (e só faz sentido
    depois da carga).
    """
    with psycopg.connect(os.environ["BANCO_URL"], autocommit=True) as conexao:
        conexao.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS documentos (
                id        bigserial PRIMARY KEY,
                caminho   text NOT NULL,          -- a chave no armazenamento
                trecho    text NOT NULL,
                criado_em timestamptz DEFAULT now(),
                vetor     vector(384)              -- dimensão fixa, do seu modelo
            )
            """
        )


# Pares de nome e função, em `lambda` de propósito: guardar a função direto
# a congelaria na importação, e os testes, que a trocam por uma função vazia,
# estariam trocando um nome que esta tupla não consulta mais.
PREPARACOES = (
    ("banco", lambda: preparar_banco()),
    # Os cinco prefixos do bucket nascem na subida.
    ("objetos", lambda: objetos.garantir_estrutura()),
)

# O que a preparação NÃO conseguiu fazer nesta subida: nome da dependência e
# tipo do erro. Só `preparar()` escreve aqui; a rota de saúde lê.
PREPARACAO_FALHOU: dict[str, str] = {}


def preparar() -> None:
    """Prepara o que estiver de pé e NUNCA derruba o processo por isso.

    Preparação é conveniência; sonda é verdade. Se a preparação matasse a subida,
    a rota de saúde — que existe para dizer QUAL dependência faltou — nunca
    chegaria a existir. O que falhar aqui reaparece em `/health` como `falhou`.
    A linha no erro padrão é para quem lê o registro do container.
    """
    PREPARACAO_FALHOU.clear()
    for nome, preparar_um in PREPARACOES:
        try:
            preparar_um()
        except Exception as erro:  # noqa: BLE001 — acusar é trabalho da rota
            PREPARACAO_FALHOU[nome] = type(erro).__name__
            # O tipo e a mensagem, nunca o valor da configuração: uma URL de
            # conexão impressa aqui vazaria a senha para o registro.
            print(
                f"preparação de {nome} não rodou — {type(erro).__name__}: {erro}",
                file=sys.stderr,
            )


def estado_saude() -> dict:
    """Verifica cada dependência e diz qual falhou — nunca propaga exceção."""
    estado = {"api": "ok"}
    for nome, sonda in DEPENDENCIAS.items():
        try:
            sonda()
            estado[nome] = "ok"
        except Exception:  # noqa: BLE001 — traduzir em estado é o trabalho da rota
            estado[nome] = "falhou"
    # Três estados, e não dois: uma dependência deixada de fora DE PROPÓSITO
    # não é "ok" — dizer "ok" onde não há serviço é uma mentira pequena.
    if not automacao_configurada():
        estado["automacao"] = "não configurada — fluxo em Python"
    if rota_rastros() == "hospedada":
        estado["rastros"] = "rota hospedada, não conferida aqui"
    # De pé e inutilizável: se a preparação não rodou, a tabela ou os prefixos
    # não existem, e a sonda — que só pergunta "você responde?" — diria `ok`.
    for nome, tipo in PREPARACAO_FALHOU.items():
        if estado.get(nome) == "ok":
            estado[nome] = f"falhou na preparação da subida ({tipo})"
    # `pronto` é sobre o que FALHOU, e não sobre o que está de pé. `startswith`,
    # e não igualdade: a linha acima acrescenta um motivo ao `falhou`.
    pronto = not any(str(v).startswith("falhou") for v in estado.values())
    return {"pronto": pronto, "detalhe": estado}
