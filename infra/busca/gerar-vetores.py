# -*- coding: utf-8 -*-
"""
gerar-vetores.py — Script responsável por gerar vetores (embeddings) a partir
dos textos fornecidos pelo usuário.

Gera embeddings de 384 dimensões para cada trecho de um arquivo CSV e salva
o resultado em outro CSV, utilizado no Laboratório 03.

Disponibiliza duas opções de execução:

1. Rota API (padrão):
   Utiliza a API do Gemini (gemini-embedding-001), com a chave GEMINI_API_KEY
   configurada no ambiente. Não exige instalação ou download de modelos locais.

2. Rota local:
   Utiliza o modelo all-MiniLM-L6-v2, por meio da biblioteca
   sentence-transformers. Não exige chave de API nem consumo de cotas externas,
   mas requer o download de mais de 1 GB de arquivos.

Uso:
   python gerar-vetores.py --rota api --trechos meus-trechos.csv --saida meus-vetores.csv
   python gerar-vetores.py --rota local --trechos meus-trechos.csv --saida meus-vetores.csv

O CSV de entrada deve conter as colunas obrigatórias id e trecho.
As demais colunas, como caminho e criado_em, são ignoradas.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import urllib.request

# Guarda de saída (docs/04 §5.1), depois do último import: este programa imprime
# ✅ e ❌, e o console do Windows usa cp1252 quando a saída é redirecionada para
# arquivo — sem o guarda ele morre no primeiro símbolo, e justamente na entrega,
# que é quando a saída é redirecionada.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DIMENSAO = 384


def _falha(problema: str, o_que_fazer: str) -> "NoReturn":  # noqa: F821
    """Encerra dizendo o que houve e o que fazer, e NUNCA com traço de pilha.

    Traço de pilha é diagnóstico para quem escreveu o programa; para quem está
    no laboratório ele é ruído que esconde a única linha que importa. Toda
    saída por erro deste arquivo passa por aqui.
    """
    print(f"❌ {problema}")
    print(f"   o que fazer: {o_que_fazer}")
    raise SystemExit(1)


def normalizar(vetor: list[float]) -> list[float]:
    """
    Normaliza o vetor para que sua norma (magnitude) seja igual a 1,0.

    Por quê:
    Os vetores gerados pela API do Gemini com dimensão reduzida podem não
    retornar normalizados. Isso pode causar resultados inconsistentes em
    cálculos de distância, principalmente na distância Euclidiana.

    A distância de cosseno compara a direção dos vetores, enquanto a
    distância Euclidiana considera também sua magnitude. A normalização
    garante maior consistência nas comparações, evitando resultados
    incorretos durante os exercícios do laboratório.
    """
    norma = math.sqrt(sum(x * x for x in vetor))
    if norma == 0:
        _falha(
            "um vetor voltou todo zero — o serviço respondeu mal",
            "rode de novo; se repetir, troque de rota (--rota local) e avise o professor",
        )
    return [x / norma for x in vetor]


def ler_trechos(caminho: str) -> list[tuple[str, str]]:
    """Lê o CSV de trechos e devolve [(id, texto), ...]."""
    try:
        with open(caminho, encoding="utf-8", newline="") as arquivo:
            linhas = list(csv.DictReader(arquivo))
    except FileNotFoundError:
        _falha(
            f"não encontrei o arquivo de trechos {caminho!r}",
            "confira o caminho; o arquivo do pacote se chama oficina-trechos.csv "
            "e mora na pasta vetores/",
        )
    except UnicodeDecodeError:
        _falha(
            f"o arquivo {caminho!r} não está em UTF-8",
            "grave-o de novo como UTF-8 (no Excel: Salvar como > CSV UTF-8)",
        )
    if not linhas:
        _falha(
            f"o arquivo {caminho!r} não tem nenhuma linha além do cabeçalho",
            "confira se você gravou os SEUS trechos nele, uma linha por trecho",
        )
    faltando = [c for c in ("id", "trecho") if c not in linhas[0]]
    if faltando:
        _falha(
            f"o CSV de trechos não tem a coluna {faltando[0]!r}",
            "compare o cabeçalho com o do oficina-trechos.csv do pacote: "
            "id, caminho, trecho, criado_em",
        )
    return [(linha["id"], linha["trecho"]) for linha in linhas]


def gravar_vetores(caminho: str, vetores: dict[str, list[float]]) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["id", "vetor"])
        for identificador, vetor in vetores.items():
            escritor.writerow([identificador, "[" + ",".join(f"{x:.6f}" for x in vetor) + "]"])


def rota_api(textos: list[str]) -> list[list[float]]:
    """Chama a API de embeddings com a chave do ambiente — a chave NUNCA é
    impressa, e o vetor volta com 384 dimensões declaradas na chamada."""
    chave = os.environ.get("GEMINI_API_KEY", "")
    if not chave:
        print("❌ GEMINI_API_KEY vazia — a rota por API precisa da chave que você já criou")
        print("   o que fazer: exporte GEMINI_API_KEY no terminal, ou use --rota local")
        raise SystemExit(1)
    print(f"gerando {len(textos)} vetores de {DIMENSAO} dimensões via API…")
    vetores = []
    for indice, texto in enumerate(textos, start=1):
        pedido = json.dumps(
            {
                "model": "models/gemini-embedding-001",
                "content": {"parts": [{"text": texto}]},
                "outputDimensionality": DIMENSAO,
            }
        ).encode("utf-8")
        requisicao = urllib.request.Request(
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-embedding-001:embedContent",
            data=pedido,
            headers={"Content-Type": "application/json", "x-goog-api-key": chave},
        )
        with urllib.request.urlopen(requisicao, timeout=60) as resposta:
            corpo = json.load(resposta)
        vetor = corpo["embedding"]["values"]
        if len(vetor) != DIMENSAO:
            _falha(
                f"a API devolveu {len(vetor)} dimensões, e não {DIMENSAO}",
                "o modelo mudou de comportamento: confira a documentação dele "
                "antes de seguir, porque a tabela do banco espera "
                f"vector({DIMENSAO})",
            )
        vetores.append(normalizar(vetor))
        if indice % 10 == 0:
            print(f"  {indice}/{len(textos)}…")
    return vetores


def rota_local(textos: list[str]) -> list[list[float]]:
    """Modelo de vetores em pacote Python — sem chave, sem cota, com descarga
    de mais de um gigabyte na primeira vez."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("❌ sentence-transformers não instalado — a rota local o exige")
        print("   o que fazer: `pip install sentence-transformers` "
              "(a descarga passa de um gigabyte; a rota por API evita isso)")
        raise SystemExit(1)
    print(f"carregando o modelo local (a primeira descarga passa de 1 GB)…")
    modelo = SentenceTransformer("all-MiniLM-L6-v2")
    bruto = modelo.encode(textos)
    return [normalizar([float(x) for x in vetor]) for vetor in bruto]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rota", choices=("api", "local"), default="api")
    parser.add_argument("--trechos", required=True, help="CSV com as colunas id e trecho")
    parser.add_argument("--saida", required=True, help="CSV de saída com id e vetor")
    argumentos = parser.parse_args()

    pares = ler_trechos(argumentos.trechos)
    print(f"{len(pares)} trechos lidos de {argumentos.trechos}")
    textos = [texto for _, texto in pares]
    identificadores = [identificador for identificador, _ in pares]

    vetores = rota_api(textos) if argumentos.rota == "api" else rota_local(textos)

    gravar_vetores(argumentos.saida, dict(zip(identificadores, vetores)))
    norma = math.sqrt(sum(x * x for x in vetores[0]))
    print(f"✅ {argumentos.saida} gravado — {len(vetores)} vetores de "
          f"{len(vetores[0])} dimensões, norma 1,0 (conferido: {norma:.4f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
