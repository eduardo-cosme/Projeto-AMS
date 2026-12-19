# -*- coding: utf-8 -*-
"""Monta meus-trechos.csv (de qualquer pasta: `python infra/busca/montar-trechos.py`): 24 justificativas gravadas (data/fixtures) + 26
descrições de leituras do ai4i2020 (8 com falha, 18 sem). As 26 descrições são
geradas por REGRA a partir dos números da linha — nada inventado além da frase."""
import csv, glob, json
from pathlib import Path

AQUI = Path(__file__).resolve().parent      # infra/busca/
RAIZ = str(AQUI.parent.parent)              # raiz do Projeto-AMS
linhas = []
# 1) justificativas gravadas
for f in sorted(glob.glob(RAIZ + "/data/fixtures/*.json"), key=lambda p: json.load(open(p, encoding="utf-8"))["ordem_id"]):
    d = json.load(open(f, encoding="utf-8"))
    try:
        j = json.loads(d["corpo"]["candidates"][0]["content"]["parts"][0]["text"])
        txt = j["justificativa"].strip()
    except Exception:
        continue  # resposta 429: sem texto
    linhas.append((f"brutos/{d['ordem_id'].lower()}.txt", txt))
# 2) leituras do ai4i2020
rows = list(csv.DictReader(open(RAIZ + "/data/amostra/ai4i2020.csv", encoding="utf-8-sig")))
NOME = {"TWF": "desgaste da ferramenta", "HDF": "falha de dissipação de calor",
        "PWF": "falha de potência", "OSF": "sobrecarga (overstrain)", "RNF": "falha aleatória"}
def leit(r):
    return (f"máquina tipo {r['Type']}, {r['Rotational speed [rpm]']} rpm, torque "
            f"{r['Torque [Nm]']} Nm, desgaste da ferramenta {r['Tool wear [min]']} min, temperatura do processo "
            f"{r['Process temperature [K]']} K e do ar {r['Air temperature [K]']} K")
falhas = [r for r in rows if r["Machine failure"] == "1"]
ok = [r for r in rows if r["Machine failure"] == "0"]
for r in falhas:
    tipos = " e ".join(NOME[k] for k in NOME if r[k] == "1")
    linhas.append((f"brutos/ai4i-{r['UDI']}.txt", f"Parada registrada por {tipos}: {leit(r)}."))
sel = []
sel += sorted(ok, key=lambda r: -float(r["Tool wear [min]"]))[:5]
sel += sorted(ok, key=lambda r: -float(r["Torque [Nm]"]))[:4]
sel += sorted(ok, key=lambda r: float(r["Rotational speed [rpm]"]))[:3]
sel += sorted(ok, key=lambda r: -(float(r["Process temperature [K]"]) - float(r["Air temperature [K]"])))[:3]
vistos = set(); fim = []
for r in sel:
    if r["UDI"] not in vistos: vistos.add(r["UDI"]); fim.append(r)
for r in ok:  # completa com operação normal, espaçado
    if len(fim) >= 18: break
    if r["UDI"] not in vistos and float(r["Tool wear [min]"]) < 120: vistos.add(r["UDI"]); fim.append(r)
for r in fim[:18]:
    w = float(r["Tool wear [min]"]); t = float(r["Torque [Nm]"])
    nota = ("desgaste da ferramenta elevado, mas sem falha" if w >= 180 else
            "torque alto, mas sem falha" if t >= 60 else
            "rotação baixa, mas sem falha" if float(r["Rotational speed [rpm]"]) < 1300 else
            "operação dentro da faixa normal")
    linhas.append((f"brutos/ai4i-{r['UDI']}.txt", f"Leitura sem falha ({nota}): {leit(r)}."))
assert len(linhas) == 50, len(linhas)
with open(AQUI / "meus-trechos.csv", "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh); w.writerow(["id", "caminho", "trecho", "criado_em"])
    for i, (c, t) in enumerate(linhas, 1):
        w.writerow([i, c, t, "2026-12-16"])
print(len(linhas), "trechos")
