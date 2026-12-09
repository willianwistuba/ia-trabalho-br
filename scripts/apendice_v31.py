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
out = ["# Apêndice de resultados (saídas pré-especificadas na versão 3.1)", "",
       "Gerado por `scripts/apendice_v31.py` a partir dos arquivos de `resultados_v31/`. Nada é reestimado aqui. "
       "Variações em %, como $100(e^{\\beta}-1)$. Valores-p de Holm com as famílias do protocolo (oito faixas; a linha "
       "\"todas\" fica fora da família e tem valor-p bruto).", ""]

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
ROT = {"medida_eloundou_beta": "Medida β de Eloundou", "medida_aei_uso": "Uso observado (AEI)", "medida_aei_exposicao_observada": "Exposição observada (AEI)",
       "gradientes_oit": "Gradientes da OIT", "pesos_2022": "Pesos de 2022", "corresp_so_exata": "Só correspondência exata",
       "corresp_sem_camada3": "Sem a camada 3 (correção de destino, embalagem)", "corresp_moda_subgrupo": "Moda do subgrupo",
       "corresp_alternativas_M_todas": "Alternativas das linhas M (7 ocupações)", "corresp_supervisor_vendas_1221": "Supervisor de vendas 520110 → 1221",
       "corresp_supervisor_vendas_5222": "Supervisor de vendas 520110 → 5222", "sem_ti": "Sem ocupações de TI", "cluster_isco": "Erros por grupo ISCO-08",
       "media_P1_P4": "Média de P1 a P4", "so_mov": "Só movimentações no prazo", "sem_aprendiz": "Sem aprendizes", "sem_intermitente": "Sem intermitentes",
       "automacao_vs_complementacao": "Automação × complementação"}
out.extend(["## 5. Sensibilidades pré-especificadas (22 a 25 anos e, quando há, todas as idades)", "",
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

(R / "docs" / "apendice_resultados_v31.md").write_text("\n".join(out), encoding="utf-8")
print("gravado docs/apendice_resultados_v31.md")
