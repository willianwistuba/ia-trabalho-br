"""Emenda 3.8 (exploratória): respostas à nona (GPT 6.2) e à décima (Gemini) rodadas de revisão.

mensal    : A  estudo de eventos mensal no Novo CAGED e data de início da divergência
score     : B  score bootstrap agrupado (Kline e Santos, 2012) com pesos de Webb, Holm e intervalos por inversão
concentr  : C  famílias necessárias para anular o contraste, peso igual por família, retirada das maiores do Q1
estoque   : D  fatores de crescimento ponderados pelos vínculos de 2021
minimo    : E  mordida do salário mínimo
secaoN    : F  sem a Seção N da CNAE
niveis    : G  crescimento do Q1 e do Q5 por escolaridade e porte
refidade  : H  teste direto entre idades com outras faixas de referência
demog     : I  população por faixa na PNAD
suporte   : J  decis 9 e 10 dentro de faixas de teletrabalhabilidade
placebo   : K  contrastes históricos na RAIS
preditiva : L  validação cruzada agrupada por família
pnadlocal : M  trabalho no domicílio (PNAD, V4022) como teletrabalho praticado
raisgrande: N  estoque da RAIS em estabelecimentos maiores (se houver RAIS 2023+)

Uso: python scripts/revisao9_v38.py --so mensal,score,...
Saídas em resultados_v31/: revisao9_*.csv/json e testes_revisao9_v38.csv
"""
import argparse
import json
import sys
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import optimize, special, stats

sys.path.insert(0, str(Path(__file__).parent))
from comum import FAIXAS, faixa, holm, periodo, periodo_tri  # noqa: E402
from v31_base import P, R, principal  # noqa: E402

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
RAW = R / "data" / "raw"
ap = argparse.ArgumentParser()
ap.add_argument("--so", default="mensal,score,concentr,estoque,minimo,secaoN,niveis,refidade,demog,suporte,placebo,preditiva")
ap.add_argument("--reps", type=int, default=9999)
A = ap.parse_args()
ETAPAS = A.so.split(",")
PER = ["P0", "P1", "P2", "P3", "P4"]
duckdb.sql("SET enable_progress_bar=false")
q, LIM, W, E = principal()
nota = E["oit_media"].dropna()
okq = set(q.dropna().index)
RNG = np.random.default_rng(20261209)
ARQ_T = OUT / "testes_revisao9_v38.csv"
TESTES = pd.read_csv(ARQ_T).to_dict("records") if ARQ_T.exists() else []


def teste(nome, fx, b, ep=np.nan, **kw):
    global TESTES
    TESTES = [t for t in TESTES if not (t["analise"] == nome and t["faixa"] == fx)]
    lin = dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1))
    if np.isfinite(ep):
        lin.update(ic95_inf=100 * (np.exp(b - 1.96 * ep) - 1), ic95_sup=100 * (np.exp(b + 1.96 * ep) - 1), p=2 * stats.norm.sf(abs(b / ep)))
    lin.update(kw)
    TESTES.append(lin)
    pd.DataFrame(TESTES).to_csv(ARQ_T, index=False)
    print(f"  {nome} {fx}: {100 * (np.exp(b) - 1):+.1f}% " + (f"(EP {ep:.4f}, p {lin['p']:.3f})" if np.isfinite(ep) else "") +
          " " + " ".join(f"{k}={v:.4g}" if isinstance(v, float) else f"{k}={v}" for k, v in kw.items()), flush=True)


def fl_cbo():
    c = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm", "desl", "soma_sal_adm", "n_sal_adm"])
    c["per"] = periodo(c.comp).values
    c["faixa"] = faixa(c.idade).astype(str)
    return c


C = fl_cbo()
FL = C[C.per.isin(PER)].groupby(["cbo2002", "per", "faixa"], observed=True)[["adm", "desl"]].sum().reset_index()


def tot(fx="todas", ok=None):
    """Admissões por ocupação em P0 e P4 (Q1 e Q5), negativas zeradas como no artigo."""
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d[d.per.isin(["P0", "P4"])].groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0)
    d = d.reindex(columns=["P0", "P4"], fill_value=0)
    d["g"] = d.index.map(q)
    d = d[d.g.isin([1, 5]) & ((d.P0 + d.P4) > 0)]
    if ok is not None:
        d = d[d.index.isin(ok)]
    d["fam"] = d.index.str[:4]
    return d


def razao(d):
    a = d.groupby("g")[["P0", "P4"]].sum()
    return np.log(a.loc[5, "P4"] / a.loc[5, "P0"]) - np.log(a.loc[1, "P4"] / a.loc[1, "P0"])


def boot_fam(d, f, reps=1999):
    fams = d.fam.unique()
    por = {k: v for k, v in d.groupby("fam")}
    out = []
    for _ in range(reps):
        s = RNG.choice(fams, len(fams))
        x = pd.concat([por[k] for k in s])
        if x.g.nunique() < 2:
            continue
        out.append(f(x))
    out = np.array(out)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), float(out.std(ddof=1))


def painel(fx, ok):
    d = FL if fx == "todas" else FL[FL.faixa == fx]
    d = d[d.cbo2002.isin(ok)].groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0)
    d = d.stack().rename("y").reset_index()
    d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
    d["fam"] = d.cbo2002.str[:4]
    return d


def ajustar(d, X, fe="cbo2002 + per"):
    dd = pd.concat([d, pd.DataFrame(X, index=d.index)], axis=1)
    return pf.fepois(f"y ~ {' + '.join(X)} | {fe}", data=dd, vcov={"CRV1": "fam"}).tidy()


def q5p(d):
    return {f"g5_{p}": ((d.g == 5) & (d.per == p)).astype(np.int8) for p in PER[1:]}


OK15 = [c for c in q.dropna().index if q[c] in (1, 5)]

# ---------------------------------------------------------------- A. mensal
if "mensal" in ETAPAS:
    linhas = []
    for fx in ("todas", "22-25"):
        d = C if fx == "todas" else C[C.faixa == fx]
        d = d.groupby(["cbo2002", "comp"]).adm.sum().clip(lower=0).unstack(fill_value=0).stack().rename("y").reset_index()
        d["g"] = d.cbo2002.map(q)
        d = d[d.g.isin([1, 5])]
        d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
        d["fam"] = d.cbo2002.str[:4]
        d["moy"] = d.cbo2002 + "_" + (d.comp % 100).astype(str)
        meses = sorted(d.comp.unique())
        # com efeitos fixos de ocupação x mês do ano, um Q5 x mês precisa sair para cada mês do ano:
        # saem os doze meses de nov/2020 a out/2021 (P-1), e cada coeficiente compara o mês com o mesmo mês de P-1
        REF = [m for m in meses if 202011 <= m <= 202110]
        X = {f"m{m}": ((d.g == 5) & (d.comp == m)).astype(np.int8) for m in meses if m not in REF}
        t = ajustar(d, X, fe="moy + comp")
        faltam = [k for k in X if k not in t.index]
        assert not faltam, faltam
        s = pd.Series({m: (float(t.loc[f"m{m}", "Estimate"]) if f"m{m}" in t.index else 0.0) for m in meses})
        ep = pd.Series({m: (float(t.loc[f"m{m}", "Std. Error"]) if f"m{m}" in t.index else np.nan) for m in meses})
        base = s[(s.index >= 202111) & (s.index <= 202210)].mean()
        for m in meses:
            linhas.append(dict(faixa=fx, comp=m, beta=s[m] - base, beta_bruto=s[m], ep=ep[m]))
        sr = s[s.index >= 202111] - base
        a = sr[(sr.index >= 202201) & (sr.index <= 202206)].mean()
        b = sr[(sr.index >= 202207) & (sr.index <= 202210)].mean()
        c = sr[(sr.index >= 202211) & (sr.index <= 202301)].mean()
        # quebra única na média por mínimos quadrados, aparando 15%
        v = sr.values
        n = len(v)
        cands = range(int(0.15 * n), int(0.85 * n))
        ssr = {k: ((v[:k] - v[:k].mean()) ** 2).sum() + ((v[k:] - v[k:].mean()) ** 2).sum() for k in cands}
        kb = min(ssr, key=ssr.get)
        # quebra restrita a nov/2021-dez/2023 (o mesmo critério, na janela em torno do lançamento)
        jan = sr[(sr.index >= 202111) & (sr.index <= 202312)].values
        nj = len(jan)
        ssr2 = {k: ((jan[:k] - jan[:k].mean()) ** 2).sum() + ((jan[k:] - jan[k:].mean()) ** 2).sum() for k in range(3, nj - 3)}
        kb2 = min(ssr2, key=ssr2.get)
        idx = list(sr.index)
        i21 = [i for i in idx if 202111 <= i <= 202312]
        res = dict(faixa=fx, media_jan_jun22=a, media_jul_out22=b, media_nov22_jan23=c,
                   fracao_antes=(b - a) / (c - a) if c != a else np.nan,
                   quebra_toda_serie=int(idx[kb]), quebra_2021_2023=int(i21[kb2]),
                   media_nov21_dez21=float(sr[(sr.index >= 202111) & (sr.index <= 202112)].mean()))
        json.dump(res, open(OUT / f"revisao9_mensal_resumo_{fx}.json", "w"), indent=1)
        print(json.dumps(res, indent=1), flush=True)
    pd.DataFrame(linhas).to_csv(OUT / "revisao9_mensal.csv", index=False)

# ---------------------------------------------------------------- B. score bootstrap
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(0.5), np.sqrt(0.5), 1, np.sqrt(1.5)])


def score_stat(d, b0, w=None):
    n = (d.P0 + d.P4).values
    y = d.P4.values
    x = (d.g == 5).values.astype(float)
    f = lambda a: (n * special.expit(a + b0 * x)).sum() - y.sum()
    a = optimize.brentq(f, -20, 20)
    p = special.expit(a + b0 * x)
    h = n * p * (1 - p)
    xb = (h * x).sum() / h.sum()
    s = (x - xb) * (y - n * p)
    S = pd.Series(s, index=d.fam.values).groupby(level=0).sum().values
    return S


def score_p(d, b0, W_):
    S = score_stat(d, b0)
    t = S.sum() / np.sqrt((S ** 2).sum())
    Sw = W_ * S[None, :]
    tb = Sw.sum(1) / np.sqrt((Sw ** 2).sum(1))
    return float((np.abs(tb) >= abs(t)).mean()), float(t)


if "score" in ETAPAS:
    res = []
    for fx in FAIXAS + ["todas"]:
        d = tot(fx)
        nf = d.fam.nunique()
        W_ = RNG.choice(WEBB, size=(A.reps, nf))
        b = razao(d)
        p0, t0 = score_p(d, 0.0, W_)
        lin = dict(faixa=fx, beta=b, efeito_pct=100 * (np.exp(b) - 1), p_score=p0, t_score=t0, familias=nf)
        if fx in ("todas", "22-25", "26-30"):
            grade = np.round(np.arange(-0.45, 0.20, 0.005), 3)
            ps = np.array([score_p(d, g, W_)[0] for g in grade])
            dentro = grade[ps >= 0.05]
            lin.update(ic95_inf=100 * (np.exp(dentro.min()) - 1), ic95_sup=100 * (np.exp(dentro.max()) - 1))
        res.append(lin)
        print(lin, flush=True)
    r = pd.DataFrame(res)
    m = r.faixa != "todas"
    r.loc[m, "p_score_holm"] = holm(r.loc[m, "p_score"].values)
    pr = pd.read_csv(OUT / "testes_principal_setor_idade.csv")
    pr = pr[pr.analise == "principal"].set_index("faixa")
    r["p_assint"] = r.faixa.map(pr.p)
    r["p_holm_assint"] = r.faixa.map(pr.p_holm)
    r.to_csv(OUT / "revisao9_score_bootstrap.csv", index=False)
    print(r.round(4).to_string(), flush=True)

# ---------------------------------------------------------------- C. concentração
if "concentr" in ETAPAS:
    out = {}
    for fx in ("todas", "22-25"):
        d = tot(fx)
        b0 = razao(d)
        # retirada sequencial gulosa: a cada passo, a família cuja saída mais aproxima o contraste de zero
        x = d.copy()
        passos, adm0 = [], (d.P0 + d.P4).sum()
        cur = b0
        while cur < 0 and len(passos) < 60:
            fams = x.fam.unique()
            melhor = max(fams, key=lambda f: razao(x[x.fam != f]) if x[x.fam != f].g.nunique() == 2 else -9)
            x = x[x.fam != melhor]
            cur = razao(x)
            passos.append(dict(familia=melhor, titulo=str(E["titulo"].get(d[d.fam == melhor].index[0], "")), contraste_pct=100 * (np.exp(cur) - 1),
                               adm_retiradas_pct=100 * (1 - (x.P0 + x.P4).sum() / adm0)))
        pd.DataFrame(passos).to_csv(OUT / f"revisao9_concentracao_sequencial_{fx}.csv", index=False)
        k_meio = next(i + 1 for i, p in enumerate(passos) if np.log(1 + p["contraste_pct"] / 100) >= b0 / 2)
        k_zero = next((i + 1 for i, p in enumerate(passos) if p["contraste_pct"] >= 0), None)
        # peso igual por família x quintil
        cel = d.groupby(["fam", "g"])[["P0", "P4"]].sum()
        cel = cel[(cel.P0 > 0) & (cel.P4 > 0)].reset_index()

        def igual(c):
            lg = np.log(c.P4 / c.P0)
            return lg[c.g == 5].mean() - lg[c.g == 1].mean()
        bi = igual(cel)
        lo, hi, ep = boot_fam(cel, igual, 1999)
        teste("peso_igual_por_familia", fx, bi, ep, ic_boot_inf=100 * (np.exp(lo) - 1), ic_boot_sup=100 * (np.exp(hi) - 1),
              celulas_q5=int((cel.g == 5).sum()), celulas_q1=int((cel.g == 1).sum()))
        # medianas
        lg = np.log(cel.P4 / cel.P0)
        out[fx] = dict(contraste_pct=100 * (np.exp(b0) - 1), familias_para_metade=k_meio, familias_para_zero=k_zero,
                       adm_retiradas_metade_pct=passos[k_meio - 1]["adm_retiradas_pct"],
                       adm_retiradas_zero_pct=passos[k_zero - 1]["adm_retiradas_pct"] if k_zero else None,
                       mediana_familia_q5=float(lg[cel.g == 5].median()), mediana_familia_q1=float(lg[cel.g == 1].median()))
        # retiradas das maiores
        top_q1 = d[d.g == 1].assign(t=d.P0 + d.P4).nlargest(5, "t").index
        top_q5 = d[d.g == 5].assign(t=d.P0 + d.P4).nlargest(5, "t").index
        ff = d.assign(t=d.P0 + d.P4).groupby(["g", "fam"]).t.sum()
        fq1, fq5 = ff.loc[1].nlargest(5).index, ff.loc[5].nlargest(5).index
        for nome, xx in (("sem_top5_ocup_q1", d[~d.index.isin(top_q1)]),
                         ("sem_top5_ocup_q1_e_q5", d[~d.index.isin(top_q1.union(top_q5))]),
                         ("sem_top5_familias_q1", d[~((d.g == 1) & d.fam.isin(fq1))]),
                         ("sem_top5_familias_q5", d[~((d.g == 5) & d.fam.isin(fq5))]),
                         ("sem_top5_familias_q1_e_q5", d[~(((d.g == 1) & d.fam.isin(fq1)) | ((d.g == 5) & d.fam.isin(fq5)))])):
            lo, hi, ep = boot_fam(xx, razao, 1999)
            teste(f"concentr_{nome}", fx, razao(xx), ep, ic_boot_inf=100 * (np.exp(lo) - 1), ic_boot_sup=100 * (np.exp(hi) - 1))
        out[fx]["top5_ocup_q1"] = {c: str(E["titulo"].get(c, "")) for c in top_q1}
        out[fx]["top5_familias_q1"] = list(fq1)
        out[fx]["top5_familias_q5"] = list(fq5)
    json.dump(out, open(OUT / "revisao9_concentracao.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False), flush=True)

# ---------------------------------------------------------------- D. peso pelo estoque de 2021
if "estoque" in ETAPAS:
    for fx in ("todas", "22-25"):
        d = tot(fx)
        d = d[d.P0 > 0].copy()
        d["w"] = W.reindex(d.index).fillna(0)
        d = d[d.w > 0]

        def pe(x):
            f = x.groupby("g").apply(lambda z: (z.w * z.P4 / z.P0).sum() / z.w.sum())
            return np.log(f.loc[5] / f.loc[1])
        lo, hi, ep = boot_fam(d, pe, 1999)
        teste("peso_estoque_2021", fx, pe(d), ep, ic_boot_inf=100 * (np.exp(lo) - 1), ic_boot_sup=100 * (np.exp(hi) - 1),
              mesma_amostra_razao_totais_pct=100 * (np.exp(razao(d)) - 1))

# ---------------------------------------------------------------- E. salário mínimo
if "minimo" in ETAPAS:
    sm = np.where(C.comp // 100 == 2021, 1100.0, np.where(C.comp // 100 == 2022, 1212.0, np.nan))
    x = C[(C.per == "P0") & np.isfinite(sm)].assign(sm=sm[(C.per == "P0").values & np.isfinite(sm)])
    x = x[x.n_sal_adm > 0]
    mord = x.groupby("cbo2002").apply(lambda z: z.soma_sal_adm.sum() / (z.n_sal_adm * z.sm).sum())
    mord.to_csv(OUT / "revisao9_mordida_ocupacao.csv")
    faixa_m = pd.cut(mord, [0, 1.5, np.inf], labels=["ate_1,5", "acima_1,5"]).astype(str)
    resumo = {}
    for g in (1, 5):
        oc = [c for c in mord.index if q.get(c) == g]
        ww = W.reindex(oc).fillna(0)
        resumo[f"Q{g}_mordida_media_pond"] = float(np.average(mord[oc], weights=ww + 1e-9))
        resumo[f"Q{g}_vinc_ate_1,5_pct"] = float(100 * ww[mord[oc] <= 1.5].sum() / ww.sum())
    json.dump(resumo, open(OUT / "revisao9_mordida_resumo.json", "w"), indent=1)
    print(resumo, flush=True)
    for fx in ("todas", "22-25"):
        ok = [c for c in OK15 if c in mord.index]
        for est in ("ate_1,5", "acima_1,5"):
            oke = [c for c in ok if faixa_m[c] == est]
            d = painel(fx, oke)
            d["g"] = d.cbo2002.map(q)
            if d.g.nunique() < 2:
                continue
            t = ajustar(d, q5p(d))
            teste(f"minimo_estrato_{est}", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]),
                  ocup_q1=int(d[d.g == 1].cbo2002.nunique()), ocup_q5=int(d[d.g == 5].cbo2002.nunique()))
        d = painel(fx, ok)
        d["g"] = d.cbo2002.map(q)
        d["m"] = d.cbo2002.map(mord)
        X = q5p(d) | {f"m_{p}": d.m * (d.per == p) for p in PER[1:]}
        t = ajustar(d, X)
        teste("minimo_controle_mordida", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        t = ajustar(d, q5p(d))
        teste("minimo_base_mesma_amostra", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))

# ---------------------------------------------------------------- F. sem Seção N
if "secaoN" in ETAPAS:
    for fx in ("todas", "22-25"):
        filtro = "" if fx == "todas" else f"AND faixa = '{fx}'"
        x = duckdb.sql(f"""SELECT cbo2002, comp, valor, SUM(adm) adm FROM '{P}/caged_cortes.parquet'
                           WHERE dim = 'secao' {filtro} GROUP BY ALL""").df()
        x["per"] = periodo(x.comp).values
        x = x[x.per.isin(PER)]
        for nome, xx in (("com_N_mesma_base", x), ("sem_secao_N", x[x.valor != "N"])):
            d = xx[xx.cbo2002.isin(OK15)].groupby(["cbo2002", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0)
            d = d.stack().rename("y").reset_index()
            d = d[d.groupby("cbo2002").y.transform("sum") > 0].copy()
            d["fam"] = d.cbo2002.str[:4]
            d["g"] = d.cbo2002.map(q)
            t = ajustar(d, q5p(d))
            teste(f"terceirizacao_{nome}", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        s = x[x.cbo2002.isin(OK15)].assign(g=lambda z: z.cbo2002.map(q))
        s = s[s.per.isin(["P0", "P4"])].groupby(["g", "per", s.valor == "N"]).adm.sum().unstack("per")
        s.to_csv(OUT / f"revisao9_secaoN_{fx}.csv")

# ---------------------------------------------------------------- G. níveis por corte
if "niveis" in ETAPAS:
    linhas = []
    for arq in ("testes_cortes_instrucao", "testes_cortes"):
        t = pd.read_csv(OUT / f"{arq}.csv")
        t = t[t.analise.str.contains("instrucao|porte") & (t.faixa == "todas")]
        for _, r in t.iterrows():
            linhas.append(dict(corte=r.analise, q1_pct=100 * (r.adm_q1_ult / r.adm_q1_p0 - 1), q5_pct=100 * (r.adm_q5_ult / r.adm_q5_p0 - 1),
                               contraste_pct=r.efeito_pct, adm_q1_p0=r.adm_q1_p0, adm_q5_p0=r.adm_q5_p0))
    g = pd.DataFrame(linhas)
    g.to_csv(OUT / "revisao9_niveis_cortes.csv", index=False)
    print(g.round(1).to_string(), flush=True)

# ---------------------------------------------------------------- H. referência do teste direto
if "refidade" in ETAPAS:
    def adm_fx(fx):
        return tot(fx)[["P0", "P4", "g", "fam"]]
    for alvo in ("22-25", "26-30"):
        for ref in ("31-34", "41-49", "50+", "31-49"):
            if ref == "31-49":
                rr = pd.concat([adm_fx(f) for f in ("31-34", "35-40", "41-49")])
                rr = rr.groupby(level=0).agg(P0=("P0", "sum"), P4=("P4", "sum"), g=("g", "first"), fam=("fam", "first"))
            else:
                rr = adm_fx(ref)
            aa = adm_fx(alvo)
            d = aa.join(rr[["P0", "P4"]], rsuffix="_r", how="outer").fillna({"P0": 0, "P4": 0, "P0_r": 0, "P4_r": 0})
            d["g"] = d.index.map(q)
            d["fam"] = d.index.str[:4]

            def dd(x):
                a = x.groupby("g")[["P0", "P4", "P0_r", "P4_r"]].sum()
                return (np.log(a.loc[5, "P4"] / a.loc[5, "P0"]) - np.log(a.loc[5, "P4_r"] / a.loc[5, "P0_r"])
                        - np.log(a.loc[1, "P4"] / a.loc[1, "P0"]) + np.log(a.loc[1, "P4_r"] / a.loc[1, "P0_r"]))
            lo, hi, ep = boot_fam(d, dd, 1999)
            teste(f"direto_{alvo}_vs_{ref}", alvo, dd(d), ep, ic_boot_inf=100 * (np.exp(lo) - 1), ic_boot_sup=100 * (np.exp(hi) - 1))

# ---------------------------------------------------------------- I. demografia
if "demog" in ETAPAS:
    p = pd.read_parquet(R / "data/processed/pnad_pessoas.parquet", columns=["ano", "tri", "idade", "peso"])
    p["per"] = periodo_tri(p.ano, p.tri).values
    p = p[p.per.isin(["P0", "P4"])]
    p["fx"] = faixa(p.idade).astype(str)
    pop = p.groupby(["per", "fx"]).peso.sum().unstack("per") / 4
    pop.loc["14+"] = p[p.idade >= 14].groupby("per").peso.sum() / 4
    pop["var_pct"] = 100 * (pop.P4 / pop.P0 - 1)
    pop.to_csv(OUT / "revisao9_populacao_pnad.csv")
    print(pop.round(1).to_string(), flush=True)
    d = tot("22-25")
    a = d.groupby("g")[["P0", "P4"]].sum()
    vp = pop.loc["22-25", "P4"] / pop.loc["22-25", "P0"]
    json.dump(dict(q5_22_25_abs_pct=float(100 * (a.loc[5, "P4"] / a.loc[5, "P0"] - 1)),
                   q5_22_25_por_habitante_pct=float(100 * (a.loc[5, "P4"] / a.loc[5, "P0"] / vp - 1)),
                   q1_22_25_por_habitante_pct=float(100 * (a.loc[1, "P4"] / a.loc[1, "P0"] / vp - 1)),
                   pop_22_25_var_pct=float(100 * (vp - 1))), open(OUT / "revisao9_demografia.json", "w"), indent=1)

# ---------------------------------------------------------------- medidas tau e D (como na emenda 3.5)
if any(e in ETAPAS for e in ("suporte", "preditiva", "pnadlocal")):
    si = pd.read_csv(RAW / "correspondencias/bls_isco08_soc10/soc10_isco08.csv", dtype=str)[["soc10", "isco08"]]
    si["soc10"] = si.soc10.str.zfill(6)

    def para_cbo(por_onet):
        s = por_onet.groupby(por_onet.index.str[:7].str.replace("-", "")).mean().rename("v").rename_axis("soc10").reset_index()
        vi = s.merge(si, on="soc10").groupby("isco08").v.mean()

        def de(c):
            if pd.isna(c):
                return np.nan
            c = str(c)
            if c in vi.index:
                return vi[c]
            f = vi[vi.index.str.startswith(c)]
            return f.mean() if len(f) else np.nan
        return E["isco08"].map(de).dropna()
    dn = pd.read_csv(RAW / "exposicao/dingel_neiman/occupations_workathome.csv", dtype={"onetsoccode": str}).set_index("onetsoccode").teleworkable
    tau = para_cbo(dn)
    wa = pd.read_csv(RAW / "exposicao/onet/Work_Activities_db25_0.txt", sep="\t", dtype=str)
    wa = wa[(wa["Element ID"] == "4.A.3.b.1") & (wa["Scale ID"] == "IM")]
    dig = para_cbo((wa.set_index("O*NET-SOC Code")["Data Value"].astype(float) - 1) / 4)

# ---------------------------------------------------------------- J. decis 9-10 dentro de faixas de tau
if "suporte" in ETAPAS:
    ok = [c for c in W.index if c in okq and c in nota.index and c in tau.index]
    n, w = nota.reindex(ok), W.reindex(ok)
    bl = pd.DataFrame({"n": n, "w": w}).groupby("n").w.sum().sort_index()
    mid = (bl.cumsum() - bl / 2) / bl.sum()
    dec = n.map(np.minimum(np.floor(10 * mid) + 1, 10).to_dict()).astype(int)
    for nome, cortes in (("3faixas", [-0.001, 0.0, 0.4999, 1.0]), ("5faixas", [-0.001, 0.0, 0.25, 0.5, 0.75, 1.0])):
        fa = pd.cut(tau.reindex(ok), cortes).astype(str)
        for fx in ("todas", "22-25", "26-30"):
            d = painel(fx, ok)
            d["top"] = (d.cbo2002.map(dec) >= 9).astype(int)
            d["fp"] = d.cbo2002.map(fa) + "_" + d.per
            t = ajustar(d, {f"t_{p}": d.top * (d.per == p) for p in PER[1:]}, fe="cbo2002 + fp")
            teste(f"suporte_decis9e10_dentro_tau_{nome}", fx, float(t.loc["t_P4", "Estimate"]), float(t.loc["t_P4", "Std. Error"]))
    # dentro da faixa [0,5;1] só: decis 9-10 contra os demais decis dessa faixa
    for fx in ("todas", "22-25"):
        oka = [c for c in ok if tau[c] >= 0.5]
        d = painel(fx, oka)
        d["top"] = (d.cbo2002.map(dec) >= 9).astype(int)
        t = ajustar(d, {f"t_{p}": d.top * (d.per == p) for p in PER[1:]})
        teste("suporte_decis9e10_so_tau_alto", fx, float(t.loc["t_P4", "Estimate"]), float(t.loc["t_P4", "Std. Error"]),
              ocup_top=int(d[d.top == 1].cbo2002.nunique()), ocup_resto=int(d[d.top == 0].cbo2002.nunique()))

# ---------------------------------------------------------------- K. placebos na RAIS
if "placebo" in ETAPAS:
    r = pd.read_parquet(P / "rais_admissoes.parquet")
    r = r[r.bloco.isin([f"R{k}" for k in range(15, 22)])]
    r["faixa"] = faixa(r.idade).astype(str)
    r["g"] = r.cbo2002.map(q)
    r = r[r.g.isin([1, 5])]
    lin = []
    for fx in ("todas", "22-25"):
        x = r if fx == "todas" else r[r.faixa == fx]
        a = x.groupby(["bloco", "g"]).adm.sum().unstack("g")
        lr = np.log(a[5] / a[1])
        bl = sorted(lr.index, key=lambda s: int(s[1:]))
        for i, b1 in enumerate(bl):
            for b2 in bl[i + 1:]:
                gap = int(b2[1:]) - int(b1[1:])
                if gap in (3, 4):
                    lin.append(dict(faixa=fx, de=b1, ate=b2, anos=gap, contraste_pct=100 * (np.exp(lr[b2] - lr[b1]) - 1)))
    pl = pd.DataFrame(lin)
    pl.to_csv(OUT / "revisao9_placebos_rais.csv", index=False)
    print(pl.round(1).to_string(), flush=True)

# ---------------------------------------------------------------- L. contribuição preditiva
if "preditiva" in ETAPAS:
    from sklearn.model_selection import GroupKFold
    res = {}
    for amostra in ("todos_quintis", "q1_q5"):
        for fx in ("todas", "22-25"):
            d = FL if fx == "todas" else FL[FL.faixa == fx]
            d = d[d.per.isin(["P0", "P4"])].groupby(["cbo2002", "per"]).adm.sum().unstack(fill_value=0)
            d = d[(d.P0 > 0) & (d.P4 > 0)]
            d = d[d.index.isin([c for c in d.index if c in tau.index and c in dig.index and c in nota.index and c in okq])]
            if amostra == "q1_q5":
                d = d[d.index.map(q).isin([1, 5])]
            y = np.log(d.P4 / d.P0).values
            w = d.P0.values
            Z = pd.DataFrame({"D": dig.reindex(d.index).values, "tau": tau.reindex(d.index).values,
                              "nota": nota.reindex(d.index).values, "q5": (d.index.map(q) == 5).astype(float)}, index=d.index)
            grp = d.index.str[:4]
            modelos = {"constante": [], "D_tau": ["D", "tau"], "D_tau_nota": ["D", "tau", "nota"], "D_tau_q5": ["D", "tau", "q5"],
                       "nota": ["nota"], "D_tau_nota_quadr": ["D", "tau", "nota", "nota2"]}
            Z["nota2"] = Z.nota ** 2
            err = {}
            for nome, cols in modelos.items():
                e = []
                for rep in range(5):
                    perm = pd.Series(RNG.permutation(pd.unique(grp)))
                    gmap = dict(zip(perm, np.arange(len(perm))))
                    gk = GroupKFold(10)
                    pred = np.zeros(len(y))
                    for tr, te in gk.split(Z, y, groups=[gmap[g] for g in grp]):
                        Xtr = np.column_stack([np.ones(len(tr))] + [Z[c].values[tr] for c in cols])
                        Xte = np.column_stack([np.ones(len(te))] + [Z[c].values[te] for c in cols])
                        sw = np.sqrt(w[tr])
                        beta = np.linalg.lstsq(Xtr * sw[:, None], y[tr] * sw, rcond=None)[0]
                        pred[te] = Xte @ beta
                    e.append(np.average((y - pred) ** 2, weights=w))
                err[nome] = float(np.mean(e))
            base = err["D_tau"]
            res[f"{amostra}|{fx}"] = dict(n=int(len(y)), erro=err, reducao_nota_pct=100 * (1 - err["D_tau_nota"] / base),
                                          reducao_q5_pct=100 * (1 - err["D_tau_q5"] / base),
                                          reducao_nota_quadr_pct=100 * (1 - err["D_tau_nota_quadr"] / base),
                                          reducao_D_tau_vs_constante_pct=100 * (1 - base / err["constante"]))
            print(amostra, fx, json.dumps(res[f"{amostra}|{fx}"], indent=1), flush=True)
    json.dump(res, open(OUT / "revisao9_preditiva.json", "w"), indent=1)

# ---------------------------------------------------------------- M. trabalho no domicílio (PNAD)
if "pnadlocal" in ETAPAS:
    p = pd.read_parquet(R / "data/processed/pnad_local.parquet")
    p["per"] = periodo_tri(p.ano, p.tri).values
    # V4022 só é perguntado a quem não trabalha no estabelecimento do negócio; ausente = não trabalha em casa
    emp = p[(p.vd4009 == 1) & p.per.isin(["P0", "P4"])].copy()
    emp["casa"] = emp.v4022.isin([4, 5]).astype(float)
    cobertura = dict(empregados_carteira_P0=float(p[(p.vd4009 == 1) & (p.per == "P0")].peso.sum() / 4),
                     casa_total_P0_pct=float(100 * np.average(emp[emp.per == "P0"].v4022.isin([4, 5]), weights=emp[emp.per == "P0"].peso)),
                     casa_total_P4_pct=float(100 * np.average(emp[emp.per == "P4"].v4022.isin([4, 5]), weights=emp[emp.per == "P4"].peso)))
    sh = emp.groupby(["cod", "per"]).apply(lambda z: np.average(z.casa, weights=z.peso)).unstack("per")
    nobs = emp.groupby(["cod", "per"]).size().unstack("per")
    sh.to_csv(OUT / "revisao9_casa_por_cod.csv")
    # COD -> ISCO-08 (4 dígitos; COD é derivada da ISCO-08) -> CBO pela ISCO da correspondência do artigo
    isco = E["isco08"].dropna().astype(str)

    def de(c, col):
        if c in sh.index:
            return sh.loc[c, col]
        f = sh[sh.index.str.startswith(c[:3])]
        return f[col].mean() if len(f) else np.nan
    h0 = isco.map(lambda c: de(c[:4], "P0")).dropna()
    h4 = isco.map(lambda c: de(c[:4], "P4")).dropna()
    for g in (1, 5):
        oc = [c for c in h0.index if q.get(c) == g]
        ww = W.reindex(oc).fillna(0)
        cobertura[f"Q{g}_casa_P0_pct"] = float(100 * np.average(h0[oc], weights=ww + 1e-9))
        oc4 = [c for c in oc if c in h4.index]
        cobertura[f"Q{g}_casa_P4_pct"] = float(100 * np.average(h4[oc4], weights=W.reindex(oc4).fillna(0) + 1e-9))
    tt = tau.reindex(h0.index).dropna()
    cobertura["corr_casa_tau"] = float(pd.Series(h0[tt.index]).corr(tt, method="spearman"))
    json.dump(cobertura, open(OUT / "revisao9_casa_resumo.json", "w"), indent=1)
    print(cobertura, flush=True)
    ok = [c for c in OK15 if c in h0.index and c in h4.index]
    for fx in ("todas", "22-25", "26-30"):
        d = painel(fx, ok)
        d["g"] = d.cbo2002.map(q)
        d["h"] = d.cbo2002.map(h0)
        d["dh"] = d.cbo2002.map(h4 - h0)
        t = ajustar(d, q5p(d))
        teste("casa_base_mesma_amostra", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        t = ajustar(d, q5p(d) | {f"h_{p}": d.h * (d.per == p) for p in PER[1:]})
        teste("casa_controle_P0", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        t = ajustar(d, q5p(d) | {f"h_{p}": d.h * (d.per == p) for p in PER[1:]} | {f"dh_{p}": d.dh * (d.per == p) for p in PER[1:]})
        teste("casa_controle_P0_e_variacao", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        # estratos: ocupações com pouco trabalho em casa em P0 (abaixo de 5%)
        oks = [c for c in ok if h0[c] < 0.05]
        d2 = painel(fx, oks)
        d2["g"] = d2.cbo2002.map(q)
        if d2.g.nunique() == 2:
            t = ajustar(d2, q5p(d2))
            teste("casa_estrato_abaixo_5pct", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]),
                  ocup_q5=int(d2[d2.g == 5].cbo2002.nunique()), ocup_q1=int(d2[d2.g == 1].cbo2002.nunique()))

# ---------------------------------------------------------------- emenda 3.9: mordida do mínimo com microdados
if "minimo39" in ETAPAS:
    src = Path("/home/claude/dados_caged")
    x = duckdb.sql(f"""
        SELECT cbo2002, competencia_mov AS comp, salario FROM read_parquet('{src}/caged_*.parquet')
        WHERE saldo = 1 AND salario > 0 AND competencia_mov BETWEEN 202111 AND 202210""").df()
    x["sm"] = np.where(x.comp // 100 == 2021, 1100.0, 1212.0)
    x["r"] = x.salario / x.sm
    b = x.groupby("cbo2002").agg(n=("r", "size"), ate110=("r", lambda v: (v <= 1.10).mean()), ate125=("r", lambda v: (v <= 1.25).mean()))
    b.to_csv(OUT / "revisao9_mordida_microdados.csv")
    resumo = dict(admissoes=int(len(x)))
    for g in (1, 5):
        oc = [c for c in b.index if q.get(c) == g]
        resumo[f"Q{g}_ate110_pct"] = float(100 * np.average(b.loc[oc, "ate110"], weights=b.loc[oc, "n"]))
        resumo[f"Q{g}_ate125_pct"] = float(100 * np.average(b.loc[oc, "ate125"], weights=b.loc[oc, "n"]))
        alto = [c for c in oc if b.loc[c, "ate125"] > 0.5]
        resumo[f"Q{g}_adm_em_ocup_mordida_alta_pct"] = float(100 * b.loc[alto, "n"].sum() / b.loc[oc, "n"].sum())
    json.dump(resumo, open(OUT / "revisao9_mordida_microdados_resumo.json", "w"), indent=1)
    print(resumo, flush=True)
    ok = [c for c in OK15 if c in b.index]
    for fx in ("todas", "22-25"):
        d = painel(fx, ok)
        d["g"] = d.cbo2002.map(q)
        t = ajustar(d, q5p(d))
        teste("minimo39_base_mesma_amostra", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        for med in ("ate110", "ate125"):
            d["m"] = d.cbo2002.map(b[med])
            t = ajustar(d, q5p(d) | {f"m_{p}": d.m * (d.per == p) for p in PER[1:]})
            teste(f"minimo39_controle_{med}", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]))
        for est, cond in (("mordida_ate_50", lambda c: b.loc[c, "ate125"] <= 0.5), ("mordida_acima_50", lambda c: b.loc[c, "ate125"] > 0.5)):
            oke = [c for c in ok if cond(c)]
            d2 = painel(fx, oke)
            d2["g"] = d2.cbo2002.map(q)
            if d2.g.nunique() < 2:
                continue
            t = ajustar(d2, q5p(d2))
            teste(f"minimo39_estrato_{est}", fx, float(t.loc["g5_P4", "Estimate"]), float(t.loc["g5_P4", "Std. Error"]),
                  ocup_q1=int(d2[d2.g == 1].cbo2002.nunique()), ocup_q5=int(d2[d2.g == 5].cbo2002.nunique()))

# ---------------------------------------------------------------- N. estoque da RAIS em estabelecimentos maiores
if "raisgrande" in ETAPAS:
    src = Path("/home/claude/dados_rais")
    x = duckdb.sql(f"""
        SELECT CAST(regexp_extract(filename, 'rais_(\\d{{4}})_', 1) AS INT) AS ano, cbo2002,
               CASE WHEN idade BETWEEN 22 AND 25 THEN '22-25' ELSE 'outra' END AS fx, tamanho_estab AS porte, COUNT(*) AS vinc
        FROM read_parquet('{src}/rais_*_*.parquet', filename = true)
        WHERE vinculo_ativo_3112 = 1 AND tipo_vinculo IN (10, 15, 20, 25, 50, 55, 60, 65, 70, 75, 90, 95, 96, 97)
        GROUP BY ALL""").df()
    x.to_parquet(P / "rais_estoque_porte.parquet", index=False)
    x["g"] = x.cbo2002.map(q)
    x = x[x.g.isin([1, 5])]
    lin = []
    anos = sorted(x.ano.unique())
    for nome, cond in (("todos", x.porte >= 1), ("50+", x.porte >= 6), ("100+", x.porte >= 7), ("250+", x.porte >= 8), ("ate_49", x.porte <= 5)):
        for fx in ("todas", "22-25"):
            z = x[cond & ((x.fx == "22-25") if fx == "22-25" else True)]
            a = z.groupby(["ano", "g"]).vinc.sum().unstack("g")
            for ano in anos:
                if ano in a.index:
                    lin.append(dict(porte=nome, faixa=fx, ano=int(ano), q1=float(a.loc[ano, 1]), q5=float(a.loc[ano, 5]),
                                    razao_q5_q1_vs_2021_pct=100 * (a.loc[ano, 5] / a.loc[ano, 1] / (a.loc[2021, 5] / a.loc[2021, 1]) - 1) if 2021 in a.index else np.nan))
    t = pd.DataFrame(lin)
    t.to_csv(OUT / "revisao9_rais_estoque_porte.csv", index=False)
    print(t.round(1).to_string(), flush=True)

print("fim", flush=True)
