"""Apêndice de resultados: saídas pré-especificadas na versão 3.1 que não cabem no texto do artigo.

Lê os arquivos de resultados_v31/ e grava docs/apendice_resultados_v31.md. Não reestima nada.
Uso: python scripts/apendice_v31.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]
RES = R / "resultados_v31"
FX = ["14-17", "18-21", "22-25", "26-30", "31-34", "35-40", "41-49", "50+", "todas"]
pct = lambda b: 100 * (np.exp(b) - 1)
f1 = lambda x: f"{x:+.1f}".replace(".", ",")
f3 = lambda x: ("<0,001" if x < 0.001 else f"{x:.3f}".replace(".", ","))
out = ["# Material suplementar: apêndice de resultados", "",
       "Gerado por `scripts/apendice_v31.py` a partir dos arquivos de `resultados_v31/`. Nada é reestimado aqui. "
       "Variações em %, como $100(e^{\\beta}-1)$. Valores-p de Holm com as famílias do protocolo (oito faixas; a linha "
       "\"todas\" fica fora da família e tem valor-p bruto). Usam as oito faixas como família de Holm as seções 1, 2, 4 e 8; o teste direto entre idades (seção 3) usa os cinco contrastes; nas demais tabelas, a família é a de cada análise, como no protocolo. O IC de Bonferroni usa, em todas as tabelas, o nível de 99,375% (oito testes); no teste direto entre idades, com cinco contrastes, é uma escolha conservadora (o nível de cinco testes seria 99%).", ""]

P = pd.read_csv(RES / "testes_principal_setor_idade.csv")


def bloco(nome, titulo):
    t = P[P.analise == nome].set_index("faixa")
    out.extend([f"## {titulo}", "",
                "| Faixa | Var. | IC 95% | IC 90% | IC Bonferroni (99,375%) | p | p Holm | p TOST ±10% (Holm) | p TOST ±5% (Holm) | MDE ind. | MDE Holm | Margem de 10% em admissões | Conclusão |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|---|"])
    for fx in FX:
        if fx not in t.index:
            continue
        r = t.loc[fx]
        out.append(f"| {fx} | {f1(r.efeito_pct)} | [{f1(pct(r.ic95_inf))}; {f1(pct(r.ic95_sup))}] | [{f1(pct(r.ic90_inf))}; {f1(pct(r.ic90_sup))}] | "
                   f"[{f1(pct(r.icbonf_inf))}; {f1(pct(r.icbonf_sup))}] | {f3(r.p)} | {f3(r.p_holm)} | {f3(r.p_tost10_holm)} | {f3(r.p_tost5_holm)} | "
                   f"{r.mde_ind:.3f} | {r.mde_holm:.3f} | ".replace(".", ",") + (f"{r.margem10_adm:,.0f}".replace(",", ".") if pd.notna(r.margem10_adm) else "-") + f" | {r.conclusao} |")
    out.append("")


for nome, tit in (("principal", "1. Teste principal (admissões, Q5 × Q1, P0 a P4)"), ("setor_dentro", "2. Comparação dentro do setor"),
                  ("idade_direto", "3. Teste direto entre idades (referência 31 a 49 anos)"), ("desligamentos", "4. Desligamentos")):
    bloco(nome, tit)

# sensibilidades
S = pd.read_csv(RES / "testes_sens_autom.csv")
ROT = {"medida_eloundou_beta": "Medida β de Eloundou", "medida_aei_uso": "Uso observado (AEI)", "medida_aei_exposicao_observada": "Exposição observada (AEI; não prevista no protocolo)",
       "gradientes_oit": "Gradientes da OIT", "pesos_2022": "Pesos de 2022", "corresp_so_exata": "Só correspondência exata",
       "corresp_sem_camada3": "Sem a camada 3 (correção de destino, embalagem)", "corresp_moda_subgrupo": "Moda do subgrupo",
       "corresp_alternativas_M_todas": "Alternativas das linhas M (7 ocupações)", "corresp_supervisor_vendas_1221": "Supervisor de vendas 520110 → 1221",
       "corresp_supervisor_vendas_5222": "Supervisor de vendas 520110 → 5222", "sem_ti": "Sem ocupações de TI", "cluster_isco": "Erros por grupo ISCO-08",
       "media_P1_P4": "Média de P1 a P4", "so_mov": "Só movimentações no prazo", "sem_aprendiz": "Sem aprendizes", "sem_intermitente": "Sem intermitentes",
       "automacao_vs_complementacao": "Automação × complementação"}
out.extend(["## 5. Sensibilidades (22 a 25 anos e, quando há, todas as idades). Todas pré-especificadas, exceto a exposição observada", "",
            "| Variante | Faixa | Var. | p | p Holm |", "|---|---|---|---|---|"])
for r in S[S.faixa.isin(["22-25", "todas"])].itertuples():
    out.append(f"| {ROT.get(r.analise, r.analise)} | {r.faixa} | {f1(r.efeito_pct)} | {f3(r.p)} | {f3(r.p_holm) if pd.notna(r.p_holm) else '-'} |")
out.append("")
out.append("Trajetórias absolutas das oito faixas: `resultados_v31/trajetorias.csv`. Cortes por seção da CNAE: `coefs_principal_setor_idade.csv`.")
out.append("")

# separação
sp = pd.read_csv(RES / "separacao_principal_setor_idade.csv")
out.extend(["## 6. Ocupações sem eventos (separação no PPML)", "",
            "| Análise | Faixa | Ocupações sem eventos | Vínculos de 2021 nessas ocupações |", "|---|---|---|---|"])
for r in sp.itertuples():
    out.append(f"| {r.analise} | {r.faixa} | {r.ocup_sem_eventos} | {r.vinc_2021_ocup_sem_eventos:,.0f} |".replace(",", "."))
out.append("")

# famílias
out.extend(["## 7. Famílias da CBO", "",
            "O protocolo cita 621 famílias com emprego (todas as ocupações com vínculos em 2021). A amostra de estimação do teste principal "
            "(todos os quintis com admissões) tem 560 famílias. Como o contraste é Q5 × Q1 e os quintis 2 a 4 têm interações próprias, só as "
            "161 famílias com ocupações do Q1 ou do Q5 informam o contraste; são essas as que entram no *bootstrap*.", ""])

# score bootstrap
sb = pd.read_csv(RES / "revisao9_score_bootstrap.csv")
out.extend(["## 8. Score bootstrap agrupado (emenda 3.8)", "",
            "| Faixa | Var. | p (score bootstrap) | p Holm (bootstrap) | p assintótico | p Holm assintótico | IC 95% por inversão |",
            "|---|---|---|---|---|---|---|"])
for r in sb.itertuples():
    icx = f"[{f1(r.ic95_inf)}; {f1(r.ic95_sup)}]" if pd.notna(getattr(r, "ic95_inf", np.nan)) else "-"
    out.append(f"| {r.faixa} | {f1(r.efeito_pct)} | {f3(r.p_score)} | {f3(r.p_score_holm) if pd.notna(r.p_score_holm) else '-'} | "
               f"{f3(r.p_assint)} | {f3(r.p_holm_assint)} | {icx} |")
out.append("")
dg = pd.read_csv(RES / "revisao13_diagnostico_score_bootstrap.csv")
out.extend(["Diagnóstico por faixa (9/12/2026): estatística do escore (t), seu máximo possível com os mesmos escores, parcela da soma dos quadrados dos escores do lado positivo e número efetivo de famílias no escore.", "",
            "| Faixa | t | t máximo | t / máximo | Parcela positiva | Famílias efetivas | p (bootstrap) |", "|---|---|---|---|---|---|---|"])
for r in dg.itertuples():
    out.append(f"| {r.faixa} | {r.t:+.2f} | {r.t_max:.2f} | {r.t_sobre_max:+.2f} | {r.parcela_S2_positiva:.2f} | {r.G_efetivo:.1f} | {f3(r.p_boot)} |".replace(".", ","))
out.append("")
out.extend(["Nota (diagnóstico de 9/12/2026): em 14 a 17 anos, o valor-p do *score bootstrap* não é confiável. A divergência depende de uma só família do Q5 (4110, auxiliares de escritório e assistentes administrativos): sem ela, +9,8% e p 0,49. Em todas as faixas, o número efetivo de famílias no escore fica entre 2,6 e 5,0 (arquivo `resultados_v31/revisao13_diagnostico_score_bootstrap.csv`); com quase todo o peso do mesmo lado, como em 14 a 17 anos (95%), a troca aleatória de sinais raramente reproduz o valor observado e o valor-p fica pequeno demais.", ""])

# quebra da RAIS
qb = pd.read_csv(RES / "rais_quebra_quintil.csv")
out.extend(["## 9. Diagnóstico da quebra da RAIS (estoque em 31/12)", "",
            "Excesso da variação do estoque celetista da RAIS sobre o saldo do Novo CAGED no ano, em % do estoque do ano anterior.", "",
            "| Ano | Q1 | Q2 | Q3 | Q4 | Q5 |", "|---|---|---|---|---|---|"])
for ano, g in qb.dropna(subset=["excesso_pct_estoque_ant"]).groupby("ano"):
    v = g.set_index("q").excesso_pct_estoque_ant
    out.append(f"| {ano} | " + " | ".join(f1(v.get(float(k), np.nan)) for k in range(1, 6)) + " |")
out.append("")
cob = json.load(open(RES / "pnad_cobertura.json"))
out.extend(["## 10. PNAD", "", f"Cobertura da nota de exposição entre os ocupados (COD → ISCO-08): {100 * cob['cobertura_ocupados_com_nota']:.1f}%.".replace(".", ",", 1),
            "Séries trimestrais por quintil, formalidade e faixa desde 2019T1: `resultados_v31/pnad_trimestral.csv`.", ""])


# ---------------------------------------------------------------- emendas 3.8 e 3.9
T9 = pd.read_csv(RES / "testes_revisao9_v38.csv")
ROT9 = {"peso_igual_por_familia": "Peso igual por família", "peso_estoque_2021": "Peso pelo estoque de 2021",
        "concentr_sem_top5_ocup_q1": "Sem as 5 maiores ocupações do Q1", "concentr_sem_top5_ocup_q1_e_q5": "Sem as 5 maiores ocupações do Q1 e do Q5",
        "concentr_sem_top5_familias_q1": "Sem as 5 maiores famílias do Q1", "concentr_sem_top5_familias_q5": "Sem as 5 maiores famílias do Q5",
        "concentr_sem_top5_familias_q1_e_q5": "Sem as 5 maiores famílias de cada lado", "terceirizacao_com_N_mesma_base": "Base da comparação sem Seção N",
        "terceirizacao_sem_secao_N": "Sem a Seção N", "minimo_controle_mordida": "Mordida (salário médio), controle (3.8)",
        "minimo_estrato_ate_1,5": "Salário médio até 1,5 mínimo (3.8)", "minimo_estrato_acima_1,5": "Salário médio acima de 1,5 mínimo (3.8)",
        "minimo_base_mesma_amostra": "Base da comparação do mínimo (3.8)", "minimo39_base_mesma_amostra": "Base da comparação do mínimo (3.9)",
        "minimo39_controle_ate110": "Controle: fração até 1,10 mínimo (3.9)", "minimo39_controle_ate125": "Controle: fração até 1,25 mínimo (3.9)",
        "minimo39_estrato_mordida_ate_50": "Mordida até 50% (3.9)", "minimo39_estrato_mordida_acima_50": "Mordida acima de 50% (3.9)",
        "casa_base_mesma_amostra": "Base da comparação do trabalho em casa", "casa_controle_P0": "Controle: parcela em casa em P0",
        "casa_controle_P0_e_variacao": "Controle: parcela em casa e variação", "casa_estrato_abaixo_5pct": "Ocupações com menos de 5% em casa",
        "suporte_decis9e10_dentro_tau_3faixas": "Decis 9 e 10 dentro de 3 faixas de τ", "suporte_decis9e10_dentro_tau_5faixas": "Decis 9 e 10 dentro de 5 faixas de τ",
        "suporte_decis9e10_so_tau_alto": "Decis 9 e 10 só com τ ≥ 0,5"}
out.extend(["## 11. Emendas 3.8 e 3.9: testes adicionais", "",
            "Intervalos por *bootstrap* de famílias quando indicados; nos demais, PPML com erros agrupados por família.", "",
            "| Teste | Faixa | Var. | IC 95% | p |", "|---|---|---|---|---|"])
for r in T9.itertuples():
    if r.analise.startswith("direto_"):
        continue
    lo = getattr(r, "ic_boot_inf", np.nan); hi = getattr(r, "ic_boot_sup", np.nan)
    if pd.isna(lo):
        lo, hi = r.ic95_inf, r.ic95_sup
    out.append(f"| {ROT9.get(r.analise, r.analise)} | {r.faixa} | {f1(r.efeito_pct)} | [{f1(lo)}; {f1(hi)}] | {f3(r.p)} |")
out.extend(["", "### Teste direto entre idades com outras referências (razão dos totais, *bootstrap* de famílias)", "",
            "| Contraste | Var. | IC 95% |", "|---|---|---|"])
for r in T9[T9.analise.str.startswith("direto_")].itertuples():
    out.append(f"| {r.analise.replace('direto_', '').replace('_vs_', ' contra ')} | {f1(r.efeito_pct)} | [{f1(r.ic_boot_inf)}; {f1(r.ic_boot_sup)}] |")
for fx in ("todas", "22-25"):
    m = json.load(open(RES / f"revisao9_mensal_resumo_{fx}.json"))
    out.extend(["", f"### Série mensal ({fx})", "",
                ("Médias do coeficiente: jan–jun/2022 " + f"{m['media_jan_jun22']:+.3f}" + "; jul–out/2022 " + f"{m['media_jul_out22']:+.3f}"
                 + "; nov/2022–jan/2023 " + f"{m['media_nov22_jan23']:+.3f}").replace(".", ",") + ". Fração anterior ao lançamento: " + f"{m['fracao_antes']:.2f}".replace(".", ",")
                + f". Quebra por mínimos quadrados (nov/2021 a dez/2023): {str(m['quebra_2021_2023'])[4:]}/{str(m['quebra_2021_2023'])[:4]}. Série completa: `resultados_v31/revisao9_mensal.csv`."])
pl = pd.read_csv(RES / "revisao9_placebos_rais.csv")
out.extend(["", "### Contrastes históricos na RAIS (Q5 × Q1, razão dos totais)", "", "| Faixa | De | Até | Anos | Var. |", "|---|---|---|---|---|"])
for r in pl.itertuples():
    out.append(f"| {r.faixa} | {r.de} | {r.ate} | {r.anos} | {f1(r.contraste_pct)} |")
pr = json.load(open(RES / "revisao9_preditiva.json"))
out.extend(["", "### Validação cruzada por família (erro quadrático médio ponderado fora da amostra)", "",
            "| Amostra | Faixa | D e τ | D, τ e nota | Variação do erro ao acrescentar a nota |", "|---|---|---|---|---|"])
for k, v in pr.items():
    a, fx = k.split("|")
    out.append(f"| {a} | {fx} | {v['erro']['D_tau']:.4f} | {v['erro']['D_tau_nota']:.4f} | {f1(-v['reducao_nota_pct'])}% |".replace(".", ",", 2))
cs = json.load(open(RES / "revisao9_casa_resumo.json"))
mm = json.load(open(RES / "revisao9_mordida_microdados_resumo.json"))
out.extend(["", "### Trabalho em casa e mordida do mínimo", "",
            f"- Empregados com carteira que trabalham no domicílio (PNAD, V4022 = 4 ou 5): {cs['casa_total_P0_pct']:.1f}% em P0; Q1 {cs['Q1_casa_P0_pct']:.1f}% e Q5 {cs['Q5_casa_P0_pct']:.1f}% (P4: {cs['Q1_casa_P4_pct']:.1f}% e {cs['Q5_casa_P4_pct']:.1f}%).".replace(".", ","),
            f"- Admissões de P0 até 1,10 mínimo: Q1 {mm['Q1_ate110_pct']:.1f}%, Q5 {mm['Q5_ate110_pct']:.1f}%; até 1,25: Q1 {mm['Q1_ate125_pct']:.1f}%, Q5 {mm['Q5_ate125_pct']:.1f}%.".replace(".", ","), ""])
ra = RES / "revisao9_rais_estoque_porte.csv"
if ra.exists():
    rr = pd.read_csv(ra)
    out.extend(["### Estoque celetista em 31/12 por porte do estabelecimento (RAIS): razão Q5/Q1 em relação a 2021", "",
                "| Porte | Faixa | " + " | ".join(str(a) for a in sorted(rr.ano.unique())) + " |", "|---|---|" + "---|" * rr.ano.nunique()])
    for (po, fx), g in rr.groupby(["porte", "faixa"], sort=False):
        v = g.set_index("ano").razao_q5_q1_vs_2021_pct
        out.append(f"| {po} | {fx} | " + " | ".join(f1(v[a]) for a in sorted(rr.ano.unique())) + " |")
    out.append("")

# ---------------------------------------------------------------- emenda 3.10
MR = json.load(open(RES / "revisao11_mensal_resumo.json"))
out.extend(["## 12. Emenda 3.10", "", "### Início da divergência com três referências sazonais (bootstrap de famílias, 1.999 réplicas)", "",
            "| Faixa | Referência | A (jan–jun/22) | B (jul–out/22) | C (nov/22–jan/23) | B − A [IC 95%] | Parcela anterior [IC 95%] | Quebra | Réplicas com quebra antes de nov/22 |",
            "|---|---|---|---|---|---|---|---|---|"])
for k, m in MR.items():
    fx, ref = k.split("|")
    g = lambda v: f"{v:+.3f}".replace(".", ",")
    out.append(f"| {fx} | {ref} | {g(m['A'])} | {g(m['B'])} | {g(m['C'])} | {g(m['B_menos_A'])} [{g(m['B_menos_A_ic'][0])}; {g(m['B_menos_A_ic'][1])}] | "
               f"{100 * m['fracao']:.0f}% [{100 * m['fracao_ic'][0]:.0f}; {100 * m['fracao_ic'][1]:.0f}] | {m['quebra'] % 100:02d}/{m['quebra'] // 100} | {m['quebra_antes_nov22_pct']:.0f}% |")
QB = pd.read_csv(RES / "revisao11_quebra_porte.csv")
out.extend(["", "### Excesso da variação do estoque da RAIS sobre o saldo do CAGED, em % do estoque do ano anterior", "",
            "| Porte | Ano | Q1 | Q5 |", "|---|---|---|---|"])
for (po, an), gq in QB.groupby(["porte", "ano"], sort=False):
    v = gq.set_index("q").excesso_pct_estoque_ant
    out.append(f"| {po} | {an} | {f1(v[1])} | {f1(v[5])} |")
rg = json.load(open(RES / "revisao11_quebra_regra.json"))
out.append("")
out.append(f"Excesso absoluto médio de 2022 e 2023: até 49 empregados {rg['excesso_abs_medio_2022_2023']['ate_49']:.1f}; 50 ou mais {rg['excesso_abs_medio_2022_2023']['50+']:.1f}; 250 ou mais {rg['excesso_abs_medio_2022_2023']['250+']:.1f}. Premissa de menor efeito nos maiores: {'válida' if rg['premissa_valida'] else 'não válida'}. Porte do CAGED em janeiro e da RAIS em 31/12.".replace(".", ",", 3))
RP = pd.read_csv(RES / "revisao11_reposicao.csv")
out.extend(["", "### Reposição e expansão (admissões = desligamentos + saldo; pontos percentuais das admissões de P0)", "",
            "| Faixa | Grupo | Admissões P0 | Admissões P4 | Var. % | Reposição (p.p.) | Expansão (p.p.) |", "|---|---|---|---|---|---|---|"])
for r in RP.itertuples():
    out.append(f"| {r.faixa} | Q{r.q} | {r.adm_P0:,.0f} | {r.adm_P4:,.0f} | ".replace(",", ".") + f"{f1(r.var_adm_pct)} | {f1(r.contrib_reposicao_pp)} | {f1(r.contrib_expansao_pp)} |")
FA = pd.read_csv(RES / "revisao11_familias.csv")
out.extend(["", "### Cinco maiores famílias de cada grupo (22 a 25 anos; todas as idades no artigo)", "",
            "| Grupo | Família | Ocupação mais frequente | P0 | P4 | Var. % | Parte da variação do grupo % |", "|---|---|---|---|---|---|---|"])
for r in FA[FA.faixa == "22-25"].itertuples():
    ex = r.exemplo if isinstance(r.exemplo, str) and r.exemplo.strip() else {"4223": "Operador de telemarketing"}.get(str(r.familia), "")
    out.append(f"| Q{r.q} | {r.familia} | {ex} | " + f"{r.P0:,.0f} | {r.P4:,.0f} | ".replace(",", ".") + f"{f1(r.var_pct)} | {f1(r.part_variacao_grupo_pct)} |")
out.append("")
import json as _json
e11 = pd.read_csv(RES / "emenda311_testes.csv")
d11 = _json.load(open(RES / "emenda311_diag.json"))
out.extend(["", "## 13. Uso da Anthropic por trabalhador (emenda 3.11)", "",
            "Parcela das conversas do AEI (release de 27/03/2025) ligada a cada ocupação, dividida pelo emprego da ocupação no OEWS de maio de 2024, como no estudo americano; ocupações sem uso registrado ficam fora dos quintis. A linha de conferência refaz a medida sem divisão pelo emprego da versão 3.1.", "",
            "| Medida | Faixa | Var. | IC 95% | p |", "|---|---|---|---|---|"])
for r in e11.itertuples():
    nome = "Uso por trabalhador (3.11)" if r.analise.endswith("trabalhador") else "Parcela de uso, sem divisão (conferência da 3.1)"
    out.append(f"| {nome} | {r.faixa} | {f1(r.efeito_pct)} | [{f1(pct(r.ic95_inf))}; {f1(pct(r.ic95_sup))}] | {f3(r.p)} |")
out.extend(["", f"Diagnóstico: {100*d11['q5_oit_no_q5_nova']:.0f}% dos vínculos de 2021 do Q5 da OIT ficam no Q5 da nova medida e {100*d11['q5_oit_no_q4_nova']:.0f}% no Q4; "
            f"{100*d11['q1_oit_uso_zero']:.0f}% dos vínculos do Q1 da OIT e {100*d11['q5_oit_uso_zero']:.0f}% dos do Q5 estão em ocupações sem uso registrado; "
            f"{f'{100*d11["vinculos_2021_uso_zero_parcela"]:.1f}'.replace('.', ',')}% de todos os vínculos com medida estão nessa categoria. "
            f"Dos {d11['soc_com_uso']} códigos SOC 2018 com uso, {d11['soc_com_uso_e_emprego']} têm emprego no OEWS ({f'{100*d11["uso_sem_emprego_parcela"]:.1f}'.replace('.', ',')}% do uso fica sem emprego e sai da medida).", ""])
tc = R / "docs" / "tabelas_complementares.md"
if tc.exists():
    out.extend(tc.read_text(encoding="utf-8").splitlines())
(R / "docs" / "apendice_resultados_v31.md").write_text("\n".join(out), encoding="utf-8")
print("gravado docs/apendice_resultados_v31.md")
