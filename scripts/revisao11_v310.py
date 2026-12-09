"""Emenda 3.10 (exploratória): respostas à décima primeira (Claude Opus 5.5) e à décima segunda (GPT 6.2) rodadas.

mensal   : A  série mensal pela razão dos totais, três referências, bootstrap de famílias
quebra   : B  excesso da RAIS sobre o saldo do CAGED por quintil e porte, 2022 a 2025
estoques : C  quatro medidas de estoque lado a lado
reposicao: D  admissões = desligamentos + saldo, Q1 e Q5, P0 e P4
familias : E  cinco maiores famílias de cada grupo, com trajetórias absolutas

Uso: python scripts/revisao11_v310.py --so mensal,quebra,estoques,reposicao,familias
Saídas em resultados_v31/revisao11_*.csv/json
"""
import argparse
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comum import faixa, periodo  # noqa: E402
from v31_base import P, R, principal  # noqa: E402

OUT = R / "resultados_v31"
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="mensal,quebra,estoques,reposicao,familias")
ap.add_argument("--reps", type=int, default=1999)
A = ap.parse_args()
ET = A.so.split(",")
duckdb.sql("SET enable_progress_bar=false")
q, LIM, W, E = principal()
RNG = np.random.default_rng(20261209)
PER = ["P0", "P1", "P2", "P3", "P4"]

C = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm", "desl"])
C["per"] = periodo(C.comp).values
C["faixa"] = faixa(C.idade).astype(str)
C["g"] = C.cbo2002.map(q)
C = C[C.g.isin([1, 5])]
C["fam"] = C.cbo2002.str[:4]

# ---------------------------------------------------------------- A. mensal
REFS = {"nov20_out21": (202011, 202110), "nov22_out23": (202211, 202310), "nov23_out24": (202311, 202410)}


def stats(s):
    """s: série por mês (índice comp), já referida; centra em P0 e calcula as estatísticas fixadas."""
    s = s - s[(s.index >= 202111) & (s.index <= 202210)].mean()
    a = s[(s.index >= 202201) & (s.index <= 202206)].mean()
    b = s[(s.index >= 202207) & (s.index <= 202210)].mean()
    c = s[(s.index >= 202211) & (s.index <= 202301)].mean()
    jan = s[(s.index >= 202111) & (s.index <= 202312)]
    v = jan.values
    ssr = {k: ((v[:k] - v[:k].mean()) ** 2).sum() + ((v[k:] - v[k:].mean()) ** 2).sum() for k in range(3, len(v) - 3)}
    kb = min(ssr, key=ssr.get)
    return dict(A=a, B=b, C=c, B_menos_A=b - a, fracao=(b - a) / (c - a) if c != a else np.nan, quebra=int(jan.index[kb])), s


def serie(T5, T1, meses, ref):
    lr = np.log(T5 / T1)
    s = pd.Series(lr, index=meses)
    moy = pd.Series(meses % 100, index=meses)
    r0, r1 = REFS[ref]
    base = s[(s.index >= r0) & (s.index <= r1)]
    base.index = base.index % 100
    return s - moy.map(base)


if "mensal" in ET:
    linhas, resumo = [], {}
    for fx in ("todas", "22-25"):
        d = C if fx == "todas" else C[C.faixa == fx]
        oc = d.groupby(["cbo2002", "comp"]).adm.sum().clip(lower=0).reset_index()
        oc["g"] = oc.cbo2002.map(q)
        oc["fam"] = oc.cbo2002.str[:4]
        fm = oc.groupby(["fam", "g", "comp"]).adm.sum().unstack("comp", fill_value=0)
        meses = np.array(sorted(oc.comp.unique()))
        fm = fm.reindex(columns=meses, fill_value=0)
        fams = sorted(fm.index.get_level_values(0).unique())
        M5 = fm.xs(5, level="g").reindex(fams, fill_value=0).values
        M1 = fm.xs(1, level="g").reindex(fams, fill_value=0).values
        for ref in REFS:
            est, s = stats(serie(M5.sum(0), M1.sum(0), meses, ref).loc[202111:])
            for m, v in s.items():
                linhas.append(dict(faixa=fx, ref=ref, comp=m, beta=v))
            bs = []
            for _ in range(A.reps):
                w = RNG.multinomial(len(fams), np.ones(len(fams)) / len(fams))
                bs.append(stats(serie(w @ M5, w @ M1, meses, ref).loc[202111:])[0])
            bs = pd.DataFrame(bs)
            out = {}
            for k in ("A", "B", "C", "B_menos_A", "fracao"):
                out[k] = float(est[k])
                out[k + "_ic"] = [float(np.nanpercentile(bs[k], 2.5)), float(np.nanpercentile(bs[k], 97.5))]
            out["quebra"] = est["quebra"]
            qb = bs.quebra.value_counts(normalize=True)
            out["quebra_dist_top"] = {str(k): float(v) for k, v in qb.head(6).items()}
            out["quebra_antes_nov22_pct"] = float(100 * (bs.quebra < 202211).mean())
            resumo[f"{fx}|{ref}"] = out
            print(fx, ref, json.dumps(out), flush=True)
    pd.DataFrame(linhas).to_csv(OUT / "revisao11_mensal.csv", index=False)
    json.dump(resumo, open(OUT / "revisao11_mensal_resumo.json", "w"), indent=1)
    # conferência da identidade com o PPML da emenda 3.8 (mesma referência)
    old = pd.read_csv(OUT / "revisao9_mensal.csv")
    new = pd.DataFrame(linhas)
    for fx in ("todas", "22-25"):
        o = old[(old.faixa == fx) & (old.comp >= 202111)].set_index("comp").beta
        n = new[(new.faixa == fx) & (new.ref == "nov20_out21")].set_index("comp").beta
        print("diferença máxima PPML x razão dos totais", fx, float((o - n).abs().max()), flush=True)

# ---------------------------------------------------------------- B. quebra da RAIS por porte
GRUPOS = {"ate_49": range(1, 6), "50+": range(6, 11), "250+": range(8, 11)}
if "quebra" in ET:
    r = pd.read_parquet(P / "rais_estoque_porte.parquet")
    r["g"] = r.cbo2002.map(q)
    r = r[r.g.isin([1, 5])]
    cg = duckdb.sql(f"""SELECT cbo2002, comp // 100 AS ano, CAST(valor AS INT) AS porte, SUM(adm) - SUM(desl) AS saldo
                        FROM '{P}/caged_cortes.parquet' WHERE dim = 'porte' AND valor <> '99' GROUP BY ALL""").df()
    cg["g"] = cg.cbo2002.map(q)
    cg = cg[cg.g.isin([1, 5])]
    lin = []
    for nome, faixa_p in GRUPOS.items():
        rr = r[r.porte.isin(faixa_p)].groupby(["ano", "g"]).vinc.sum().unstack("g")
        cc = cg[cg.porte.isin(faixa_p)].groupby(["ano", "g"]).saldo.sum().unstack("g")
        for ano in (2022, 2023, 2024, 2025):
            for g in (1, 5):
                var = rr.loc[ano, g] - rr.loc[ano - 1, g]
                lin.append(dict(porte=nome, ano=ano, q=g, var_rais=float(var), saldo_caged=float(cc.loc[ano, g]),
                                excesso_pct_estoque_ant=float(100 * (var - cc.loc[ano, g]) / rr.loc[ano - 1, g])))
    t = pd.DataFrame(lin)
    t.to_csv(OUT / "revisao11_quebra_porte.csv", index=False)
    print(t.round(2).to_string(), flush=True)
    m = t[t.ano.isin([2022, 2023])].groupby("porte").excesso_pct_estoque_ant.apply(lambda v: v.abs().mean())
    regra = dict(excesso_abs_medio_2022_2023=m.to_dict(), premissa_valida=bool(m["50+"] < 0.5 * m["ate_49"]))
    json.dump(regra, open(OUT / "revisao11_quebra_regra.json", "w"), indent=1)
    print(regra, flush=True)

# ---------------------------------------------------------------- C. quatro medidas de estoque
if "estoques" in ET:
    rs = pd.read_csv(OUT / "revisao9_rais_estoque_porte.csv")
    out = {}
    for fx in ("todas", "22-25"):
        x = rs[(rs.faixa == fx) & (rs.ano == 2025)].set_index("porte").razao_q5_q1_vs_2021_pct
        out[fx] = dict(rais_todos_2021_2025=float(x["todos"]), rais_50mais_2021_2025=float(x["50+"]))
    out["fontes_adicionais"] = "saldo acumulado do CAGED e PNAD: ver testes_e35 (taxas com estoque do período) e pnad_resultados"
    json.dump(out, open(OUT / "revisao11_estoques.json", "w"), indent=1)
    print(out, flush=True)

# ---------------------------------------------------------------- D. reposição e expansão
if "reposicao" in ET:
    lin = []
    for fx in ("todas", "22-25"):
        d = C if fx == "todas" else C[C.faixa == fx]
        a = d[d.per.isin(["P0", "P4"])].groupby(["g", "per"])[["adm", "desl"]].sum()
        for g in (1, 5):
            p0, p4 = a.loc[(g, "P0")], a.loc[(g, "P4")]
            s0, s4 = p0.adm - p0.desl, p4.adm - p4.desl
            dA = p4.adm - p0.adm
            lin.append(dict(faixa=fx, q=g, adm_P0=p0.adm, adm_P4=p4.adm, desl_P0=p0.desl, desl_P4=p4.desl, saldo_P0=s0, saldo_P4=s4,
                            var_adm_pct=100 * dA / p0.adm, contrib_reposicao_pp=100 * (p4.desl - p0.desl) / p0.adm,
                            contrib_expansao_pp=100 * (s4 - s0) / p0.adm))
    t = pd.DataFrame(lin)
    t.to_csv(OUT / "revisao11_reposicao.csv", index=False)
    print(t.round(1).to_string(), flush=True)

# ---------------------------------------------------------------- E. famílias
if "familias" in ET:
    tit = pd.read_csv(R / "data/raw/cbo/familia.csv", sep=";", encoding="latin-1", dtype=str) if (R / "data/raw/cbo/familia.csv").exists() else None
    lin = []
    for fx in ("todas", "22-25"):
        d = C if fx == "todas" else C[C.faixa == fx]
        oc = d[d.per.isin(["P0", "P4"])].groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0)
        oc["g"] = oc.index.map(q)
        oc["fam"] = oc.index.str[:4]
        f = oc.groupby(["g", "fam"])[["P0", "P4"]].sum()
        tot = oc.groupby("g")[["P0", "P4"]].sum()
        for g in (1, 5):
            ff = f.loc[g].sort_values("P0", ascending=False)
            dg = tot.loc[g, "P4"] - tot.loc[g, "P0"]
            for fam, row in ff.head(5).iterrows():
                lin.append(dict(faixa=fx, q=g, familia=fam, exemplo=str(E["titulo"].get(oc[oc.fam == fam].P0.idxmax(), "")),
                                P0=row.P0, P4=row.P4, var_pct=100 * (row.P4 / row.P0 - 1), part_P0_pct=100 * row.P0 / tot.loc[g, "P0"],
                                part_variacao_grupo_pct=100 * (row.P4 - row.P0) / dg))
            resto = ff.iloc[5:].sum()
            lin.append(dict(faixa=fx, q=g, familia="demais", exemplo="", P0=resto.P0, P4=resto.P4, var_pct=100 * (resto.P4 / resto.P0 - 1),
                            part_P0_pct=100 * resto.P0 / tot.loc[g, "P0"], part_variacao_grupo_pct=100 * (resto.P4 - resto.P0) / dg))
    t = pd.DataFrame(lin)
    t.to_csv(OUT / "revisao11_familias.csv", index=False)
    print(t.round(1).to_string(), flush=True)
print("fim", flush=True)
