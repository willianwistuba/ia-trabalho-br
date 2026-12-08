# Fontes, licenças e citação

## Microdados do mercado de trabalho

**Novo CAGED.** Ministério do Trabalho e Emprego, Programa de Disseminação das Estatísticas do Trabalho (PDET). Microdados mensais desde jan/2020, captados pelo eSocial. FTP: `ftp://ftp.mtps.gov.br/pdet/microdados/NOVO CAGED/`. Três arquivos por competência: `CAGEDMOV` (declarações no prazo), `CAGEDFOR` (fora do prazo, com a competência original em `competencia_mov`) e `CAGEDEXC` (declarações excluídas). Para séries de saldo e estoque, o MTE soma MOV e FOR e subtrai EXC, sempre pela competência da movimentação.

**RAIS.** Ministério do Trabalho e Emprego, PDET. Microdados públicos de vínculos, anuais, por região. FTP: `ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/`. A versão pública não traz CNPJ nem CPF; a RAIS identificada é de acesso restrito, mediante termo com o MTE.

**PNAD Contínua.** Instituto Brasileiro de Geografia e Estatística (IBGE). Microdados trimestrais e documentação em `https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/`. A ocupação segue a COD, construída sobre a ISCO-08.

## Exposição à IA

**OIT 2025.** Gmyrek, P.; Berg, J.; Kamiński, K.; Konopczyński, F.; Ładna, A.; Nafradi, B.; Rosłaniec, K.; Troszyński, M. *Generative AI and Jobs: A Refined Global Index of Occupational Exposure*. ILO Working Paper 140. Genebra: OIT, 2025. PDF em `data/raw/exposicao/oit/WP140_web.pdf`; a Tabela A1 (média, desvio-padrão e gradiente por ISCO-08 de 4 dígitos) foi extraída por `scripts/parse_oit_wp140.py`. Conferência: 112 ocupações nos gradientes 1 a 4, como no texto do relatório. Licença CC BY 4.0 (© ILO 2025); a tabela em `data/processed/` é uma extração do original, sem alteração dos valores.

**Eloundou et al. 2024.** Eloundou, T.; Manning, S.; Mishkin, P.; Rock, D. GPTs are GPTs: Labor market impact potential of LLMs. *Science*, 384(6702), 2024. Dados em `https://github.com/openai/GPTs-are-GPTs` (`occ_level.csv`, taxonomia O\*NET-SOC 2019). `beta = E1 + 0,5 × E2`, a medida usada no paper de Stanford.

**Anthropic Economic Index.** Handa, K. et al. *Which Economic Tasks are Performed with AI? Evidence from Millions of Claude Conversations*, 2025, e relatórios seguintes. Dados em `https://huggingface.co/datasets/Anthropic/EconomicIndex`, licença CC-BY (dados) e MIT (código). Usamos a release de 27/03/2025, a mesma dos resultados principais do paper de Stanford: parcela de uso por tarefa (`task_pct_v2.csv`) e modo de interação por tarefa (`automation_vs_augmentation_by_task.csv`). Automação = *directive* + *feedback loop*; complementação = *task iteration* + *validation* + *learning*, como em Handa et al. As tarefas usam a taxonomia O\*NET-SOC 2010. Também guardamos `labor_market_impacts/job_exposure.csv` (exposição observada por SOC 2018).

## Correspondências entre classificações

**CBO 2002 → ISCO-88.** Tábua oficial de conversão CBO2002–CBO94–CIUO88 do MTE, mais a "escada" de prefixos da CBO para ocupações ausentes da tábua, ambas redistribuídas com proveniência e hashes pelo pacote R `ocupacoesBR` 0.8.2 (Vitor de Moraes Peixoto, CRAN, licença MIT para o código; materiais de terceiros conforme `data/raw/correspondencias/ocupacoesBR/LICENSE.note`).

**ISCO-88 → ISCO-08.** Ganzeboom, H. B. G.; Treiman, D. J. *International Stratification and Mobility File: Conversion Tools*. Amsterdam, Department of Social Research Methodology (sintaxe `isco8808.sps`, redistribuída pelo `ocupacoesBR`).

**ISCO-08 ↔ SOC 2010.** U.S. Bureau of Labor Statistics, crosswalk aprovado pelo SOCPC em julho de 2012, na versão distribuída pelo pacote R `iscoCrosswalks` 1.0.0 (MIT).

**O\*NET-SOC 2010 ↔ 2019 e O\*NET-SOC 2019 → SOC 2018.** O\*NET Resource Center, `https://www.onetcenter.org/taxonomy.html` (CC-BY 4.0).

## Limitações conhecidas das correspondências

* 283 das 2.777 ocupações da CBO 2002 não alcançam nenhum código ISCO pela tábua e pela escada. O peso delas no emprego será medido com os microdados antes de decidir o tratamento.
* Parte das ocupações só chega a um código ISCO-08 agregado (por exemplo, `2500`). Nesses casos a exposição é a média simples dos grupos de base abaixo dele; a coluna `nivel_cbo` indica a origem de cada linha.
* As medidas americanas passam por duas conversões (O\*NET → SOC → ISCO-08) e são médias simples, sem ponderação pelo emprego americano.
