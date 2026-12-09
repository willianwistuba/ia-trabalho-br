"""Emenda 3.3, partes B, C e D: explicações alternativas com os dados já coletados.

B  influencia : retirada de ocupações (exata, pela identidade do PPML) e PPML sem telemarketing / sem as 5 maiores do Q5
C  pnad_pj    : PNAD, empregados com carteira e empregadores/conta própria com CNPJ (Q5 x Q1, P0 a P4)
D  reversao   : controle pelo crescimento das admissões no ano-base (g_o = ln A_P0 / A_Pm1) x período

Uso: python scripts/alternativas_v33.py --so influencia,reversao,pnad_pj
Saídas em resultados_v31/: testes_alternativas_v33.csv, influencia_loo.csv
"""
import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from comum import FAIXAS, faixa, holm_por_familia, periodo, periodo_tri  # noqa: E402
from v31_base import P, PROC, R, principal, quintil_por_limiar  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
RAW = R / "data" / "raw"
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="influencia,reversao,pnad_pj")
A = ap.parse_args()
ETAPAS = A.so.split(",")
PER = ["P0", "P1", "P2", "P3", "P4"]
q, LIM, W, E = principal()
TESTES = []


def teste(nome, fx, b, ep, **kw):
    TESTES.append(dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1),
                       ic95_inf=b - 1.96 * ep, ic95_sup=b + 1.96 * ep, p=2 * stats.norm.sf(abs(b / ep)), **kw))
    print(f"  {nome} {fx}: {b:+.4f} ({ep:.4f})", flush=True)


def painel_adm(per=PER, incluir=None):
    c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm"])
    c["per"] = periodo(c.comp).values
    c = c[c.per.isin(per)]
    c["faixa"] = faixa(c.idade).astype(str)
    return c.groupby(["cbo2002", "per", "faixa"], observed=True).adm.sum().reset_index()


def painel(FL, fx, ocup_ok=None, per=PER):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d.groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=per, fill_value=0)
    d = d.stack().rename("y").reset_index()
    d["grupo"] = d.cbo2002.map(q)
    d = d[d.grupo.notna()]
    if ocup_ok is not None:
        d = d[d.cbo2002.isin(ocup_ok)]
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["grupo"] = d.grupo.astype(int)
    d["fam"] = d.cbo2002.str[:4]
    return d


def ppml(d, extra=None, per=PER):
    X = {f"g{g}_{t}": ((d.grupo == g) & (d.per == t)).astype(np.int8) for g in (2, 3, 4, 5) for t in per[1:]}
    if extra is not None:
        X.update({f"x_{t}": d[extra] * (d.per == t) for t in per[1:]})
    d = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
    fit = pf.fepois(f"y ~ {' + '.join(X)} | cbo2002 + per", data=d, vcov={"CRV1": "fam"})
    t = fit.tidy()
    return float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"])


# ---------------------------------------------------------------- B. influência
if "influencia" in ETAPAS:
    FL = painel_adm()
    titulos = E["titulo"] if "titulo" in E else pd.Series(dtype=str)
    linhas = []
    for fx in ["todas", "22-25"]:
        d = painel(FL, fx)
        w = d[d.per.isin(["P0", "P4"]) & d.grupo.isin([1, 5])].pivot_table(index=["cbo2002", "grupo"], columns="per", values="y", aggfunc="sum").fillna(0).reset_index()
        T = w.groupby("grupo")[["P0", "P4"]].sum()
        base = np.log(T.loc[5, "P4"] / T.loc[5, "P0"]) - np.log(T.loc[1, "P4"] / T.loc[1, "P0"])
        for r in w.itertuples():
            t5 = T.loc[5].copy(); t1 = T.loc[1].copy()
            if r.grupo == 5:
                t5 = t5 - pd.Series({"P0": r.P0, "P4": r.P4})
            else:
                t1 = t1 - pd.Series({"P0": r.P0, "P4": r.P4})
            b = np.log(t5.P4 / t5.P0) - np.log(t1.P4 / t1.P0)
            linhas.append(dict(faixa=fx, cbo2002=r.cbo2002, grupo=r.grupo, titulo=titulos.get(r.cbo2002, ""),
                               adm_P0=r.P0, adm_P4=r.P4, beta_sem=b, beta_base=base, mudanca=b - base))
    L = pd.DataFrame(linhas)
    L["abs_mud"] = L.mudanca.abs()
    L.sort_values(["faixa", "abs_mud"], ascending=[True, False]).drop(columns="abs_mud").to_csv(OUT / "influencia_loo.csv", index=False)
    for fx, g in L.groupby("faixa"):
        print(fx, "base", round(g.beta_base.iloc[0], 4), "min", round(g.beta_sem.min(), 4), "max", round(g.beta_sem.max(), 4))
        print(g.reindex(g.mudanca.abs().sort_values(ascending=False).index).head(5)[["cbo2002", "grupo", "titulo", "mudanca"]].to_string())
    # PPML completo: (a) sem telemarketing (família 4223); (b) sem as 5 maiores ocupações do Q5 (vínculos de 2021)
    top5 = W[q.reindex(W.index) == 5].sort_values(ascending=False).head(5).index
    json.dump({"top5_q5": {c: [str(titulos.get(c, "")), float(W[c])] for c in top5}}, open(OUT / "influencia_top5.json", "w"), indent=1, ensure_ascii=False)
    todas = set(q.dropna().index)
    for nome, ok in (("sem_telemarketing_4223", {c for c in todas if not c.startswith("4223")}),
                     ("sem_top5_q5", todas - set(top5))):
        for fx in FAIXAS + ["todas"]:
            teste(f"infl_{nome}", fx, *ppml(painel(FL, fx, ocup_ok=ok)))

# ---------------------------------------------------------------- D. volta ao normal (crescimento no ano-base)
if "reversao" in ETAPAS:
    FL2 = painel_adm(per=["Pm1"] + PER)
    tot = FL2.groupby(["cbo2002", "per"]).adm.sum().unstack(fill_value=0)
    g_o = np.log(tot.P0.where(tot.P0 > 0) / tot.Pm1.where(tot.Pm1 > 0)).dropna()
    g_o = g_o.clip(g_o.quantile(0.01), g_o.quantile(0.99))  # limita extremos de ocupações pequenas
    FL = FL2[FL2.per.isin(PER)]
    ok = set(g_o.index)
    for fx in FAIXAS + ["todas"]:
        d = painel(FL, fx, ocup_ok=ok)
        d["g"] = d.cbo2002.map(g_o)
        teste("rev_base_mesma_amostra", fx, *ppml(d))
        teste("rev_controle_g", fx, *ppml(d, extra="g"))
    json.dump({"g_o_medio_q": {str(int(k)): float(v) for k, v in g_o.groupby(q.reindex(g_o.index)).mean().items()}},
              open(OUT / "reversao_diagnostico.json", "w"), indent=1)

# ---------------------------------------------------------------- C. PNAD: carteira x CNPJ
if "pnad_pj" in ETAPAS:
    import pyreadr
    p = pd.read_parquet(PROC / "pnad_pessoas.parquet", columns=["ano", "tri", "upa", "estrato", "peso", "idade", "cod", "vd4002", "vd4009", "v4019"])
    cod = next(iter(pyreadr.read_r(RAW / "correspondencias/ocupacoesBR/rda/cod_isco08.rda").values())).drop_duplicates("cod").set_index("cod")["isco08"]
    isco = pd.read_csv(PROC / "exposicao_isco08.csv", dtype={"isco08": str}).set_index("isco08")["oit_media"]
    p["faixa"] = faixa(p.idade).astype(str)
    p["per"] = periodo_tri(p.ano, p.tri).values
    p = p[p.per.isin(["P0", "P4"])]
    ocup = (p.vd4002 == 1).fillna(False).astype(bool)
    p["q"] = quintil_por_limiar(p.cod.map(cod).map(isco), LIM).where(ocup)
    p["psu"] = p.estrato.astype(str) + "_" + p.upa.astype(str)
    TUDO = pd.read_parquet(PROC / "pnad_pessoas.parquet", columns=["ano", "tri", "estrato", "upa"])
    TUDO["per"] = periodo_tri(TUDO.ano, TUDO.tri).values
    TUDO = TUDO[TUDO.per.isin(["P0", "P4"])]
    TUDO = pd.DataFrame({"h": TUDO.estrato.astype(str), "psu": TUDO.estrato.astype(str) + "_" + TUDO.upa.astype(str)}).drop_duplicates()

    def contraste(d, fx):
        d = d[d.q.isin([1, 5])]
        if fx != "todas":
            d = d[d.faixa == fx]
        T = d.groupby(["q", "per"]).peso.sum()
        g = np.log(T[(5, "P4")]) - np.log(T[(5, "P0")]) - np.log(T[(1, "P4")]) + np.log(T[(1, "P0")])
        sinal = {(5, "P4"): 1, (5, "P0"): -1, (1, "P4"): -1, (1, "P0"): 1}
        f = pd.Series({k: v / T[k] for k, v in sinal.items()})
        z = d.peso.values * f.reindex(pd.MultiIndex.from_arrays([d.q.astype(int).values, d.per.values])).values
        zz = pd.DataFrame({"h": d.estrato.astype(str).values, "psu": d.psu.values, "z": z}).groupby(["h", "psu"]).z.sum().reset_index()
        t = TUDO.merge(zz, on=["h", "psu"], how="left").fillna({"z": 0})
        nh = t.groupby("h").psu.transform("count")
        dev = t.z - t.groupby("h").z.transform("mean")
        return g, float(np.sqrt(((nh / (nh - 1)).where(nh > 1, 0) * dev ** 2).sum()))

    carteira = ocup & (p.vd4009 == 1).fillna(False).astype(bool)
    cnpj = ocup & (p.vd4009.isin([8, 9]) & (p.v4019 == 1)).fillna(False).astype(bool)
    for nome, sub in (("pnad_carteira_privado", p[carteira]), ("pnad_cnpj_empregador_conta_propria", p[cnpj])):
        for fx in FAIXAS + ["todas"]:
            teste(nome, fx, *contraste(sub, fx))
    json.dump({"cnpj_peso_P0_q": {str(int(k)): float(v) for k, v in p[cnpj & (p.per == "P0")].groupby("q").peso.sum().items()}},
              open(OUT / "pnad_pj_diagnostico.json", "w"), indent=1)

if TESTES:
    T = pd.DataFrame(TESTES)
    T["p_holm"] = holm_por_familia(T)
    arq = OUT / "testes_alternativas_v33.csv"
    if arq.exists():
        velho = pd.read_csv(arq)
        T = pd.concat([velho[~velho.analise.isin(T.analise.unique())], T])
        T["p_holm"] = holm_por_familia(T)
    T.to_csv(arq, index=False)
    print("gravado", arq.name, len(T))
