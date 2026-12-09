"""Novo CAGED: admissões e desligamentos por quintil de exposição à IA e faixa etária.

Períodos de 12 meses, de novembro a outubro (elimina a sazonalidade):
  Pm1 = nov/2020-out/2021, P0 = nov/2021-out/2022 (base, último ano antes do ChatGPT),
  P1 = nov/2022-out/2023, P2, P3, P4 = nov/2025-out/2026.
Modelo por faixa: PPML com efeitos fixos de CBO e período, interações quintil x período,
erros agrupados por família CBO (4 dígitos).

Uso: python scripts/analise_caged.py [medida] [ano_peso]
Saídas: resultados/caged_{series,ppml,teste}_<medida>.csv
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

from comum import FAIXAS, periodo, PROC, RES, exposicao_cbo, faixa, holm, media_pos, ppml_evento, quintis_ponderados

medida = sys.argv[1] if len(sys.argv) > 1 else "oit_media"
P = PROC / "painel"
rais = pd.read_parquet(P / "rais_cbo_idade.parquet")
ano_peso = int(sys.argv[2]) if len(sys.argv) > 2 else min(2022, rais.ano.max())
print(f"pesos dos quintis: RAIS {ano_peso}" + ("" if ano_peso == 2022 else "  (PROVISÓRIO: o plano usa 2022)"))

w = rais[rais.ano == ano_peso].groupby("cbo2002")["vinc"].sum()
ex = exposicao_cbo()[medida]
q = quintis_ponderados(ex.reindex(w.index), w)
print(f"vínculos com quintil: {100 * w[q.notna()].sum() / w.sum():.1f}%")
print("participação de cada quintil:", (w.groupby(q).sum() / w[q.notna()].sum()).round(3).to_dict())

c = pd.read_parquet(P / "caged_cbo_idade.parquet")
c["faixa"] = faixa(c.idade)
c["quintil"] = c.cbo2002.map(q)
c = c[c.quintil.notna()]
c["trim"] = periodo(c.comp).values  # corrigido em 09/12/2026: sem .values a série desalinhava os períodos (erro das estimativas exploratórias da versão 1)
g = c[c.trim.notna()].groupby(["cbo2002", "trim", "faixa", "quintil"], observed=True)[["adm", "desl"]].sum().reset_index()

# ---------- séries descritivas: somas móveis de 12 meses, índice nov/2022 = 1 ----------
m = c.groupby(["comp", "quintil", "faixa"], observed=True)[["adm", "desl"]].sum().reset_index().sort_values("comp")
m[["adm12", "desl12"]] = m.groupby(["quintil", "faixa"], observed=True)[["adm", "desl"]].transform(lambda s: s.rolling(12).sum())
b = m[m.comp == 202211].set_index(["quintil", "faixa"])[["adm12", "desl12"]]
idx = m.set_index(["quintil", "faixa"]).index
m["adm_idx"] = m.adm12.values / b.adm12.reindex(idx).values
m["desl_idx"] = m.desl12.values / b.desl12.reindex(idx).values
m.to_csv(RES / f"caged_series_{medida}.csv", index=False)

# ---------- estudo de eventos ----------
pos = ["P4"]
coefs, testes = [], []
for y in ("adm", "desl"):
    for f in FAIXAS:
        d = g[g.faixa == f].set_index(["cbo2002", "trim"])[y].unstack(fill_value=0).stack().rename("y").reset_index()
        d["y"] = d.y.clip(lower=0)
        d["quintil"] = d.cbo2002.map(q)
        d["fam"] = d.cbo2002.str[:4]
        out, fit = ppml_evento(d, "y", "cbo2002", "trim", "quintil", "P0", "fam")
        out["faixa"], out["fluxo"] = f, y
        coefs.append(out)
        est, ep = media_pos(fit, [f"g5_t{t}" for t in pos])
        pre = ["g5_tPm1"]
        estp, epp = media_pos(fit, pre)
        testes.append(dict(fluxo=y, faixa=f, efeito_q5_P4=est, ep=ep, p=2 * stats.norm.sf(abs(est / ep)),
                           pre_q5=estp, ep_pre=epp, p_pre=2 * stats.norm.sf(abs(estp / epp)), n_cbo=d.cbo2002.nunique(),
                           eventos_base=int(d.loc[d.trim == "P0", "y"].sum())))
        print(f"{y} {f}: q5 = {est:+.3f} (EP {ep:.3f}); pré = {estp:+.3f} (EP {epp:.3f})", flush=True)
pd.concat(coefs).to_csv(RES / f"caged_ppml_{medida}.csv", index=False)
t = pd.DataFrame(testes)
t["p_holm"] = t.groupby("fluxo")["p"].transform(lambda s: pd.Series(holm(s.values), index=s.index))
t["ic_inf"], t["ic_sup"] = t.efeito_q5_P4 - 1.96 * t.ep, t.efeito_q5_P4 + 1.96 * t.ep
t.to_csv(RES / f"caged_teste_{medida}.csv", index=False)
print(t.drop(columns=["n_cbo"]).round(3).to_string(index=False))
