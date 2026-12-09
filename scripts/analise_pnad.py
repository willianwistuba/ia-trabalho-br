"""PNAD Contínua: ocupados por quintil de exposição à IA e faixa etária, 1º tri/2019 a 3º tri/2026.

Saídas em resultados/pnad_*.csv:
  pnad_series.csv   ocupados por trimestre x quintil x faixa (total, formal, informal), índice 4º tri/2022 = 1
  pnad_ppml.csv     coeficientes do estudo de eventos (quintil x trimestre, base Q1 e 4º tri/2022) por faixa
  pnad_teste.csv    teste principal: média dos 4 últimos trimestres para o quintil 5, por faixa, com Holm
Uso: python scripts/analise_pnad.py [medida]   (medida padrão: oit_media)
"""
import sys

import numpy as np
import pandas as pd
import pyreadr
from scipy import stats

from comum import FAIXAS, periodo_tri, PROC, R, RES, exposicao_isco, faixa, holm, media_pos, ppml_evento, quintis_ponderados

medida = sys.argv[1] if len(sys.argv) > 1 else "oit_media"
p = pd.read_parquet(PROC / "pnad_pessoas.parquet")
p = p[(p.vd4002 == 1) & p.cod.notna()].copy()
p["t"] = p.ano.astype(int).astype(str) + "T" + p.tri.astype(int).astype(str)
p["faixa"] = faixa(p.idade)
# formal = empregado com carteira (01, 03), militar/estatutário (05, 07) ou empregador/conta própria com contribuição
p["formal"] = p.vd4009.isin([1, 3, 5, 7]) | (p.vd4009.isin([8, 9]) & (p.vd4012 == 1))

cod = next(iter(pyreadr.read_r(R / "data/raw/correspondencias/ocupacoesBR/rda/cod_isco08.rda").values()))
cod = cod.drop_duplicates("cod").set_index("cod")["isco08"]
ex = exposicao_isco()[medida]
p["isco08"] = p.cod.map(cod)
p["expo"] = p.isco08.map(ex)

base = p[p.t == "2022T4"].groupby("cod").agg(w=("peso", "sum"), v=("expo", "first"))
q = quintis_ponderados(base.v, base.w)
p["quintil"] = p.cod.map(q)
cob = p.loc[p.quintil.notna(), "peso"].sum() / p.peso.sum()
print(f"ocupados com quintil de exposição: {100 * cob:.1f}%")

# ---------- séries descritivas ----------
linhas = []
for nome, filtro in [("total", slice(None)), ("formal", p.formal), ("informal", ~p.formal)]:
    s = p.loc[filtro].groupby(["t", "quintil", "faixa"], observed=True)["peso"].sum().rename("ocupados").reset_index()
    s["vinculo"] = nome
    linhas.append(s)
ser = pd.concat(linhas)
b = ser[ser.t == "2022T4"].set_index(["vinculo", "quintil", "faixa"])["ocupados"]
ser["indice"] = ser.ocupados / ser.set_index(["vinculo", "quintil", "faixa"]).index.map(b)
ser.to_csv(RES / f"pnad_series_{medida}.csv", index=False)

# ---------- estudo de eventos por faixa ----------
p["per"] = periodo_tri(p.ano, p.tri).values
painel = p[p.quintil.notna() & p.per.notna()].groupby(["cod", "per", "faixa", "quintil"], observed=True)["peso"].sum().rename("y").reset_index()
painel = painel.rename(columns={"per": "t"})  # períodos de 4 trimestres, T4 a T3
painel["fam"] = painel["cod"].str[:3]
tempos_pos = ["P4"]
coefs, testes = [], []
for f in FAIXAS:
    d = painel[painel.faixa == f].copy()
    d["y"] = d.y / 1000  # milhares de pessoas; não altera os coeficientes do PPML
    # completa células sem ocupados (zeros) dentro de cada ocupação observada
    d = d.set_index(["cod", "t"]).y.unstack(fill_value=0).stack().rename("y").reset_index()
    d["quintil"] = d.cod.map(q)
    d["fam"] = d.cod.str[:2]
    out, fit = ppml_evento(d, "y", "cod", "t", "quintil", "P0", "fam")
    out["faixa"] = f
    coefs.append(out)
    est, ep = media_pos(fit, [f"g5_t{t}" for t in tempos_pos])
    pre = ["g5_tPm1"]
    estp, epp = media_pos(fit, pre)
    testes.append(dict(faixa=f, efeito_q5_P4=est, ep=ep, p=2 * stats.norm.sf(abs(est / ep)),
                       pre_q5_Pm1=estp, ep_pre=epp, p_pre=2 * stats.norm.sf(abs(estp / epp)), n_cod=d.cod.nunique()))
    print(f"{f}: q5 P4 = {est:+.3f} (EP {ep:.3f}); pré = {estp:+.3f} (EP {epp:.3f})", flush=True)
pd.concat(coefs).to_csv(RES / f"pnad_ppml_{medida}.csv", index=False)
t = pd.DataFrame(testes)
t["p_holm"] = holm(t.p)
t["ic_inf"], t["ic_sup"] = t.efeito_q5_P4 - 1.96 * t.ep, t.efeito_q5_P4 + 1.96 * t.ep
t.to_csv(RES / f"pnad_teste_{medida}.csv", index=False)
print(t.round(3).to_string(index=False))
