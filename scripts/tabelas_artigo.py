"""Rotina única das tabelas de resultados do artigo IATB-01.

1. Reaplica as famílias de Holm do protocolo v3.1 (comum.familia_holm) aos resultados da rodada definitiva,
   sem reestimar nada: oito faixas por análise, com 'todas' fora da família; cortes com Holm dentro da
   dimensão, por faixa. Os valores ajustados da rodada ficam guardados na coluna p_holm_rodada.
2. Gera os corpos das tabelas em artigo/tabelas/*.tex, lidos pelo artigo com \\input.

Uso: python scripts/tabelas_artigo.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from comum import holm_por_familia  # noqa: E402

R = Path(__file__).resolve().parents[1]
RES = R / "resultados_v31"
TAB = R / "artigo" / "tabelas"
TAB.mkdir(exist_ok=True)
FX = ["14-17", "18-21", "22-25", "26-30", "31-34", "35-40", "41-49", "50+"]

# ---------------------------------------------------------------- 1. famílias de Holm
ARQS = ["testes_principal_setor_idade", "testes_sens_autom", "testes_cortes", "testes_cortes_instrucao", "testes_extra_pnad"]


def reajustar(nome):
    T = pd.read_csv(RES / f"{nome}.csv")
    if "p_holm_rodada" not in T.columns:
        for c in ("p_holm", "p_tost10_holm", "p_tost5_holm"):
            if c in T.columns:
                T[c.replace("_holm", "_holm_rodada")] = T[c]
    for c, orig in (("p_holm", "p"), ("p_tost10_holm", "p_tost10"), ("p_tost5_holm", "p_tost5")):
        if orig in T.columns:
            T[c] = holm_por_familia(T, orig)
    if "divergencia" in T.columns:
        T["divergencia"] = T.p_holm < 0.05
        T["equivalencia10"] = T.p_tost10_holm < 0.05
        T["equivalencia5"] = T.p_tost5_holm < 0.05
        T["conclusao"] = np.select(
            [T.divergencia & T.equivalencia10, T.divergencia, T.equivalencia10],
            ["divergência detectável, menor que 10%", "divergência", "descarta divergência de 10% ou mais"],
            "inconclusivo")
    T.to_csv(RES / f"{nome}.csv", index=False)
    return T


T = {n: reajustar(n) for n in ARQS}

# ---------------------------------------------------------------- formatação


def num(x, d=1, sinal=True):
    s = f"{x:+.{d}f}" if sinal else f"{x:.{d}f}"
    return "$" + s.replace(".", "{,}") + "$"


def pv(p):
    if p < 0.001:
        return "$<$0,001"
    return (f"{p:.3f}" if p < 0.1 else f"{p:.2f}").replace(".", ",")


def ic(lo, hi, log=True):
    f = (lambda v: 100 * (np.exp(v) - 1)) if log else (lambda v: v)
    return "$[" + f"{f(lo):+.1f};{f(hi):+.1f}".replace(".", "{,}") + "]$"


rot = lambda fx: {"todas": "Todas"}.get(fx, fx.replace("-", "--"))


def gravar(nome, linhas):
    (TAB / f"{nome}.tex").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("gravado", nome)


# ---------------------------------------------------------------- Tabela II: principal e dentro do setor
P = T["testes_principal_setor_idade"]
pr, st = P[P.analise == "principal"].set_index("faixa"), P[P.analise == "setor_dentro"].set_index("faixa")
SB = pd.read_csv(RES / "revisao9_score_bootstrap.csv").set_index("faixa")
L = []
for fx in FX + ["todas"]:
    r = pr.loc[fx]
    pcol = pv(r.p_holm) + ("$^{a}$" if fx == "todas" else "")
    pb = pv(SB.loc[fx, "p_score"] if fx == "todas" else SB.loc[fx, "p_score_holm"]) + ("$^{a}$" if fx == "todas" else "")
    L.append(f"{rot(fx)} & {num(r.efeito_pct)} & {ic(r.ic95_inf, r.ic95_sup)} & {pcol} & {pb} & {num(st.loc[fx].efeito_pct)} \\\\")
gravar("tab_principal", L)

# ---------------------------------------------------------------- Tabela III: teste direto entre idades (ref. 31-49)
idd = P[P.analise == "idade_direto"].set_index("faixa")
L = []
for fx in ["14-17", "18-21", "22-25", "26-30", "50+"]:
    r = idd.loc[fx]
    L.append(f"{rot(fx)} & {num(r.efeito_pct)} & {ic(r.ic95_inf, r.ic95_sup)} & {pv(r.p_holm)} & {pv(r.p_tost10_holm)} \\\\")
gravar("tab_idade", L)

# ---------------------------------------------------------------- Tabela IV: cortes (todas as idades)
C = pd.concat([T["testes_cortes"], T["testes_cortes_instrucao"]])
C = C[C.faixa == "todas"].set_index("analise")


def lin(rotulo, chaves):
    rs = [C.loc[f"corte_{k}"] for k in chaves]
    v = "; ".join(num(r.efeito_pct).strip("$") for r in rs)
    p = "; ".join(pv(r.p_holm) for r in rs)
    return f"{rotulo} & ${v}$ & {p} \\\\"


L = [lin("Homens; mulheres", ["sexo=1", "sexo=3"]),
     lin("Até fundamental; médio", ["instrucao=ate_fundamental", "instrucao=medio"]),
     lin("Sup. incompleto; completo", ["instrucao=superior_incompleto", "instrucao=superior_completo_ou_mais"]),
     lin("Até 4; 5 a 9 empregados", ["porte=2", "porte=3"]),
     lin("10 a 19; 20 a 49", ["porte=4", "porte=5"]),
     lin("50 a 99; 100 a 249", ["porte=6", "porte=7"]),
     lin("250 a 499; 500 a 999", ["porte=8", "porte=9"]),
     lin("1.000 ou mais", ["porte=10"]),
     lin("Norte; Nordeste", ["regiao=1", "regiao=2"]),
     lin("Sudeste", ["regiao=3"]),
     lin("Sul; Centro-Oeste", ["regiao=4", "regiao=5"])]
gravar("tab_het", [x.replace("$; $", "; ") for x in L])

# ---------------------------------------------------------------- Tabela V: diferenças diretas entre cortes
H = pd.read_csv(RES / "testes_heterogeneidade_direta.csv")
CURTO = {"Mulheres vs. homens": "Mulheres vs. homens", "1.000 ou mais vs. 1 a 9 empregados": "1.000+ vs. 1 a 9 empreg.",
         "500 ou mais vs. 1 a 9 empregados": "500+ vs. 1 a 9 empreg.", "Superior completo vs. médio": "Superior vs. médio",
         "Superior completo vs. até fundamental": "Superior vs. até fund.", "Sudeste vs. demais regiões": "Sudeste vs. demais"}
L = [f"{CURTO[r.contraste]} & {num(r.efeito_pct)} & {ic(r.ic95_inf, r.ic95_sup, log=False)} & {pv(r.p_holm)} \\\\" for r in H.itertuples()]
gravar("tab_hetdir", L)

# ---------------------------------------------------------------- Tabela VI: robustez (22-25)
S = T["testes_sens_autom"]
S = S[S.faixa == "22-25"].set_index("analise")
X = pd.read_csv(RES / "testes_extra_calendario_taxas_rais_validacao_concordancia.csv")
X = X[X.faixa == "22-25"].set_index("analise")
M = pd.read_csv(RES / "testes_extra_maturacao.csv").set_index(["analise", "faixa"])
VAR = [("Principal (OIT, pesos de 2021)", pr.loc["22-25"]),
       ("Eloundou et al.\\ ($\\beta$)", S.loc["medida_eloundou_beta"]),
       ("Gradientes da OIT", S.loc["gradientes_oit"]),
       ("Exposição observada (AEI)", S.loc["medida_aei_exposicao_observada"]),
       ("Uso observado (AEI), parcela", S.loc["medida_aei_uso"]),
       ("Uso por trabalhador (AEI; emenda 3.11)", pd.read_csv(RES / "emenda311_testes.csv").set_index(["analise", "faixa"]).loc[("medida_aei_uso_por_trabalhador", "22-25")]),
       ("Pesos de 2022", S.loc["pesos_2022"]),
       ("Só correspondência exata da tábua", S.loc["corresp_so_exata"]),
       ("Alternativas de conf.\\ M (7 ocup.)", S.loc["corresp_alternativas_M_todas"]),
       ("Sem ocupações de TI", S.loc["sem_ti"]),
       ("Sem aprendizes", S.loc["sem_aprendiz"]),
       ("Sem intermitentes", S.loc["sem_intermitente"]),
       ("Só declarações no prazo", S.loc["so_mov"]),
       ("Janelas de janeiro a outubro", X.loc["calendario_jan_out"]),
       ("Média de P1 a P4", S.loc["media_P1_P4"]),
       ("Erros agrupados por ISCO-08", S.loc["cluster_isco"])]
L = [f"{n} & {num(r.efeito_pct)} & {pv(r.p)} \\\\" for n, r in VAR]
c3, l3 = M.loc[("maturacao_completa_9m", "22-25")], M.loc[("maturacao_limitada3m_9m", "22-25")]
L.append(f"Nove meses, revisão completa & {num(c3.efeito_pct)} & {pv(c3.p)} \\\\")
L.append(f"Nove meses, três meses de revisão & {num(l3.efeito_pct)} & {pv(l3.p)} \\\\")
gravar("tab_rob", L)

# ---------------------------------------------------------------- Tabela VII: tendência anterior
D = pd.read_csv(RES / "pre_tendencia.csv").set_index("faixa")
f3 = lambda v: f"{v:+.3f}".replace(".", ",").replace("+", "$+$").replace("-", "$-$")
f2 = lambda v: f"{v:+.2f}".replace(".", ",").replace("+", "$+$").replace("-", "$-$")
L = [f"{rot(fx)} & {f3(r.delta)} ({r.ep_delta_boot:.3f}".replace(".", ",") + f") & {f3(r.beta)} & {f3(r.cenario_beta_menos_16delta)} [{f2(r.cen_ic95_inf)}; {f2(r.cen_ic95_sup)}] \\\\"
     for fx, r in D.loc[FX].iterrows()]
gravar("tab_pre", L)

# ---------------------------------------------------------------- números citados no texto (conferência)
cit = {
    "todas_p_bruto": pr.loc["todas"].p,
    "pnad_formal_todas_p_bruto": T["testes_extra_pnad"].set_index(["analise", "faixa"]).loc[("pnad_formal", "todas")].p,
    "desl_pedido_40": C.loc["corte_tipo_desl=40"][["efeito_pct", "p_holm"]].to_dict(),
    "desl_termino_43": C.loc["corte_tipo_desl=43"][["efeito_pct", "p_holm"]].to_dict(),
    "desl_sem_justa_causa_31": C.loc["corte_tipo_desl=31"][["efeito_pct", "p_holm"]].to_dict(),
    "sem_aprendiz_14_17": S.loc["sem_aprendiz"].name and T["testes_sens_autom"].set_index(["analise", "faixa"]).loc[("sem_aprendiz", "14-17")][["efeito_pct", "p"]].to_dict(),
    "maturacao_dif_max": float((M.xs("maturacao_limitada3m_9m").beta - M.xs("maturacao_completa_9m").beta).abs().max()),
}
for k, v in cit.items():
    print(k, v)

# ---------------------------------------------------------------- Emenda 3.2: gradiente Q2-Q5 (descritivo)
G = pd.read_csv(RES / "coefs_principal_setor_idade.csv")
G = G[(G.analise == "principal") & (G.per == "P4")].set_index(["faixa", "grupo"])
L = []
for g in (2, 3, 4, 5):
    cel = []
    for fx in ("todas", "22-25"):
        r = G.loc[(fx, g)]
        cel.append(f"{num(100 * (np.exp(r.beta) - 1))} {ic(r.beta - 1.96 * r.ep, r.beta + 1.96 * r.ep)}")
    L.append(f"Q{g} & " + " & ".join(cel) + " \\\\")
gravar("tab_gradiente", L)

# ---------------------------------------------------------------- Emenda 3.2: controle por teletrabalho (com intervalos)
TT = pd.read_csv(RES / "testes_teletrabalho_v32.csv").set_index(["analise", "faixa"])
L = []
for fx in ["22-25", "26-30", "31-34", "35-40", "todas"]:
    cel = []
    for a in ("tele_base_mesma_amostra", "tele_tele_continuo", "tele_tele_quartil"):
        r = TT.loc[(a, fx)]
        cel.append(f"{num(r.efeito_pct)} {ic(r.ic95_inf, r.ic95_sup)} & {pv(r.p_holm)}")
    L.append(f"{rot(fx)} & " + " & ".join(cel) + " \\\\")
gravar("tab_tele", L)

# ---------------------------------------------------------------- Emendas 3.3 e 3.4: explicações alternativas
ALT = pd.concat([pd.read_csv(RES / "testes_alternativas_v33.csv"), pd.read_csv(RES / "testes_revisao6_v34.csv")]).set_index(["analise", "faixa"])
LOO = pd.read_csv(RES / "influencia_loo.csv")
VAR = [("Principal (Q5 contra Q1)", None),
       ("Q5 contra Q3", "ref_q5_vs_q3"),
       ("Sem telemarketing (família 4223)", "infl_sem_telemarketing_4223"),
       ("Sem as cinco maiores ocupações do Q5", "infl_sem_top5_q5"),
       ("Admissões somadas por família da CBO", "familia_cbo_agregada"),
       ("Dentro da divisão da CNAE", "divisao_dentro"),
       ("Controle de recuperação no ano-base", "rev_controle_g")]
L = []
for nome, a in VAR:
    cel = []
    for fx in ("todas", "22-25"):
        r = pr.loc[fx] if a is None else ALT.loc[(a, fx)]
        cel.append(f"{num(r.efeito_pct)} & {pv(r.p_holm)}")
    L.append(f"{nome} & " + " & ".join(cel) + " \\\\")
cel = []
for fx in ("todas", "22-25"):
    g = LOO[LOO.faixa == fx]
    lo, hi = 100 * (np.exp(g.beta_sem.min()) - 1), 100 * (np.exp(g.beta_sem.max()) - 1)
    cel.append(f"${lo:+.1f}$ a ${hi:+.1f}$".replace(".", "{,}") + " & ")
L.append("Retirando uma ocupação por vez (mín.\\ a máx.) & " + " & ".join(cel) + " \\\\")
gravar("tab_alt", L)



# ---------------------------------------------------------------- Emendas 3.3 e 3.4: janela longa na RAIS (coordenadas da figura e tabela)
RC = pd.read_csv(RES / "rais_janela_coefs.csv")
ordem = ["R15", "R16", "R17", "R18", "R19", "R20", "R21"]
linhas_fig = []
for fx, nome in (("todas", "Todas as idades"), ("22-25", "22 a 25 anos")):
    g = RC[RC.faixa == fx].set_index("bloco")
    pts = []
    for b in ordem:
        if b == "R19":
            pts.append(f"({b},0) +- (0,0)")
        else:
            pts.append(f"({b},{g.loc[b, 'beta']:.3f}) +- (0,{1.96 * g.loc[b, 'ep']:.3f})")
    linhas_fig.append("% " + nome)
    linhas_fig.append(" ".join(pts))
gravar("fig_rais_coords", linhas_fig)
J3 = pd.read_csv(RES / "testes_rais_janela_v33.csv").set_index(["analise", "faixa"])
J4 = pd.read_csv(RES / "testes_rais_janela_v34.csv").set_index(["analise", "faixa"])
L = []
for fx in ["18-21", "22-25", "26-30", "31-34", "35-40", "41-49", "todas"]:
    d1 = J3.loc[("rais_tendencia_anual_2015_2019", fx)]
    d2 = J4.loc[("rais_tendencia_anual_2015_2018", fx)]
    c = J4.loc[("rais_cenario_bootstrap", fx)]
    L.append(f"{rot(fx)} & {f3(d1.beta)} ({d1.ep:.3f}".replace(".", ",") + f") & {f3(d2.beta)} & {f3(c.beta)} [{f2(c.ic95_inf)}; {f2(c.ic95_sup)}] \\\\")
gravar("tab_rais", L)

# ---------------------------------------------------------------- Emenda 3.5 (exploratória)
R7 = pd.read_csv(RES / "testes_revisao7_v35.csv").set_index(["analise", "faixa"])
VAR7 = [("Sem controle (amostra com as três medidas)", "dig_base"),
        ("Controle: digitalização prévia $D_o$", "dig_controle_D"),
        ("Controle: teletrabalho $\\tau_o$", "dig_controle_tau"),
        ("Controle: $D_o$ e $\\tau_o$", "dig_controle_D_e_tau"),
        ("Dentro de divisão da CNAE $\\times$ UF", "celulas_dentro_divisao_uf"),
        ("Nota contínua, por 0,1 de nota", "nota_continua_por_0,1"),
        ("Nota contínua dentro de faixas de $\\tau_o$, por 0,1", "suporte_nota_dentro_tau_5faixas_por_0,1")]
L = []
for nome, a in VAR7:
    cel = []
    for fx in ("todas", "22-25"):
        r = R7.loc[(a, fx)]
        cel.append(f"{num(r.efeito_pct)} {ic(r.ic95_inf, r.ic95_sup)} & {pv(r.p)}")
    L.append(f"{nome} & " + " & ".join(cel) + " \\\\")
gravar("tab_e35", L)
DC = pd.read_csv(RES / "revisao7_decis_coefs.csv")
L = []
for d in range(2, 11):
    cel = []
    for fx in ("todas", "22-25"):
        r = DC[(DC.faixa == fx) & (DC.decil == d)].iloc[0]
        cel.append(num(100 * (np.exp(r.beta) - 1)) + ("$^{*}$" if abs(r.beta / r.ep) > 1.96 else ""))
    L.append(f"{d}º & " + " & ".join(cel) + " \\\\")
gravar("tab_decis", L)

# ---------------------------------------------------------------- Emenda 3.7: modelo de ciclo calibrado antes de 2022
CI = pd.read_csv(RES / "revisao8_ciclo.csv")
nomes = {"ibcbr": "IBC-Br", "admissoes_totais": "Admissões"}
L = []
for ind in ("ibcbr", "admissoes_totais"):
    for jan in ("2015_2019", "2015_2021"):
        for mod in ("ciclo", "ciclo_tendencia"):
            cel = []
            for fx in ("todas", "22-25"):
                r = CI[(CI.indicador == ind) & (CI.janela == jan) & (CI.modelo == mod) & (CI.faixa == fx)].iloc[0]
                cel.append(f3(r.previsto) + " (" + f"{100 * r.parcela_explicada:+.0f}".replace("-", "$-$").replace("+", "") + "\\%)")
            L.append(f"{nomes[ind]} & {jan.replace('_', '--')} & {'sim' if mod == 'ciclo_tendencia' else 'não'} & " + " & ".join(cel) + " \\\\")
gravar("tab_ciclo", L)

# ---------------------------------------------------------------- Tabela: emenda 3.8
R9 = pd.read_csv(RES / "testes_revisao9_v38.csv").set_index(["analise", "faixa"])
SBi = SB


def cel(chave, fx):
    if (chave, fx) not in R9.index:
        return "--- & ---"
    r = R9.loc[(chave, fx)]
    if "ic_boot_inf" in r and pd.notna(r.ic_boot_inf):
        lo, hi = r.ic_boot_inf, r.ic_boot_sup
    else:
        lo, hi = r.ic95_inf, r.ic95_sup
    faixa_ic = "$[" + f"{lo:+.1f};{hi:+.1f}".replace(".", "{,}") + "]$"
    return f"{num(r.efeito_pct)} {faixa_ic} & {pv(r.p)}"


L = []
for fx in ("todas", "22-25"):
    pass
linhas = [("Base (Tabela~\\ref{tab:principal})", None),
          ("Peso pelo estoque de 2021", "peso_estoque_2021"),
          ("Peso igual por família", "peso_igual_por_familia"),
          ("Sem as 5 maiores famílias do Q1", "concentr_sem_top5_familias_q1"),
          ("Sem as 5 maiores famílias do Q5", "concentr_sem_top5_familias_q5"),
          ("Sem as 5 maiores de cada lado", "concentr_sem_top5_familias_q1_e_q5"),
          ("Base da Seção N (mesma amostra)", "terceirizacao_com_N_mesma_base"),
          ("Sem a Seção N (terceirização)", "terceirizacao_sem_secao_N"),
          ("Base do mínimo (mesma amostra)", "minimo39_base_mesma_amostra"),
          ("Controle: fração até 1,25 mínimo", "minimo39_controle_ate125"),
          ("Mordida até 50\\%", "minimo39_estrato_mordida_ate_50"),
          ("Mordida acima de 50\\%", "minimo39_estrato_mordida_acima_50"),
          ("Base do trabalho em casa (mesma amostra)", "casa_base_mesma_amostra"),
          ("Controle: trabalho em casa (PNAD)", "casa_controle_P0_e_variacao"),
          ("Ocupações com menos de 5\\% em casa", "casa_estrato_abaixo_5pct"),
          ("Decis 9 e 10 dentro de faixas de $\\tau_o$", "suporte_decis9e10_dentro_tau_3faixas")]
for rotulo, chave in linhas:
    if chave is None:
        a = SB.loc["todas"]
        b = SB.loc["22-25"]
        c1 = f"{num(a.efeito_pct)} " + "$[" + f"{a.ic95_inf:+.1f};{a.ic95_sup:+.1f}".replace(".", "{,}") + "]$" + f" & {pv(a.p_score)}"
        c2 = f"{num(b.efeito_pct)} " + "$[" + f"{b.ic95_inf:+.1f};{b.ic95_sup:+.1f}".replace(".", "{,}") + "]$" + f" & {pv(b.p_score)}"
        L.append(f"{rotulo} & {c1} & {c2} \\\\")
    else:
        L.append(f"{rotulo} & {cel(chave, 'todas')} & {cel(chave, '22-25')} \\\\")
gravar("tab_e38", L)

# ---------------------------------------------------------------- emenda 3.10: início e famílias
import json as _json
MR = _json.load(open(RES / "revisao11_mensal_resumo.json"))
ROTREF = {"nov20_out21": "nov/2020--out/2021", "nov22_out23": "nov/2022--out/2023", "nov23_out24": "nov/2023--out/2024"}
MES = {1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun", 7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez"}
L = []
for ref, rot_ in ROTREF.items():
    m = MR[f"todas|{ref}"]
    ba = f"${m['B_menos_A']:+.3f}$ $[{m['B_menos_A_ic'][0]:+.3f};{m['B_menos_A_ic'][1]:+.3f}]$".replace(".", "{,}")
    fr = f"{100 * m['fracao']:.0f}\\% $[{100 * m['fracao_ic'][0]:.0f};{100 * m['fracao_ic'][1]:.0f}]$"
    qb = f"{MES[m['quebra'] % 100]}/{m['quebra'] // 100} ({m['quebra_antes_nov22_pct']:.0f}\\% antes de nov/22)"
    L.append(f"{rot_} & {ba} & {fr} & {qb} \\\\")
gravar("tab_inicio", L)
FA = pd.read_csv(RES / "revisao11_familias.csv")
FA = FA[FA.faixa == "todas"]
NOMES = {"4223": "Operadores de telemarketing", "2124": "Analistas de sistemas"}
L = []
for r in FA.itertuples():
    nome = "Demais famílias" if r.familia == "demais" else f"{r.familia} ({NOMES.get(r.familia, r.exemplo)})"
    mil = lambda v: f"{v / 1000:,.0f}".replace(",", ".")
    L.append(f"Q{r.q} & {nome} & {mil(r.P0)} & {mil(r.P4)} & {num(r.var_pct)} & {num(r.part_variacao_grupo_pct)} \\\\")
gravar("tab_familias", L)
