"""Emenda 3.6 (exploratória): a divergência é maior nos setores mais dependentes de crédito?

C_s = saldo de crédito por atividade em dez/2021 (BCB/SGS) / valor adicionado de 2021 (IBGE, SIDRA 1846), 12 atividades.
Modelos: ocupação x seção da CNAE, efeitos fixos da unidade e de seção x período, Q1 e Q5.
Saídas: data/raw/credito/*.csv (insumos), resultados_v31/testes_credito_v36.csv, credito_setores.csv
"""
import json
import subprocess
import sys
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
from v31_base import P, R, principal  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
CRD = R / "data" / "raw" / "credito"
CRD.mkdir(parents=True, exist_ok=True)
duckdb.sql("SET enable_progress_bar=false")

ATIV = {  # atividade: (séries SGS com sinal, código SIDRA do valor adicionado, seções CNAE)
    "Agropecuária": ({22027: 1}, "90687", "A"),
    "Extrativas": ({27749: 1}, "90692", "B"),
    "Transformação": ({22043: 1, 22030: -1, 22034: -1, 27749: -1}, "90693", "C"),
    "Eletricidade, gás, água": ({22034: 1}, "90695", "DE"),
    "Construção": ({22030: 1}, "90694", "F"),
    "Comércio": ({22036: 1}, "90697", "G"),
    "Transporte": ({22037: 1}, "90698", "H"),
    "Informação e comunicação": ({27739: 1}, "90699", "J"),
    "Financeiras": ({27742: 1}, "90700", "K"),
    "Imobiliárias": ({27738: 1}, "90702", "L"),
    "Outros serviços": ({27740: 1, 27741: 1}, "90701", "IMNPQRST"),
    "Administração pública": ({22039: 1}, "90703", "O"),
}


def baixar(url):
    import time
    for k in range(6):  # a API do BCB recusa pedidos muito próximos
        r = subprocess.run(["curl", "-sSf", url], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip().startswith("["):
            time.sleep(1.5)
            return json.loads(r.stdout)
        time.sleep(5 * (k + 1))
    raise RuntimeError(f"falha ao baixar {url}")


# ---------------------------------------------------------------- insumos (gravados para reprodução)
arq_c, arq_v = CRD / "bcb_sgs_credito_atividade_2021_12.csv", CRD / "ibge_sidra_1846_va_2021.csv"
if not arq_c.exists():
    cod = sorted({c for a in ATIV.values() for c in a[0]})
    lin = []
    for c in cod:
        d = baixar(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{c}/dados?formato=json&dataInicial=01/12/2021&dataFinal=31/12/2021")
        lin.append(dict(serie=c, data=d[0]["data"], valor_milhoes=float(d[0]["valor"])))
    pd.DataFrame(lin).to_csv(arq_c, index=False)
if not arq_v.exists():
    d = baixar("https://apisidra.ibge.gov.br/values/t/1846/n1/all/v/585/p/202101,202102,202103,202104/c11255/all?formato=json")
    v = pd.DataFrame(d[1:])[["D3C", "D4C", "D4N", "V"]].rename(columns={"D3C": "trimestre", "D4C": "codigo", "D4N": "atividade", "V": "valor_milhoes"})
    v.to_csv(arq_v, index=False)
sg = pd.read_csv(arq_c).set_index("serie").valor_milhoes
va = pd.read_csv(arq_v, dtype={"codigo": str})
va = va.assign(valor_milhoes=pd.to_numeric(va.valor_milhoes, errors="coerce")).groupby("codigo").valor_milhoes.sum()
S = pd.DataFrame([dict(atividade=a, credito=sum(sg[c] * k for c, k in ser.items()), va=va[cv], secoes=sec) for a, (ser, cv, sec) in ATIV.items()])
S["C"] = S.credito / S.va
sec2C = {s: r.C for r in S.itertuples() for s in r.secoes}
sec2A = {s: r.atividade for r in S.itertuples() for s in r.secoes}

# ---------------------------------------------------------------- painel ocupação x seção
q, LIM, W, E = principal()
PERSQL = """CASE WHEN comp BETWEEN 202111 AND 202210 THEN 'P0' WHEN comp BETWEEN 202211 AND 202310 THEN 'P1'
 WHEN comp BETWEEN 202311 AND 202410 THEN 'P2' WHEN comp BETWEEN 202411 AND 202510 THEN 'P3' ELSE 'P4' END"""
x = duckdb.sql(f"""SELECT valor AS secao, cbo2002, (faixa = '22-25') AS j, {PERSQL} AS per, SUM(adm) adm
                   FROM '{P}/caged_cortes.parquet' WHERE dim = 'secao' AND comp BETWEEN 202111 AND 202610 GROUP BY ALL""").df()
x["g"] = x.cbo2002.map(q)
x = x[x.g.isin([1, 5]) & x.secao.isin(sec2C)]
x["C"] = x.secao.map(sec2C)
b = x[x.per == "P0"].groupby("secao").adm.sum()
S["adm_P0_q1q5"] = S.secoes.map(lambda ss: float(sum(b.get(s, 0) for s in ss)))
m = np.average(S.C, weights=S.adm_P0_q1q5)
dp = np.sqrt(np.average((S.C - m) ** 2, weights=S.adm_P0_q1q5))
o = S.sort_values("C")
cum = (o.adm_P0_q1q5.cumsum() - o.adm_P0_q1q5 / 2) / o.adm_P0_q1q5.sum()
S["alto"] = S.atividade.map(dict(zip(o.atividade, (cum > 0.5).astype(int))))
S["z"] = (S.C - m) / dp
S.to_csv(OUT / "credito_setores.csv", index=False)
print(S[["atividade", "credito", "va", "C", "z", "alto", "adm_P0_q1q5"]].round(3).to_string(), flush=True)
alto = {s: r.alto for r in S.itertuples() for s in r.secoes}
x["z"], x["alto"] = (x.C - m) / dp, x.secao.map(alto)

T = []


def teste(nome, fx, b_, ep, **kw):
    T.append(dict(analise=nome, faixa=fx, beta=b_, ep=ep, efeito_pct=100 * (np.exp(b_) - 1), ic95_inf=b_ - 1.96 * ep, ic95_sup=b_ + 1.96 * ep,
                  p=2 * stats.norm.sf(abs(b_ / ep)), **kw))
    print(f"  {nome} {fx}: {b_:+.4f} ({ep:.4f})", flush=True)


def painel(sub, per):
    d = sub[sub.per.isin(per)].groupby(["cbo2002", "secao", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=per, fill_value=0)
    d = d[d.sum(axis=1) > 0].stack().rename("y").reset_index()
    d["g"] = d.cbo2002.map(q).astype(int)
    d["z"], d["alto"] = d.secao.map(lambda s: (sec2C[s] - m) / dp), d.secao.map(alto)
    d["u"], d["sp"], d["fam"] = d.cbo2002 + "_" + d.secao, d.secao + "_" + d.per, d.cbo2002.str[:4]
    return d


for fx, sub in (("todas", x), ("22-25", x[x.j])):
    d = painel(sub, ["P0", "P4"])
    d["tr"] = ((d.g == 5) & (d.per == "P4")).astype(float)
    d["tr_z"], d["tr_alto"] = d.tr * d.z, d.tr * d.alto
    t = pf.fepois("y ~ tr + tr_z | u + sp", data=d, vcov={"CRV1": "fam"}).tidy()
    teste("credito_divergencia_na_media", fx, float(t.loc["tr", "Estimate"]), float(t.loc["tr", "Std. Error"]))
    teste("credito_theta_por_dp", fx, float(t.loc["tr_z", "Estimate"]), float(t.loc["tr_z", "Std. Error"]))
    t = pf.fepois("y ~ tr + tr_alto | u + sp", data=d, vcov={"CRV1": "fam"}).tidy()
    teste("credito_estrato_baixo", fx, float(t.loc["tr", "Estimate"]), float(t.loc["tr", "Std. Error"]))
    teste("credito_dif_alto_menos_baixo", fx, float(t.loc["tr_alto", "Estimate"]), float(t.loc["tr_alto", "Std. Error"]))
    for est in (0, 1):
        de = d[d.alto == est]
        t = pf.fepois("y ~ tr | u + sp", data=de, vcov={"CRV1": "fam"}).tidy()
        teste(f"credito_estrato_{'alto' if est else 'baixo'}_separado", fx, float(t.loc["tr", "Estimate"]), float(t.loc["tr", "Std. Error"]))
        # trajetória P1..P4
        dd = painel(sub[sub.alto == est], ["P0", "P1", "P2", "P3", "P4"])
        X = {f"q5_{p}": ((dd.g == 5) & (dd.per == p)).astype(np.int8) for p in ["P1", "P2", "P3", "P4"]}
        t = pf.fepois(f"y ~ {' + '.join(X)} | u + sp", data=pd.concat([dd, pd.DataFrame(X, index=dd.index)], axis=1), vcov={"CRV1": "fam"}).tidy()
        for p in X:
            teste(f"credito_trajetoria_{'alto' if est else 'baixo'}_{p[3:]}", fx, float(t.loc[p, "Estimate"]), float(t.loc[p, "Std. Error"]))
pd.DataFrame(T).to_csv(OUT / "testes_credito_v36.csv", index=False)
print("gravado testes_credito_v36.csv")
