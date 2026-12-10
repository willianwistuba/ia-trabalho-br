"""Monta IATB-01_<lang>.tex a partir de i18n/<lang>/p1..p4.tex e gera tabelas_<lang>/.

As tabelas vêm das mesmas saídas de tabelas/ (geradas por scripts/tabelas_artigo.py):
só os rótulos são traduzidos e, em inglês, o separador decimal vira ponto e o de milhar, vírgula.
Uso: python artigo/i18n/montar.py en es de fr
"""
import re
import sys
from pathlib import Path

ART = Path(__file__).resolve().parents[1]
PT = (ART / "IATB-01_pt.tex").read_text(encoding="utf-8").splitlines()
TABS = ["tab_principal", "tab_idade", "tab_het", "tab_hetdir", "tab_rob", "tab_gradiente",
        "tab_tele", "tab_alt", "tab_inicio", "tab_familias", "tab_e38"]

R = {}  # rótulos por idioma: lista de pares (pt, tradução), aplicados em ordem
R["en"] = [
    ("Principal (Q5 contra Q1)", "Main (Q5 vs.\\ Q1)"), ("Q5 contra Q3", "Q5 vs.\\ Q3"),
    ("Sem telemarketing (família 4223)", "Without telemarketing (family 4223)"),
    ("Sem as cinco maiores ocupações do Q5", "Without the five largest Q5 occupations"),
    ("Admissões somadas por família da CBO", "Hires summed by CBO family"),
    ("Dentro da divisão da CNAE", "Within CNAE division"),
    ("Controle de recuperação no ano-base", "Base-year recovery control"),
    ("Retirando uma ocupação por vez (mín.\\ a máx.)", "Removing one occupation at a time (min.\\ to max.)"),
    ("Homens; mulheres", "Men; women"), ("Até fundamental; médio", "Up to primary; secondary"),
    ("Sup. incompleto; completo", "Some college; college degree"), ("Até 4; 5 a 9 empregados", "Up to 4; 5 to 9 employees"),
    ("10 a 19; 20 a 49", "10 to 19; 20 to 49"), ("50 a 99; 100 a 249", "50 to 99; 100 to 249"),
    ("250 a 499; 500 a 999", "250 to 499; 500 to 999"), ("1.000 ou mais", "1.000 or more"),
    ("Norte; Nordeste", "North; Northeast"), ("Sudeste", "Southeast"), ("Sul; Centro-Oeste", "South; Center-West"),
    ("Mulheres vs. homens", "Women vs.\\ men"), ("1.000+ vs. 1 a 9 empreg.", "1.000+ vs.\\ 1 to 9 empl."),
    ("500+ vs. 1 a 9 empreg.", "500+ vs.\\ 1 to 9 empl."), ("Superior vs. médio", "College vs.\\ secondary"),
    ("Superior vs. até fund.", "College vs.\\ up to primary"), ("Sudeste vs. demais", "Southeast vs.\\ others"),
    ("Principal (OIT, pesos de 2021)", "Main (ILO, 2021 weights)"), ("Gradientes da OIT", "ILO gradients"),
    ("Exposição observada (AEI)", "Observed exposure (AEI)"), ("Uso observado (AEI), parcela", "Observed usage (AEI), share"),
    ("Uso por trabalhador (AEI; emenda 3.11)", "Usage per worker (AEI; amendment 3.11)"),
    ("Pesos de 2022", "2022 weights"), ("Só correspondência exata da tábua", "Exact crosswalk matches only"),
    ("Alternativas de conf.\\ M (7 ocup.)", "Medium-confidence alternatives (7 occ.)"),
    ("Sem ocupações de TI", "Without IT occupations"), ("Sem aprendizes", "Without apprentices"),
    ("Sem intermitentes", "Without intermittent workers"), ("Só declarações no prazo", "On-time declarations only"),
    ("Janelas de janeiro a outubro", "January-to-October windows"), ("Média de P1 a P4", "Mean of P1 to P4"),
    ("Erros agrupados por ISCO-08", "Errors clustered by ISCO-08"), ("Nove meses, revisão completa", "Nine months, complete revision"),
    ("Nove meses, três meses de revisão", "Nine months, three months of revision"),
    ("Base (Tabela~\\ref{tab:principal})", "Base (Table~\\ref{tab:principal})"),
    ("Peso pelo estoque de 2021", "Weight by 2021 stock"), ("Peso igual por família", "Equal weight per family"),
    ("Sem as 5 maiores famílias do Q1", "Without the 5 largest Q1 families"),
    ("Sem as 5 maiores famílias do Q5", "Without the 5 largest Q5 families"),
    ("Sem as 5 maiores de cada lado", "Without the 5 largest on each side"),
    ("Base da Seção N (mesma amostra)", "Section N base (same sample)"),
    ("Sem a Seção N (terceirização)", "Without Section N (outsourcing)"),
    ("Base do mínimo (mesma amostra)", "Minimum-wage base (same sample)"),
    ("Controle: fração até 1,25 mínimo", "Control: share up to 1,25 minimum"),
    ("Mordida até 50\\%", "Bite up to 50\\%"), ("Mordida acima de 50\\%", "Bite above 50\\%"),
    ("Base do trabalho em casa (mesma amostra)", "Work-from-home base (same sample)"),
    ("Controle: trabalho em casa (PNAD)", "Control: working from home (PNAD)"),
    ("Ocupações com menos de 5\\% em casa", "Occupations with under 5\\% at home"),
    ("Decis 9 e 10 dentro de faixas de $\\tau_o$", "Deciles 9 and 10 within $\\tau_o$ bands"),
    ("(Faxineiro)", "(Cleaner)"), ("(Alimentador de linha de produção)", "(Production-line feeder)"),
    ("(Servente de obras)", "(Construction laborer)"), ("(Ajudante de motorista)", "(Driver's helper)"),
    ("(Pedreiro)", "(Bricklayer)"), ("Demais famílias", "Other families"),
    ("(Auxiliar de escritório)", "(Office assistant)"), ("(Recepcionista, em geral)", "(Receptionist, general)"),
    ("(Operadores de telemarketing)", "(Telemarketing operators)"), ("(Assistente de vendas)", "(Sales assistant)"),
    ("(Analistas de sistemas)", "(Systems analysts)"),
    ("antes de nov/22", "before Nov 22"),
    ("nov/2020--out/2021", "Nov 2020--Oct 2021"), ("nov/2022--out/2023", "Nov 2022--Oct 2023"),
    ("nov/2023--out/2024", "Nov 2023--Oct 2024"), ("mai/2022", "May 2022"), ("nov/2022", "Nov 2022"),
    ("Todas &", "All &"), ("$ a $", "$ to $"),
]
R["es"] = [
    ("Principal (Q5 contra Q1)", "Principal (Q5 frente a Q1)"), ("Q5 contra Q3", "Q5 frente a Q3"),
    ("Sem telemarketing (família 4223)", "Sin telemarketing (familia 4223)"),
    ("Sem as cinco maiores ocupações do Q5", "Sin las cinco mayores ocupaciones del Q5"),
    ("Admissões somadas por família da CBO", "Contrataciones sumadas por familia de la CBO"),
    ("Dentro da divisão da CNAE", "Dentro de la división de la CNAE"),
    ("Controle de recuperação no ano-base", "Control de recuperación en el año base"),
    ("Retirando uma ocupação por vez (mín.\\ a máx.)", "Retirando una ocupación por vez (mín.\\ a máx.)"),
    ("Homens; mulheres", "Hombres; mujeres"), ("Até fundamental; médio", "Hasta primaria; secundaria"),
    ("Sup. incompleto; completo", "Sup. incompleta; completa"), ("Até 4; 5 a 9 empregados", "Hasta 4; 5 a 9 empleados"),
    ("1.000 ou mais", "1.000 o más"), ("Norte; Nordeste", "Norte; Nordeste"), ("Sudeste", "Sudeste"),
    ("Sul; Centro-Oeste", "Sur; Centro-Oeste"),
    ("Mulheres vs. homens", "Mujeres vs.\\ hombres"), ("1.000+ vs. 1 a 9 empreg.", "1.000+ vs.\\ 1 a 9 empl."),
    ("500+ vs. 1 a 9 empreg.", "500+ vs.\\ 1 a 9 empl."), ("Superior vs. médio", "Superior vs.\\ secundaria"),
    ("Superior vs. até fund.", "Superior vs.\\ hasta primaria"), ("Sudeste vs. demais", "Sudeste vs.\\ resto"),
    ("Principal (OIT, pesos de 2021)", "Principal (OIT, pesos de 2021)"), ("Gradientes da OIT", "Gradientes de la OIT"),
    ("Exposição observada (AEI)", "Exposición observada (AEI)"), ("Uso observado (AEI), parcela", "Uso observado (AEI), proporción"),
    ("Uso por trabalhador (AEI; emenda 3.11)", "Uso por trabajador (AEI; enmienda 3.11)"),
    ("Pesos de 2022", "Pesos de 2022"), ("Só correspondência exata da tábua", "Solo correspondencia exacta de la tabla"),
    ("Alternativas de conf.\\ M (7 ocup.)", "Alternativas de conf.\\ media (7 ocup.)"),
    ("Sem ocupações de TI", "Sin ocupaciones de TI"), ("Sem aprendizes", "Sin aprendices"),
    ("Sem intermitentes", "Sin intermitentes"), ("Só declarações no prazo", "Solo declaraciones en plazo"),
    ("Janelas de janeiro a outubro", "Ventanas de enero a octubre"), ("Média de P1 a P4", "Media de P1 a P4"),
    ("Erros agrupados por ISCO-08", "Errores agrupados por ISCO-08"), ("Nove meses, revisão completa", "Nueve meses, revisión completa"),
    ("Nove meses, três meses de revisão", "Nueve meses, tres meses de revisión"),
    ("Base (Tabela~\\ref{tab:principal})", "Base (Tabla~\\ref{tab:principal})"),
    ("Peso pelo estoque de 2021", "Peso por el stock de 2021"), ("Peso igual por família", "Peso igual por familia"),
    ("Sem as 5 maiores famílias do Q1", "Sin las 5 mayores familias del Q1"),
    ("Sem as 5 maiores famílias do Q5", "Sin las 5 mayores familias del Q5"),
    ("Sem as 5 maiores de cada lado", "Sin las 5 mayores de cada lado"),
    ("Base da Seção N (mesma amostra)", "Base de la Sección N (misma muestra)"),
    ("Sem a Seção N (terceirização)", "Sin la Sección N (tercerización)"),
    ("Base do mínimo (mesma amostra)", "Base del mínimo (misma muestra)"),
    ("Controle: fração até 1,25 mínimo", "Control: fracción hasta 1,25 mínimos"),
    ("Mordida até 50\\%", "Mordida hasta 50\\%"), ("Mordida acima de 50\\%", "Mordida mayor a 50\\%"),
    ("Base do trabalho em casa (mesma amostra)", "Base del trabajo en casa (misma muestra)"),
    ("Controle: trabalho em casa (PNAD)", "Control: trabajo en casa (PNAD)"),
    ("Ocupações com menos de 5\\% em casa", "Ocupaciones con menos de 5\\% en casa"),
    ("Decis 9 e 10 dentro de faixas de $\\tau_o$", "Deciles 9 y 10 dentro de franjas de $\\tau_o$"),
    ("(Faxineiro)", "(Limpiador)"), ("(Alimentador de linha de produção)", "(Alimentador de línea de producción)"),
    ("(Servente de obras)", "(Peón de obras)"), ("(Ajudante de motorista)", "(Ayudante de conductor)"),
    ("(Pedreiro)", "(Albañil)"), ("Demais famílias", "Demás familias"),
    ("(Auxiliar de escritório)", "(Auxiliar de oficina)"), ("(Recepcionista, em geral)", "(Recepcionista, en general)"),
    ("(Operadores de telemarketing)", "(Operadores de telemarketing)"), ("(Assistente de vendas)", "(Asistente de ventas)"),
    ("(Analistas de sistemas)", "(Analistas de sistemas)"),
    ("antes de nov/22", "antes de nov/22"),
    ("nov/2020--out/2021", "nov/2020--oct/2021"), ("nov/2022--out/2023", "nov/2022--oct/2023"),
    ("nov/2023--out/2024", "nov/2023--oct/2024"), ("mai/2022", "may/2022"),
    ("Todas &", "Todas &"),
]
R["de"] = [
    ("Principal (Q5 contra Q1)", "Hauptanalyse (Q5 gegenüber Q1)"), ("Q5 contra Q3", "Q5 gegenüber Q3"),
    ("Sem telemarketing (família 4223)", "Ohne Telemarketing (Familie 4223)"),
    ("Sem as cinco maiores ocupações do Q5", "Ohne die fünf größten Berufe in Q5"),
    ("Admissões somadas por família da CBO", "Einstellungen nach CBO-Familie summiert"),
    ("Dentro da divisão da CNAE", "Innerhalb der CNAE-Abteilung"),
    ("Controle de recuperação no ano-base", "Kontrolle der Erholung im Basisjahr"),
    ("Retirando uma ocupação por vez (mín.\\ a máx.)", "Je ein Beruf entfernt (Min.\\ bis Max.)"),
    ("Homens; mulheres", "Männer; Frauen"), ("Até fundamental; médio", "Bis Grundschule; Sekundarstufe"),
    ("Sup. incompleto; completo", "Hochschule unvollst.; vollst."), ("Até 4; 5 a 9 empregados", "Bis 4; 5 bis 9 Beschäftigte"),
    ("10 a 19; 20 a 49", "10 bis 19; 20 bis 49"), ("50 a 99; 100 a 249", "50 bis 99; 100 bis 249"),
    ("250 a 499; 500 a 999", "250 bis 499; 500 bis 999"), ("1.000 ou mais", "1.000 oder mehr"),
    ("Norte; Nordeste", "Norden; Nordosten"), ("Sudeste", "Südosten"), ("Sul; Centro-Oeste", "Süden; Mittelwesten"),
    ("Mulheres vs. homens", "Frauen vs.\\ Männer"), ("1.000+ vs. 1 a 9 empreg.", "1.000+ vs.\\ 1 bis 9 Besch."),
    ("500+ vs. 1 a 9 empreg.", "500+ vs.\\ 1 bis 9 Besch."), ("Superior vs. médio", "Hochschule vs.\\ Sekundarstufe"),
    ("Superior vs. até fund.", "Hochschule vs.\\ bis Grundschule"), ("Sudeste vs. demais", "Südosten vs.\\ übrige"),
    ("Principal (OIT, pesos de 2021)", "Hauptanalyse (ILO, Gewichte 2021)"), ("Gradientes da OIT", "ILO-Gradienten"),
    ("Exposição observada (AEI)", "Beobachtete Exposition (AEI)"), ("Uso observado (AEI), parcela", "Beobachtete Nutzung (AEI), Anteil"),
    ("Uso por trabalhador (AEI; emenda 3.11)", "Nutzung je Beschäftigten (AEI; Änderung 3.11)"),
    ("Pesos de 2022", "Gewichte 2022"), ("Só correspondência exata da tábua", "Nur exakte Zuordnung der Tabelle"),
    ("Alternativas de conf.\\ M (7 ocup.)", "Alternativen mittl.\\ Konfidenz (7 Berufe)"),
    ("Sem ocupações de TI", "Ohne IT-Berufe"), ("Sem aprendizes", "Ohne Auszubildende"),
    ("Sem intermitentes", "Ohne intermittent Beschäftigte"), ("Só declarações no prazo", "Nur fristgerechte Meldungen"),
    ("Janelas de janeiro a outubro", "Fenster Januar bis Oktober"), ("Média de P1 a P4", "Mittel von P1 bis P4"),
    ("Erros agrupados por ISCO-08", "Fehler nach ISCO-08 geclustert"), ("Nove meses, revisão completa", "Neun Monate, vollständige Revision"),
    ("Nove meses, três meses de revisão", "Neun Monate, drei Monate Revision"),
    ("Base (Tabela~\\ref{tab:principal})", "Basis (Tabelle~\\ref{tab:principal})"),
    ("Peso pelo estoque de 2021", "Gewichtung nach Bestand 2021"), ("Peso igual por família", "Gleiches Gewicht je Familie"),
    ("Sem as 5 maiores famílias do Q1", "Ohne die 5 größten Familien in Q1"),
    ("Sem as 5 maiores famílias do Q5", "Ohne die 5 größten Familien in Q5"),
    ("Sem as 5 maiores de cada lado", "Ohne die 5 größten je Seite"),
    ("Base da Seção N (mesma amostra)", "Basis Abschnitt N (gleiche Stichprobe)"),
    ("Sem a Seção N (terceirização)", "Ohne Abschnitt N (Outsourcing)"),
    ("Base do mínimo (mesma amostra)", "Basis Mindestlohn (gleiche Stichprobe)"),
    ("Controle: fração até 1,25 mínimo", "Kontrolle: Anteil bis 1,25 Mindestlöhne"),
    ("Mordida até 50\\%", "Biss bis 50\\%"), ("Mordida acima de 50\\%", "Biss über 50\\%"),
    ("Base do trabalho em casa (mesma amostra)", "Basis Heimarbeit (gleiche Stichprobe)"),
    ("Controle: trabalho em casa (PNAD)", "Kontrolle: Arbeit von zu Hause (PNAD)"),
    ("Ocupações com menos de 5\\% em casa", "Berufe mit unter 5\\% zu Hause"),
    ("Decis 9 e 10 dentro de faixas de $\\tau_o$", "Dezile 9 und 10 innerhalb der $\\tau_o$-Bänder"),
    ("(Faxineiro)", "(Reinigungskraft)"), ("(Alimentador de linha de produção)", "(Maschinenbeschicker)"),
    ("(Servente de obras)", "(Bauhilfsarbeiter)"), ("(Ajudante de motorista)", "(Beifahrer)"),
    ("(Pedreiro)", "(Maurer)"), ("Demais famílias", "Übrige Familien"),
    ("(Auxiliar de escritório)", "(Bürohilfskraft)"), ("(Recepcionista, em geral)", "(Empfangskraft, allgemein)"),
    ("(Operadores de telemarketing)", "(Telefonverkäufer)"), ("(Assistente de vendas)", "(Verkaufsassistent)"),
    ("(Analistas de sistemas)", "(Systemanalytiker)"),
    ("antes de nov/22", "vor Nov.\\ 22"),
    ("nov/2020--out/2021", "Nov.\\ 2020--Okt.\\ 2021"), ("nov/2022--out/2023", "Nov.\\ 2022--Okt.\\ 2023"),
    ("nov/2023--out/2024", "Nov.\\ 2023--Okt.\\ 2024"), ("mai/2022", "Mai 2022"), ("nov/2022", "Nov.\\ 2022"),
    ("Todas &", "Alle &"), ("$ a $", "$ bis $"),
]
R["fr"] = [
    ("Principal (Q5 contra Q1)", "Principal (Q5 face à Q1)"), ("Q5 contra Q3", "Q5 face à Q3"),
    ("Sem telemarketing (família 4223)", "Sans télémarketing (famille 4223)"),
    ("Sem as cinco maiores ocupações do Q5", "Sans les cinq plus grandes professions du Q5"),
    ("Admissões somadas por família da CBO", "Embauches sommées par famille de la CBO"),
    ("Dentro da divisão da CNAE", "Au sein de la division de la CNAE"),
    ("Controle de recuperação no ano-base", "Contrôle de la reprise de l'année de base"),
    ("Retirando uma ocupação por vez (mín.\\ a máx.)", "En retirant une profession à la fois (min.\\ à max.)"),
    ("Homens; mulheres", "Hommes ; femmes"), ("Até fundamental; médio", "Jusqu'au primaire ; secondaire"),
    ("Sup. incompleto; completo", "Sup. incomplet ; complet"), ("Até 4; 5 a 9 empregados", "Jusqu'à 4 ; 5 à 9 salariés"),
    ("10 a 19; 20 a 49", "10 à 19 ; 20 à 49"), ("50 a 99; 100 a 249", "50 à 99 ; 100 à 249"),
    ("250 a 499; 500 a 999", "250 à 499 ; 500 à 999"), ("1.000 ou mais", "1.000 ou plus"),
    ("Norte; Nordeste", "Nord ; Nord-Est"), ("Sudeste", "Sud-Est"), ("Sul; Centro-Oeste", "Sud ; Centre-Ouest"),
    ("Mulheres vs. homens", "Femmes vs.\\ hommes"), ("1.000+ vs. 1 a 9 empreg.", "1.000+ vs.\\ 1 à 9 sal."),
    ("500+ vs. 1 a 9 empreg.", "500+ vs.\\ 1 à 9 sal."), ("Superior vs. médio", "Supérieur vs.\\ secondaire"),
    ("Superior vs. até fund.", "Supérieur vs.\\ jusqu'au primaire"), ("Sudeste vs. demais", "Sud-Est vs.\\ autres"),
    ("Principal (OIT, pesos de 2021)", "Principal (OIT, poids 2021)"), ("Gradientes da OIT", "Gradients de l'OIT"),
    ("Exposição observada (AEI)", "Exposition observée (AEI)"), ("Uso observado (AEI), parcela", "Usage observé (AEI), part"),
    ("Uso por trabalhador (AEI; emenda 3.11)", "Usage par travailleur (AEI ; amendement 3.11)"),
    ("Pesos de 2022", "Poids 2022"), ("Só correspondência exata da tábua", "Seulement la correspondance exacte de la table"),
    ("Alternativas de conf.\\ M (7 ocup.)", "Alternatives de conf.\\ moyenne (7 prof.)"),
    ("Sem ocupações de TI", "Sans professions informatiques"), ("Sem aprendizes", "Sans apprentis"),
    ("Sem intermitentes", "Sans intermittents"), ("Só declarações no prazo", "Seulement déclarations dans les délais"),
    ("Janelas de janeiro a outubro", "Fenêtres de janvier à octobre"), ("Média de P1 a P4", "Moyenne de P1 à P4"),
    ("Erros agrupados por ISCO-08", "Erreurs groupées par CITP-08"), ("Nove meses, revisão completa", "Neuf mois, révision complète"),
    ("Nove meses, três meses de revisão", "Neuf mois, trois mois de révision"),
    ("Base (Tabela~\\ref{tab:principal})", "Base (Tableau~\\ref{tab:principal})"),
    ("Peso pelo estoque de 2021", "Poids selon le stock 2021"), ("Peso igual por família", "Poids égal par famille"),
    ("Sem as 5 maiores famílias do Q1", "Sans les 5 plus grandes familles du Q1"),
    ("Sem as 5 maiores famílias do Q5", "Sans les 5 plus grandes familles du Q5"),
    ("Sem as 5 maiores de cada lado", "Sans les 5 plus grandes de chaque côté"),
    ("Base da Seção N (mesma amostra)", "Base de la section N (même échantillon)"),
    ("Sem a Seção N (terceirização)", "Sans la section N (externalisation)"),
    ("Base do mínimo (mesma amostra)", "Base du minimum (même échantillon)"),
    ("Controle: fração até 1,25 mínimo", "Contrôle : part jusqu'à 1,25 salaire minimum"),
    ("Mordida até 50\\%", "Proximité du minimum jusqu'à 50\\%"), ("Mordida acima de 50\\%", "Proximité du minimum au-delà de 50\\%"),
    ("Base do trabalho em casa (mesma amostra)", "Base du travail à domicile (même échantillon)"),
    ("Controle: trabalho em casa (PNAD)", "Contrôle : travail à domicile (PNAD)"),
    ("Ocupações com menos de 5\\% em casa", "Professions avec moins de 5\\% à domicile"),
    ("Decis 9 e 10 dentro de faixas de $\\tau_o$", "Déciles 9 et 10 dans les tranches de $\\tau_o$"),
    ("(Faxineiro)", "(Agent d'entretien)"), ("(Alimentador de linha de produção)", "(Alimentateur de ligne de production)"),
    ("(Servente de obras)", "(Manœuvre du bâtiment)"), ("(Ajudante de motorista)", "(Aide-chauffeur)"),
    ("(Pedreiro)", "(Maçon)"), ("Demais famílias", "Autres familles"),
    ("(Auxiliar de escritório)", "(Employé de bureau)"), ("(Recepcionista, em geral)", "(Réceptionniste, en général)"),
    ("(Operadores de telemarketing)", "(Téléopérateurs)"), ("(Assistente de vendas)", "(Assistant commercial)"),
    ("(Analistas de sistemas)", "(Analystes de systèmes)"),
    ("antes de nov/22", "avant nov. 22"),
    ("nov/2020--out/2021", "nov. 2020--oct. 2021"), ("nov/2022--out/2023", "nov. 2022--oct. 2023"),
    ("nov/2023--out/2024", "nov. 2023--oct. 2024"), ("mai/2022", "mai 2022"), ("nov/2022", "nov. 2022"),
    ("Todas &", "Toutes &"), ("$ a $", "$ à $"),
]
LEG = {"en": ("All ages", "Ages 22 to 25"), "es": ("Todas las edades", "22 a 25 años"),
       "de": ("Alle Altersgruppen", "22 bis 25 Jahre"), "fr": ("Tous âges", "22 à 25 ans")}


def numeros_en(t):
    """Português -> inglês: vírgula decimal vira ponto; ponto de milhar vira vírgula."""
    t = t.replace("{,}", "§")
    t = re.sub(r"(?<=\d),(?=\d)", "§", t)
    t = re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", ",", t)
    return t.replace("§", ".")


def tabelas(lang):
    out = ART / f"tabelas_{lang}"
    out.mkdir(exist_ok=True)
    for nome in TABS:
        t = (ART / "tabelas" / f"{nome}.tex").read_text(encoding="utf-8")
        for a, b in R[lang]:
            t = t.replace(a, b)
        if lang == "en":
            t = numeros_en(t)
        if lang == "fr":
            t = re.sub(r"(?<=\d)\.(?=\d{3}(?!\d))", r"\\,", t)
        (out / f"{nome}.tex").write_text(t, encoding="utf-8")


def mensal(lang):
    i = next(k for k, l in enumerate(PT) if l.startswith(r"\addplot[color=fraccent,thick] coordinates {(0,0.084)"))
    l1, _, l3, _ = PT[i:i + 4]
    a, b = LEG[lang]
    return "\n".join([l1, r"\addlegendentry{%s}" % a, l3, r"\addlegendentry{%s}" % b])


def montar(lang):
    tabelas(lang)
    s = "".join((ART / "i18n" / lang / f"p{k}.tex").read_text(encoding="utf-8") for k in (1, 2, 3, 4))
    s = s.replace(r"\input{i18n/fig_mensal_coords}", mensal(lang))
    s = s.replace(r"\input{tabelas/", r"\input{tabelas_%s/" % lang)
    (ART / f"IATB-01_{lang}.tex").write_text(s, encoding="utf-8")
    print(lang, "montado")


if __name__ == "__main__":
    for lang in sys.argv[1:]:
        montar(lang)
