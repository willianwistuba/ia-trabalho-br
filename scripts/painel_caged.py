"""Constrói os painéis mensais de fluxos do Novo CAGED a partir dos Parquet das releases.

Regra de contagem (a mesma do MTE): cada movimentação entra pela competência em que ocorreu
(competencia_mov); MOV e FOR somam, EXC subtrai. Admissão = saldo +1; desligamento = saldo -1.

Saídas (data/processed/painel/):
  caged_cbo_idade.parquet  competência x CBO 2002 x idade (anos) com admissões, desligamentos e
                            soma e contagem de salários mensais válidos das admissões
  caged_cortes.parquet      competência x CBO x faixa etária x dimensão (sexo, instrução, região,
                            seção CNAE, porte, tipo de desligamento) em formato longo

Uso: python scripts/painel_caged.py dados_caged
"""
import sys
from pathlib import Path

import duckdb

R = Path(__file__).resolve().parents[1]
src = Path(sys.argv[1] if len(sys.argv) > 1 else R / "dados_caged")
out = R / "data/processed/painel"
out.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()
con.execute("PRAGMA threads=8")
con.execute(f"""
CREATE VIEW mov AS
SELECT *, CASE WHEN arquivo = 'EXC' THEN -1 ELSE 1 END AS peso
FROM read_parquet('{src}/caged_*_*.parquet', union_by_name = true)
WHERE competencia_mov BETWEEN 202001 AND 209912
""")

con.execute(f"""
COPY (
  SELECT competencia_mov AS comp, cbo2002,
         LEAST(GREATEST(idade, 14), 80)::SMALLINT AS idade,
         SUM(peso * (saldo = 1)::INT)  AS adm,
         SUM(peso * (saldo = -1)::INT) AS desl,
         SUM(CASE WHEN saldo = 1 AND unidade_salario = 5 AND salario BETWEEN 100 AND 200000
                  THEN peso * salario END) AS soma_sal_adm,
         SUM(CASE WHEN saldo = 1 AND unidade_salario = 5 AND salario BETWEEN 100 AND 200000
                  THEN peso END) AS n_sal_adm
  FROM mov
  WHERE idade IS NOT NULL AND cbo2002 IS NOT NULL
  GROUP BY ALL
) TO '{out}/caged_cbo_idade.parquet' (FORMAT parquet, COMPRESSION zstd)
""")

# versão de "primeira divulgação": só declarações no prazo (MOV), mesma maturação para todos os meses
con.execute(f"""
COPY (
  SELECT competencia_mov AS comp, cbo2002, LEAST(GREATEST(idade, 14), 80)::SMALLINT AS idade,
         SUM((saldo = 1)::INT) AS adm, SUM((saldo = -1)::INT) AS desl
  FROM mov WHERE arquivo = 'MOV' AND idade IS NOT NULL AND cbo2002 IS NOT NULL
  GROUP BY ALL
) TO '{out}/caged_cbo_idade_mov.parquet' (FORMAT parquet, COMPRESSION zstd)
""")

faixa = """CASE WHEN idade < 18 THEN '14-17' WHEN idade <= 21 THEN '18-21' WHEN idade <= 25 THEN '22-25'
                WHEN idade <= 30 THEN '26-30' WHEN idade <= 34 THEN '31-34' WHEN idade <= 40 THEN '35-40'
                WHEN idade <= 49 THEN '41-49' ELSE '50+' END"""
dims = {
    "sexo": "CAST(sexo AS VARCHAR)",
    "instrucao": """CASE WHEN grau_instrucao <= 6 THEN 'fund_incompleto_ou_menos'
                         WHEN grau_instrucao IN (7, 8) THEN 'medio_incompleto'
                         WHEN grau_instrucao IN (9, 10) THEN 'medio_ou_sup_incompleto'
                         WHEN grau_instrucao >= 11 AND grau_instrucao < 80 THEN 'superior_ou_mais' ELSE 'ign' END""",
    "regiao": "CAST(regiao AS VARCHAR)",
    "secao": "secao",
    "porte": "CAST(tam_estab_jan AS VARCHAR)",
    "aprendiz": "CAST(ind_aprendiz AS VARCHAR)",
    "intermitente": "CAST(ind_intermitente AS VARCHAR)",
}
partes = [
    f"""SELECT competencia_mov AS comp, cbo2002, {faixa} AS faixa, '{d}' AS dim, {expr} AS valor,
               SUM(peso * (saldo = 1)::INT) AS adm, SUM(peso * (saldo = -1)::INT) AS desl
        FROM mov WHERE idade IS NOT NULL AND cbo2002 IS NOT NULL GROUP BY ALL"""
    for d, expr in dims.items()
]
# tipo de desligamento (31 sem justa causa, 32 justa causa, 40 a pedido, 43 término contrato prazo, 90 acordo etc.)
partes.append(f"""SELECT competencia_mov AS comp, cbo2002, {faixa} AS faixa, 'tipo_desl' AS dim,
                         CAST(tipo_movimentacao AS VARCHAR) AS valor, 0 AS adm, SUM(peso) AS desl
                  FROM mov WHERE saldo = -1 AND idade IS NOT NULL AND cbo2002 IS NOT NULL GROUP BY ALL""")
con.execute(f"COPY ({' UNION ALL '.join(partes)}) TO '{out}/caged_cortes.parquet' (FORMAT parquet, COMPRESSION zstd)")

for f in ("caged_cbo_idade", "caged_cortes"):
    n, a, d = con.execute(f"SELECT COUNT(*), SUM(adm), SUM(desl) FROM '{out}/{f}.parquet'").fetchone()
    print(f"{f}: {n:,} linhas; admissões {a:,}; desligamentos {d:,}".replace(",", "."))
