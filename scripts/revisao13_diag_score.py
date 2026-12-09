"""Diagnóstico do score bootstrap (9/12/2026): concentração do escore por família e retirada das famílias dominantes.

Refaz a conta da emenda 3.8 (sem análise nova) para entender por que, em 14 a 17 anos,
o valor-p do score bootstrap ficou menor que o assintótico.
Saída: resultados_v31/revisao13_diagnostico_score_bootstrap.csv
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, special

sys.path.insert(0, str(Path(__file__).parent))
from comum import FAIXAS, faixa, periodo  # noqa: E402
from v31_base import P, R, principal  # noqa: E402

warnings.filterwarnings("ignore")
q, _, _, _ = principal()
c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm"])
c["per"] = periodo(c.comp).values
c["faixa"] = faixa(c.idade).astype(str)
FL = c[c.per.isin(["P0", "P4"])].groupby(["cbo2002", "per", "faixa"], observed=True).adm.sum().reset_index()
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])
RNG = np.random.default_rng(20261209)


def tot(fx):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d.groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=["P0", "P4"], fill_value=0)
    d["g"] = d.index.map(q)
    d = d[d.g.isin([1, 5]) & ((d.P0 + d.P4) > 0)].copy()
    d["fam"] = d.index.str[:4]
    return d


def score_S(d):
    n = (d.P0 + d.P4).values
    y = d.P4.values
    x = (d.g == 5).values.astype(float)
    a = optimize.brentq(lambda a: (n * special.expit(a)).sum() - y.sum(), -20, 20)
    p = special.expit(a + 0 * x)
    h = n * p * (1 - p)
    xb = (h * x).sum() / h.sum()
    return pd.Series((x - xb) * (y - n * p), index=d.fam.values).groupby(level=0).sum().values


def pboot(S, reps=9999):
    t = S.sum() / np.sqrt((S ** 2).sum())
    Sw = RNG.choice(WEBB, size=(reps, S.size)) * S[None, :]
    tb = Sw.sum(1) / np.sqrt((Sw ** 2).sum(1))
    return t, (np.abs(tb) >= abs(t)).mean()


def efeito(d):
    a = d.groupby("g")[["P0", "P4"]].sum()
    return 100 * (np.exp(np.log(a.loc[5, "P4"] / a.loc[5, "P0"]) - np.log(a.loc[1, "P4"] / a.loc[1, "P0"])) - 1)


rows = []
for fx in FAIXAS + ["todas"]:
    S = score_S(tot(fx))
    t, p = pboot(S)
    tmax = np.abs(S).sum() / np.sqrt((S ** 2).sum())
    rows.append(dict(faixa=fx, t=round(t, 2), t_max=round(tmax, 2), t_sobre_max=round(t / tmax, 2),
                     parcela_S2_positiva=round((S[S > 0] ** 2).sum() / (S ** 2).sum(), 2),
                     G_efetivo=round((S ** 2).sum() ** 2 / ((S ** 2) ** 2).sum(), 1), p_boot=round(p, 4)))
tab = pd.DataFrame(rows)
print(tab.to_string(index=False))
tab.to_csv(R / "resultados_v31" / "revisao13_diagnostico_score_bootstrap.csv", index=False)

d = tot("14-17")
for k in ["7632", "4110", "7170"]:
    t, p = pboot(score_S(d[d.fam != k]))
    print(f"14-17 sem {k}: efeito {efeito(d[d.fam != k]):+.1f}%, p_boot {p:.4f}")
