"""Emenda 3.2, parte B: a divergência se explica pela parcela teletrabalhável das ocupações?

Medida: Dingel e Neiman (2020), indicador 0/1 por O*NET-SOC 2010 -> SOC 2010 -> ISCO-08 -> CBO 2002.
Modelos (admissões, P0 a P4, oito faixas e todas):
  base_mesma_amostra : modelo principal só nas ocupações com medida de teletrabalho
  tele_continuo      : + tau_o x período (interação contínua)
  tele_quartil       : + efeitos fixos de (quartil de tau_o, ponderado pelos vínculos de 2021) x período
Saídas: resultados_v31/testes_teletrabalho_v32.csv e teletrabalho_diagnostico.json
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from comum import FAIXAS, faixa, holm_por_familia, periodo  # noqa: E402
from v31_base import P, R, principal  # noqa: E402

warnings.filterwarnings("ignore")
RAW = R / "data" / "raw"
OUT = R / "resultados_v31"
PER = ["P0", "P1", "P2", "P3", "P4"]

# ---------------------------------------------------------------- medida de teletrabalho por CBO
dn = pd.read_csv(RAW / "exposicao/dingel_neiman/occupations_workathome.csv", dtype={"onetsoccode": str})
dn["soc10"] = dn.onetsoccode.str[:7].str.replace("-", "")
si = pd.read_csv(RAW / "correspondencias/bls_isco08_soc10/soc10_isco08.csv", dtype=str)[["soc10", "isco08"]]
si["soc10"] = si.soc10.str.zfill(6)
por_soc = dn.groupby("soc10").teleworkable.mean().rename("tele").reset_index()
tele_isco = por_soc.merge(si, on="soc10").groupby("isco08").tele.mean()
q, LIM, W, E = principal()


def tele_de(cod):
    """ISCO-08 de 4 dígitos: valor direto; código agregado (menos dígitos): média dos grupos de base, como na nota da OIT."""
    if pd.isna(cod):
        return np.nan
    cod = str(cod)
    if cod in tele_isco.index:
        return tele_isco[cod]
    filhos = tele_isco[tele_isco.index.str.startswith(cod)]
    return filhos.mean() if len(filhos) else np.nan


tele_cbo = E["isco08"].map(tele_de).dropna()
nota = E["oit_media"].reindex(W.index)
ok = W.index[q.reindex(W.index).notna() & W.index.isin(tele_cbo.index)]
w = W.reindex(ok)


def spearman_w(x, y, wt):
    rx, ry = x.rank(), y.rank()
    m = lambda v: np.average(v, weights=wt)
    cx, cy = rx - m(rx), ry - m(ry)
    return float(m(cx * cy) / np.sqrt(m(cx ** 2) * m(cy ** 2)))


diag = {
    "vinc_2021_com_quintil": float(W[q.reindex(W.index).notna()].sum()),
    "vinc_2021_com_tele": float(w.sum()),
    "cobertura_pct": float(100 * w.sum() / W[q.reindex(W.index).notna()].sum()),
    "spearman_ponderado_tele_oit": spearman_w(tele_cbo.reindex(ok), nota.reindex(ok), w),
    "tele_medio_por_quintil": {str(int(g)): float(np.average(tele_cbo.reindex(ok)[q.reindex(ok) == g], weights=w[q.reindex(ok) == g]))
                               for g in range(1, 6)},
}
# quartis de tau ponderados pelo emprego de 2021 (empates no mesmo quartil, pelo ponto médio)
t_ok = tele_cbo.reindex(ok)
ordem = t_ok.sort_values()
blocos = pd.DataFrame({"t": ordem, "w": w.reindex(ordem.index)}).groupby("t").w.sum()
mid = (blocos.cumsum() - blocos / 2) / blocos.sum()
tq = t_ok.map((np.minimum(np.floor(4 * mid) + 1, 4)).to_dict()).astype(int)
diag["participacao_quartis_tele"] = {str(k): float(v) for k, v in (w.groupby(tq).sum() / w.sum()).items()}
print(json.dumps(diag, indent=1), flush=True)

# ---------------------------------------------------------------- painel
c = pd.read_parquet(P / "caged_cbo_idade.parquet")
c["per"] = periodo(c.comp).values
c = c[c.per.isin(PER)]
c["faixa"] = faixa(c.idade).astype(str)
FL = c.groupby(["cbo2002", "per", "faixa"], observed=True)[["adm"]].sum().reset_index()
del c


def painel(fx):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d.groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0)
    d = d.stack().rename("y").reset_index()
    d = d[d.cbo2002.isin(ok)]
    d["grupo"] = d.cbo2002.map(q).astype(int)
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["fam"] = d.cbo2002.str[:4]
    d["tau"] = d.cbo2002.map(tele_cbo)
    d["tq_per"] = d.cbo2002.map(tq).astype(str) + "_" + d.per
    return d


def estimar(d, modo):
    X = {f"g{g}_{t}": ((d.grupo == g) & (d.per == t)).astype(np.int8) for g in (2, 3, 4, 5) for t in PER[1:]}
    if modo == "tele_continuo":
        X.update({f"tau_{t}": d.tau * (d.per == t) for t in PER[1:]})
    d = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
    fe = "cbo2002 + per" + (" + tq_per" if modo == "tele_quartil" else "")
    fit = pf.fepois(f"y ~ {' + '.join(X)} | {fe}", data=d, vcov={"CRV1": "fam"})
    t = fit.tidy()
    th = (float(t.loc["tau_P4", "Estimate"]), float(t.loc["tau_P4", "Std. Error"])) if "tau_P4" in t.index else (np.nan, np.nan)
    return float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]), th


linhas = []
for fx in FAIXAS + ["todas"]:
    d = painel(fx)
    for modo in ("base_mesma_amostra", "tele_continuo", "tele_quartil"):
        b, ep, (th, eth) = estimar(d, modo)
        linhas.append(dict(analise=f"tele_{modo}", faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1),
                           ic95_inf=b - 1.96 * ep, ic95_sup=b + 1.96 * ep, p=2 * stats.norm.sf(abs(b / ep)),
                           n_ocup=d.cbo2002.nunique(), theta_tau_P4=th, ep_theta_tau_P4=eth))
        print(f"{fx:6s} {modo:20s} {b:+.4f} ({ep:.4f})", flush=True)

T = pd.DataFrame(linhas)
T["p_holm"] = holm_por_familia(T)
T.to_csv(OUT / "testes_teletrabalho_v32.csv", index=False)
json.dump(diag, open(OUT / "teletrabalho_diagnostico.json", "w"), indent=1)
print("gravado testes_teletrabalho_v32.csv")
