"""Funções comuns da análise: exposição, quintis ponderados, faixas etárias e PPML com efeitos fixos."""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
PROC = R / "data/processed"
RES = R / "resultados"
RES.mkdir(exist_ok=True)

FAIXAS = ["14-17", "18-21", "22-25", "26-30", "31-34", "35-40", "41-49", "50+"]
CORTES = [17, 21, 25, 30, 34, 40, 49]


def faixa(idade):
    idade = np.asarray(idade, dtype=float)
    idx = np.searchsorted(CORTES, idade, side="left")
    return pd.Categorical(np.array(FAIXAS, dtype=object)[idx], categories=FAIXAS, ordered=True)


def exposicao_cbo(medida="oit_media"):
    e = pd.read_csv(PROC / "exposicao_cbo2002.csv", dtype={"cbo2002": str, "isco08": str})
    return e.set_index("cbo2002")


def exposicao_isco(medida="oit_media"):
    e = pd.read_csv(PROC / "exposicao_isco08.csv", dtype={"isco08": str})
    return e.set_index("isco08")


def quintis_ponderados(valor: pd.Series, peso: pd.Series, n=5):
    """Quintis de `valor` (índice = ocupação) tais que cada um reúna ~1/n do peso (emprego).
    Ocupações empatadas ficam no mesmo quintil; ausentes recebem NaN."""
    d = pd.DataFrame({"v": valor, "w": peso}).dropna()
    d = d[d.w > 0].sort_values("v")
    acum = d.groupby("v")["w"].sum().cumsum() / d["w"].sum()
    # quintil do valor = posição do ponto médio do bloco de empate
    meio = acum - d.groupby("v")["w"].sum() / d["w"].sum() / 2
    q = np.minimum((meio * n).astype(int) + 1, n)
    return d["v"].map(q).reindex(valor.index)


def ppml_evento(df, y, unidade, tempo, grupo, ref, cluster, controles_fe=None, grupo_base=1):
    """PPML com efeitos fixos de unidade e tempo e interações grupo x tempo (estudo de eventos).
    Devolve DataFrame com coef, ep, ic95 por grupo e tempo (ref = 0 por construção)."""
    import pyfixest as pf

    d = df[[y, unidade, tempo, grupo, cluster] + (controles_fe or [])].dropna().copy()
    d = d[d.groupby(unidade)[y].transform("sum") > 0]
    tempos = sorted(d[tempo].unique())
    grupos = sorted(g for g in d[grupo].unique() if g != grupo_base)
    nomes, novas = [], {}
    for g in grupos:
        for t in tempos:
            if t == ref:
                continue
            c = f"g{int(g)}_t{t}"
            novas[c] = ((d[grupo] == g) & (d[tempo] == t)).astype(np.int8)
            nomes.append(c)
    d = pd.concat([d, pd.DataFrame(novas, index=d.index)], axis=1)
    fe = " + ".join([unidade, tempo] + (controles_fe or []))
    fit = pf.fepois(f"{y} ~ {' + '.join(nomes)} | {fe}", data=d, vcov={"CRV1": cluster})
    t = fit.tidy()
    t = t.loc[[n for n in nomes if n in t.index]]
    out = pd.DataFrame({
        "grupo": [int(n.split("_")[0][1:]) for n in t.index],
        "tempo": [n.split("_t", 1)[1] for n in t.index],
        "coef": t["Estimate"].values, "ep": t["Std. Error"].values,
        "ic_inf": t["2.5%"].values, "ic_sup": t["97.5%"].values,
    })
    return out, fit


def media_pos(fit, nomes_pos):
    """Média dos coeficientes nomeados, com EP pela matriz de covariância (delta linear)."""
    b = fit.coef()
    V = fit._vcov if hasattr(fit, "_vcov") else fit.vcov
    idx = [list(b.index).index(n) for n in nomes_pos if n in b.index]
    if not idx:
        return float("nan"), float("nan")
    w = np.zeros(len(b))
    w[idx] = 1 / len(idx)
    est = float(w @ b.values)
    ep = float(np.sqrt(w @ np.asarray(V) @ w))
    return est, ep


def holm(p):
    p = np.asarray(p, dtype=float)
    o = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0
    for k, i in enumerate(o):
        run = max(run, (m - k) * p[i])
        adj[i] = min(run, 1)
    return adj


def periodo(comp):
    """Competência AAAAMM -> período de 12 meses nov-out: Pm1 (nov/2020-out/2021) ... P4 (nov/2025-out/2026).
    Meses anteriores a nov/2020 ficam fora (NaN)."""
    comp = np.asarray(comp)
    ano, mes = comp // 100, comp % 100
    k = ano - 2022 + (mes >= 11).astype(int)  # nov/2021-out/2022 -> 0
    rot = np.where(k >= -1, np.char.add("P", np.char.replace(k.astype(str), "-", "m")), None)
    return pd.Series(rot, dtype="object")


def periodo_tri(ano, tri):
    """Trimestre da PNAD -> período de 4 trimestres T4-T3: P0 = 2021T4-2022T3 ... P4 = 2025T4-2026T3."""
    ano, tri = np.asarray(ano, dtype=int), np.asarray(tri, dtype=int)
    k = ano - 2022 + (tri == 4).astype(int)
    rot = np.where(k >= -1, np.char.add("P", np.char.replace(k.astype(str), "-", "m")), None)
    return pd.Series(rot, dtype="object")


def familia_holm(T):
    """Família de Holm de cada linha, como no protocolo v3.1:
    - análises por faixa: as oito faixas etárias de cada análise; a linha 'todas' é o resultado agregado,
      fora da família (fica com o valor-p bruto);
    - cortes ('corte_<dim>=<valor>'): as categorias da mesma dimensão, na mesma faixa (Holm dentro da dimensão).
    Devolve uma Series com o rótulo da família, ou NaN para as linhas fora de qualquer família."""
    dim = T.analise.str.extract(r"^corte_(\w+)=")[0]
    fam = np.where(dim.notna(), "corte_" + dim.fillna("") + "|" + T.faixa.astype(str), T.analise)
    fam = pd.Series(fam, index=T.index, dtype=object)
    fam[(T.faixa.astype(str) == "todas") & dim.isna()] = np.nan
    return fam


def holm_por_familia(T, col="p"):
    """Valor-p ajustado por Holm dentro de cada família (familia_holm); fora de família, o bruto.
    Trabalha por posição (índice reiniciado), para não errar com índices duplicados de tabelas concatenadas."""
    idx_orig = T.index
    T = T.reset_index(drop=True)
    fam = familia_holm(T)
    fam[T[col].isna()] = np.nan   # linha sem estimativa (ex.: região ignorada) não entra na família
    out = T[col].astype(float).copy()
    for _, idx in fam.dropna().groupby(fam.dropna()).groups.items():
        out.loc[idx] = holm(T.loc[idx, col].values)
    out.index = idx_orig
    return out
