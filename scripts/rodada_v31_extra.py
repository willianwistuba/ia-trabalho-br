"""Rodada definitiva do protocolo v3.1, parte 2: maturação, calendário, salários, PNAD, taxas,
diagnóstico da quebra da RAIS, validação da correspondência e concordância entre medidas.

Uso: python scripts/rodada_v31_extra.py [--so etapa1,etapa2]
"""
import argparse
import json
import warnings

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf
import pyreadr
from scipy import stats

from comum import FAIXAS, faixa, holm, periodo, periodo_tri
from v31_base import P, PROC, R, RAW, exposicao, pesos, principal, quintil_por_limiar, quintis_blocos

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
OUT.mkdir(exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="")
A = ap.parse_args()
q, LIM, W, E = principal()
CAG = R / "dados_caged"


def etapa(n):
    return (not A.so) or (n in A.so.split(","))


def salvar(df, nome):
    df.to_csv(OUT / f"{nome}.csv", index=False)
    print(f"gravado {nome} ({len(df)} linhas)", flush=True)


def ppml_2per(d, p0, p1):
    """d: cbo2002, per, y, grupo -> beta do Q5 em p1 (relativo a p0 e ao Q1), EP agrupado por família."""
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["fam"] = d.cbo2002.str[:4]
    nov = {f"g{g}": ((d.grupo == g) & (d.per == p1)).astype(np.int8) for g in (2, 3, 4, 5)}
    d = pd.concat([d, pd.DataFrame(nov, index=d.index)], axis=1)
    fit = pf.fepois(f"y ~ {' + '.join(nov)} | cbo2002 + per", data=d, vcov={"CRV1": "fam"})
    t = fit.tidy()
    return float(t.loc["g5", "Estimate"]), float(t.loc["g5", "Std. Error"])


def balancear(df, pers):
    d = df.groupby(["cbo2002", "per"]).y.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=pers, fill_value=0).stack().rename("y").reset_index()
    d["grupo"] = d.cbo2002.map(q)
    return d[d.grupo.notna()]


TESTES = []


def teste(nome, fx, b, ep, **kw):
    TESTES.append(dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1),
                       ic95_inf=b - 1.96 * ep, ic95_sup=b + 1.96 * ep, p=2 * stats.norm.sf(abs(b / ep)), **kw))
    print(f"  {nome} {fx}: {b:+.4f} ({ep:.4f})", flush=True)


FAIXA_SQL = """CASE WHEN idade < 18 THEN '14-17' WHEN idade <= 21 THEN '18-21' WHEN idade <= 25 THEN '22-25'
 WHEN idade <= 30 THEN '26-30' WHEN idade <= 34 THEN '31-34' WHEN idade <= 40 THEN '35-40'
 WHEN idade <= 49 THEN '41-49' ELSE '50+' END"""
MES = "((x // 100) * 12 + x % 100 - 1)"

# ---------------------------------------------------------------- maturação: mesmos nove meses, revisão de 3 meses vs completa
if etapa("maturacao"):
    m = lambda col: MES.replace("x", col)
    x = duckdb.sql(f"""
      SELECT cbo2002, {FAIXA_SQL} AS faixa,
             CASE WHEN competencia_mov BETWEEN 202111 AND 202207 THEN 'N0' ELSE 'N4' END AS per,
             SUM(CASE WHEN arquivo = 'EXC' THEN -1 ELSE 1 END * (saldo = 1)::INT) AS completa,
             SUM(CASE
                   WHEN arquivo = 'MOV' THEN 1
                   WHEN arquivo = 'FOR' AND {m('competencia_dec')} <= {m('competencia_mov')} + 3 THEN 1
                   WHEN arquivo = 'EXC' AND {m('competencia_exc')} <= {m('competencia_mov')} + 3
                        AND {m('competencia_dec')} <= {m('competencia_mov')} + 3 THEN -1
                   ELSE 0 END * (saldo = 1)::INT) AS limitada
      FROM read_parquet('{CAG}/caged_*_*.parquet', union_by_name = true)
      WHERE (competencia_mov BETWEEN 202111 AND 202207 OR competencia_mov BETWEEN 202511 AND 202607)
        AND idade IS NOT NULL AND cbo2002 IS NOT NULL
      GROUP BY ALL""").df()
    for fx in FAIXAS + ["todas"]:
        d0 = x if fx == "todas" else x[x.faixa == fx]
        res = {}
        for v in ("completa", "limitada"):
            d = balancear(d0.rename(columns={v: "y"}), ["N0", "N4"])
            res[v] = ppml_2per(d, "N0", "N4")
        teste("maturacao_completa_9m", fx, *res["completa"])
        teste("maturacao_limitada3m_9m", fx, *res["limitada"], dif_vs_completa=res["limitada"][0] - res["completa"][0])

# ---------------------------------------------------------------- calendário: janelas jan a out
if etapa("calendario"):
    c = pd.read_parquet(P / "caged_cbo_idade.parquet")
    c = c[(c.comp % 100 <= 10) & (c.comp // 100 >= 2022)]
    c["per"] = "J" + (c.comp // 100 - 2022).astype(str)
    c["faixa"] = faixa(c.idade).astype(str)
    for fx in FAIXAS + ["todas"]:
        d0 = c if fx == "todas" else c[c.faixa == fx]
        d = balancear(d0.rename(columns={"adm": "y"}), ["J0", "J1", "J2", "J3", "J4"])
        d = d[d.per.isin(["J0", "J4"])]
        teste("calendario_jan_out", fx, *ppml_2per(d, "J0", "J4"))

# ---------------------------------------------------------------- salário real de admissão (mediana)
if etapa("salarios"):
    ipca = pd.read_csv(PROC / "ipca_mensal.csv")
    duckdb.register("ipca", ipca)
    ref = float(ipca.loc[ipca.comp == 202610, "ipca"].iloc[0])
    x = duckdb.sql(f"""
      SELECT m.cbo2002, {FAIXA_SQL.replace('idade', 'm.idade')} AS faixa,
             CASE WHEN m.competencia_mov BETWEEN 202111 AND 202210 THEN 'P0' ELSE 'P4' END AS per,
             median(m.salario * {ref} / i.ipca) AS mediana, COUNT(*) AS n
      FROM read_parquet('{CAG}/caged_*_*.parquet', union_by_name = true) m JOIN ipca i ON i.comp = m.competencia_mov
      WHERE m.arquivo IN ('MOV', 'FOR') AND m.saldo = 1 AND m.unidade_salario = 5 AND m.salario BETWEEN 100 AND 200000
        AND m.ind_aprendiz = 0 AND m.ind_intermitente = 0 AND m.horas_contratuais >= 30
        AND (m.competencia_mov BETWEEN 202111 AND 202210 OR m.competencia_mov BETWEEN 202511 AND 202610)
      GROUP BY ALL""").df()
    x["grupo"] = x.cbo2002.map(q)
    x = x[x.grupo.notna() & (x.n >= 10)]
    for fx in FAIXAS:
        d = x[x.faixa == fx].copy()
        d = d[d.groupby("cbo2002").per.transform("nunique") == 2]
        w0 = d[d.per == "P0"].set_index("cbo2002").n
        d["w"] = d.cbo2002.map(w0)
        d["ly"] = np.log(d.mediana)
        d["fam"] = d.cbo2002.str[:4]
        for g in (2, 3, 4, 5):
            d[f"g{g}"] = ((d.grupo == g) & (d.per == "P4")).astype(int)
        fit = pf.feols("ly ~ g2 + g3 + g4 + g5 | cbo2002 + per", data=d, weights="w", vcov={"CRV1": "fam"})
        teste("salario_admissao_mediana", fx, float(fit.coef()["g5"]), float(fit.se()["g5"]), n_ocup=d.cbo2002.nunique())

# ---------------------------------------------------------------- taxas sobre o estoque celetista de 2021
if etapa("taxas"):
    r = pd.read_parquet(P / "rais_cbo_idade.parquet")
    r = r[r.ano == 2021].assign(faixa=lambda d: faixa(d.idade).astype(str)).groupby(["cbo2002", "faixa"]).vinc_clt.sum()
    c = pd.read_parquet(P / "caged_cbo_idade.parquet")
    c["per"] = periodo(c.comp).values
    c = c[c.per.isin(["P0", "P1", "P2", "P3", "P4"])]
    c["faixa"] = faixa(c.idade).astype(str)
    c = c.groupby(["cbo2002", "faixa", "per"])[["adm", "desl"]].sum().reset_index()
    c["estoque2021"] = c.set_index(["cbo2002", "faixa"]).index.map(r).fillna(0).values
    c["q"] = c.cbo2002.map(q)
    c = c[c.q.notna()]
    fora = c[c.estoque2021 <= 0].groupby(["faixa", "per"]).adm.sum().rename("adm_fora").reset_index()
    est = c[c.estoque2021 > 0].drop_duplicates(["cbo2002", "faixa"]).groupby(["faixa", "q"]).estoque2021.sum()
    fl = c[c.estoque2021 > 0].groupby(["faixa", "q", "per"])[["adm", "desl"]].sum().reset_index()
    fl["estoque2021"] = fl.set_index(["faixa", "q"]).index.map(est).values
    fl["taxa_adm"], fl["taxa_desl"] = fl.adm / fl.estoque2021, fl.desl / fl.estoque2021
    salvar(fl, "taxas")
    salvar(fora, "taxas_adm_fora")

# ---------------------------------------------------------------- PNAD Contínua
if etapa("pnad"):
    p = pd.read_parquet(PROC / "pnad_pessoas.parquet", columns=["ano", "tri", "upa", "estrato", "peso", "idade", "cod", "vd4002", "vd4009", "vd4012", "v4019"])
    for col in ("upa", "estrato", "cod"):
        p[col] = p[col].astype("category")
    cod = next(iter(pyreadr.read_r(RAW / "correspondencias/ocupacoesBR/rda/cod_isco08.rda").values())).drop_duplicates("cod").set_index("cod")["isco08"]
    isco = pd.read_csv(PROC / "exposicao_isco08.csv", dtype={"isco08": str}).set_index("isco08")["oit_media"]
    p["faixa"] = faixa(p.idade).astype(str)
    p["per"] = periodo_tri(p.ano, p.tri).values
    p["tq"] = p.ano.astype(int).astype(str) + "T" + p.tri.astype(int).astype(str)
    ocup = (p.vd4002 == 1).fillna(False).astype(bool)
    p["nota"] = p.cod.map(cod).map(isco)
    p["q"] = quintil_por_limiar(p["nota"], LIM).where(ocup)
    cobertura = float(p.loc[ocup & p.q.notna(), "peso"].sum() / p.loc[ocup, "peso"].sum())
    informal = (p.vd4009.isin([2, 4, 10]) | (p.vd4009.isin([8, 9]) & (p.v4019 == 2))).fillna(False).astype(bool)
    p["vinc"] = np.where(~ocup, "nao_ocupado", np.where(informal, "informal", "formal"))
    p["contribui"] = (p.vd4012 == 1).fillna(False).astype(bool)
    p["psu"] = (p.estrato.astype(str) + "_" + p.upa.astype(str)).astype("category")
    TUDO = pd.DataFrame({"estrato": p.estrato.astype(str), "psu": p.psu.astype(str)}).drop_duplicates()
    json.dump({"cobertura_ocupados_com_nota": cobertura}, open(OUT / "pnad_cobertura.json", "w"))
    # série trimestral descritiva (2019T1 a 2026T3): ocupados por 100 pessoas da faixa
    pop = p.groupby(["tq", "faixa"]).peso.sum()
    s = p[ocup & p.q.notna()].groupby(["tq", "faixa", "q", "vinc"]).peso.sum().reset_index()
    s["por100"] = s.peso / s.set_index(["tq", "faixa"]).index.map(pop).values * 100
    salvar(s, "pnad_trimestral")

    def contraste(sub, fx):
        """g = log T5P4 - log T5P0 - log T1P4 + log T1P0, com variância por linearização (estratos e UPA)."""
        d = sub[sub.per.isin(["P0", "P4"]) & sub.q.isin([1, 5])]
        if fx != "todas":
            d = d[d.faixa == fx]
        T = d.groupby(["q", "per"]).peso.sum()
        g = np.log(T[(5, "P4")]) - np.log(T[(5, "P0")]) - np.log(T[(1, "P4")]) + np.log(T[(1, "P0")])
        sinal = {(5, "P4"): 1, (5, "P0"): -1, (1, "P4"): -1, (1, "P0"): 1}
        fator = pd.Series({k: v / T[k] for k, v in sinal.items()})
        chave = pd.MultiIndex.from_arrays([d.q.astype(int).values, d.per.values])
        z = d.peso.values * fator.reindex(chave).values
        zz = pd.DataFrame({"h": d.estrato.astype(str).values, "psu": d.psu.astype(str).values, "z": z}).groupby(["h", "psu"]).z.sum().reset_index()
        tudo = TUDO
        tudo = tudo.rename(columns={"estrato": "h"}).merge(zz, on=["h", "psu"], how="left").fillna({"z": 0})
        nh = tudo.groupby("h").psu.transform("count")
        dev = tudo.z - tudo.groupby("h").z.transform("mean")
        var = float(((nh / (nh - 1)).where(nh > 1, 0) * dev ** 2).sum())
        return g, np.sqrt(var)

    for nome, sub in (("pnad_total", p[ocup]), ("pnad_formal", p[ocup & (p.vinc == "formal")]),
                      ("pnad_informal", p[ocup & (p.vinc == "informal")]), ("pnad_contribui", p[ocup & p.contribui])):
        for fx in FAIXAS + ["todas"]:
            g, ep = contraste(sub, fx)
            teste(nome, fx, g, ep)

# ---------------------------------------------------------------- RAIS: diagnóstico da quebra de 2022
if etapa("rais"):
    r = pd.read_parquet(P / "rais_cbo_idade.parquet")
    r["q"] = r.cbo2002.map(q)
    r["faixa"] = faixa(r.idade).astype(str)
    anos = sorted(r.ano.unique())
    est = r[r.q.notna()].groupby(["ano", "q"])[["vinc_clt", "vinc_estatutario", "vinc"]].sum().reset_index()
    c = pd.read_parquet(P / "caged_cbo_idade.parquet")
    c["ano"] = c.comp // 100
    c["q"] = c.cbo2002.map(q)
    sal = c[c.q.notna()].groupby(["ano", "q"]).apply(lambda d: d.adm.sum() - d.desl.sum()).rename("saldo_caged").reset_index()
    est = est.merge(sal, on=["ano", "q"], how="left")
    est["var_clt_rais"] = est.groupby("q").vinc_clt.diff()
    est["excesso_rais_sobre_caged"] = est.var_clt_rais - est.saldo_caged
    est["excesso_pct_estoque_ant"] = est.excesso_rais_sobre_caged / est.groupby("q").vinc_clt.shift() * 100
    salvar(est, "rais_quebra_quintil")
    fx = r[r.q.notna()].groupby(["ano", "q", "faixa"]).vinc_clt.sum().reset_index()
    salvar(fx, "rais_estoque_faixa")
    co = pd.read_parquet(P / "rais_cortes.parquet")
    co = co[co.dim == "porte"].assign(q=lambda d: d.cbo2002.map(q)).dropna(subset=["q"]).groupby(["ano", "q", "valor"]).vinc.sum().reset_index()
    salvar(co, "rais_porte_quintil")

# ---------------------------------------------------------------- validação da regra da moda (deixando a família de fora)
if etapa("validacao"):
    cw = pd.read_csv(PROC / "cbo2002_isco08.csv", dtype=str).set_index("cbo2002")
    from v31_base import nota_com_cbo_isco
    base = cw[cw.nivel_cbo == "ocupacao"].copy()
    base["w"] = base.index.map(W).fillna(0)
    base["fam"], base["sub"] = base.index.str[:4], base.index.str[:3]
    prev = {}
    for f, g in base.groupby("fam"):
        outros = base[(base["sub"] == f[:3]) & (base.fam != f)]
        if outros.empty:
            continue
        moda = outros.groupby("isco08").w.sum().idxmax()
        for cbo in g.index:
            prev[cbo] = moda
    prev = pd.Series(prev)
    q_real = quintil_por_limiar(nota_com_cbo_isco(base.isco08.reindex(prev.index)), LIM)
    q_prev = quintil_por_limiar(nota_com_cbo_isco(prev), LIM)
    w_ = W.reindex(prev.index).fillna(0)
    res = {"vinc_testados": float(w_.sum()), "vinc_mudam_quintil": float(w_[q_real != q_prev].sum()),
           "isco_identica_pct": float(100 * w_[base.isco08.reindex(prev.index) == prev].sum() / w_.sum()),
           "entram_Q5": float(w_[(q_prev == 5) & (q_real != 5)].sum()), "saem_Q5": float(w_[(q_real == 5) & (q_prev != 5)].sum()),
           "entram_Q1": float(w_[(q_prev == 1) & (q_real != 1)].sum()), "saem_Q1": float(w_[(q_real == 1) & (q_prev != 1)].sum()),
           "sem_previsao_vinc": float(W.reindex(base.index.difference(prev.index)).fillna(0).sum())}
    res["mudam_pct"] = 100 * res["vinc_mudam_quintil"] / res["vinc_testados"]
    json.dump(res, open(OUT / "validacao_moda.json", "w"), indent=1)
    print(res)

# ---------------------------------------------------------------- concordância entre medidas (mesma amostra)
if etapa("concordancia"):
    cols = ["oit_media", "eloundou_beta", "aei_uso", "aei_exposicao_observada"]
    d = E.reindex(W.index)[cols].dropna()
    w_ = W.reindex(d.index)
    rk = d.rank()
    def wcorr(a, b):
        m1, m2 = np.average(a, weights=w_), np.average(b, weights=w_)
        return float(np.average((a - m1) * (b - m2), weights=w_) / np.sqrt(np.average((a - m1) ** 2, weights=w_) * np.average((b - m2) ** 2, weights=w_)))
    cor = {f"{a}~{b}": wcorr(rk[a], rk[b]) for i, a in enumerate(cols) for b in cols[i + 1:]}
    qs = {c_: quintis_blocos(d[c_], w_)[0] for c_ in cols}
    trans = pd.crosstab(qs["oit_media"], qs["eloundou_beta"], values=w_, aggfunc="sum", normalize="index").round(4)
    json.dump({"spearman_ponderado": cor, "n_ocup": len(d), "vinc": float(w_.sum())}, open(OUT / "concordancia.json", "w"), indent=1)
    trans.to_csv(OUT / "transicao_oit_eloundou.csv")
    print(cor)

def gravar_testes(sufixo):
    global TESTES
    if not TESTES:
        return
    T = pd.DataFrame(TESTES)
    T["p_holm"] = T.groupby("analise").p.transform(lambda s: pd.Series(holm(s.fillna(1).values), index=s.index))
    salvar(T, f"testes_extra_{sufixo}")
    TESTES = []


if TESTES:
    T = pd.DataFrame(TESTES)
    T["p_holm"] = T.groupby("analise").p.transform(lambda s: pd.Series(holm(s.fillna(1).values), index=s.index))
    salvar(T, "testes_extra" if not A.so else f"testes_extra_{A.so.replace(',', '_')}")
