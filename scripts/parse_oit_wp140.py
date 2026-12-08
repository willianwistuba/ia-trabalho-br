"""Extrai a Tabela A1 do ILO Working Paper 140 (2025): exposição à IA generativa
por ocupação ISCO-08 de 4 dígitos (média, desvio-padrão e gradiente).

Uso: python scripts/parse_oit_wp140.py data/raw/exposicao/oit/wp140.txt data/processed/oit_isco08_2025.csv
(wp140.txt vem de: pdftotext -layout WP140_web.pdf wp140.txt)
"""
import csv
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
lines = open(src, encoding="utf-8").read().splitlines()
start = next(i for i, l in enumerate(lines) if "Table A1. ISCO-08 occupations by exposure gradient" in l and "XX" in l)

row_re = re.compile(r"^\s*(?P<label>Gradient \d|Exposure|Not Exposed)?\s*(?P<code>\d{4})\s+(?P<name>.*?)\s+(?P<mean>\d?\.\d+|[01])\s+(?P<sd>\d?\.\d+|0)\s*$")
rows, pending_name = {}, ""
for l in lines[start:]:
    m = row_re.match(l)
    if m:
        label = m["label"] or ""
        if label.startswith("Gradient"):
            cat = label
        elif label == "Exposure":
            cat = "Minimal Exposure"
        elif label == "Not Exposed":
            cat = "Not Exposed"
        else:
            cat = ""
        name = (pending_name + " " + m["name"]).strip() if pending_name else m["name"].strip()
        rows[m["code"]] = dict(isco08=m["code"], ocupacao=name, media=float(m["mean"]), dp=float(m["sd"]), categoria_tabela=cat)
        pending_name = ""
        continue
    s = l.strip()
    # continuação de nome quebrado em duas linhas (texto sem números, recuado)
    if s and not re.search(r"\d", s) and s not in ("Minimal", "Exposure") and "Occupation Name" not in s and len(l) - len(l.lstrip()) > 15:
        pending_name = s
    elif not s:
        pass
    else:
        pending_name = ""

# Regras do próprio paper (Tabela 2): gradientes 1-4 exigem média >= 0,5 ou combinação de média e DP;
# aqui mantemos o rótulo da tabela e recalculamos só onde ele faltou.
for r in rows.values():
    if not r["categoria_tabela"]:
        mu, sd = r["media"], r["dp"]
        r["categoria_tabela"] = "Minimal Exposure" if (mu < 0.5 and mu + sd > 0.4) else "Not Exposed"

with open(dst, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["isco08", "ocupacao", "media", "dp", "categoria_tabela"])
    w.writeheader()
    for code in sorted(rows):
        w.writerow(rows[code])
print(f"{len(rows)} ocupações ISCO-08 extraídas para {dst}")
