"""Testes diretos de diferença entre cortes (análise exploratória, posterior ao congelamento).

Pergunta: a divergência Q5 x Q1 (P0 a P4, todas as idades) é diferente entre duas categorias de um corte?
Especificação (tripla diferença em PPML): somente ocupações de Q1 e Q5; somente P0 e P4; unidade
ocupação x categoria; efeitos fixos de ocupação x categoria, ocupação x período e categoria x período.
Coeficiente: 1{Q5} x 1{categoria B} x 1{P4}. Leitura: razão entre a divergência na categoria B e na A.
O efeito fixo de ocupação x período faz a comparação dentro da ocupação; por isso o coeficiente
não reproduz a diferença entre as divergências agregadas, que é gravada à parte (dif_agregada).
Erros agrupados por família da CBO. Holm sobre o conjunto dos contrastes desta rotina.

Saída: resultados_v31/testes_heterogeneidade_direta.csv
"""
import sys
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from comum import holm  # noqa: E402
from v31_base import P, R, principal  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
q, _, _, _ = principal()
Q = q[q.isin([1, 5])]
duckdb.register("quint", pd.DataFrame({"cbo2002": Q.index, "grupo": Q.values.astype(int)}))

PER = """CASE WHEN comp BETWEEN 202111 AND 202210 THEN 'P0' WHEN comp BETWEEN 202511 AND 202610 THEN 'P4' END"""

# (rótulo, dimensão, arquivo, categoria A [referência], categoria B)
CONTRASTES = [
    ("Mulheres vs. homens", "sexo", "caged_cortes", ["1"], ["3"]),
    ("1.000 ou mais vs. 1 a 9 empregados", "porte", "caged_cortes", ["2", "3"], ["10"]),
    ("500 ou mais vs. 1 a 9 empregados", "porte", "caged_cortes", ["2", "3"], ["9", "10"]),
    ("Superior completo vs. médio", "instrucao", "caged_instrucao", ["medio"], ["superior_completo_ou_mais"]),
    ("Superior completo vs. até fundamental", "instrucao", "caged_instrucao", ["ate_fundamental"], ["superior_completo_ou_mais"]),
    ("Sudeste vs. demais regiões", "regiao", "caged_cortes", ["1", "2", "4", "5"], ["3"]),
]


def lista(v):
    return ",".join(f"'{x}'" for x in v)


linhas = []
for rot, dim, arq, a, b in CONTRASTES:
    d = duckdb.sql(f"""
        SELECT c.cbo2002, CASE WHEN valor IN ({lista(b)}) THEN 'B' ELSE 'A' END AS cat, {PER} AS per,
               SUM(adm) AS y, ANY_VALUE(q.grupo) AS grupo
        FROM '{P}/{arq}.parquet' c JOIN quint q ON q.cbo2002 = c.cbo2002
        WHERE dim = '{dim}' AND valor IN ({lista(a + b)})
          AND (comp BETWEEN 202111 AND 202210 OR comp BETWEEN 202511 AND 202610)
        GROUP BY ALL""").df()
    d["y"] = d.y.clip(lower=0)
    # painel balanceado: zeros verdadeiros nas células ocupação x categoria x período
    full = pd.MultiIndex.from_product([d.cbo2002.unique(), ["A", "B"], ["P0", "P4"]], names=["cbo2002", "cat", "per"])
    d = d.set_index(["cbo2002", "cat", "per"]).y.reindex(full, fill_value=0).rename("y").reset_index()
    d["grupo"] = d.cbo2002.map(Q).astype(int)
    d = d[d.groupby(["cbo2002", "cat"]).y.transform("sum") > 0]
    d = d[d.groupby("cbo2002").cat.transform("nunique") == 2]
    d["u"] = d.cbo2002 + "_" + d.cat
    d["op"] = d.cbo2002 + "_" + d.per
    d["cp"] = d.cat + "_" + d.per
    d["fam"] = d.cbo2002.str[:4]
    d["tr"] = ((d.grupo == 5) & (d.cat == "B") & (d.per == "P4")).astype(float)
    fit = pf.fepois("y ~ tr | u + op + cp", data=d, vcov={"CRV1": "fam"})
    bb, ep = float(fit.coef()["tr"]), float(fit.se()["tr"])
    # diferença agregada (divergência de B menos a de A, nos totais): referência descritiva. Não coincide com o
    # coeficiente, que compara as categorias dentro da mesma ocupação (efeito fixo de ocupação x período).
    s = d.groupby(["cat", "grupo", "per"]).y.sum()
    div = lambda c: np.log(s[(c, 5, "P4")] / s[(c, 5, "P0")]) - np.log(s[(c, 1, "P4")] / s[(c, 1, "P0")])
    linhas.append(dict(contraste=rot, dimensao=dim, beta=bb, ep=ep, efeito_pct=100 * (np.exp(bb) - 1),
                       ic95_inf=100 * (np.exp(bb - 1.96 * ep) - 1), ic95_sup=100 * (np.exp(bb + 1.96 * ep) - 1),
                       p=2 * stats.norm.sf(abs(bb / ep)), div_a=div("A"), div_b=div("B"),
                       dif_agregada=div("B") - div("A"), n_ocup=d.cbo2002.nunique(), n_fam=d.fam.nunique()))
    print(f"{rot}: {bb:+.4f} ({ep:.4f})  agregada {div('B') - div('A'):+.4f}", flush=True)

T = pd.DataFrame(linhas)
T["p_holm"] = holm(T.p.values)
T.to_csv(OUT / "testes_heterogeneidade_direta.csv", index=False)
print(T[["contraste", "efeito_pct", "ic95_inf", "ic95_sup", "p", "p_holm"]].round(4).to_string())
