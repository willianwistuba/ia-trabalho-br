"""Emenda 3.4, partes A a E (respostas à sexta rodada de revisão).

A  referencia : contribuição de cada quintil (total, seção, região) e contraste Q5 x Q3
B  tele       : sobreposição de tau por quintil e contraste por exposição dentro dos estratos tau = 0 e tau >= 0,5
C  idade_sem_aprendiz : teste direto entre idades só com não aprendizes
D  divisao    : comparação dentro da divisão da CNAE (2 dígitos)
E  familia    : contraste com admissões agregadas por família da CBO

Uso: python scripts/revisao6_v34.py --so referencia,tele,idade_sem_aprendiz,divisao,familia
Saídas em resultados_v31/: testes_revisao6_v34.csv e arquivos descritivos (revisao6_*.csv/json)
"""
import argparse
import json
import sys
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from comum import FAIXAS, faixa, holm_por_familia, periodo  # noqa: E402
from v31_base import P, R, principal, quintil_por_limiar  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="referencia,tele,idade_sem_aprendiz,divisao,familia")
A = ap.parse_args()
ETAPAS = A.so.split(",")
PER = ["P0", "P1", "P2", "P3", "P4"]
q, LIM, W, E = principal()
TESTES = []
duckdb.sql("SET enable_progress_bar=false")


def teste(nome, fx, b, ep, **kw):
    TESTES.append(dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1), ic95_inf=b - 1.96 * ep,
                       ic95_sup=b + 1.96 * ep, p=2 * stats.norm.sf(abs(b / ep)), **kw))
    print(f"  {nome} {fx}: {b:+.4f} ({ep:.4f})", flush=True)


def fl_adm():
    c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm"])
    c["per"] = periodo(c.comp).values
    c = c[c.per.isin(PER)]
    c["faixa"] = faixa(c.idade).astype(str)
    return c.groupby(["cbo2002", "per", "faixa"], observed=True).adm.sum().reset_index()


def painel(FL, fx, grupos, unid="cbo2002"):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d.groupby([unid, "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0)
    d = d.stack().rename("y").reset_index()
    d["grupo"] = d[unid].map(grupos)
    d = d[d.grupo.notna()]
    d = d[d.groupby(unid).y.transform("sum") > 0].copy()
    d["grupo"] = d.grupo.astype(int)
    return d


def ppml(d, ref=1, grupos=(1, 2, 3, 4, 5), unid="cbo2002", fe_extra="", cluster="fam", alvo=5):
    X = {f"g{g}_{t}": ((d.grupo == g) & (d.per == t)).astype(np.int8) for g in grupos if g != ref for t in PER[1:]}
    dd = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
    t = pf.fepois(f"y ~ {' + '.join(X)} | {unid} + per{fe_extra}", data=dd, vcov={"CRV1": cluster}).tidy()
    return float(t.loc[f"g{alvo}_P4", "Estimate"]), float(t.loc[f"g{alvo}_P4", "Std. Error"])


FL = fl_adm() if set(ETAPAS) & {"referencia", "tele", "familia"} else None

# ---------------------------------------------------------------- A. dependência do Q1 como referência
if "referencia" in ETAPAS:
    t = FL.assign(q=FL.cbo2002.map(q)).dropna(subset=["q"]).groupby(["q", "per"]).adm.sum().unstack()
    desc = pd.DataFrame({"adm_P0": t.P0, "adm_P4": t.P4, "cresc_pct": 100 * (t.P4 / t.P0 - 1), "contrib_adm": t.P4 - t.P0})
    desc["contrib_pct_do_total"] = 100 * desc.contrib_adm / desc.contrib_adm.sum()
    desc.to_csv(OUT / "revisao6_quintis_niveis.csv")
    print(desc.round(1).to_string(), flush=True)
    for dim in ("secao", "regiao"):
        x = duckdb.sql(f"""SELECT valor, cbo2002,
                 CASE WHEN comp BETWEEN 202111 AND 202210 THEN 'P0' WHEN comp BETWEEN 202511 AND 202610 THEN 'P4' END AS per,
                 SUM(adm) adm FROM '{P}/caged_cortes.parquet' WHERE dim = '{dim}'
                 AND (comp BETWEEN 202111 AND 202210 OR comp BETWEEN 202511 AND 202610) GROUP BY ALL""").df()
        x["q"] = x.cbo2002.map(q)
        g = x[x.q == 1].groupby(["valor", "per"]).adm.sum().unstack(fill_value=0)
        g["contrib_q1"] = g.P4 - g.P0
        g["contrib_pct_q1"] = 100 * g.contrib_q1 / g.contrib_q1.sum()
        g.sort_values("contrib_q1", ascending=False).to_csv(OUT / f"revisao6_q1_contrib_{dim}.csv")
        print(dim, g.sort_values("contrib_q1", ascending=False).head(6).round(1).to_string(), flush=True)
    for fx in FAIXAS + ["todas"]:
        d = painel(FL, fx, q)
        d["fam"] = d.cbo2002.str[:4]
        teste("ref_q5_vs_q3", fx, *ppml(d, ref=3))

# ---------------------------------------------------------------- B. teletrabalho: sobreposição e estratos
if "tele" in ETAPAS:
    dn = pd.read_csv(R / "data/raw/exposicao/dingel_neiman/occupations_workathome.csv", dtype={"onetsoccode": str})
    dn["soc10"] = dn.onetsoccode.str[:7].str.replace("-", "")
    si = pd.read_csv(R / "data/raw/correspondencias/bls_isco08_soc10/soc10_isco08.csv", dtype=str)[["soc10", "isco08"]]
    si["soc10"] = si.soc10.str.zfill(6)
    ti = dn.groupby("soc10").teleworkable.mean().rename("t").reset_index().merge(si, on="soc10").groupby("isco08").t.mean()

    def tele_de(c):
        if pd.isna(c):
            return np.nan
        c = str(c)
        if c in ti.index:
            return ti[c]
        f = ti[ti.index.str.startswith(c)]
        return f.mean() if len(f) else np.nan

    tau = E["isco08"].map(tele_de).dropna()
    ok = W.index[q.reindex(W.index).notna() & W.index.isin(tau.index)]
    w, tq = W.reindex(ok), tau.reindex(ok)
    faixa_tau = pd.cut(tq, [-0.001, 0.0, 0.4999, 1.0], labels=["tau=0", "0<tau<0,5", "tau>=0,5"])
    sob = (w.groupby([q.reindex(ok), faixa_tau]).sum().unstack() / w.groupby(q.reindex(ok)).sum().values[:, None] * 100)
    sob.to_csv(OUT / "revisao6_tele_sobreposicao.csv")
    print(sob.round(1).to_string(), flush=True)
    nota = E["oit_media"]
    resumo = {}
    for est, sel in (("tau0", tq[tq == 0].index), ("tau_ge_05", tq[tq >= 0.5].index)):
        n = nota.reindex(sel)
        ww = w.reindex(sel)
        o = n.sort_values()
        cum = ww.reindex(o.index).cumsum() / ww.sum()
        med = float(o[cum >= 0.5].iloc[0])
        alto = (n > med).astype(int) + 1  # 2 = exposição acima da mediana do estrato, 1 = abaixo
        resumo[est] = {"vinc_2021": float(ww.sum()), "mediana_nota": med, "vinc_alto": float(ww[alto == 2].sum()),
                       "quintis_vinc": {str(int(k)): float(v) for k, v in ww.groupby(q.reindex(sel)).sum().items()}}
        for fx in ["22-25", "26-30", "31-34", "35-40", "todas"]:
            d = painel(FL, fx, alto)
            d["fam"] = d.cbo2002.str[:4]
            teste(f"tele_estrato_{est}_alto_vs_baixo", fx, *ppml(d, ref=1, grupos=(1, 2), alvo=2))
    json.dump(resumo, open(OUT / "revisao6_tele_estratos.json", "w"), indent=1)

# ---------------------------------------------------------------- C. teste direto entre idades sem aprendizes
if "idade_sem_aprendiz" in ETAPAS:
    x = duckdb.sql(f"""SELECT cbo2002, faixa, CASE WHEN comp BETWEEN 202111 AND 202210 THEN 'P0' ELSE 'P4' END AS per, SUM(adm) adm
                       FROM '{P}/caged_cortes.parquet' WHERE dim = 'aprendiz' AND valor = '0'
                       AND (comp BETWEEN 202111 AND 202210 OR comp BETWEEN 202511 AND 202610) GROUP BY ALL""").df()
    x["fx"] = x.faixa.replace({"31-34": "31-49", "35-40": "31-49", "41-49": "31-49"})
    x["grupo"] = x.cbo2002.map(q)
    x = x[x.grupo.isin([1, 5])]
    d = x.groupby(["cbo2002", "fx", "per"]).adm.sum().unstack(fill_value=0).reindex(columns=["P0", "P4"], fill_value=0).stack().rename("y").reset_index()
    d["grupo"] = d.cbo2002.map(q)
    d = d[d.groupby(["cbo2002", "fx"]).y.transform("sum") > 0]
    d["fam"] = d.cbo2002.str[:4]
    d["cbo_per"], d["fx_per"], d["cbo_fx"] = d.cbo2002 + "_" + d.per, d.fx + "_" + d.per, d.cbo2002 + "_" + d.fx
    alvos = ["14-17", "18-21", "22-25", "26-30", "50+"]
    nv = {f"q5_{a.replace('-', '_').replace('+', 'mais')}_P4": ((d.grupo == 5) & (d.fx == a) & (d.per == "P4")).astype(np.int8) for a in alvos}
    d = pd.concat([d, pd.DataFrame(nv, index=d.index)], axis=1)
    tt = pf.fepois(f"y ~ {' + '.join(nv)} | cbo_per + fx_per + cbo_fx", data=d, vcov={"CRV1": "fam"}).tidy()
    for a, n in zip(alvos, nv):
        teste("idade_direto_sem_aprendiz", a, float(tt.loc[n, "Estimate"]), float(tt.loc[n, "Std. Error"]))

# ---------------------------------------------------------------- D. dentro da divisão da CNAE
if "divisao" in ETAPAS:
    x = duckdb.sql(f"""
      SELECT cbo2002, substr(lpad(CAST(subclasse AS VARCHAR), 7, '0'), 1, 2) AS div,
             CASE WHEN idade < 18 THEN '14-17' WHEN idade <= 21 THEN '18-21' WHEN idade <= 25 THEN '22-25'
                  WHEN idade <= 30 THEN '26-30' WHEN idade <= 34 THEN '31-34' WHEN idade <= 40 THEN '35-40'
                  WHEN idade <= 49 THEN '41-49' ELSE '50+' END AS faixa,
             CASE WHEN competencia_mov BETWEEN 202111 AND 202210 THEN 'P0' WHEN competencia_mov BETWEEN 202211 AND 202310 THEN 'P1'
                  WHEN competencia_mov BETWEEN 202311 AND 202410 THEN 'P2' WHEN competencia_mov BETWEEN 202411 AND 202510 THEN 'P3'
                  ELSE 'P4' END AS per,
             SUM(CASE WHEN arquivo = 'EXC' THEN -1 ELSE 1 END * (saldo = 1)::INT) AS adm
      FROM read_parquet('{R}/dados_caged/caged_*_*.parquet', union_by_name = true)
      WHERE competencia_mov BETWEEN 202111 AND 202610 AND cbo2002 IS NOT NULL AND idade IS NOT NULL
      GROUP BY ALL""").df()
    x["q"] = x.cbo2002.map(q)
    x = x[x.q.notna()]
    b0 = x[(x.per == "P0") & x.q.isin([1, 5])].groupby(["div", "q"]).adm.sum().unstack(fill_value=0)
    sup = b0[(b0[1.0] >= 1000) & (b0[5.0] >= 1000)].index
    json.dump({"divisoes_suporte": len(sup), "parcela_adm_P0_no_suporte": float(x[(x.per == "P0") & x["div"].isin(sup)].adm.sum() / x[x.per == "P0"].adm.sum())},
              open(OUT / "revisao6_divisao_suporte.json", "w"), indent=1)
    x = x[x["div"].isin(sup)]
    for fx in FAIXAS + ["todas"]:
        d0 = x if fx == "todas" else x[x.faixa == fx]
        d = d0.groupby(["cbo2002", "div", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0).stack().rename("y").reset_index()
        d = d[d.groupby(["cbo2002", "div"]).y.transform("sum") > 0].copy()
        d["grupo"] = d.cbo2002.map(q).astype(int)
        d["unid"] = d.cbo2002 + "_" + d["div"]
        d["div_per"] = d["div"] + "_" + d.per
        d["fam"] = d.cbo2002.str[:4]
        teste("divisao_nacional_suporte", fx, *ppml(d, unid="unid"))
        teste("divisao_dentro", fx, *ppml(d, unid="unid", fe_extra=" + div_per"))

# ---------------------------------------------------------------- E. família da CBO
if "familia" in ETAPAS:
    nota = E["oit_media"].reindex(W.index)
    ok = nota.dropna().index
    fam = pd.Series(ok.str[:4], index=ok)
    nf = (nota[ok] * W[ok]).groupby(fam).sum() / W[ok].groupby(fam).sum()
    qf = quintil_por_limiar(nf, LIM)
    mistas = (q.reindex(ok).groupby(fam).nunique() > 1)
    json.dump({"familias": int(len(nf)), "familias_com_quintis_mistos": int(mistas.sum()),
               "vinc_em_familias_mistas": float(W[ok][fam.map(mistas).values].sum())}, open(OUT / "revisao6_familia.json", "w"), indent=1)
    F2 = FL.assign(fam=FL.cbo2002.str[:4])
    for fx in FAIXAS + ["todas"]:
        d = painel(F2, fx, qf, unid="fam")
        teste("familia_cbo_agregada", fx, *ppml(d, unid="fam", cluster="fam"))

if TESTES:
    T = pd.DataFrame(TESTES)
    arq = OUT / "testes_revisao6_v34.csv"
    if arq.exists():
        v = pd.read_csv(arq)
        T = pd.concat([v[~v.analise.isin(T.analise.unique())], T])
    T["p_holm"] = holm_por_familia(T)
    T.to_csv(arq, index=False)
    print("gravado", arq.name, len(T))
