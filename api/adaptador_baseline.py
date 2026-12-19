# -*- coding: utf-8 -*-
"""O adaptador da linha de base — a única função que é SUA nesta API.

A rota `/decidir` chama SEMPRE o adaptador, nunca o seu código diretamente
(D4-E3 slide 6). É esta assinatura que faz quarenta e quatro linhas de base
diferentes caberem no mesmo formato — **a assinatura não muda**; quem muda é
o corpo.

No AMS, a linha de base completa (`ams.baseline`) lê o registro de sensores
da reserva do curso (`d2/lab6/casos-de-reserva.csv`), que não viaja na imagem.
Por isso o adaptador usa a regra trivial por prioridade, sugerida pelo
esqueleto, e a migração da linha de base do AMS fica para depois.
"""

from __future__ import annotations

import sys

# Emojis e acentos precisam sobreviver ao console do Windows mesmo quando a
# saída é redirecionada para arquivo (o PowerShell às vezes usa cp1252 aí).
for canal in (sys.stdout, sys.stderr):
    if hasattr(canal, "reconfigure"):
        canal.reconfigure(encoding="utf-8", errors="replace")


def decidir(texto: str, prioridade: int = 3) -> dict:
    """Recebe o caso do domínio, devolve a decisão.

    Contrato de retorno: um dicionário com, no mínimo, as chaves
      `decisao` — o que o sistema diz a fazer
      `fonte`   — quem decidiu (a auditoria da D12 vai pedir)
    """
    if prioridade <= 2:
        decisao = "atender agora"
    elif prioridade == 3:
        decisao = "agendar na janela da semana"
    else:
        decisao = "aguardar próxima janela"
    return {"decisao": decisao, "fonte": "baseline (regra por prioridade)"}
