"""Emenda 3.3, parte A: janela anterior longa com as admissões celetistas da RAIS (nov/2014 a out/2021).

1. Painel de admissões: vínculos celetistas com mês de admissão de 1 a 12 no ano da RAIS (o campo vem zerado para
   quem foi admitido em anos anteriores, então não há dupla contagem), por CBO, faixa etária e bloco nov-out.
   A idade é a informada na RAIS do ano (não a da data da admissão).
2. Estudo de evento: PPML, efeitos fixos de ocupação e de bloco, quintil x bloco, referência R19 (nov/2018-out/2019).
3. Tendência pré-pandemia: Q1 e Q5, blocos R15 a R19, efeitos fixos de ocupação e de bloco, Q5 x tempo (anos).
4. Cenário: beta_P4 (rodada definitiva, Novo CAGED) - 4 delta_R, variâncias somadas (bases e anos diferentes).
5. Ponte: RAIS R21 (nov/2020-out/2021) contra Novo CAGED Pm1 (mesmo período), por quintil e por ocupação.

Uso: python scripts/rais_admissoes_v33.py dados_rais
Saídas: data/processed/painel/rais_admissoes.parquet; resultados_v31/testes_rais_janela_v33.csv,
        rais_janela_coefs.csv, rais_ponte.json
"""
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
src = sys.argv[1] if len(sys.argv) > 1 else "dados_rais"
CLT = "(10, 15, 20, 25, 50, 55, 60, 65, 70, 75, 90, 95, 96, 97)"
BLOCOS = ["R15", "R16", "R17", "R18", "R19", "R20", "R21"]
q, LIM, W, E = principal()

# ---------------------------------------------------------------- 1. painel
alvo = P / "rais_admissoes.parquet"
con = duckdb.connect()
con.execute("SET memory_limit='4GB'"); con.execute("SET enable_progress_bar=false")
con.execute(f"""
COPY (
  SELECT cbo2002, LEAST(GREATEST(idade, 14), 80)::SMALLINT AS idade,
         'R' || CAST((ano + CASE WHEN mes >= 11 THEN 1 ELSE 0 END) % 100 AS VARCHAR) AS bloco,
         ano, mes, COUNT(*) AS adm
  FROM (SELECT CAST(regexp_extract(filename, 'rais_(\\d{{4}})_', 1) AS INT) AS ano,
               TRY_CAST(mes_admissao AS INT) AS mes, cbo2002, TRY_CAST(idade AS INT) AS idade,
               TRY_CAST(tipo_vinculo AS INT) AS tv
        FROM read_parquet('{src}/rais_201[4-9]_*.parquet', filename = true, union_by_name = true)
        UNION ALL
        SELECT CAST(regexp_extract(filename, 'rais_(\\d{{4}})_', 1) AS INT), TRY_CAST(mes_admissao AS INT), cbo2002,
               TRY_CAST(idade AS INT), TRY_CAST(tipo_vinculo AS INT)
        FROM read_parquet('{src}/rais_202[01]_*.parquet', filename = true, union_by_name = true))
  WHERE mes BETWEEN 1 AND 12 AND tv IN {CLT} AND idade IS NOT NULL AND cbo2002 IS NOT NULL
  GROUP BY ALL
) TO '{alvo}' (FORMAT PARQUET)""")
r = pd.read_parquet(alvo)
r = r[r.bloco.isin(BLOCOS)]
r["faixa"] = faixa(r.idade).astype(str)
cont = r.groupby(["bloco"]).adm.sum()
print("admissões celetistas por bloco (RAIS):", cont.to_dict(), flush=True)
FL = r.groupby(["cbo2002", "bloco", "faixa"], observed=True).adm.sum().reset_index()


def painel(fx, blocos):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d[d.bloco.isin(blocos)].groupby(["cbo2002", "bloco"]).adm.sum().unstack(fill_value=0).reindex(columns=blocos, fill_value=0)
    d = d.stack().rename("y").reset_index()
    d["grupo"] = d.cbo2002.map(q)
    d = d[d.grupo.notna()]
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["grupo"] = d.grupo.astype(int)
    d["fam"] = d.cbo2002.str[:4]
    return d


linhas, coefs = [], []


def teste(nome, fx, b, ep, **kw):
    linhas.append(dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1), ic95_inf=b - 1.96 * ep,
                       ic95_sup=b + 1.96 * ep, p=2 * stats.norm.sf(abs(b / ep)), **kw))
    print(f"  {nome} {fx}: {b:+.4f} ({ep:.4f})", flush=True)


principal_csv = pd.read_csv(OUT / "testes_principal_setor_idade.csv")
principal_csv = principal_csv[principal_csv.analise == "principal"].set_index("faixa")

for fx in FAIXAS + ["todas"]:
    # 2. estudo de evento, referência R19
    d = painel(fx, BLOCOS)
    outros = [b for b in BLOCOS if b != "R19"]
    X = {f"g{g}_{b}": ((d.grupo == g) & (d.bloco == b)).astype(np.int8) for g in (2, 3, 4, 5) for b in outros}
    dd = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
    t = pf.fepois(f"y ~ {' + '.join(X)} | cbo2002 + bloco", data=dd, vcov={"CRV1": "fam"}).tidy()
    for b in outros:
        coefs.append(dict(faixa=fx, bloco=b, beta=float(t.loc[f"g5_{b}", "Estimate"]), ep=float(t.loc[f"g5_{b}", "Std. Error"])))
    # 3. tendência pré-pandemia (R15 a R19), só Q1 e Q5
    d2 = painel(fx, BLOCOS[:5])
    d2 = d2[d2.grupo.isin([1, 5])].copy()
    d2["tend"] = (d2.grupo == 5) * d2.bloco.str[1:].astype(int).sub(19)
    t2 = pf.fepois("y ~ tend | cbo2002 + bloco", data=d2, vcov={"CRV1": "fam"}).tidy()
    delta, ep_d = float(t2.loc["tend", "Estimate"]), float(t2.loc["tend", "Std. Error"])
    teste("rais_tendencia_anual_2015_2019", fx, delta, ep_d)
    # 4. cenário
    bP4, eP4 = float(principal_csv.loc[fx, "beta"]), float(principal_csv.loc[fx, "ep"])
    teste("rais_cenario_beta_menos_4delta", fx, bP4 - 4 * delta, float(np.sqrt(eP4 ** 2 + 16 * ep_d ** 2)), beta_p4=bP4, delta=delta)
    # ciclo de juros: R17 contra R15 (descritivo)
    c = {x["bloco"]: x for x in coefs if x["faixa"] == fx}
    teste("rais_ciclo_R17_menos_R15", fx, c["R17"]["beta"] - c["R15"]["beta"], float(np.sqrt(c["R17"]["ep"] ** 2 + c["R15"]["ep"] ** 2)))

T = pd.DataFrame(linhas)
T["p_holm"] = holm_por_familia(T)
T.to_csv(OUT / "testes_rais_janela_v33.csv", index=False)
pd.DataFrame(coefs).to_csv(OUT / "rais_janela_coefs.csv", index=False)

# ---------------------------------------------------------------- 5. ponte RAIS x Novo CAGED (nov/2020 a out/2021)
c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "adm"])
c["per"] = periodo(c.comp).values
cg = c[c.per == "Pm1"].groupby("cbo2002").adm.sum()
rs = FL[FL.bloco == "R21"].groupby("cbo2002").adm.sum()
m = pd.concat([rs.rename("rais"), cg.rename("caged")], axis=1).fillna(0)
m["q"] = m.index.map(q)
m = m[m.q.notna()]
porq = m.groupby("q")[["rais", "caged"]].sum()
ponte = {"razao_rais_caged_por_quintil": (porq.rais / porq.caged).round(4).to_dict(),
         "correlacao_ocupacoes_log": float(np.corrcoef(np.log1p(m.rais), np.log1p(m.caged))[0, 1]),
         "total_rais": float(m.rais.sum()), "total_caged": float(m.caged.sum())}
json.dump(ponte, open(OUT / "rais_ponte.json", "w"), indent=1)
print(json.dumps(ponte, indent=1))
print("gravado testes_rais_janela_v33.csv")

# ================================================================ Emenda 3.4, parte F
# (i) inclinação sem R19; (ii) cenário com bootstrap por família (mesmo sorteio nas duas bases);
# (iii) controle de recuperação sem P0: g'_o = ln(A_R21 / A_R19), na RAIS.
import time  # noqa: E402

NBOOT = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--boot=")), "499"))
rng = np.random.default_rng(20261209)
cag = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm"])
cag["per"] = periodo(cag.comp).values
cag = cag[cag.per.isin(["P0", "P1", "P2", "P3", "P4"])]
cag["faixa"] = faixa(cag.idade).astype(str)
CFL = cag.groupby(["cbo2002", "per", "faixa"], observed=True).adm.sum().reset_index()
del cag
linhas2 = []


def delta_R(d2):
    t2 = pf.fepois("y ~ tend | cbo2002 + bloco", data=d2, vcov="iid").tidy()
    return float(t2.loc["tend", "Estimate"])


rec = FL[FL.bloco.isin(["R19", "R21"])].groupby(["cbo2002", "bloco"]).adm.sum().unstack(fill_value=0)
g2 = np.log(rec.R21.where(rec.R21 > 0) / rec.R19.where(rec.R19 > 0)).dropna()
g2 = g2.clip(g2.quantile(0.01), g2.quantile(0.99))
PERC = ["P0", "P1", "P2", "P3", "P4"]

for fx in FAIXAS + ["todas"]:
    # (i) sem R19
    d3 = painel(fx, BLOCOS[:4])
    d3 = d3[d3.grupo.isin([1, 5])].copy()
    d3["tend"] = (d3.grupo == 5) * d3.bloco.str[1:].astype(int).sub(18)
    t3 = pf.fepois("y ~ tend | cbo2002 + bloco", data=d3, vcov={"CRV1": "fam"}).tidy()
    linhas2.append(dict(analise="rais_tendencia_anual_2015_2018", faixa=fx, beta=float(t3.loc["tend", "Estimate"]), ep=float(t3.loc["tend", "Std. Error"])))
    # (ii) bootstrap conjunto por família
    d2 = painel(fx, BLOCOS[:5])
    d2 = d2[d2.grupo.isin([1, 5])].copy()
    d2["tend"] = (d2.grupo == 5) * d2.bloco.str[1:].astype(int).sub(19)
    dc = CFL if fx == "todas" else CFL[CFL.faixa == fx]
    dc = dc[dc.per.isin(["P0", "P4"])].groupby(["cbo2002", "per"]).adm.sum().unstack(fill_value=0)
    dc["grupo"] = dc.index.map(q)
    dc = dc[dc.grupo.isin([1, 5])]
    dc["fam"] = dc.index.str[:4]
    famc = dc.groupby(["fam", "grupo"])[["P0", "P4"]].sum()
    fams = sorted(set(d2.fam) | set(dc.fam))
    g2fam = {f: g for f, g in d2.groupby("fam")}
    t0, res = time.time(), []
    for b in range(NBOOT):
        sorteio = rng.choice(fams, size=len(fams), replace=True)
        cont = pd.Series(sorteio).value_counts()
        tot = famc.reset_index().merge(cont.rename("k"), left_on="fam", right_index=True)
        tot = tot.assign(P0=tot.P0 * tot.k, P4=tot.P4 * tot.k).groupby("grupo")[["P0", "P4"]].sum()
        bb = np.log(tot.loc[5, "P4"] / tot.loc[5, "P0"]) - np.log(tot.loc[1, "P4"] / tot.loc[1, "P0"])
        partes = []
        for i, f in enumerate(sorteio):
            if f in g2fam:
                x = g2fam[f].copy()
                x["cbo2002"] = x.cbo2002 + f"_{i}"
                partes.append(x)
        try:
            dd = delta_R(pd.concat(partes))
            res.append(bb - 4 * dd)
        except Exception:
            continue
    res = np.array(res)
    bP4, dl = float(principal_csv.loc[fx, "beta"]), [x for x in linhas if x["analise"] == "rais_tendencia_anual_2015_2019" and x["faixa"] == fx][0]["beta"]
    linhas2.append(dict(analise="rais_cenario_bootstrap", faixa=fx, beta=bP4 - 4 * dl, ep=float(res.std(ddof=1)),
                        ic95_inf=float(np.percentile(res, 2.5)), ic95_sup=float(np.percentile(res, 97.5)), n_boot=len(res)))
    print(f"  bootstrap {fx}: {len(res)} réplicas em {time.time() - t0:.0f}s; IC [{np.percentile(res, 2.5):+.3f}; {np.percentile(res, 97.5):+.3f}]", flush=True)
    # (iii) recuperação sem P0
    d = CFL if fx == "todas" else CFL[CFL.faixa == fx]
    d = d.groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PERC, fill_value=0).stack().rename("y").reset_index()
    d = d[d.cbo2002.isin(g2.index)]
    d["grupo"] = d.cbo2002.map(q)
    d = d[d.grupo.notna()]
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["grupo"] = d.grupo.astype(int)
    d["fam"] = d.cbo2002.str[:4]
    d["g"] = d.cbo2002.map(g2)
    for modo in ("base", "controle"):
        X = {f"q{g}_{t}": ((d.grupo == g) & (d.per == t)).astype(np.int8) for g in (2, 3, 4, 5) for t in PERC[1:]}
        if modo == "controle":
            X.update({f"x_{t}": d.g * (d.per == t) for t in PERC[1:]})
        dd = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
        tt = pf.fepois(f"y ~ {' + '.join(X)} | cbo2002 + per", data=dd, vcov={"CRV1": "fam"}).tidy()
        linhas2.append(dict(analise=f"rais_recuperacao_sem_P0_{modo}", faixa=fx, beta=float(tt.loc["q5_P4", "Estimate"]), ep=float(tt.loc["q5_P4", "Std. Error"])))

T2 = pd.DataFrame(linhas2)
T2["efeito_pct"] = 100 * (np.exp(T2.beta) - 1)
T2["p"] = 2 * stats.norm.sf(np.abs(T2.beta / T2.ep))
for c in ("ic95_inf", "ic95_sup"):
    if c not in T2:
        T2[c] = np.nan
T2["ic95_inf"] = T2.ic95_inf.fillna(T2.beta - 1.96 * T2.ep)
T2["ic95_sup"] = T2.ic95_sup.fillna(T2.beta + 1.96 * T2.ep)
T2["p_holm"] = holm_por_familia(T2)
T2.to_csv(OUT / "testes_rais_janela_v34.csv", index=False)
print(T2[["analise", "faixa", "beta", "ep", "ic95_inf", "ic95_sup", "p_holm"]].round(4).to_string())
