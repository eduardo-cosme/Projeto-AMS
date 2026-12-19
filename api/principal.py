# -*- coding: utf-8 -*-
"""A aplicação FastAPI do seu projeto — a rota que atende e a rota que diagnostica.

Três peças (D4-E3 slides 5 a 7):
  POST /decidir  recebe o caso do domínio e devolve a decisão do adaptador;
  GET  /health   verifica as dependências e diz qual falhou;
  GET  /docs     documentação que nasce sozinha, a partir dos modelos.

Regra da rota: ela não é onde o agente pensa — recebe, valida, chama o
adaptador e traduz (slide 5). Nada de lógica aqui dentro.
"""

from __future__ import annotations

import os

import psycopg
from fastapi import FastAPI
from pydantic import BaseModel, Field

from .adaptador_baseline import decidir
from .ferramentas import roteador  # o roteador de ferramentas: pronto, ligado e vazio

app = FastAPI(title="API do projeto")
app.include_router(roteador)


# ── os dois modelos — é deles que a documentação nasce sozinha ───────────────

class Caso(BaseModel):
    # Teto de tamanho da entrada (slide 8): sem ele a rota aceita um livro
    # inteiro. 10.000 caracteres comportam a maior descrição do domínio e
    # recusam o resto com HTTP 422, sem lógica de validação dentro da rota.
    texto: str = Field(max_length=10_000)
    prioridade: int = 3


class Decisao(BaseModel):
    # Os dois campos que o contrato do adaptador garante. Este modelo é o TIPO
    # DE RESPOSTA da rota — e é por ele que a documentação automática mostra o
    # modelo de saída.
    decisao: str  # o que o sistema diz a fazer
    fonte: str    # quem decidiu


# ── a conexão com o banco ────────────────────────────────────────────────────

_conexao = None


def conexao():
    """A conexão com o banco, preguiçosa: cria na primeira necessidade.

    O ENDEREÇO vem da variável BANCO_URL — e dentro do conjunto, o banco não é
    localhost: é o NOME DO SERVIÇO no arquivo de orquestração. O
    connect_timeout=3 impede a rota de saúde de travar com o banco fora.

    Uma conexão fechada ou quebrada (o banco foi derrubado e voltou) é
    descartada e recriada: sem isso a rota de saúde ficaria em `falhou` para
    sempre depois da primeira queda.
    """
    global _conexao
    if _conexao is None or _conexao.closed or _conexao.broken:
        _conexao = psycopg.connect(
            os.environ["BANCO_URL"], connect_timeout=3, autocommit=True
        )
    return _conexao


# ── as rotas ─────────────────────────────────────────────────────────────────


@app.get("/health")
def saude() -> dict:
    """Verifica as dependências e diz qual falhou — nunca propaga exceção.

    Uma rota de saúde que só devolve a palavra certa não serve para nada: ela
    responde bem enquanto o banco está fora do ar, e é justamente aí que
    alguém precisaria dela (slide 7). A exceção é capturada e traduzida em
    estado — uma rota de saúde que devolve erro de servidor não é
    diagnóstico, é mais um sintoma.
    """
    estado = {"api": "ok"}
    try:
        conexao().execute("SELECT 1")
        estado["banco"] = "ok"
    except Exception:  # noqa: BLE001 — traduzir em estado é o trabalho da rota
        estado["banco"] = "falhou"
    pronto = all(v == "ok" for v in estado.values())
    return {"pronto": pronto, "detalhe": estado}


@app.post("/decidir")
def rota_decidir(caso: Caso) -> Decisao:
    # A rota chama sempre o adaptador, nunca o código da linha de base; o tipo
    # de retorno declarado é o que a documentação automática usa.
    return decidir(caso.texto, caso.prioridade)
