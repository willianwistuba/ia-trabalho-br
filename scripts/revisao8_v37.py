"""Emenda 3.7 (exploratória): respostas à oitava rodada de revisão.

A ciclo      : modelo de ciclo calibrado na RAIS (2015-2019 e 2015-2021) e previsão da divergência de P0 a P4
B bootstrap  : bootstrap por família da CBO e retirada de uma família por vez (razão dos totais)
C diagnost   : transição de quintis OIT x uso observado (AEI) e peso das exclusões nas admissões

Uso: python scripts/revisao8_v37.py --so ciclo,bootstrap,diagnost
Saídas em resultados_v31/: revisao8_*.csv/json; insumo do IBC-Br em data/raw/ciclo/
"""
import argparse
import json
import subprocess
import sys
import time
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf

sys.path.insert(0, str(Path(__file__).parent))
from comum import faixa, periodo  # noqa: E402
from v31_base import P, R, exposicao, pesos, principal, quintis_blocos  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="ciclo,bootstrap,diagnost")
ETAPAS = ap.parse_args().so.split(",")
duckdb.sql("SET enable_progress_bar=false")
q, LIM, W, E = principal()
PRINC = pd.read_csv(OUT / "testes_principal_setor_idade.csv")
PRINC = PRINC[PRINC.analise == "principal"].set_index("faixa")


def caged_fl():
    c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm"])
    c["per"] = periodo(c.comp).values
    c["faixa"] = faixa(c.idade).astype(str)
    return c


# ---------------------------------------------------------------- A. ciclo
if "ciclo" in ETAPAS:
    arq = R / "data/raw/ciclo/ibcbr_sgs24363.csv"
    arq.parent.mkdir(parents=True, exist_ok=True)
    if not arq.exists():
        for k in range(6):
            r = subprocess.run(["curl", "-sSf", "https://api.bcb.gov.br/dados/serie/bcdata.sgs.24363/dados?formato=json&dataInicial=01/01/2013&dataFinal=31/12/2026"],
                               capture_output=True, text=True)
            if r.returncode == 0 and r.stdout.startswith("["):
                break
            time.sleep(5 * (k + 1))
        d = pd.DataFrame(json.loads(r.stdout))
        d["comp"] = d.data.str[6:10].astype(int) * 100 + d.data.str[3:5].astype(int)
        d[["comp", "valor"]].to_csv(arq, index=False)
    ib = pd.read_csv(arq).set_index("comp").valor.astype(float)
    ib.index = pd.PeriodIndex([f"{c // 100}-{c % 100:02d}" for c in ib.index], freq="M")
    c_ibc = np.log(ib).diff(12).dropna()

    r = pd.read_parquet(P / "rais_admissoes.parquet")
    r = r[r.ano.between(2014, 2021)]
    r["faixa"] = faixa(r.idade).astype(str)
    r["g"] = r.cbo2002.map(q)
    r["m"] = pd.PeriodIndex([f"{a}-{b:02d}" for a, b in zip(r.ano, r.mes)], freq="M")
    tot = r[r.g.notna()].groupby("m").adm.sum()
    c_adm = np.log(tot).diff(12).dropna()

    cg = caged_fl()
    cg["g"] = cg.cbo2002.map(q)
    cg_tot = cg[cg.g.notna()].groupby("comp").adm.sum()
    cg_tot.index = pd.PeriodIndex([f"{c // 100}-{c % 100:02d}" for c in cg_tot.index], freq="M")
    c_adm_caged = np.log(cg_tot).diff(12).dropna()

    def media_periodo(serie, ini, fim):
        s = serie[(serie.index >= pd.Period(ini, "M")) & (serie.index <= pd.Period(fim, "M"))]
        return float(s.mean()), int(len(s))

    res = {}
    linhas = []
    for nome_c, C, Cprev in (("ibcbr", c_ibc, c_ibc), ("admissoes_totais", c_adm, c_adm_caged)):
        cP0, n0 = media_periodo(Cprev, "2021-11", "2022-10")
        cP4, n4 = media_periodo(Cprev, "2025-11", "2026-10")
        for fx in ("todas", "22-25"):
            sub = r if fx == "todas" else r[r.faixa == fx]
            sub = sub[sub.g.isin([1, 5])]
            for janela, fim in (("2015_2019", "2019-12"), ("2015_2021", "2021-12")):
                d = sub[(sub.m >= pd.Period("2015-01", "M")) & (sub.m <= pd.Period(fim, "M"))]
                d = d.groupby(["cbo2002", "m"]).adm.sum().unstack(fill_value=0)
                d = d[d.sum(axis=1) > 0].stack().rename("y").reset_index()
                d["g"] = d.cbo2002.map(q).astype(int)
                d["C"] = d.m.map(C)
                d = d.dropna(subset=["C"])
                d["q5C"] = (d.g == 5) * d.C
                d["t"] = (d.m.dt.year - 2015) + (d.m.dt.month - 1) / 12
                d["q5t"] = (d.g == 5) * d.t
                d["om"] = d.cbo2002 + "_" + d.m.dt.month.astype(str)
                d["mm"] = d.m.astype(str)
                d["fam"] = d.cbo2002.str[:4]
                for var, form in (("ciclo", "q5C"), ("ciclo_tendencia", "q5C + q5t")):
                    t = pf.fepois(f"y ~ {form} | om + mm", data=d, vcov={"CRV1": "fam"}).tidy()
                    th, se = float(t.loc["q5C", "Estimate"]), float(t.loc["q5C", "Std. Error"])
                    prev = th * (cP4 - cP0)
                    se_prev = abs(cP4 - cP0) * se
                    tend = 0.0
                    if var == "ciclo_tendencia":
                        tend = 4 * float(t.loc["q5t", "Estimate"])
                        prev += tend
                    obs = float(PRINC.loc[fx, "beta"])
                    linhas.append(dict(indicador=nome_c, faixa=fx, janela=janela, modelo=var, theta=th, ep_theta=se,
                                       C_P0=cP0, C_P4=cP4, dC=cP4 - cP0, parte_tendencia=tend, previsto=prev,
                                       previsto_ic_inf=prev - 1.96 * se_prev, previsto_ic_sup=prev + 1.96 * se_prev,
                                       observado=obs, parcela_explicada=prev / obs))
                    print(f"  {nome_c} {fx} {janela} {var}: theta={th:+.3f} ({se:.3f}) dC={cP4 - cP0:+.3f} previsto={prev:+.3f} observado={obs:+.3f}", flush=True)
                # validação fora da amostra: theta de 2015-2019 prevê 2019->2020 e 2020->2021 (média anual da razão)
                if janela == "2015_2019":
                    t = pf.fepois("y ~ q5C | om + mm", data=d, vcov={"CRV1": "fam"}).tidy()
                    th = float(t.loc["q5C", "Estimate"])
                    a = sub.groupby(["ano", "g"]).adm.sum().unstack()
                    lr = np.log(a[5.0] / a[1.0])
                    Ca = C.groupby(C.index.year).mean()
                    for a0, a1 in ((2019, 2020), (2020, 2021)):
                        res.setdefault(f"{nome_c}|{fx}", {})[f"{a0}->{a1}"] = {"previsto": th * float(Ca[a1] - Ca[a0]), "observado": float(lr[a1] - lr[a0])}
    T = pd.DataFrame(linhas)
    T.to_csv(OUT / "revisao8_ciclo.csv", index=False)
    json.dump(res, open(OUT / "revisao8_ciclo_validacao.json", "w"), indent=1)
    print(json.dumps(res, indent=1), flush=True)

# ---------------------------------------------------------------- B. bootstrap e retirada de famílias
if "bootstrap" in ETAPAS:
    cg = caged_fl()
    cg = cg[cg.per.isin(["P0", "P4"])]
    cg["g"] = cg.cbo2002.map(q)
    cg = cg[cg.g.isin([1, 5])]
    rng = np.random.default_rng(20261209)
    out, loo = {}, []
    for fx in ("todas", "22-25"):
        d = cg if fx == "todas" else cg[cg.faixa == fx]
        F = d.assign(fam=d.cbo2002.str[:4]).groupby(["fam", "g", "per"]).adm.sum().unstack(["g", "per"]).fillna(0)
        cols = [(1.0, "P0"), (1.0, "P4"), (5.0, "P0"), (5.0, "P4")]
        F = F.reindex(columns=pd.MultiIndex.from_tuples(cols), fill_value=0)
        M = F.values

        def beta(tt):
            return np.log(tt[..., 3] / tt[..., 2]) - np.log(tt[..., 1] / tt[..., 0])
        b0 = float(beta(M.sum(0)))
        idx = rng.integers(0, len(M), size=(9999, len(M)))
        bb = beta(M[idx].sum(1))
        jk = np.array([beta(M.sum(0) - M[i]) for i in range(len(M))])
        se_jk = float(np.sqrt((len(M) - 1) / len(M) * ((jk - jk.mean()) ** 2).sum()))
        out[fx] = {"beta": b0, "boot_ic95": [float(np.percentile(bb, 2.5)), float(np.percentile(bb, 97.5))],
                   "boot_ep": float(bb.std(ddof=1)), "jackknife_ep": se_jk, "ep_assintotico": float(PRINC.loc[fx, "ep"]),
                   "familias": int(len(M)), "loo_min": float(jk.min()), "loo_max": float(jk.max()),
                   "boot_p_bilateral": float(2 * min((bb >= 0).mean(), (bb <= 0).mean()))}
        for f, v in zip(F.index, jk):
            loo.append(dict(faixa=fx, familia=f, beta_sem=v, mudanca=v - b0))
        print(fx, json.dumps(out[fx]), flush=True)
    L = pd.DataFrame(loo)
    L["abs"] = L.mudanca.abs()
    L.sort_values(["faixa", "abs"], ascending=[True, False]).drop(columns="abs").to_csv(OUT / "revisao8_loo_familias.csv", index=False)
    print(L.sort_values("abs", ascending=False).groupby("faixa").head(5).to_string(), flush=True)
    json.dump(out, open(OUT / "revisao8_bootstrap_familias.json", "w"), indent=1)

# ---------------------------------------------------------------- C. diagnósticos
if "diagnost" in ETAPAS:
    w = pesos(2021)
    e = exposicao()
    qa, _ = quintis_blocos(e["aei_uso"].reindex(w.index), w) if "aei_uso" in e else (None, None)
    diag = {}
    if qa is not None:
        m = pd.DataFrame({"oit": q.reindex(w.index), "aei": qa.reindex(w.index), "w": w}).dropna()
        tab = m.pivot_table(index="oit", columns="aei", values="w", aggfunc="sum", fill_value=0)
        tab = (100 * tab.div(tab.sum(axis=1), axis=0)).round(1)
        tab.to_csv(OUT / "revisao8_transicao_oit_aei_uso.csv")
        diag["q5_oit_que_fica_no_q5_aei_uso_pct"] = float(tab.loc[5.0, 5.0]) if 5.0 in tab.columns else None
        print(tab.to_string(), flush=True)
    x = duckdb.sql(f"""SELECT cbo2002, arquivo, CASE WHEN competencia_mov <= 202210 THEN 'P0' ELSE 'P4' END AS per, COUNT(*) n
                      FROM read_parquet('{R}/dados_caged/caged_*_*.parquet', union_by_name = true)
                      WHERE saldo = 1 AND (competencia_mov BETWEEN 202111 AND 202210 OR competencia_mov BETWEEN 202511 AND 202610)
                      GROUP BY ALL""").df()
    x["g"] = x.cbo2002.map(q)
    s = x[x.g.isin([1, 5])].groupby(["g", "per", "arquivo"]).n.sum().unstack(fill_value=0)
    s["exc_pct_de_mov_for"] = 100 * s.get("EXC", 0) / (s.get("MOV", 0) + s.get("FOR", 0))
    s.to_csv(OUT / "revisao8_exclusoes.csv")
    diag["exclusoes"] = {f"Q{int(g)}_{p}": float(v) for (g, p), v in s.exc_pct_de_mov_for.items()}
    json.dump(diag, open(OUT / "revisao8_diagnosticos.json", "w"), indent=1)
    print(s.round(2).to_string(), flush=True)
