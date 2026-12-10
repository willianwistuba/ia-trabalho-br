"""Emenda 3.11: medida de uso da Anthropic por trabalhador (parcela de uso dividida pelo emprego do BLS).

Construção e regra de leitura em docs/metodologia/emenda_v3_11.md (registrada antes de rodar).
Entradas: release do AEI de 27/03/2025 e OEWS nacional de maio de 2024 (data/raw/exposicao/bls_oews/).
Saídas (pasta SAIDA, padrão resultados_v31/): emenda311_medida_cbo.csv, emenda311_testes.csv, emenda311_diag.json
"""
import json
import os
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
RAW = RAIZ / "data/raw"
SAIDA = Path(os.environ.get("SAIDA", RAIZ / "resultados_v31"))
OEWS = Path(os.environ.get("OEWS_XLSX", RAW / "exposicao/bls_oews/national_M2024_dl.xlsx"))

# ---------------------------------------------------------------- uso por O*NET-SOC 2010 (igual a build_exposicao_cbo.py)
A = RAW / "exposicao/anthropic/release_2025_03_27"
pct = pd.read_csv(A / "task_pct_v2.csv")
tasks = pd.read_csv(A / "onet_task_statements.csv", dtype=str)[["O*NET-SOC Code", "Task"]]
tasks["task_name"] = tasks["Task"].str.strip().str.lower()
tasks = tasks.rename(columns={"O*NET-SOC Code": "onet10"}).drop_duplicates(["onet10", "task_name"])
tasks["peso"] = 1 / tasks.groupby("task_name")["onet10"].transform("nunique")
tt = tasks.merge(pct[["task_name", "pct"]], on="task_name", how="left")
tt["uso"] = tt["pct"].fillna(0) * tt["peso"]
uso10 = tt.groupby("onet10").uso.sum()

# ---------------------------------------------------------------- O*NET 2010 -> O*NET 2019 -> SOC 2018 (divisão igual)
o10_19 = pd.read_csv(RAW / "correspondencias/onet/onetsoc2010_to_2019.csv", dtype=str)
o10_19 = o10_19.rename(columns={"O*NET-SOC 2010 Code": "onet10", "O*NET-SOC 2019 Code": "onet19"})[["onet10", "onet19"]].drop_duplicates()
o19_s18 = pd.read_csv(RAW / "correspondencias/onet/onetsoc2019_to_soc2018.csv", dtype=str)
o19_s18 = o19_s18.rename(columns={"O*NET-SOC 2019 Code": "onet19", "2018 SOC Code": "soc18"})[["onet19", "soc18"]].drop_duplicates()
m = uso10.rename("uso").reset_index().merge(o10_19, on="onet10")
m["uso"] /= m.groupby("onet10").onet19.transform("nunique")
m = m.merge(o19_s18, on="onet19")
m["uso"] /= m.groupby(["onet10", "onet19"]).soc18.transform("nunique")
uso18 = m.groupby("soc18").uso.sum()

# ---------------------------------------------------------------- emprego do OEWS (SOC 2018 detalhado)
oe = pd.read_excel(OEWS)
oe = oe[(oe.O_GROUP == "detailed")][["OCC_CODE", "TOT_EMP"]]
oe["emp"] = pd.to_numeric(oe.TOT_EMP, errors="coerce")
emp18 = oe.dropna(subset=["emp"]).groupby("OCC_CODE").emp.sum()
soc = pd.DataFrame({"uso": uso18}).join(emp18.rename("emp"), how="outer")
diag = dict(soc_com_uso=int(uso18.size), soc_com_uso_e_emprego=int((soc.uso.notna() & soc.emp.notna()).sum()),
            uso_sem_emprego_parcela=float(soc.loc[soc.emp.isna(), "uso"].sum() / soc.uso.sum()))
soc = soc[soc.emp.notna()].fillna({"uso": 0.0})

# ---------------------------------------------------------------- SOC 2018 -> SOC 2010 -> ISCO-08 (divisão igual)
s18_10 = o19_s18.merge(o10_19, on="onet19")
s18_10["soc10"] = s18_10.onet10.str[:7].str.replace("-", "")
s18_10 = s18_10[["soc18", "soc10"]].drop_duplicates()
soc_isco = pd.read_csv(RAW / "correspondencias/bls_isco08_soc10/soc10_isco08.csv", dtype=str)[["soc10", "isco08"]]
soc_isco["soc10"] = soc_isco.soc10.str.zfill(6)
lig = s18_10.merge(soc_isco, on="soc10")[["soc18", "isco08"]].drop_duplicates()
lig["frac"] = 1 / lig.groupby("soc18").isco08.transform("nunique")
lig = lig.merge(soc, left_on="soc18", right_index=True)
isco = lig.assign(u=lig.uso * lig.frac, e=lig.emp * lig.frac).groupby("isco08")[["u", "e"]].sum()
isco["aei_uso_por_trab"] = isco.u / isco.e
diag["soc_com_emprego_ligados_isco"] = int(lig.soc18.nunique())

# ---------------------------------------------------------------- ISCO -> CBO (mesma regra da medida principal)
PROC = RAIZ / "data/processed"
cbo = pd.read_csv(PROC / "cbo2002_isco08.csv", dtype=str)
oit_base = set(pd.read_csv(PROC / "exposicao_isco08.csv", dtype=str).dropna(subset=["oit_media"]).isco08)
num = isco["aei_uso_por_trab"]


def valor(codigo):
    if pd.isna(codigo):
        return np.nan
    if codigo in oit_base:
        return num.get(codigo, np.nan)
    pref = codigo.rstrip("0")
    filhos = num[num.index.str.startswith(pref) & num.index.isin(oit_base)]
    return filhos.mean() if len(filhos) else np.nan


cbo["aei_uso_por_trab"] = cbo.isco08.apply(valor)
med = cbo.set_index("cbo2002").aei_uso_por_trab

# ---------------------------------------------------------------- estimação com o código da rodada 3.1 (nenhuma etapa executada)
sys.argv = ["rodada_v31.py", "--so", "nenhuma"]
sys.path.insert(0, str(AQUI))
ns = runpy.run_path(str(AQUI / "rodada_v31.py"), run_name="rodada")
W, q_oit, quintis_blocos, rodar_faixas, FL = ns["W"], ns["q"], ns["quintis_blocos"], ns["rodar_faixas"], ns["FL"]
mv = med.reindex(W.index)
zero = mv.notna() & (mv <= 0)
diag["vinculos_2021_uso_zero_parcela"] = float(W[zero].sum() / W[mv.notna()].sum())
diag["vinculos_2021_sem_medida_parcela"] = float(W[mv.isna()].sum() / W.sum())
qm, _ = quintis_blocos(mv.where(~zero), W)
q5_oit = q_oit[q_oit == 5].index
diag["q5_oit_no_q5_nova"] = float(W.reindex(q5_oit)[qm.reindex(q5_oit) == 5].sum() / W.reindex(q5_oit).sum())
diag["q5_oit_no_q4_nova"] = float(W.reindex(q5_oit)[qm.reindex(q5_oit) == 4].sum() / W.reindex(q5_oit).sum())
diag["q5_oit_uso_zero"] = float(W.reindex(q5_oit)[zero.reindex(q5_oit).fillna(False)].sum() / W.reindex(q5_oit).sum())
diag["q1_oit_uso_zero"] = float(W.reindex(q_oit[q_oit == 1].index)[zero.reindex(q_oit[q_oit == 1].index).fillna(False)].sum() / W.reindex(q_oit[q_oit == 1].index).sum())

linhas, _, _ = rodar_faixas("medida_aei_uso_por_trabalhador", FL, "adm", qm, faixas=["22-25", "todas"], guardar_coefs=False)
# conferência: a medida antiga (sem divisão pelo emprego) deve reproduzir a sensibilidade da versão 3.1
q_ant, _ = quintis_blocos(ns["E"]["aei_uso"].reindex(W.index), W)
l2, _, _ = rodar_faixas("medida_aei_uso_conferencia_v31", FL, "adm", q_ant, faixas=["22-25", "todas"], guardar_coefs=False)
linhas += l2
T = pd.DataFrame(linhas)
SAIDA.mkdir(parents=True, exist_ok=True)
T.to_csv(SAIDA / "emenda311_testes.csv", index=False)
cbo[["cbo2002", "isco08", "aei_uso_por_trab"]].assign(quintil=cbo.cbo2002.map(qm)).to_csv(SAIDA / "emenda311_medida_cbo.csv", index=False)
json.dump(diag, open(SAIDA / "emenda311_diag.json", "w"), indent=1)
print(json.dumps(diag, indent=1))
print(T.to_string(index=False))
