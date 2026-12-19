"""API local do AMS — janela de exploração do E4-B4 (FastAPI).

Transforma o cliente do modelo em serviço: Pydantic na entrada e na saída, /docs
automático, TestClient nos testes. Prepara o deploy da D4.

Rodar:
    uvicorn ams.api:app --reload
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from ams import stack
from ams.config import carregar_config
from ams.llm import ErroLlm, avaliar_risco
from ams.modelos import AvaliacaoRisco, OrdemServico


@asynccontextmanager
async def _vida(app: FastAPI) -> AsyncIterator[None]:
    """Na subida, prepara o banco (extensão e tabela) e o bucket (cinco prefixos).

    Nunca derruba o processo: o que falhar reaparece em `/health`, que é onde
    se olha (ver `ams.stack.preparar`).
    """
    stack.preparar()
    yield


app = FastAPI(
    title="AMS — Assistente de Manutenção Segura",
    description="Avalia risco de falha e normas aplicáveis de uma ordem de serviço (D1).",
    version="0.1.0",
    lifespan=_vida,
)

CONFIG = carregar_config()


@app.get("/saude")
def saude() -> dict[str, str]:
    """Endpoint de verificação: a API está de pé e em que modo está."""
    return {"status": "ok", "modo": "offline" if CONFIG.modo_offline else "online"}


@app.get("/health")
def health() -> dict:
    """Verifica cada dependência externa (banco, objetos, automação, rastros).

    Diferente de `/saude`, que só diz que a API está de pé e em que modo: esta
    rota diz QUAL dependência falhou, e nunca propaga exceção.
    """
    return stack.estado_saude()


@app.post("/avaliar", response_model=AvaliacaoRisco)
def avaliar(ordem: OrdemServico) -> AvaliacaoRisco:
    """Recebe uma ordem de serviço e devolve o parecer validado.

    Falhas da camada de modelo (cota, esquema, rede) viram 503: o problema
    é do fornecedor, não do cliente que chamou — e a resposta diz o que
    fazer, no mesmo padrão do resto do curso.
    """
    try:
        return avaliar_risco(ordem, CONFIG)
    except ErroLlm as erro:
        raise HTTPException(
            status_code=503,
            detail=f"camada de modelo indisponível: {erro}",
        ) from erro
