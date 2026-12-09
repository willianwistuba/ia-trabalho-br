"""Rodadas do estudo sobre os fluxos do CAGED e o estoque da RAIS: principal, medidas alternativas,
robustez, automação x complementação e cortes (sexo, instrução, região, setor, porte, aprendiz, intermitente).

Uso: python scripts/rodadas.py [ano_peso]
Saídas: resultados/rodadas_testes.csv (um teste principal por linha) e resultados/rodadas_coefs.csv
"""
import sys
import warnings

import numpy as np
import pandas as pd
from scipy import stats

from comum import FAIXAS, PROC, RES, exposicao_cbo, faixa, holm, media_pos, periodo, ppml_evento, quintis_ponderados

warnings.filterwarnings("ignore")
P = PROC / "painel"
rais = pd.read_parquet(P / "rais_cbo_idade.parquet")
ANO_PESO = int(sys.argv[1]) if len(sys.argv) > 1 else 2022
w = rais[rais.ano == ANO_PESO].groupby("cbo2002")["vinc"].sum()
EXP = exposicao_cbo()
TI = ("2124", "2123", "2122", "2121", "3171", "3172", "1425")

# ---------------- grupos ----------------
def grupos_quintil(medida, excluir=None):
    v = EXP[medida].reindex(w.index)
    if excluir is not None:
        v = v[~v.index.isin(excluir)]
    return quintis_ponderados(v, w.reindex(v.index))


def grupos_automacao():
    """1 = uso no AEI abaixo da mediana (ponderada pelo emprego); 2 = uso acima e automação no tercil
    superior; 3 = uso acima e complementação no tercil superior; 4 = uso acima, demais."""
    e = EXP.reindex(w.index)
    ww = w.reindex(e.index)
    ok = e.aei_uso.notna() & e.aei_automacao.notna()
    def qtl(s, q):
        o = s[ok].sort_values(); c = ww[o.index].cumsum() / ww[o.index].sum()
        return o[c >= q].iloc[0]
    alto = ok & (e.aei_uso > qtl(e.aei_uso, 0.5))
    g = pd.Series(np.where(ok, 1, np.nan), index=e.index)
    g[alto] = 4
    a_cut = e.aei_automacao[alto].quantile(2 / 3)
    c_cut = e.aei_complementacao[alto].quantile(2 / 3)
    g[alto & (e.aei_automacao >= a_cut)] = 2
    g[alto & (e.aei_complementacao >= c_cut) & (g != 2)] = 3
    return g


# ---------------- dados ----------------
c = pd.read_parquet(P / "caged_cbo_idade.parquet")
c["per"] = periodo(c.comp).values
c = c[c.per.notna()]
c["faixa"] = faixa(c.idade)
cc = c.groupby(["cbo2002", "per", "faixa"], observed=True)[["adm", "desl"]].sum().reset_index()

import duckdb

PER_SQL = """CASE WHEN comp >= 202011 THEN 'P' || replace(CAST((comp // 100) - 2022 + CAST(comp % 100 >= 11 AS INT) AS VARCHAR), '-', 'm') END"""
cortes = duckdb.sql(f"""
  SELECT dim, valor, cbo2002, {PER_SQL} AS per, faixa, SUM(adm) AS adm, SUM(desl) AS desl
  FROM '{P}/caged_cortes.parquet' WHERE comp >= 202011 AND dim <> 'tipo_desl'
  GROUP BY ALL""").df()

rs = rais.copy()
rs["faixa"] = faixa(rs.idade)
rs["per"] = "A" + rs.ano.astype(str)  # estoque em 31/12 de cada ano; base A2022
rs = rs.groupby(["cbo2002", "per", "faixa"], observed=True)["vinc"].sum().rename("estoque").reset_index()

testes, coefs = [], []


def rodar(nome, df, y, grupos, faixas, ref, pos, pre, extra=None):
    for f in faixas:
        d = df if f == "todas" else df[df.faixa == f]
        d = d.groupby(["cbo2002", "per"])[y].sum().unstack(fill_value=0).stack().rename("y").reset_index()
        d["y"] = d.y.clip(lower=0)
        d["grupo"] = d.cbo2002.map(grupos)
        d = d[d.grupo.notna()]
        d["fam"] = d.cbo2002.str[:4]
        if d.y.sum() < 2000 or d.grupo.nunique() < 2:
            continue
        try:
            out, fit = ppml_evento(d, "y", "cbo2002", "per", "grupo", ref, "fam")
        except Exception as e:  # registra e segue
            print(f"  falhou {nome} {y} {f}: {e}"); continue
        out = out.assign(rodada=nome, resultado=y, faixa=f, **(extra or {}))
        coefs.append(out)
        for g in sorted(out.grupo.unique()):
            est, ep = media_pos(fit, [f"g{g}_t{pos}"])
            if pre:
                estp, epp = media_pos(fit, [f"g{g}_t{pre}"])
            else:
                estp = epp = np.nan
            testes.append(dict(rodada=nome, resultado=y, faixa=f, grupo=g, efeito=est, ep=ep,
                               p=2 * stats.norm.sf(abs(est / ep)) if ep > 0 else np.nan,
                               pre=estp, ep_pre=epp, n_cbo=d.cbo2002.nunique(), eventos_base=float(d.loc[d.per == ref, "y"].sum()),
                               **(extra or {})))
    print(f"ok {nome} {y}", flush=True)


q_oit = grupos_quintil("oit_media")
# 1. principal (fluxos e estoque) por faixa
for y in ("adm", "desl"):
    rodar("principal_oit", cc, y, q_oit, FAIXAS + ["todas"], "P0", "P4", "Pm1")
anos = sorted(rs.per.unique())
if "A2022" in anos:
    ult = anos[-1]
    rodar("estoque_rais_oit", rs, "estoque", q_oit, FAIXAS + ["todas"], "A2022", ult, "A2020" if "A2020" in anos else None)
# 2. medidas alternativas
for m in ("eloundou_beta", "aei_uso", "aei_exposicao_observada"):
    rodar(f"medida_{m}", cc, "adm", grupos_quintil(m), FAIXAS, "P0", "P4", "Pm1")
# 3. sem TI
rodar("sem_ti", cc, "adm", grupos_quintil("oit_media", excluir=[k for k in w.index if k.startswith(TI)]), FAIXAS, "P0", "P4", "Pm1")
# 4. sem correspondência agregada (só ISCO-08 de 4 dígitos)
cw = pd.read_csv(PROC / "cbo2002_isco08.csv", dtype=str).set_index("cbo2002")
agreg = cw.index[~cw.nivel_cbo.eq("ocupacao")]
rodar("so_correspondencia_exata", cc, "adm", grupos_quintil("oit_media", excluir=agreg), FAIXAS, "P0", "P4", "Pm1")
# 5. automação x complementação
ga = grupos_automacao()
for y in ("adm", "desl"):
    rodar("automacao_complementacao", cc, y, ga, FAIXAS + ["todas"], "P0", "P4", "Pm1")
if "A2022" in anos:
    rodar("automacao_complementacao_estoque", rs, "estoque", ga, FAIXAS + ["todas"], "A2022", anos[-1], None)
# 6. cortes do CAGED (admissões), faixas jovens e todas
for (dim, valor), d in cortes.groupby(["dim", "valor"]):
    if dim == "tipo_desl" or d.adm.sum() < 50000:
        continue
    rodar(f"corte_{dim}", d, "adm", q_oit, ["18-21", "22-25", "26-30", "todas"], "P0", "P4", "Pm1", extra={"valor": valor})

T = pd.DataFrame(testes)
T["ic_inf"], T["ic_sup"] = T.efeito - 1.96 * T.ep, T.efeito + 1.96 * T.ep
T["p_holm"] = T.groupby(["rodada", "resultado", "grupo"])["p"].transform(lambda s: pd.Series(holm(s.fillna(1).values), index=s.index))
T.to_csv(RES / "rodadas_testes.csv", index=False)
pd.concat(coefs).to_csv(RES / "rodadas_coefs.csv", index=False)
print(f"{len(T)} testes gravados")
