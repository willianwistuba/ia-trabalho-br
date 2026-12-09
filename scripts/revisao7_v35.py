"""Emenda 3.5 (exploratória): respostas à sétima rodada de revisão.

A decis        : decis de exposição e nota contínua
B digital      : controle por digitalização prévia (O*NET 25.0, "Interacting With Computers"), com e sem teletrabalho
C suporte      : nota contínua com efeitos fixos de faixa de tau x período (novo estimando)
D decomp       : contribuição por ocupação e decomposição simétrica (dentro x composição)
E celulas      : ocupação x divisão CNAE x UF, com efeitos fixos de divisão x UF x período
F taxas        : taxas de admissão e desligamento com estoque contemporâneo
G previsao     : previsão fora da amostra na RAIS (tendência linear e modelo cíclico)
H camadas, I clusters : diagnósticos da correspondência e dos agrupamentos

Uso: python scripts/revisao7_v35.py --so decis,digital,...
Saídas em resultados_v31/: testes_revisao7_v35.csv e arquivos revisao7_*.csv/json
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
from v31_base import P, R, principal  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
RAW = R / "data" / "raw"
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="decis,digital,suporte,decomp,celulas,taxas,previsao,camadas,clusters")
ETAPAS = ap.parse_args().so.split(",")
PER = ["P0", "P1", "P2", "P3", "P4"]
duckdb.sql("SET enable_progress_bar=false")
q, LIM, W, E = principal()
nota = E["oit_media"].dropna()
TESTES = []


def teste(nome, fx, b, ep, **kw):
    TESTES.append(dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1), ic95_inf=b - 1.96 * ep,
                       ic95_sup=b + 1.96 * ep, p=2 * stats.norm.sf(abs(b / ep)), **kw))
    print(f"  {nome} {fx}: {b:+.4f} ({ep:.4f})", flush=True)


# ---------------------------------------------------------------- medidas por CBO: tau (Dingel-Neiman) e D (O*NET)
si = pd.read_csv(RAW / "correspondencias/bls_isco08_soc10/soc10_isco08.csv", dtype=str)[["soc10", "isco08"]]
si["soc10"] = si.soc10.str.zfill(6)


def para_cbo(por_onet):
    """Série por código O*NET-SOC (taxonomia 2010) -> SOC 2010 (média) -> ISCO-08 (média) -> CBO (prefixos: média dos grupos de base)."""
    s = por_onet.groupby(por_onet.index.str[:7].str.replace("-", "")).mean().rename("v").rename_axis("soc10").reset_index()
    vi = s.merge(si, on="soc10").groupby("isco08").v.mean()

    def de(c):
        if pd.isna(c):
            return np.nan
        c = str(c)
        if c in vi.index:
            return vi[c]
        f = vi[vi.index.str.startswith(c)]
        return f.mean() if len(f) else np.nan
    return E["isco08"].map(de).dropna()


dn = pd.read_csv(RAW / "exposicao/dingel_neiman/occupations_workathome.csv", dtype={"onetsoccode": str}).set_index("onetsoccode").teleworkable
tau = para_cbo(dn)
wa = pd.read_csv(RAW / "exposicao/onet/Work_Activities_db25_0.txt", sep="\t", dtype=str)
wa = wa[(wa["Element ID"] == "4.A.3.b.1") & (wa["Scale ID"] == "IM")]
dig = para_cbo((wa.set_index("O*NET-SOC Code")["Data Value"].astype(float) - 1) / 4)


def fl_adm():
    c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm", "desl"])
    c["per"] = periodo(c.comp).values
    c = c[c.per.isin(PER)]
    c["faixa"] = faixa(c.idade).astype(str)
    return c.groupby(["cbo2002", "per", "faixa"], observed=True)[["adm", "desl"]].sum().reset_index()


FL = fl_adm()


def painel(fx, ok):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d[d.cbo2002.isin(ok)].groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0)
    d = d.stack().rename("y").reset_index()
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["fam"] = d.cbo2002.str[:4]
    return d


def ajustar(d, X, fe="cbo2002 + per"):
    dd = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
    return pf.fepois(f"y ~ {' + '.join(X)} | {fe}", data=dd, vcov={"CRV1": "fam"}).tidy()


def spearman_w(x, y, w):
    rx, ry = x.rank(), y.rank()
    m = lambda v: np.average(v, weights=w)
    cx, cy = rx - m(rx), ry - m(ry)
    return float(m(cx * cy) / np.sqrt(m(cx ** 2) * m(cy ** 2)))


okq = set(q.dropna().index)

# ---------------------------------------------------------------- A. decis e nota contínua
if "decis" in ETAPAS:
    ok = [c for c in W.index if c in okq and c in nota.index]
    n, w = nota.reindex(ok), W.reindex(ok)
    bl = pd.DataFrame({"n": n, "w": w}).groupby("n").w.sum().sort_index()
    mid = (bl.cumsum() - bl / 2) / bl.sum()
    dec = n.map(np.minimum(np.floor(10 * mid) + 1, 10).to_dict()).astype(int)
    lim = pd.DataFrame({"n": n, "d": dec, "w": w}).groupby("d").agg(nota_min=("n", "min"), nota_max=("n", "max"), vinc=("w", "sum"))
    lim["part_pct"] = 100 * lim.vinc / lim.vinc.sum()
    lim.to_csv(OUT / "revisao7_decis_limites.csv")
    print(lim.round(3).to_string(), flush=True)
    linhas = []
    for fx in ("todas", "22-25"):
        d = painel(fx, ok)
        d["g"] = d.cbo2002.map(dec)
        gs = sorted(d.g.unique())
        t = ajustar(d, {f"d{g}_{p}": ((d.g == g) & (d.per == p)).astype(np.int8) for g in gs if g != gs[0] for p in PER[1:]})
        for g in gs[1:]:
            linhas.append(dict(faixa=fx, decil=g, beta=float(t.loc[f"d{g}_P4", "Estimate"]), ep=float(t.loc[f"d{g}_P4", "Std. Error"])))
        d["n"] = d.cbo2002.map(nota)
        t = ajustar(d, {f"n_{p}": d.n * (d.per == p) for p in PER[1:]})
        teste("nota_continua_por_0,1", fx, 0.1 * float(t.loc["n_P4", "Estimate"]), 0.1 * float(t.loc["n_P4", "Std. Error"]))
    pd.DataFrame(linhas).to_csv(OUT / "revisao7_decis_coefs.csv", index=False)
    print(pd.DataFrame(linhas).round(3).to_string(), flush=True)

# ---------------------------------------------------------------- B. digitalização prévia
if "digital" in ETAPAS:
    ok = [c for c in W.index if c in okq and c in tau.index and c in dig.index]
    w = W.reindex(ok)
    diag = {"cobertura_pct": float(100 * w.sum() / W[[c for c in W.index if c in okq]].sum()),
            "spearman_nota_dig": spearman_w(nota.reindex(ok), dig.reindex(ok), w),
            "spearman_nota_tau": spearman_w(nota.reindex(ok), tau.reindex(ok), w),
            "spearman_dig_tau": spearman_w(dig.reindex(ok), tau.reindex(ok), w),
            "dig_medio_por_quintil": {str(int(g)): float(np.average(dig.reindex(ok)[q.reindex(ok) == g], weights=w[q.reindex(ok) == g])) for g in range(1, 6)}}
    json.dump(diag, open(OUT / "revisao7_digital_diagnostico.json", "w"), indent=1)
    print(json.dumps(diag, indent=1), flush=True)
    for fx in FAIXAS + ["todas"]:
        d = painel(fx, ok)
        d["grupo"] = d.cbo2002.map(q).astype(int)
        d["tau"], d["dig"] = d.cbo2002.map(tau), d.cbo2002.map(dig)
        base = {f"g{g}_{p}": ((d.grupo == g) & (d.per == p)).astype(np.int8) for g in (2, 3, 4, 5) for p in PER[1:]}
        for nome, extra in (("dig_base", []), ("dig_controle_D", ["dig"]), ("dig_controle_tau", ["tau"]), ("dig_controle_D_e_tau", ["dig", "tau"])):
            X = dict(base)
            for v in extra:
                X.update({f"{v}_{p}": d[v] * (d.per == p) for p in PER[1:]})
            t = ajustar(d, X)
            kw = {f"theta_{v}_P4": float(t.loc[f"{v}_P4", "Estimate"]) for v in extra}
            kw.update({f"ep_theta_{v}_P4": float(t.loc[f"{v}_P4", "Std. Error"]) for v in extra})
            teste(nome, fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]), **kw)

# ---------------------------------------------------------------- C. suporte comum: nota contínua dentro de faixas de tau
if "suporte" in ETAPAS:
    ok = [c for c in W.index if c in nota.index and c in tau.index and c in okq]
    for nome, cortes, rot in (("5faixas", [-0.001, 0.0, 0.25, 0.5, 0.75, 1.0], ["0", "(0;0,25]", "(0,25;0,5]", "(0,5;0,75]", "(0,75;1]"]),
                              ("3faixas", [-0.001, 0.0, 0.4999, 1.0], ["0", "(0;0,5)", "[0,5;1]"])):
        fa = pd.cut(tau.reindex(ok), cortes, labels=rot).astype(str)
        tab = pd.DataFrame({"f": fa, "w": W.reindex(ok), "n": nota.reindex(ok), "fam": pd.Series(ok, index=ok).str[:4]})
        res = tab.groupby("f").agg(ocupacoes=("n", "size"), familias=("fam", "nunique"), vinc=("w", "sum"), nota_min=("n", "min"), nota_max=("n", "max"))
        res["nota_p10"] = [np.quantile(np.repeat(g.n.values, 1), 0.1) for _, g in tab.groupby("f")]
        res["nota_p90"] = [np.quantile(g.n.values, 0.9) for _, g in tab.groupby("f")]
        res.to_csv(OUT / f"revisao7_suporte_{nome}.csv")
        print(res.round(3).to_string(), flush=True)
        for fx in ("todas", "22-25", "26-30"):
            d = painel(fx, ok)
            d["n"] = d.cbo2002.map(nota)
            d["fp"] = d.cbo2002.map(fa) + "_" + d.per
            t = ajustar(d, {f"n_{p}": d.n * (d.per == p) for p in PER[1:]}, fe="cbo2002 + fp")
            teste(f"suporte_nota_dentro_tau_{nome}_por_0,1", fx, 0.1 * float(t.loc["n_P4", "Estimate"]), 0.1 * float(t.loc["n_P4", "Std. Error"]))
            if nome == "5faixas":
                t0 = ajustar(d, {f"n_{p}": d.n * (d.per == p) for p in PER[1:]})
                teste("suporte_nota_sem_faixas_mesma_amostra_por_0,1", fx, 0.1 * float(t0.loc["n_P4", "Estimate"]), 0.1 * float(t0.loc["n_P4", "Std. Error"]))

# ---------------------------------------------------------------- D. decomposição contábil
if "decomp" in ETAPAS:
    t = FL.assign(g=FL.cbo2002.map(q)).dropna(subset=["g"])
    t = t[t.per.isin(["P0", "P4"])].groupby(["cbo2002", "g", "per"]).adm.sum().unstack(fill_value=0)
    t["tot0"] = t.groupby("g").P0.transform("sum")
    t["contrib_pp"] = 100 * (t.P4 - t.P0) / t.tot0
    t["titulo"] = t.index.get_level_values(0).map(E["titulo"])
    t.reset_index().sort_values(["g", "contrib_pp"]).to_csv(OUT / "revisao7_contribuicao_ocupacoes.csv", index=False)
    for g in (1.0, 5.0):
        x = t.xs(g, level="g").sort_values("contrib_pp")
        print(f"Q{int(g)}: menores e maiores contribuições (p.p. do crescimento do quintil)")
        print(pd.concat([x.head(4), x.tail(4)])[["titulo", "P0", "P4", "contrib_pp"]].round(2).to_string(), flush=True)
    dec = {}
    for dim, arq in (("secao", "caged_cortes"), ("regiao", "caged_cortes"), ("instrucao", "caged_instrucao")):
        x = duckdb.sql(f"""SELECT valor, cbo2002, CASE WHEN comp BETWEEN 202111 AND 202210 THEN 'P0' ELSE 'P4' END AS per, SUM(adm) adm
                           FROM '{P}/{arq}.parquet' WHERE dim = '{dim}' AND (comp BETWEEN 202111 AND 202210 OR comp BETWEEN 202511 AND 202610)
                           GROUP BY ALL""").df()
        x["g"] = x.cbo2002.map(q)
        a = x[x.g.isin([1, 5])].groupby(["valor", "g", "per"]).adm.sum().unstack(["g", "per"]).fillna(0)
        a = a[(a[(1.0, "P0")] > 100) & (a[(5.0, "P0")] > 100)]
        s1, s5 = a[(1.0, "P0")] / a[(1.0, "P0")].sum(), a[(5.0, "P0")] / a[(5.0, "P0")].sum()
        r1, r5 = a[(1.0, "P4")] / a[(1.0, "P0")] - 1, a[(5.0, "P4")] / a[(5.0, "P0")] - 1
        dentro, comp = float(((s1 + s5) / 2 * (r5 - r1)).sum()), float(((r1 + r5) / 2 * (s5 - s1)).sum())
        dec[dim] = {"dif_crescimento_pp": 100 * float((s5 * r5).sum() - (s1 * r1).sum()), "dentro_das_celulas_pp": 100 * dentro,
                    "composicao_pp": 100 * comp, "celulas": int(len(a))}
        pd.DataFrame({"s1": s1, "s5": s5, "r1_pct": 100 * r1, "r5_pct": 100 * r5,
                      "dentro_pp": 100 * (s1 + s5) / 2 * (r5 - r1), "composicao_pp": 100 * (r1 + r5) / 2 * (s5 - s1)}).to_csv(OUT / f"revisao7_decomp_{dim}.csv")
    json.dump(dec, open(OUT / "revisao7_decomposicao.json", "w"), indent=1)
    print(json.dumps(dec, indent=1), flush=True)

# ---------------------------------------------------------------- E. células ocupação x divisão x UF
if "celulas" in ETAPAS:
    duckdb.register("quint", pd.DataFrame({"cbo2002": q[q.isin([1, 5])].index, "g": q[q.isin([1, 5])].values.astype(int)}))
    x = duckdb.sql(f"""
      SELECT m.cbo2002, substr(lpad(CAST(subclasse AS VARCHAR), 7, '0'), 1, 2) || '_' || CAST(uf AS VARCHAR) AS cel,
             (idade BETWEEN 22 AND 25) AS j, CASE WHEN competencia_mov <= 202210 THEN 'P0' ELSE 'P4' END AS per, ANY_VALUE(g) AS g,
             SUM(CASE WHEN arquivo = 'EXC' THEN -1 ELSE 1 END * (saldo = 1)::INT) AS adm
      FROM read_parquet('{R}/dados_caged/caged_*_*.parquet', union_by_name = true) m JOIN quint USING (cbo2002)
      WHERE (competencia_mov BETWEEN 202111 AND 202210 OR competencia_mov BETWEEN 202511 AND 202610) AND idade IS NOT NULL
      GROUP BY ALL""").df()
    for fx, sub in (("todas", x), ("22-25", x[x.j])):
        d = sub.groupby(["cbo2002", "cel", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=["P0", "P4"], fill_value=0)
        d = d[d.sum(axis=1) > 0].stack().rename("y").reset_index()
        d["g"] = d.cbo2002.map(q).astype(int)
        # suporte: células divisão x UF com Q1 e Q5 presentes
        tem = d.groupby("cel").g.nunique()
        d = d[d.cel.isin(tem[tem == 2].index)].copy()
        d["u"], d["cp"], d["fam"] = d.cbo2002 + "_" + d.cel, d.cel + "_" + d.per, d.cbo2002.str[:4]
        d["tr"] = ((d.g == 5) & (d.per == "P4")).astype(np.int8)
        for nome, fe in (("celulas_nacional_mesma_amostra", "u + per"), ("celulas_dentro_divisao_uf", "u + cp")):
            t = pf.fepois(f"y ~ tr | {fe}", data=d, vcov={"CRV1": "fam"}).tidy()
            teste(nome, fx, float(t.loc["tr", "Estimate"]), float(t.loc["tr", "Std. Error"]), n_unid=int(d.u.nunique()), n_celulas=int(d.cel.nunique()))
    del x

# ---------------------------------------------------------------- F. taxas com estoque contemporâneo
if "taxas" in ETAPAS:
    c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "adm", "desl"])
    c = c.groupby(["cbo2002", "comp"])[["adm", "desl"]].sum().reset_index()
    c["g"] = c.cbo2002.map(q)
    c = c[c.g.notna()]
    c["per"] = periodo(c.comp).values
    linhas = []
    for per, meio in (("P0", 202204), ("P4", 202604)):
        saldo = c[(c.comp >= 202201) & (c.comp <= meio)].assign(s=lambda z: z.adm - z.desl).groupby("g").s.sum()
        est = W[[i for i in W.index if i in okq]].groupby(q).sum() + saldo
        fl = c[c.per == per].groupby("g")[["adm", "desl"]].sum()
        for g in (1.0, 2.0, 3.0, 4.0, 5.0):
            linhas.append(dict(per=per, quintil=int(g), estoque=float(est[g]), taxa_adm=float(fl.adm[g] / est[g]), taxa_desl=float(fl.desl[g] / est[g]),
                               rotatividade_min=float(min(fl.adm[g], fl.desl[g]) / est[g])))
    tx = pd.DataFrame(linhas)
    tx.to_csv(OUT / "revisao7_taxas_estoque_contemporaneo.csv", index=False)
    print(tx.round(3).to_string(), flush=True)

# ---------------------------------------------------------------- G. previsão fora da amostra (RAIS)
if "previsao" in ETAPAS:
    r = pd.read_parquet(P / "rais_admissoes.parquet")
    r["g"] = r.cbo2002.map(q)
    r["faixa"] = faixa(r.idade).astype(str)
    B = ["R15", "R16", "R17", "R18", "R19", "R20", "R21"]
    res = {}
    for fx in ("todas", "22-25"):
        d = r if fx == "todas" else r[r.faixa == fx]
        a = d[d.g.isin([1, 5]) & d.bloco.isin(B)].groupby(["bloco", "g"]).adm.sum().unstack()
        y = np.log(a[5.0] / a[1.0]).reindex(B)
        tot = np.log(d[d.g.notna() & d.bloco.isin(B)].groupby("bloco").adm.sum().reindex(B))
        tt = np.arange(len(B))
        prev = {}
        for fim, alvos in ((3, [3, 4]), (4, [4])):
            co = np.polyfit(tt[:fim], y.values[:fim], 1)
            for k in alvos:
                prev[f"ajuste_ate_{B[fim - 1]}_preve_{B[k]}"] = {"previsto": float(np.polyval(co, k)), "observado": float(y.values[k]), "erro": float(y.values[k] - np.polyval(co, k))}
        dy, dx = np.diff(y.values), np.diff(tot.values)
        gama, a0 = np.polyfit(dx, dy, 1)
        cg = FL if fx == "todas" else FL[FL.faixa == fx]
        cg = cg[cg.cbo2002.isin(okq)].groupby("per").adm.sum()
        dtot = float(np.log(cg["P4"] / cg["P0"]))
        res[fx] = {"ln_A5_A1": {b: float(v) for b, v in y.items()}, "previsao_linear": prev,
                   "ciclo": {"elasticidade": float(gama), "intercepto": float(a0), "r2": float(np.corrcoef(dx, dy)[0, 1] ** 2), "n": int(len(dx)),
                             "dln_total_P0_P4_caged": dtot, "previsto_dln_razao_P0_P4": float(4 * a0 + gama * dtot),
                             "previsto_sem_intercepto": float(gama * dtot)}}
    json.dump(res, open(OUT / "revisao7_previsao_rais.json", "w"), indent=1)
    print(json.dumps(res, indent=1), flush=True)

# ---------------------------------------------------------------- H. camadas da correspondência; I. clusters
if "camadas" in ETAPAS:
    t = FL[FL.per.isin(["P0", "P4"])].groupby(["cbo2002", "per"]).adm.sum().unstack(fill_value=0)
    t["g"], t["camada"] = t.index.map(q), t.index.map(E["nivel_cbo"])
    t = t[t.g.notna()]
    cam = t.groupby(["g", "camada"])[["P0", "P4"]].sum()
    cam["part_P0_pct"] = 100 * cam.P0 / cam.groupby("g").P0.transform("sum")
    cam["cresc_pct"] = 100 * (cam.P4 / cam.P0 - 1)
    cam.to_csv(OUT / "revisao7_camadas.csv")
    print(cam.round(1).to_string(), flush=True)
if "clusters" in ETAPAS:
    t = FL[FL.per.isin(["P0", "P4"]) & FL.cbo2002.map(q).isin([1, 5])]
    s = t.groupby(t.cbo2002.str[:4]).adm.sum()
    s = (s / s.sum()).sort_values(ascending=False)
    cl = {"familias": int(len(s)), "top5_pct": float(100 * s.head(5).sum()), "top10_pct": float(100 * s.head(10).sum()),
          "n_efetivo": float(1 / (s ** 2).sum()), "maiores": {k: round(float(100 * v), 2) for k, v in s.head(5).items()}}
    json.dump(cl, open(OUT / "revisao7_clusters.json", "w"), indent=1)
    print(cl, flush=True)

if TESTES:
    T = pd.DataFrame(TESTES)
    arq = OUT / "testes_revisao7_v35.csv"
    if arq.exists():
        v = pd.read_csv(arq)
        T = pd.concat([v[~v.analise.isin(T.analise.unique())], T]).reset_index(drop=True)
    T["p_holm"] = holm_por_familia(T)
    T.to_csv(arq, index=False)
    print("gravado", arq.name, len(T))
