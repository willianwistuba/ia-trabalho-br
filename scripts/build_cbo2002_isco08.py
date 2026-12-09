"""Monta a correspondência CBO 2002 (6 dígitos) -> ISCO-88 -> ISCO-08.

Fontes (redistribuídas pelo pacote R ocupacoesBR 0.8.2, com proveniência e hashes):
  * Tábua oficial do MTE CBO2002-CBO94-CIUO88 (cbo2002_isco88), por ocupação;
  * "escada" de prefixos da CBO (família, subgrupo, subgrupo principal) para
    ocupações ausentes da tábua (cbo2002_escada);
  * recodificação ISCO-88 -> ISCO-08 de Ganzeboom e Treiman (isco88_isco08);
  * domínio oficial da CBO 2002 usado no Novo CAGED (2.777 ocupações);
  * correspondência complementar validada ocupação a ocupação (data/raw/correspondencias/
    complementar_cbo2002_isco08.csv) para códigos criados depois da tábua oficial;
  * para sensibilidade, a ISCO-08 mais frequente no subgrupo da CBO (coluna isco08_moda_subgrupo).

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

# correção: códigos cuja ponte termina num grupo ISCO-08 sem nota da OIT (8189) e que têm grupo próprio
corr = pd.read_csv(ROOT / "data/raw/correspondencias/correcoes_isco08_sem_nota.csv", dtype=str).set_index("cbo2002")
alvo = df["cbo2002"].isin(corr.index)
df.loc[alvo, "isco08"] = df.loc[alvo, "cbo2002"].map(corr["isco08"])
df.loc[alvo, "nivel_cbo"] = "correcao_sem_nota"

# camada 3: correspondência complementar validada ocupação a ocupação (só para códigos ainda sem ISCO-08)
comp = pd.read_csv(ROOT / "data/raw/correspondencias/complementar_cbo2002_isco08.csv", dtype=str).set_index("cbo2002")
falta = df["isco08"].isna() & df["cbo2002"].isin(comp.index)
df.loc[falta, "isco08"] = df.loc[falta, "cbo2002"].map(comp["isco08"])
df.loc[falta, "nivel_cbo"] = "complementar"
df["confianca_complementar"] = df["cbo2002"].map(comp["confianca"]).where(df["nivel_cbo"] == "complementar")

# camada 4 (só para sensibilidade): ISCO-08 mais frequente entre as ocupações já correspondidas do mesmo
# subgrupo da CBO (3 dígitos), ponderada pelo emprego em 31/12/2021; forças armadas (01xx) ficam de fora
pesos = ROOT / "data/processed/painel/rais_cbo_idade.parquet"
df["isco08_moda_subgrupo"] = None
if pesos.exists():
    r = pd.read_parquet(pesos)
    w = r[r["ano"] == 2021].groupby("cbo2002")["vinc"].sum()
    base = df[df["isco08"].notna()].assign(w=lambda d: d["cbo2002"].map(w).fillna(0), sub=lambda d: d["cbo2002"].str[:3])
    moda = base.groupby(["sub", "isco08"])["w"].sum().reset_index().sort_values("w").drop_duplicates("sub", keep="last").set_index("sub")["isco08"]
    resto = df["isco08"].isna() & ~df["cbo2002"].str.startswith("01")
    df.loc[resto, "isco08_moda_subgrupo"] = df.loc[resto, "cbo2002"].str[:3].map(moda)
df["titulo"] = df["titulo"].fillna(df.get("titulo_dominio"))
df = df[["cbo2002", "titulo", "isco88", "isco08", "nivel_cbo", "confianca_complementar", "isco08_moda_subgrupo", "n_alternativas"]].sort_values("cbo2002")
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)

n = len(df)
print(f"{n} ocupações CBO 2002 no domínio do Novo CAGED")
print(df["nivel_cbo"].value_counts(dropna=False).to_string())
print(f"sem ISCO-08: {df['isco08'].isna().sum()}")
print(f"só pela moda do subgrupo (sensibilidade): {df['isco08_moda_subgrupo'].notna().sum()}")
