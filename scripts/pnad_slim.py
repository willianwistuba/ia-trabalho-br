"""Extrai dos microdados trimestrais da PNAD Contínua um Parquet enxuto (pessoas de 14 a 80 anos).

Posições conforme input_PNADC_trimestral (IBGE, 31/10/2022), estáveis em todo o período 2019-2026
(conferido: ocupados no 3º tri/2026 = 103,6 milhões, em linha com a divulgação do IBGE).

Uso: python scripts/pnad_slim.py data/raw/pnad/microdados data/processed/pnad_pessoas.parquet
"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

COLS = [  # (início 1-based, largura, nome)
    (1, 4, "ano"), (5, 1, "tri"), (6, 2, "uf"), (12, 9, "upa"), (21, 7, "estrato"),
    (28, 2, "v1008"), (30, 2, "v1014"), (91, 2, "v2003"), (186, 1, "v4019"),
    (50, 15, "peso"), (95, 1, "sexo"), (104, 3, "idade"), (152, 4, "cod"), (158, 5, "cnae_dom"),
    (405, 1, "instrucao"), (410, 1, "vd4002"), (417, 2, "vd4009"), (419, 2, "vd4010"),
    (423, 1, "vd4012"), (427, 8, "renda_hab"),
]
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
partes = []
for z in sorted(src.glob("PNADC_*.zip")):
    if z.stat().st_size == 0:
        continue
    with zipfile.ZipFile(z) as zf:
        with zf.open(zf.namelist()[0]) as f:
            df = pd.read_fwf(f, colspecs=[(a - 1, a - 1 + w) for a, w, _ in COLS],
                             names=[n for *_, n in COLS], dtype=str)
    for c in ("ano", "tri", "uf", "sexo", "idade", "instrucao", "vd4002", "vd4009", "vd4010", "vd4012", "v4019", "v1014"):
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int16")
    df["peso"] = pd.to_numeric(df["peso"], errors="coerce").astype("float32")
    df["renda_hab"] = pd.to_numeric(df["renda_hab"], errors="coerce").astype("float32")
    df = df[(df["idade"] >= 14) & (df["idade"] <= 80)]
    partes.append(df)
    print(f"{z.name}: {len(df):,} pessoas de 14 a 80 anos; ocupados {df.loc[df.vd4002 == 1, 'peso'].sum() / 1e6:.1f} mi".replace(",", "."), flush=True)
pd.concat(partes, ignore_index=True).to_parquet(dst, index=False, compression="zstd")
print(f"gravado {dst}")
