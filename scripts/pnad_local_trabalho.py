"""Emenda 3.8 (exploratória): extrai da PNAD Contínua o local onde a pessoa exerce o trabalho (V4022).

V4022 = 4 ou 5: no próprio domicílio de residência (com ou sem local exclusivo).
Grava data/processed/pnad_local.parquet com ano, tri, peso, cod, idade, vd4009, v4022.
Uso: python scripts/pnad_local_trabalho.py data/raw/pnad/microdados data/processed/pnad_local.parquet
"""
import io
import sys
import zipfile
from pathlib import Path

import pandas as pd

CAMPOS = {"ano": (1, 4), "tri": (5, 1), "peso": (50, 15), "idade": (104, 3), "cod": (152, 4),
          "vd4009": (417, 2), "v4022": (189, 1)}
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
partes = []
for z in sorted(src.glob("PNADC_*.zip")):
    if z.stat().st_size == 0:
        continue
    cols = {k: [] for k in CAMPOS}
    with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as f:
        for l in io.TextIOWrapper(f, encoding="latin1"):
            for k, (a, w) in CAMPOS.items():
                cols[k].append(l[a - 1:a - 1 + w].strip())
    d = pd.DataFrame(cols)
    del cols
    d = d[d.cod != ""]
    for c in ("ano", "tri", "idade"):
        d[c] = d[c].astype(int)
    d["peso"] = d.peso.astype(float)
    d["vd4009"] = pd.to_numeric(d.vd4009, errors="coerce")
    d["v4022"] = pd.to_numeric(d.v4022, errors="coerce")
    partes.append(d.astype({"cod": "category"}))
    print(z.name, len(d), flush=True)
pd.concat(partes).to_parquet(dst, index=False)
