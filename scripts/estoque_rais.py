"""Estoques de vínculos formais ativos em 31/12 (RAIS) por CBO x idade e por cortes.

Lê os Parquet rais_<ano>_*.parquet de um diretório e grava em data/processed/painel/:
  rais_cbo_idade.parquet  ano x CBO x idade com vínculos ativos e remuneração de dezembro
  rais_cortes.parquet     ano x CBO x faixa x dimensão (sexo, instrução, região, seção CNAE, porte)
Os arquivos de saída são acumulativos: anos já presentes são substituídos.

Uso: python scripts/estoque_rais.py dados_rais
"""
import sys
from pathlib import Path

import duckdb

R = Path(__file__).resolve().parents[1]
src = Path(sys.argv[1])
out = R / "data/processed/painel"
out.mkdir(parents=True, exist_ok=True)
con = duckdb.connect()

# seção CNAE a partir da divisão (2 primeiros dígitos da subclasse)
SECAO = """CASE
 WHEN d BETWEEN 1 AND 3 THEN 'A' WHEN d BETWEEN 5 AND 9 THEN 'B' WHEN d BETWEEN 10 AND 33 THEN 'C'
 WHEN d = 35 THEN 'D' WHEN d BETWEEN 36 AND 39 THEN 'E' WHEN d BETWEEN 41 AND 43 THEN 'F'
 WHEN d BETWEEN 45 AND 47 THEN 'G' WHEN d BETWEEN 49 AND 53 THEN 'H' WHEN d BETWEEN 55 AND 56 THEN 'I'
 WHEN d BETWEEN 58 AND 63 THEN 'J' WHEN d BETWEEN 64 AND 66 THEN 'K' WHEN d = 68 THEN 'L'
 WHEN d BETWEEN 69 AND 75 THEN 'M' WHEN d BETWEEN 77 AND 82 THEN 'N' WHEN d = 84 THEN 'O'
 WHEN d = 85 THEN 'P' WHEN d BETWEEN 86 AND 88 THEN 'Q' WHEN d BETWEEN 90 AND 93 THEN 'R'
 WHEN d BETWEEN 94 AND 96 THEN 'S' WHEN d = 97 THEN 'T' WHEN d = 99 THEN 'U' END"""

con.execute(f"""
CREATE VIEW v AS
SELECT CAST(regexp_extract(filename, 'rais_(\\d{{4}})_', 1) AS INT) AS ano, cbo2002,
       LEAST(GREATEST(idade, 14), 80) AS idade, sexo, escolaridade, municipio,
       TRY_CAST(substr(cnae_subclasse, 1, 2) AS INT) AS d, tamanho_estab, remun_dezembro_nom, tipo_vinculo
FROM read_parquet('{src}/rais_*_*.parquet', filename = true)
WHERE vinculo_ativo_3112 = 1 AND idade IS NOT NULL
""")
anos = [r[0] for r in con.execute("SELECT DISTINCT ano FROM v ORDER BY 1").fetchall()]

con.execute(f"""CREATE TABLE a AS SELECT ano, cbo2002, idade::SMALLINT AS idade, COUNT(*) AS vinc,
  SUM(CASE WHEN remun_dezembro_nom > 0 THEN remun_dezembro_nom END) AS soma_rem,
  COUNT(CASE WHEN remun_dezembro_nom > 0 THEN 1 END) AS n_rem,
  COUNT(CASE WHEN tipo_vinculo IN (30, 31, 35) THEN 1 END) AS vinc_estatutario,
  COUNT(CASE WHEN tipo_vinculo IN (10, 15, 20, 25, 50, 55, 60, 65, 70, 75, 90, 95, 96, 97) THEN 1 END) AS vinc_clt
  FROM v GROUP BY ALL""")

faixa = """CASE WHEN idade < 18 THEN '14-17' WHEN idade <= 21 THEN '18-21' WHEN idade <= 25 THEN '22-25'
 WHEN idade <= 30 THEN '26-30' WHEN idade <= 34 THEN '31-34' WHEN idade <= 40 THEN '35-40'
 WHEN idade <= 49 THEN '41-49' ELSE '50+' END"""
dims = {
    "sexo": "CAST(sexo AS VARCHAR)",
    "instrucao": """CASE WHEN escolaridade <= 6 THEN 'fund_incompleto_ou_menos' WHEN escolaridade IN (7, 8) THEN 'medio_incompleto'
                    WHEN escolaridade IN (9, 10) THEN 'medio_ou_sup_incompleto' WHEN escolaridade >= 11 THEN 'superior_ou_mais' ELSE 'ign' END""",
    "regiao": "CAST(municipio // 100000 AS VARCHAR)",
    "secao": SECAO,
    "porte": "CAST(tamanho_estab AS VARCHAR)",
}
partes = [f"SELECT ano, cbo2002, {faixa} AS faixa, '{k}' AS dim, {e} AS valor, COUNT(*) AS vinc FROM v GROUP BY ALL" for k, e in dims.items()]
con.execute(f"CREATE TABLE c AS {' UNION ALL '.join(partes)}")

for nome, tab in (("rais_cbo_idade", "a"), ("rais_cortes", "c")):
    f = out / f"{nome}.parquet"
    if f.exists():
        con.execute(f"INSERT INTO {tab} SELECT * FROM '{f}' WHERE ano NOT IN ({','.join(map(str, anos))})")
    con.execute(f"COPY (SELECT * FROM {tab} ORDER BY ano) TO '{f}' (FORMAT parquet, COMPRESSION zstd)")
for ano, n in con.execute("SELECT ano, SUM(vinc) FROM a GROUP BY 1 ORDER BY 1").fetchall():
    print(f"RAIS {ano}: {n:,} vínculos ativos em 31/12".replace(",", "."))
