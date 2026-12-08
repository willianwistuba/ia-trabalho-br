"""Monta a correspondência CBO 2002 (6 dígitos) -> ISCO-88 -> ISCO-08.

Fontes (redistribuídas pelo pacote R ocupacoesBR 0.8.2, com proveniência e hashes):
  * Tábua oficial do MTE CBO2002-CBO94-CIUO88 (cbo2002_isco88), por ocupação;
  * "escada" de prefixos da CBO (família, subgrupo, subgrupo principal) para
    ocupações ausentes da tábua (cbo2002_escada);
  * recodificação ISCO-88 -> ISCO-08 de Ganzeboom e Treiman (isco88_isco08);
  * domínio oficial da CBO 2002 usado no Novo CAGED (2.777 ocupações).

Saída: data/processed/cbo2002_isco08.csv com o nível de precisão de cada linha.
Uso: python scripts/build_cbo2002_isco08.py
"""
from pathlib import Path

import pandas as pd
import pyreadr

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/correspondencias/ocupacoesBR"
OUT = ROOT / "data/processed/cbo2002_isco08.csv"


def rda(nome):
    return next(iter(pyreadr.read_r(RAW / "rda" / f"{nome}.rda").values()))


tabua = rda("cbo2002_isco88")[["cbo2002", "titulo", "isco88"]]
escada = rda("cbo2002_escada")
i88_08 = rda("isco88_isco08")[["isco88", "isco08", "n_alternativas"]]

linhas = (RAW / "fontes/cbo2002_dominio.txt").read_text(encoding="utf-8").split()
dom = pd.DataFrame({"cbo2002": [l.strip().zfill(6) for l in linhas if l.strip().isdigit()]})
dom["titulo_dominio"] = None
dom = dom[dom["cbo2002"] != "999999"].drop_duplicates("cbo2002")

df = dom.merge(tabua, on="cbo2002", how="left")
df["nivel_cbo"] = df["isco88"].notna().map({True: "ocupacao", False: None})

for k, rotulo in [(4, "familia"), (3, "subgrupo"), (2, "subgrupo_principal")]:
    falta = df["isco88"].isna()
    if not falta.any():
        break
    deg = escada[escada["nivel"] == k].set_index("prefixo")["isco88"]
    v = df.loc[falta, "cbo2002"].str[:k].map(deg)
    df.loc[falta & v.notna().reindex(df.index, fill_value=False), "nivel_cbo"] = rotulo
    df.loc[falta, "isco88"] = df.loc[falta, "isco88"].fillna(v)

df = df.merge(i88_08, on="isco88", how="left")
df["titulo"] = df["titulo"].fillna(df.get("titulo_dominio"))
df["nivel_isco08"] = df["isco08"].str.rstrip("0").str.len().clip(lower=1)
df = df[["cbo2002", "titulo", "isco88", "isco08", "nivel_cbo", "nivel_isco08", "n_alternativas"]].sort_values("cbo2002")
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

n = len(df)
print(f"{n} ocupações CBO 2002 no domínio do Novo CAGED")
print(df["nivel_cbo"].value_counts(dropna=False).to_string())
print(f"sem ISCO-08: {df['isco08'].isna().sum()}")
print(f"ISCO-08 com 4 dígitos significativos: {(df['isco08'].str[-1] != '0').sum() + (df['isco08'].str.len() == 4).sum() - (df['isco08'].str[-1] != '0').sum()}")
