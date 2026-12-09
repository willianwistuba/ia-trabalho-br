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
