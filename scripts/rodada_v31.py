"""Rodada definitiva do protocolo v3.1 (CAGED: análise principal, setor, idade, pré-tendência,
sensibilidades, secundárias). Saídas em resultados_v31/.

Uso: python scripts/rodada_v31.py [--boot 999]
"""
import argparse
import json
import warnings
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

from comum import FAIXAS, faixa, holm, holm_por_familia, periodo
from v31_base import P, PROC, R, cenarios_correspondencia, exposicao, pesos, principal, quintil_por_limiar, quintis_blocos

warnings.filterwarnings("ignore")
OUT = R / "resultados_v31"
OUT.mkdir(exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument("--boot", type=int, default=999)
ap.add_argument("--so", default="")
ap.add_argument("--dims", default="")
A = ap.parse_args()
rng = np.random.default_rng(20261208)
LN9, LN11, LN95, LN105 = np.log(0.9), np.log(1.1), np.log(0.95), np.log(1.05)
PER = ["P0", "P1", "P2", "P3", "P4"]


def salvar(df, nome):
    df.to_csv(OUT / f"{nome}.csv", index=False)
    print(f"gravado {nome} ({len(df)} linhas)", flush=True)


# ---------------------------------------------------------------- dados
q, LIM, W, E = principal()
c = pd.read_parquet(P / "caged_cbo_idade.parquet")
c["per"] = periodo(c.comp).values
c = c[c.per.isin(PER)]
c["faixa"] = faixa(c.idade).astype(str)
FL = c.groupby(["cbo2002", "per", "faixa"], observed=True)[["adm", "desl"]].sum().reset_index()


def painel(df, y, grupos, faixa_sel=None, unidade=("cbo2002",), per=PER):
    """Painel balanceado (zeros verdadeiros) para as ocupações com grupo e algum evento."""
    d = df if faixa_sel is None else df[df.faixa == faixa_sel]
    d = d[d.per.isin(per)]
    u = list(unidade)
    d = d.groupby(u + ["per"])[y].sum().clip(lower=0).unstack(fill_value=0)
    for p in per:
        if p not in d.columns:
            d[p] = 0
    d = d[per].stack().rename("y").reset_index()
    d["grupo"] = d["cbo2002"].map(grupos)
    d = d[d.grupo.notna()]
    tot = d.groupby(u)["y"].transform("sum")
    sai = d[tot == 0]
    d = d[tot > 0].copy()
    d["fam"] = d["cbo2002"].str[:4]
    return d, sai


def ppml(d, ref="P0", grupos_int=(2, 3, 4, 5), fe=("unid", "per"), cluster="fam", extra_fe=None):
    d = d.copy()
    if "unid" not in d:
        d["unid"] = d["cbo2002"]
    novas = {}
    for g in grupos_int:
        for t in sorted(d.per.unique()):
            if t != ref:
                novas[f"g{g}_{t}"] = ((d.grupo == g) & (d.per == t)).astype(np.int8)
    d = pd.concat([d, pd.DataFrame(novas, index=d.index)], axis=1)
    fes = " + ".join(list(fe) + list(extra_fe or []))
    fit = pf.fepois(f"y ~ {' + '.join(novas)} | {fes}", data=d, vcov={"CRV1": cluster})
    return fit


def coef(fit, nome):
    t = fit.tidy()
    if nome not in t.index:
        return np.nan, np.nan
    return float(t.loc[nome, "Estimate"]), float(t.loc[nome, "Std. Error"])


def razao_totais(d, g=5, t="P4", ref="P0"):
    s = d.groupby(["grupo", "per"])["y"].sum()
    return np.log(s[(g, t)] / s[(g, ref)]) - np.log(s[(1, t)] / s[(1, ref)])


def linha_teste(nome, fx, b, ep, extra=None):
    z = b / ep if ep and ep > 0 else np.nan
    p = 2 * stats.norm.sf(abs(z))
    # TOST nas margens de 10% e 5%
    p10 = max(stats.norm.sf((b - LN9) / ep), stats.norm.cdf((b - LN11) / ep)) if ep > 0 else np.nan
    p5 = max(stats.norm.sf((b - LN95) / ep), stats.norm.cdf((b - LN105) / ep)) if ep > 0 else np.nan
    r = dict(analise=nome, faixa=fx, beta=b, ep=ep, efeito_pct=100 * (np.exp(b) - 1), p=p,
             ic95_inf=b - 1.96 * ep, ic95_sup=b + 1.96 * ep, ic90_inf=b - 1.645 * ep, ic90_sup=b + 1.645 * ep,
             icbonf_inf=b - stats.norm.ppf(1 - 0.05 / 16) * ep, icbonf_sup=b + stats.norm.ppf(1 - 0.05 / 16) * ep,
             p_tost10=p10, p_tost5=p5, mde_ind=2.8 * ep, mde_holm=3.58 * ep)
    r.update(extra or {})
    return r


def ajustar(T):
    # Famílias do protocolo (comum.familia_holm): oito faixas por análise, com 'todas' fora da família;
    # cortes com Holm dentro da dimensão, por faixa. Correção pós-rodada: a versão usada na rodada
    # definitiva agrupava por 'analise' (nove linhas, com 'todas') e, nos cortes, por categoria.
    T = T.copy()
    for col, nova in (("p", "p_holm"), ("p_tost10", "p_tost10_holm"), ("p_tost5", "p_tost5_holm")):
        T[nova] = holm_por_familia(T, col)
    T["divergencia"] = T.p_holm < 0.05
    T["equivalencia10"] = T.p_tost10_holm < 0.05
    T["equivalencia5"] = T.p_tost5_holm < 0.05
    T["conclusao"] = np.select(
        [T.divergencia & T.equivalencia10, T.divergencia, T.equivalencia10],
        ["divergência detectável, menor que 10%", "divergência", "descarta divergência de 10% ou mais"],
        "inconclusivo")
    return T


def rodar_faixas(nome, df, y, grupos, cluster="fam", per=PER, faixas=FAIXAS, guardar_coefs=True):
    linhas, coefs, separ = [], [], []
    for fx in faixas:
        d, sai = painel(df, y, grupos, None if (fx == "todas" and "todas" not in set(df.faixa)) else fx, per=per)
        if cluster == "isco":
            d["fam"] = d.cbo2002.map(E["isco08"]).fillna("sem")
        fit = ppml(d)
        b, ep = coef(fit, "g5_P4" if "P4" in per else f"g5_{per[-1]}")
        ident = razao_totais(d, t="P4" if "P4" in per else per[-1])
        s = d.groupby(["grupo", "per"])["y"].sum()
        ref = s[(5, "P0")] * s[(1, per[-1])] / s[(1, "P0")]
        linhas.append(linha_teste(nome, fx, b, ep, dict(
            identidade_razao_totais=ident, dif_identidade=abs(ident - b),
            adm_q5_p0=s[(5, "P0")], adm_q1_p0=s[(1, "P0")], adm_q5_ult=s[(5, per[-1])], adm_q1_ult=s[(1, per[-1])],
            ref_q5_ult=ref, margem10_adm=0.1 * ref, n_ocup=d.cbo2002.nunique(), n_fam=d.fam.nunique())))
        separ.append(dict(analise=nome, faixa=fx, ocup_sem_eventos=sai.cbo2002.nunique(),
                          vinc_2021_ocup_sem_eventos=float(W.reindex(sai.cbo2002.unique()).sum())))
        if guardar_coefs:
            t = fit.tidy()
            for n in t.index:
                g, per_ = n.split("_")
                coefs.append(dict(analise=nome, faixa=fx, grupo=int(g[1:]), per=per_, beta=t.loc[n, "Estimate"],
                                  ep=t.loc[n, "Std. Error"]))
        print(f"  {nome} {y} {fx}: beta={b:+.4f} (EP {ep:.4f}) ident={ident:+.4f}", flush=True)
    return linhas, coefs, separ


TESTES, COEFS, SEPAR = [], [], []


def registrar(nome, df, y, grupos, **kw):
    l, c_, s = rodar_faixas(nome, df, y, grupos, **kw)
    TESTES.extend(l); COEFS.extend(c_); SEPAR.extend(s)


def etapa(nome):
    return (not A.so) or (nome in A.so.split(","))


# ---------------------------------------------------------------- 1. principal e trajetórias
if etapa("principal"):
    registrar("principal", FL, "adm", q, faixas=FAIXAS + ["todas"])
    registrar("desligamentos", FL, "desl", q, faixas=FAIXAS + ["todas"])
    tr = FL.assign(q=FL.cbo2002.map(q)).dropna(subset=["q"]).groupby(["faixa", "q", "per"])[["adm", "desl"]].sum().reset_index()
    tr["adm_idx"] = tr.adm / tr.groupby(["faixa", "q"]).adm.transform(lambda s: s.iloc[0]) * 100
    tt = FL.assign(q=FL.cbo2002.map(q)).dropna(subset=["q"]).groupby(["q", "per"])[["adm", "desl"]].sum().reset_index().assign(faixa="todas")
    tt["adm_idx"] = tt.adm / tt.groupby("q").adm.transform(lambda s: s.iloc[0]) * 100
    salvar(pd.concat([tr, tt]), "trajetorias")

# ---------------------------------------------------------------- 2. dentro do setor (suporte comum)
if etapa("setor"):
    cs = duckdb.sql(f"""
      SELECT cbo2002, faixa, valor AS secao,
             CASE WHEN comp >= 202111 AND comp <= 202210 THEN 'P0' WHEN comp >= 202211 AND comp <= 202310 THEN 'P1'
                  WHEN comp >= 202311 AND comp <= 202410 THEN 'P2' WHEN comp >= 202411 AND comp <= 202510 THEN 'P3'
                  WHEN comp >= 202511 AND comp <= 202610 THEN 'P4' END AS per,
             SUM(adm) AS adm
      FROM '{P}/caged_cortes.parquet' WHERE dim = 'secao' AND comp >= 202111 GROUP BY ALL""").df()
    cs = cs[cs.secao.notna()]
    cs["q"] = cs.cbo2002.map(q)
    b0 = cs[(cs.per == "P0") & cs.q.isin([1, 5])].groupby(["secao", "q"]).adm.sum().unstack(fill_value=0)
    suporte = b0[(b0.get(1, 0) >= 1000) & (b0.get(5, 0) >= 1000)].index.tolist()
    fora = cs[~cs.secao.isin(suporte) & (cs.per == "P0")].adm.sum() / cs[cs.per == "P0"].adm.sum()
    json.dump({"secoes_suporte": suporte, "parcela_admissoes_P0_fora": float(fora),
               "secoes_fora": sorted(set(cs.secao) - set(suporte))}, open(OUT / "setor_suporte.json", "w"), indent=1)
    sup = cs[cs.secao.isin(suporte)]
    for fx in FAIXAS + ["todas"]:
        d0 = sup if fx == "todas" else sup[sup.faixa == fx]
        d = d0.groupby(["cbo2002", "secao", "per"]).adm.sum().clip(lower=0).unstack(fill_value=0).reindex(columns=PER, fill_value=0).stack().rename("y").reset_index()
        d["grupo"] = d.cbo2002.map(q)
        d = d[d.grupo.notna()]
        d = d[d.groupby(["cbo2002", "secao"]).y.transform("sum") > 0]
        d["fam"] = d.cbo2002.str[:4]
        d["unid"] = d.cbo2002 + "_" + d.secao
        d["secao_per"] = d.secao + "_" + d.per
        f1 = ppml(d)  # nacional na amostra de suporte
        f2 = ppml(d, fe=("unid", "secao_per"))  # dentro do setor
        for nome, f in (("setor_nacional_suporte", f1), ("setor_dentro", f2)):
            b, ep = coef(f, "g5_P4")
            TESTES.append(linha_teste(nome, fx, b, ep, dict(n_unid=d.unid.nunique())))
            print(f"  {nome} {fx}: {b:+.4f} ({ep:.4f})", flush=True)

# ---------------------------------------------------------------- 3. teste direto entre idades
if etapa("idade"):
    fl = FL[FL.per.isin(["P0", "P4"])].copy()
    fl["fx"] = fl.faixa.replace({"31-34": "31-49", "35-40": "31-49", "41-49": "31-49"})
    fl["grupo"] = fl.cbo2002.map(q)
    fl = fl[fl.grupo.isin([1, 5])]
    d = fl.groupby(["cbo2002", "fx", "per"]).adm.sum().unstack(fill_value=0).reindex(columns=["P0", "P4"], fill_value=0).stack().rename("y").reset_index()
    d["grupo"] = d.cbo2002.map(q)
    d = d[d.groupby(["cbo2002", "fx"]).y.transform("sum") > 0]
    d["fam"] = d.cbo2002.str[:4]
    d["cbo_per"] = d.cbo2002 + "_" + d.per
    d["fx_per"] = d.fx + "_" + d.per
    d["cbo_fx"] = d.cbo2002 + "_" + d.fx
    alvos = ["14-17", "18-21", "22-25", "26-30", "50+"]
    novas = {f"q5_{a.replace('-', '_').replace('+', 'mais')}_P4": ((d.grupo == 5) & (d.fx == a) & (d.per == "P4")).astype(np.int8) for a in alvos}
    d = pd.concat([d, pd.DataFrame(novas, index=d.index)], axis=1)
    fit = pf.fepois(f"y ~ {' + '.join(novas)} | cbo_per + fx_per + cbo_fx", data=d, vcov={"CRV1": "fam"})
    for a, n in zip(alvos, novas):
        b, ep = coef(fit, n)
        TESTES.append(linha_teste("idade_direto", a, b, ep))
        print(f"  idade {a}: {b:+.4f} ({ep:.4f})", flush=True)
    # participação em pontos percentuais (descritiva)
    part = fl.groupby(["grupo", "per", "fx"]).adm.sum()
    part = (part / part.groupby(["grupo", "per"]).transform("sum") * 100).rename("participacao_pct").reset_index()
    salvar(part, "idade_participacao")

# ---------------------------------------------------------------- 4. pré-tendência e cenário 16 delta (bootstrap por família)
if etapa("pre"):
    cq = c0 = pd.read_parquet(P / "caged_cbo_idade.parquet", columns=["comp", "cbo2002", "idade", "adm"])
    cq = cq[(cq.comp >= 202101) & (cq.comp <= 202209)].copy()
    cq["faixa"] = faixa(cq.idade).astype(str)
    cq["tri"] = (cq.comp // 100).astype(str) + "T" + ((cq.comp % 100 - 1) // 3 + 1).astype(str)
    cq["grupo"] = cq.cbo2002.map(q)
    cq = cq[cq.grupo.isin([1, 5])]
    TRIS = sorted(cq.tri.unique())
    tau = {t: i for i, t in enumerate(TRIS)}
    QA = cq.groupby(["cbo2002", "faixa", "tri"]).adm.sum()
    FA = FL[FL.per.isin(["P0", "P4"])].assign(grupo=lambda d: d.cbo2002.map(q))
    FA = FA[FA.grupo.isin([1, 5])].groupby(["cbo2002", "faixa", "per"]).adm.sum()

    def delta_beta(fams_amostra, fx):
        """Reestima delta (PPML nas contagens trimestrais) e beta (razão dos totais = PPML) na mesma amostra."""
        qa = QA.xs(fx, level="faixa").unstack(fill_value=0).reindex(columns=TRIS, fill_value=0)
        fa = FA.xs(fx, level="faixa").unstack(fill_value=0).reindex(columns=["P0", "P4"], fill_value=0)
        if fams_amostra is not None:
            idx = []
            for k, f in enumerate(fams_amostra):
                for cbo in FAMS[f]:
                    idx.append((cbo, f"{cbo}#{k}"))
            mapa = pd.DataFrame(idx, columns=["cbo2002", "rep"])
            qa = mapa.join(qa, on="cbo2002", how="inner").set_index("rep")
            fa = mapa.join(fa, on="cbo2002", how="inner").set_index("rep")
            qa.index.name = fa.index.name = "unid"
        else:
            qa = qa.copy(); fa = fa.copy(); qa.index.name = fa.index.name = "unid"
            qa["cbo2002"] = qa.index; fa["cbo2002"] = fa.index
        g_q = qa["cbo2002"].map(q)
        g_f = fa["cbo2002"].map(q)
        s = fa[["P0", "P4"]].groupby(g_f).sum()
        beta = np.log(s.loc[5, "P4"] / s.loc[5, "P0"]) - np.log(s.loc[1, "P4"] / s.loc[1, "P0"])
        d = qa[TRIS].stack().rename("y").reset_index().rename(columns={"level_1": "tri"})
        d.columns = ["unid", "tri", "y"]
        d["grupo"] = d.unid.map(g_q)
        d = d[d.groupby("unid").y.transform("sum") > 0]
        d["unid_qoy"] = d.unid.astype(str) + "_" + d.tri.str[-1]
        d["q5tau"] = (d.grupo == 5) * d.tri.map(tau)
        fit = pf.fepois("y ~ q5tau | unid_qoy + tri", data=d, vcov="iid")
        return float(fit.coef()["q5tau"]), float(beta), fit

    fam_de = pd.Series(sorted(set(QA.index.get_level_values(0)) | set(FA.index.get_level_values(0))))
    FAMS = fam_de.groupby(fam_de.str[:4]).apply(list).to_dict()
    lista_fams = list(FAMS)
    arq_pre = OUT / "pre_tendencia_parcial.csv"
    pre = pd.read_csv(arq_pre).to_dict("records") if arq_pre.exists() else []
    feitas = {r["faixa"] for r in pre}
    for fx in FAIXAS:
        if fx in feitas:
            print(f"  pre {fx}: já calculada (retomada)", flush=True)
            continue
        dl, bt, fit0 = delta_beta(None, fx)
        # checagem: três contrastes do mesmo trimestre 2021Tk vs 2022Tk (cada um estima -4 delta), GLS por bootstrap
        reps_d, reps_b, reps_c = [], [], []
        for _ in range(A.boot):
            amostra = rng.choice(lista_fams, size=len(lista_fams), replace=True)
            try:
                d_, b_, _f = delta_beta(amostra, fx)
            except Exception:
                continue
            reps_d.append(d_); reps_b.append(b_)
        reps_d, reps_b = np.array(reps_d), np.array(reps_b)
        cen = bt - 16 * dl
        reps_cen = reps_b - 16 * reps_d
        pre.append(dict(faixa=fx, delta=dl, ep_delta_boot=reps_d.std(ddof=1), beta=bt, ep_beta_boot=reps_b.std(ddof=1),
                        cov_beta_delta=np.cov(reps_b, reps_d)[0, 1], cenario_beta_menos_16delta=cen,
                        cen_ic95_inf=np.percentile(reps_cen, 2.5), cen_ic95_sup=np.percentile(reps_cen, 97.5),
                        ruptura_delta_por_trimestre=bt / 16, ruptura_delta_por_ano=bt / 4, n_boot=len(reps_d)))
        pd.DataFrame(pre).to_csv(arq_pre, index=False)
        print(f"  pre {fx}: delta={dl:+.4f} (EP {reps_d.std(ddof=1):.4f}); beta={bt:+.4f}; cenário={cen:+.4f} "
              f"[{np.percentile(reps_cen, 2.5):+.3f}, {np.percentile(reps_cen, 97.5):+.3f}]", flush=True)
    salvar(pd.DataFrame(pre), "pre_tendencia")

    # coeficientes trimestrais (descritivos): 2021T1..2026T3, efeitos de ocupação x trimestre do ano, base = 4 trimestres de 2021T4-2022T3
    cq2 = c0[(c0.comp >= 202101) & (c0.comp <= 202609)].copy()
    cq2["faixa"] = faixa(cq2.idade).astype(str)
    cq2["tri"] = (cq2.comp // 100).astype(str) + "T" + ((cq2.comp % 100 - 1) // 3 + 1).astype(str)
    BASE = ["2021T4", "2022T1", "2022T2", "2022T3"]
    tris = []
    for fx in FAIXAS:
        d = cq2[cq2.faixa == fx].groupby(["cbo2002", "tri"]).adm.sum().unstack(fill_value=0).stack().rename("y").reset_index()
        d["grupo"] = d.cbo2002.map(q)
        d = d[d.grupo.isin([1, 5])]
        d = d[d.groupby("cbo2002").y.transform("sum") > 0]
        d["fam"] = d.cbo2002.str[:4]
        d["cbo_qoy"] = d.cbo2002 + "_" + d.tri.str[-1]
        nov = {f"g5_{t}": ((d.grupo == 5) & (d.tri == t)).astype(np.int8) for t in sorted(d.tri.unique()) if t not in BASE}
        d = pd.concat([d, pd.DataFrame(nov, index=d.index)], axis=1)
        fit = pf.fepois(f"y ~ {' + '.join(nov)} | cbo_qoy + tri", data=d, vcov={"CRV1": "fam"})
        t = fit.tidy()
        faltam = [n for n in nov if n not in t.index]
        for n in t.index:
            tris.append(dict(faixa=fx, tri=n[3:], beta=t.loc[n, "Estimate"], ep=t.loc[n, "Std. Error"]))
        print(f"  trimestral {fx}: {len(t)} coeficientes, colineares: {faltam}", flush=True)
    salvar(pd.DataFrame(tris), "trimestral")

# ---------------------------------------------------------------- 5. sensibilidades
if etapa("sens"):
    # medidas alternativas e pesos de 2022 (recalculam quintis)
    for m in ("eloundou_beta", "aei_uso", "aei_exposicao_observada"):
        qm, _ = quintis_blocos(E[m].reindex(W.index), W)
        registrar(f"medida_{m}", FL, "adm", qm, guardar_coefs=False)
    # gradientes da OIT: grupo 1 = não exposto; 5 = gradientes 3 e 4 (demais em 2, 3, 4)
    cat = E["oit_categoria"].map({"Not Exposed": 1, "Minimal Exposure": 2, "Gradient 1": 3, "Gradient 2": 4, "Gradient 3": 5, "Gradient 4": 5})
    registrar("gradientes_oit", FL, "adm", cat, guardar_coefs=False)
    try:
        w22 = pesos(2022)
        q22, _ = quintis_blocos(E["oit_media"].reindex(w22.index), w22)
        registrar("pesos_2022", FL, "adm", q22, guardar_coefs=False)
    except Exception as e:
        print("pesos 2022 indisponíveis:", e)
    # cenários de correspondência (limiares fixos)
    cen, _ = cenarios_correspondencia()
    for k, nota in cen.items():
        registrar(f"corresp_{k}", FL, "adm", quintil_por_limiar(nota.reindex(W.index), LIM), guardar_coefs=False)
    # sem TI
    ti = [k for k in W.index if k.startswith(("2121", "2122", "2123", "2124", "3171", "3172", "1425"))]
    registrar("sem_ti", FL[~FL.cbo2002.isin(ti)], "adm", q, guardar_coefs=False)
    # agrupamento por ISCO-08
    registrar("cluster_isco", FL, "adm", q, cluster="isco", guardar_coefs=False)
    # média P1-P4 (sensibilidade fixada): período pós único
    fm = FL.copy(); fm["per"] = fm.per.replace({"P1": "Pm", "P2": "Pm", "P3": "Pm", "P4": "Pm"})
    registrar("media_P1_P4", fm, "adm", q, per=["P0", "Pm"], guardar_coefs=False)
    # só MOV
    m = pd.read_parquet(P / "caged_cbo_idade_mov.parquet"); m["per"] = periodo(m.comp).values; m = m[m.per.isin(PER)]
    m["faixa"] = faixa(m.idade).astype(str)
    registrar("so_mov", m.groupby(["cbo2002", "per", "faixa"], observed=True)[["adm"]].sum().reset_index(), "adm", q, guardar_coefs=False)
    # sem aprendizes e sem intermitentes (painel de cortes, valor 0)
    for dim in ("aprendiz", "intermitente"):
        x = duckdb.sql(f"""SELECT cbo2002, faixa, comp, SUM(adm) adm FROM '{P}/caged_cortes.parquet'
                           WHERE dim = '{dim}' AND valor = '0' AND comp >= 202111 GROUP BY ALL""").df()
        x["per"] = periodo(x.comp).values
        registrar(f"sem_{dim}", x.groupby(["cbo2002", "per", "faixa"])[["adm"]].sum().reset_index(), "adm", q, guardar_coefs=False)

# ---------------------------------------------------------------- 6. automação x complementação (exploratória)
if etapa("autom"):
    e = E.reindex(W.index); ww = W.reindex(e.index)
    ok = e.aei_uso.notna() & e.aei_automacao.notna()
    o = e.aei_uso[ok].sort_values(); cum = ww[o.index].cumsum() / ww[o.index].sum()
    alto = ok & (e.aei_uso > o[cum >= 0.5].iloc[0])
    ga = pd.Series(np.where(ok, 1.0, np.nan), index=e.index)
    a_cut = e.aei_automacao[alto].quantile(2 / 3); c_cut = e.aei_complementacao[alto].quantile(2 / 3)
    ga[alto] = 4
    ga[alto & (e.aei_complementacao >= c_cut)] = 3
    ga[alto & (e.aei_automacao >= a_cut)] = 2  # quem está nos dois terços superiores fica em automação
    json.dump({"corte_automacao": float(a_cut), "corte_complementacao": float(c_cut),
               "vinc": {str(int(k)): float(v) for k, v in W.groupby(ga).sum().items()}}, open(OUT / "automacao_grupos.json", "w"), indent=1)
    for fx in FAIXAS + ["todas"]:
        d, _ = painel(FL, "adm", ga, None if fx == "todas" else fx)
        fit = ppml(d, grupos_int=(2, 3, 4))
        b2, e2 = coef(fit, "g2_P4"); b3, e3 = coef(fit, "g3_P4")
        V = fit._vcov; nm = list(fit.coef().index)
        i2, i3 = nm.index("g2_P4"), nm.index("g3_P4")
        dif = b2 - b3; ep_dif = float(np.sqrt(V[i2, i2] + V[i3, i3] - 2 * V[i2, i3]))
        TESTES.append(linha_teste("automacao_vs_complementacao", fx, dif, ep_dif, dict(b_automacao=b2, ep_automacao=e2, b_complementacao=b3, ep_complementacao=e3)))
        print(f"  autom {fx}: aut={b2:+.3f} comp={b3:+.3f} dif={dif:+.3f} ({ep_dif:.3f})", flush=True)

# ---------------------------------------------------------------- 7. cortes (admissões), taxas e tipos de desligamento
if etapa("cortes"):
    PER_SQL = """CASE WHEN comp BETWEEN 202111 AND 202210 THEN 'P0' WHEN comp BETWEEN 202211 AND 202310 THEN 'P1'
                 WHEN comp BETWEEN 202311 AND 202410 THEN 'P2' WHEN comp BETWEEN 202411 AND 202510 THEN 'P3'
                 WHEN comp BETWEEN 202511 AND 202610 THEN 'P4' END"""
    for dim in (A.dims.split(",") if A.dims else ("sexo", "instrucao", "regiao", "porte", "tipo_desl")):
        fonte = f"{P}/caged_instrucao.parquet" if dim == "instrucao" else f"{P}/caged_cortes.parquet"  # escala oficial do grau de instrução
        x = duckdb.sql(f"""SELECT valor, cbo2002, faixa, {PER_SQL} AS per, SUM(adm) adm, SUM(desl) desl
                           FROM '{fonte}' WHERE comp >= 202111 AND dim = '{dim}'
                             AND faixa IN ('18-21', '22-25', '26-30') OR (comp >= 202111 AND dim = '{dim}' AND FALSE)
                           GROUP BY ALL""").df()
        xt = duckdb.sql(f"""SELECT valor, cbo2002, 'todas' AS faixa, {PER_SQL} AS per, SUM(adm) adm, SUM(desl) desl
                            FROM '{fonte}' WHERE comp >= 202111 AND dim = '{dim}' GROUP BY ALL""").df()
        x = pd.concat([x, xt])
        for valor, d in x.groupby("valor"):
            y = "desl" if dim == "tipo_desl" else "adm"
            if dim == "tipo_desl" and valor not in ("31", "32", "40", "43", "45", "90"):
                continue
            if d[(d.per == "P0") & (d.faixa == "todas")][y].sum() < 50000:
                continue
            l, _, _ = rodar_faixas(f"corte_{dim}={valor}", d.drop(columns=[]), y, q, faixas=["18-21", "22-25", "26-30", "todas"], guardar_coefs=False)
            TESTES.extend(l)
        del x, xt

# ---------------------------------------------------------------- gravação
if TESTES:
    T = ajustar(pd.DataFrame(TESTES))
    nome = "testes" if not A.so else f"testes_{A.so.replace(',', '_')}"
    salvar(T, nome)
if COEFS:
    salvar(pd.DataFrame(COEFS), "coefs" if not A.so else f"coefs_{A.so.replace(',', '_')}")
if SEPAR:
    salvar(pd.DataFrame(SEPAR), "separacao" if not A.so else f"separacao_{A.so.replace(',', '_')}")
