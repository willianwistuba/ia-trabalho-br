"""Atribui a cada ocupação da CBO 2002 as medidas de exposição à IA usadas no estudo.

Medidas (todas levadas à ISCO-08 de 4 dígitos e daí à CBO):
  oit_media, oit_dp, oit_categoria  ILO WP 140 (2025), nativa em ISCO-08
  eloundou_beta                     Eloundou et al. (2024), GPT-4 beta, por O*NET-SOC
  aei_uso                           Anthropic Economic Index (release 2025-03-27): parcela das conversas
  aei_automacao, aei_complementacao parcela do uso classificada como automação (directive + feedback loop)
                                    e como complementação (task iteration + validation + learning)
  aei_exposicao_observada           Anthropic, "labor market impacts" (observed_exposure por SOC)

Cadeia das medidas americanas: O*NET-SOC 2019 (Eloundou; o AEI já vem em 2010) -> O*NET-SOC 2010 (6 primeiros dígitos = SOC 2010)
-> ISCO-08 (tabela BLS) -> média simples por ISCO-08 -> CBO 2002.
Quando a CBO só chega a um código ISCO-08 agregado (ex.: 2200), usa-se a média dos códigos de
4 dígitos abaixo dele; a coluna nivel_isco08 registra esse grau de precisão.

Saída: data/processed/exposicao_cbo2002.csv e data/processed/exposicao_isco08.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
RAW, PROC = R / "data/raw", R / "data/processed"

# ---------- correspondências americanas ----------
o10_19 = pd.read_csv(RAW / "correspondencias/onet/onetsoc2010_to_2019.csv", dtype=str)
o10_19 = o10_19.rename(columns={"O*NET-SOC 2010 Code": "onet10", "O*NET-SOC 2019 Code": "onet19"})[["onet10", "onet19"]]
o10_19["soc10"] = o10_19["onet10"].str[:7].str.replace("-", "")
o19_s18 = pd.read_csv(RAW / "correspondencias/onet/onetsoc2019_to_soc2018.csv", dtype=str)
o19_s18 = o19_s18.rename(columns={"O*NET-SOC 2019 Code": "onet19", "2018 SOC Code": "soc18"})[["onet19", "soc18"]]
soc_isco = pd.read_csv(RAW / "correspondencias/bls_isco08_soc10/soc10_isco08.csv", dtype=str)[["soc10", "isco08"]]
soc_isco["soc10"] = soc_isco["soc10"].str.zfill(6)


def onet19_para_isco(df, col_valores, taxonomia=2019):
    """df com coluna onet19 (códigos O*NET-SOC da taxonomia indicada) e medidas -> média simples por ISCO-08.
    A tabela de tarefas do Anthropic Economic Index usa a taxonomia O*NET-SOC 2010; Eloundou usa a 2019."""
    if taxonomia == 2010:
        m = df.assign(soc10=df["onet19"].str[:7].str.replace("-", "")).merge(soc_isco, on="soc10")
    else:
        m = df.merge(o10_19, on="onet19").merge(soc_isco, on="soc10")
    # cada O*NET pesa 1 dentro de cada SOC; cada SOC pesa 1 dentro de cada ISCO
    por_soc = m.groupby(["isco08", "soc10"])[col_valores].mean().reset_index()
    return por_soc.groupby("isco08")[col_valores].mean()


# ---------- Eloundou et al. ----------
el = pd.read_csv(RAW / "exposicao/eloundou/occ_level.csv", dtype={"O*NET-SOC Code": str})
el = el.rename(columns={"O*NET-SOC Code": "onet19", "dv_rating_beta": "eloundou_beta", "human_rating_beta": "eloundou_beta_humano"})
isco_el = onet19_para_isco(el, ["eloundou_beta", "eloundou_beta_humano"])

# ---------- Anthropic Economic Index (março de 2025, como no paper) ----------
A = RAW / "exposicao/anthropic/release_2025_03_27"
pct = pd.read_csv(A / "task_pct_v2.csv")
modo = pd.read_csv(A / "automation_vs_augmentation_by_task.csv")
tasks = pd.read_csv(A / "onet_task_statements.csv", dtype=str)[["O*NET-SOC Code", "Task"]]
tasks["task_name"] = tasks["Task"].str.strip().str.lower()
tasks = tasks.rename(columns={"O*NET-SOC Code": "onet19"}).drop_duplicates(["onet19", "task_name"])
n_occ = tasks.groupby("task_name")["onet19"].transform("nunique")
tasks["peso"] = 1 / n_occ  # tarefa presente em várias ocupações divide o uso igualmente

t = pct.merge(modo, on="task_name", how="left")
validos = t[["directive", "feedback_loop", "task_iteration", "validation", "learning"]].sum(axis=1)
t["auto"] = (t["directive"] + t["feedback_loop"]) / validos.replace(0, np.nan)
t["compl"] = (t["task_iteration"] + t["validation"] + t["learning"]) / validos.replace(0, np.nan)
tt = tasks.merge(t[["task_name", "pct", "auto", "compl"]], on="task_name", how="left")
tt["uso"] = tt["pct"].fillna(0) * tt["peso"]
occ = tt.groupby("onet19").apply(lambda g: pd.Series({
    "aei_uso": g["uso"].sum(),
    "aei_automacao": np.average(g["auto"].fillna(0), weights=g["uso"]) if g["uso"].sum() > 0 and g["auto"].notna().any() else np.nan,
    "aei_complementacao": np.average(g["compl"].fillna(0), weights=g["uso"]) if g["uso"].sum() > 0 and g["compl"].notna().any() else np.nan,
}), include_groups=False).reset_index()
isco_aei = onet19_para_isco(occ, ["aei_uso", "aei_automacao", "aei_complementacao"], taxonomia=2010)

# exposição observada (SOC 2018)
je = pd.read_csv(RAW / "exposicao/anthropic/labor_market_impacts/job_exposure.csv", dtype={"occ_code": str})
je = je.rename(columns={"occ_code": "soc18", "observed_exposure": "aei_exposicao_observada"})
je = je.merge(o19_s18, on="soc18")[["onet19", "aei_exposicao_observada"]]
isco_obs = onet19_para_isco(je, ["aei_exposicao_observada"])

# ---------- OIT (nativa em ISCO-08) ----------
oit = pd.read_csv(PROC / "oit_isco08_2025.csv", dtype={"isco08": str}).set_index("isco08")
oit = oit.rename(columns={"media": "oit_media", "dp": "oit_dp", "categoria_tabela": "oit_categoria"})

isco = oit[["ocupacao", "oit_media", "oit_dp", "oit_categoria"]].join([isco_el, isco_aei, isco_obs], how="outer")
isco.index.name = "isco08"
isco.reset_index().to_csv(PROC / "exposicao_isco08.csv", index=False)

# ---------- CBO 2002 ----------
cbo = pd.read_csv(PROC / "cbo2002_isco08.csv", dtype=str)
num = isco.drop(columns=["ocupacao", "oit_categoria"])
cols = list(num.columns)


def valores(codigo):
    if pd.isna(codigo):
        return pd.Series(np.nan, index=cols)
    if codigo in oit.index:  # grupo de base oficial da ISCO-08 (há grupos de base terminados em 0, como 2120)
        return num.loc[codigo]
    pref = codigo.rstrip("0")  # código agregado: média dos grupos de base abaixo dele
    filhos = num[num.index.str.startswith(pref) & num.index.isin(oit.index)]
    return filhos.mean() if len(filhos) else pd.Series(np.nan, index=cols)


vals = cbo["isco08"].apply(valores)
out = pd.concat([cbo, vals], axis=1)
out["oit_categoria"] = out["isco08"].map(isco["oit_categoria"])
out.to_csv(PROC / "exposicao_cbo2002.csv", index=False)

print(f"ISCO-08: {len(isco)} códigos; cobertura por medida:\n{isco[cols].notna().sum().to_string()}")
print(f"\nCBO 2002: {len(out)} ocupações; com medida:\n{out[cols].notna().sum().to_string()}")
