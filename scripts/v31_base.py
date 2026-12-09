"""Protocolo v3.1: construção dos grupos de exposição e dos cenários de sensibilidade.

Regras (protocolo v3.1, seções 4 e 5):
  * universo de pesos: vínculos celetistas ativos em 31/12/2021 (RAIS);
  * quintis da nota média da OIT ponderados pelo emprego, por blocos de nota igual;
    quintil = min(floor(5 m) + 1, 5), com m = ponto médio acumulado do bloco;
  * cenários de correspondência mantêm os LIMIARES de nota da análise principal;
  * cenários que mudam a medida ou os pesos recalculam os quintis.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
PROC = R / "data/processed"
P = PROC / "painel"
RAW = R / "data/raw"


def pesos(ano=2021, coluna="vinc_clt"):
    r = pd.read_parquet(P / "rais_cbo_idade.parquet")
    return r[r.ano == ano].groupby("cbo2002")[coluna].sum()


def exposicao():
    return pd.read_csv(PROC / "exposicao_cbo2002.csv", dtype={"cbo2002": str, "isco08": str}).set_index("cbo2002")


def quintis_blocos(nota: pd.Series, w: pd.Series):
    """Devolve (quintil por ocupação, limiares) pela regra do ponto médio por bloco de nota igual."""
    d = pd.DataFrame({"v": nota, "w": w.reindex(nota.index)}).dropna()
    d = d[d.w > 0]
    bloco = d.groupby("v")["w"].sum().sort_index()
    acum = bloco.cumsum() / bloco.sum()
    meio = acum - bloco / bloco.sum() / 2
    qb = np.minimum(np.floor(5 * meio.values).astype(int) + 1, 5)
    qv = pd.Series(qb, index=bloco.index)
    q = d["v"].map(qv).reindex(nota.index)
    lim = {int(k): [float(bloco.index[qb == k].min()), float(bloco.index[qb == k].max())] for k in range(1, 6)}
    return q, lim


def quintil_por_limiar(nota: pd.Series, lim: dict):
    """Aplica limiares fixos (cenários de correspondência e PNAD): cada nota vai ao quintil cujo intervalo
    a contém; notas entre intervalos vão ao quintil de cima (mesma convenção da fronteira)."""
    cortes = [lim[k][0] for k in range(2, 6)]  # menor nota de cada quintil 2..5
    v = nota.values.astype(float)
    q = np.where(np.isnan(v), np.nan, 1 + np.searchsorted(np.array(cortes), v, side="right"))
    return pd.Series(q, index=nota.index)


def nota_com_cbo_isco(cbo_isco: pd.Series, medida="oit_media"):
    """Recalcula a nota de cada CBO a partir de uma correspondência CBO->ISCO-08 alternativa."""
    isco = pd.read_csv(PROC / "exposicao_isco08.csv", dtype={"isco08": str}).set_index("isco08")
    oit = pd.read_csv(PROC / "oit_isco08_2025.csv", dtype={"isco08": str}).set_index("isco08")
    num = isco[medida]

    def val(c):
        if pd.isna(c):
            return np.nan
        if c in oit.index:
            return num.get(c, np.nan)
        pref = c.rstrip("0")
        f = num[num.index.str.startswith(pref) & num.index.isin(oit.index)]
        return f.mean() if len(f) else np.nan

    return cbo_isco.map(val)


def cenarios_correspondencia():
    """Notas OIT por CBO em cada cenário de correspondência (limiares fixos)."""
    cw = pd.read_csv(PROC / "cbo2002_isco08.csv", dtype=str).set_index("cbo2002")
    comp = pd.read_csv(RAW / "correspondencias/complementar_cbo2002_isco08.csv", dtype=str).set_index("cbo2002")
    corr = pd.read_csv(RAW / "correspondencias/correcoes_isco08_sem_nota.csv", dtype=str).set_index("cbo2002")
    base = cw["isco08"]
    out = {}
    # só correspondência exata da tábua (camada 1)
    out["so_exata"] = base.where(cw["nivel_cbo"] == "ocupacao")
    # sem a camada 3 (embaladores voltam ao destino 8189, sem nota)
    s = base.copy(); s[s.index.isin(corr.index)] = corr["isco08_ponte"].reindex(s.index[s.index.isin(corr.index)])
    out["sem_camada3"] = s
    # moda do subgrupo preenchendo o que falta
    out["moda_subgrupo"] = base.fillna(cw["isco08_moda_subgrupo"])
    # alternativas das linhas M: código alternativo citado na justificativa ("alternativa NNNN")
    alt = comp[comp.confianca == "M"].justificativa.str.extract(r"[Aa]lternativa (\d{4})")[0].dropna()
    s = base.copy(); s.loc[alt.index] = alt.values
    out["alternativas_M_todas"] = s
    # supervisor de vendas comercial: 1221 e 5222
    for c in ("1221", "5222"):
        s = base.copy(); s.loc["520110"] = c; s.loc["520105"] = c
        out[f"supervisor_vendas_{c}"] = s
    return {k: nota_com_cbo_isco(v) for k, v in out.items()}, alt


def principal():
    w = pesos(2021)
    e = exposicao()
    q, lim = quintis_blocos(e["oit_media"].reindex(w.index), w)
    return q, lim, w, e


if __name__ == "__main__":
    q, lim, w, e = principal()
    print(json.dumps(lim, indent=1))
    print((w.groupby(q).sum() / w[q.notna()].sum()).round(4).to_dict())
