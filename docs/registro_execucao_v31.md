# Registro de execução da rodada definitiva (protocolo v3.1)

Protocolo congelado no commit `cde9ef5` (código) e `23184eb` (manifesto `docs/congelamento_v3.json`), em 9/12/2026, antes de qualquer estimativa da rodada definitiva. Este arquivo registra tudo o que aconteceu na execução e não estava previsto no protocolo.

## Erro nas estimativas exploratórias da versão 1 (antes do congelamento)

As estimativas exploratórias da versão 1 (cerca de −3% para 22 a 25 anos e +20% para 18 a 21 anos, nas admissões do Q5 em relação ao Q1) vieram de um erro de indexação em `scripts/analise_caged.py`. A função `periodo()` devolve uma série com índice 0..n−1, e ela foi atribuída sem `.values` a uma tabela já filtrada; o pandas alinhou pelo índice e embaralhou os períodos entre as linhas. Com os quintis da própria versão 1, o contraste correto é −19,7%. O erro foi encontrado na rodada definitiva, ao investigar a diferença entre as duas versões, e corrigido no script exploratório em 9/12/2026. Todo o código da rodada definitiva usa `.values`; a análise da PNAD da versão 1 já usava. A identidade entre o coeficiente do PPML e a razão dos totais foi verificada em todas as estimativas definitivas.

## Desvios e correções de execução

1. **Memória.** O ambiente tem 7 GB. A PNAD e a etapa de cortes estouraram a memória e derrubaram o ambiente (o que também interrompeu o bootstrap da pré-tendência). Correções sem mudança de método: leitura da PNAD só com as colunas necessárias, cálculo da variância por linearização sem listas em Python, agregação dos cortes por período dentro do DuckDB, gravação por etapa e por faixa (com retomada).
2. **PNAD, valores ausentes.** Colunas booleanas com valor ausente (`pd.NA`) impediam a classificação formal/informal; tratadas como falso (`fillna(False)`), o que corresponde a "não ocupado" ou "não informal" conforme o caso.
3. **Escolaridade nos cortes.** O painel de cortes, construído antes do congelamento, usava uma escala errada dos códigos de grau de instrução do Novo CAGED. A dimensão foi refeita dos microdados com a escala oficial (1 a 5 até fundamental completo; 6 e 7 médio; 8 superior incompleto; 9, 10, 11 e 80 superior completo ou mais) em `data/processed/painel/caged_instrucao.parquet`. Os resultados de escolaridade publicados são os desta versão corrigida.
4. **Gradientes da OIT.** O protocolo previa os gradientes como sensibilidade sem detalhar os grupos. Execução: 1 = não exposto, 2 = exposição mínima, 3 = gradiente 1, 4 = gradiente 2, 5 = gradientes 3 e 4.
5. **Validação da regra da moda.** Implementada deixando de fora a própria família: para cada família com correspondência exata, a ISCO-08 prevista é a mais frequente (ponderada pelo emprego) entre as demais famílias do mesmo subgrupo. Resultado: 32% dos vínculos testados mudariam de quintil.
6. **Salários.** A mediana usa as declarações no prazo e fora do prazo (MOV e FOR); exclusões (EXC) não são subtraídas no cálculo da mediana.
7. **Bootstrap.** 999 réplicas por faixa; na faixa de 14 a 17 anos, 4 réplicas não convergiram e foram descartadas (995 válidas).
8. **Região 9** (não identificada) não tem dados suficientes e aparece como ausente nos cortes.
9. **Alternativas das linhas M.** Só 7 das linhas de confiança M têm código alternativo explícito no arquivo; o cenário usa essas 7.

## Correções depois da quinta rodada de revisão (sobre o artigo, 9/12/2026)

A quinta rodada de revisão com apoio de IA (modelo GPT 6.2 Sol Médio) confrontou o artigo com o protocolo, o código e os resultados depositados. Nenhuma estimativa foi refeita; as correções abaixo dizem respeito às famílias de testes, à geração das tabelas e à redação.

10. **Família de Holm das faixas.** O protocolo fixa Holm sobre as oito faixas etárias. A rotina `ajustar` da rodada agrupava por análise e incluía a linha "todas" (nove testes). Corrigido em `comum.familia_holm`: "todas" é o resultado agregado, fora da família, e fica com o valor-p bruto. Nenhuma decisão das oito faixas muda na análise principal, nas sensibilidades e na PNAD. Mudam só as linhas agregadas, que deixam de ser ajustadas (ex.: desligamentos, todas as idades: p bruto 0,029, antes 0,147 ajustado; PNAD formal, todas: p bruto 0,024, antes 0,122 ajustado).
11. **Família de Holm dos cortes.** O protocolo prevê Holm dentro de cada dimensão. A rotina agrupava por categoria (as quatro faixas de uma mesma categoria). Corrigido: família = categorias da mesma dimensão, na mesma faixa; linhas sem estimativa (região 9) ficam fora. Mudam para não significativas quatro linhas de 18 a 21 anos (homens; porte 20 a 49, 250 a 499 e 500 a 999). Na versão anterior do artigo, a tabela de cortes tinha valores-p de região digitados de uma execução anterior; agora todas as tabelas de resultados saem de `scripts/tabelas_artigo.py` (arquivos `artigo/tabelas/*.tex`), que também regrava os CSV com as famílias do protocolo e guarda os valores da rodada na coluna `p_holm_rodada`.
12. **Maturação depositada.** A etapa de maturação tinha rodado junto com a PNAD, que falhou antes de gravar o CSV (os valores estavam só no log). Ela foi rodada de novo isolada, com o código congelado, e os resultados coincidem com o log: `resultados_v31/testes_extra_maturacao.csv`. Diferença máxima entre a revisão de três meses e a completa, nos mesmos nove meses: 0,0054 ponto logarítmico (50 anos ou mais).
13. **Testes diretos entre cortes (novos, exploratórios).** `scripts/heterogeneidade_direta.py`: tripla diferença em PPML (Q1 e Q5; P0 e P4; unidade ocupação × categoria; efeitos fixos de ocupação × categoria, ocupação × período e categoria × período; erros por família da CBO; Holm sobre seis contrastes). Definidos depois do congelamento, a pedido da revisão, para sustentar as afirmações de que a divergência é maior entre mulheres, nos estabelecimentos grandes, com ensino superior e no Sudeste. O coeficiente compara as categorias dentro da mesma ocupação e, por isso, não coincide com a diferença entre as divergências agregadas (gravada à parte, coluna `dif_agregada`). Saída: `resultados_v31/testes_heterogeneidade_direta.csv`.
14. **Redação.** Os desvios 6 (salários) e 9 (sete linhas M) passaram a constar do artigo; a conclusão sobre jovens passou a ser dada faixa a faixa, com tabela própria; a leitura de rotatividade passou a ser "compatível com"; e a frase sobre robustez passou a registrar a exceção da medida de uso observado.

## Execução da emenda 3.2 (9/12/2026)

A emenda (`docs/metodologia/emenda_v3_2.md`) foi versionada no commit `fde2604`, antes das análises abaixo.

15. **Gradiente (parte A).** Coeficientes do Q2 ao Q4 lidos de `coefs_principal_setor_idade.csv`, sem reestimação. Resultado: não monotônico (todas as idades: Q2 −9,2%, Q3 −2,3%, Q4 +11,8% impreciso, Q5 −13,4%). Publicado como está.
16. **Teletrabalho (parte B).** `scripts/teletrabalho_v32.py`. Dados de Dingel e Neiman copiados do repositório público dos autores (licença GPL-3) para `data/raw/exposicao/dingel_neiman/`. Códigos ISCO-08 agregados (camada de prefixos) recebem a média dos grupos de base, como na nota da OIT. Cobertura: 85,3% dos vínculos celetistas de 2021 com quintil. Correlação de postos ponderada entre teletrabalho e nota da OIT: 0,47; parcela teletrabalhável média de 1% no Q1 e de 80% no Q5.
    - Desvio: na sensibilidade por quartis de τ, 51% dos vínculos têm τ = 0, e o ponto médio desse bloco cai no quartil 2; o quartil 1 fica vazio, e a sensibilidade usa três faixas.
    - Resultado: com o controle contínuo, a divergência de todas as idades passa de −12,8% para −1,0% (p 0,87), e a de 22 a 25 anos, de −18,3% para −8,2% (Holm 1,00). Coeficiente do teletrabalho em P4 (todas as idades): −0,157 (EP 0,059).
    - Leitura, pela regra fixada na emenda: parte relevante da divergência acompanha o teletrabalho. O artigo passou a dizer isso no resumo, na discussão e nas conclusões.
17. **Literatura (parte C).** Entraram, conferidas na fonte: Acemoglu, Autor, Hazell e Restrepo (2022); Humlum e Vestergaard (NBER WP 33777, 2025, e texto na Brookings de out/2026); Gimbel et al. (Budget Lab de Yale, 2025); Barbosa Filho, Feijó e Peruchetti (Blog do Ibre, 2026); Dingel e Neiman (2020). As referências passaram a ser numeradas pela ordem da primeira citação.

## Execução das emendas 3.3 (partes B a D) e 3.4 (9/12/2026)

Emenda 3.3 versionada no commit `99b54a2`; emenda 3.4, depois da sexta revisão (mesmo modelo, GPT 6.2 Sol Médio, pedida como cega, mas na mesma conversa das anteriores; não independente), no `8a211e8`. Ambas antes das análises.

18. **Influência (3.3 B).** `scripts/alternativas_v33.py`. Retirando uma ocupação por vez: todas as idades de −10,7% a −15,1%; 22 a 25 anos de −16,1% a −19,7%. Sem telemarketing e sem as cinco maiores do Q5: significativo de 22 a 34 anos; 35 a 40 sem as cinco maiores: Holm 0,053.
19. **CNPJ (3.3 C).** PNAD, empregadores e conta própria com CNPJ: +17,1% no Q5 em relação ao Q1 (p bruto 0,0006); empregados com carteira: +1,4% (n.s.). Leitura da emenda: compatível com substituição de carteira por CNPJ. Nenhuma faixa resiste a Holm.
20. **Volta ao normal (3.3 D).** Controle por g_o não altera a divergência (−13,4% para −13,2%).
21. **Erro corrigido em `holm_por_familia`.** Com tabelas concatenadas (índices repetidos), a atribuição por rótulo deixava a linha "todas" dentro da família. A função passou a trabalhar por posição; os arquivos `testes_alternativas_v33.csv` e `testes_revisao6_v34.csv` foram regravados. Os arquivos da rodada definitiva não eram concatenados e não mudam.
22. **Referência Q3 (3.4 A).** Q5 contra Q3: −11,4% (todas; p 0,004), −13,6% (22 a 25; Holm 0,010). O Q1 cresceu sobretudo pela seção N (33% do aumento), C e F, e pelo Sudeste (52%).
23. **Teletrabalho (3.4 B).** 99,6% dos vínculos do Q5 em τ ≥ 0,5; nenhum vínculo do Q1. No estrato τ ≥ 0,5 (10,2 milhões de vínculos), exposição alta contra baixa: −4,8% (n.s.); 26 a 30 anos −10,4% (Holm 0,064). No estrato τ = 0: nenhuma diferença.
24. **Idade sem aprendizes (3.4 C).** Teste direto 14 a 17 anos: +26,2% sem aprendizes, contra +45,2% com eles. Demais faixas praticamente iguais.
25. **Divisão da CNAE (3.4 D).** 73 divisões, 99,5% das admissões no suporte. Dentro da divisão: −16,3% (todas), −17,9% (22 a 25).
26. **Família da CBO (3.4 E).** 25 de 560 famílias têm ocupações em quintis diferentes. Agregado por família: −13,3% (todas), −17,8% (22 a 25).
27. **Tipo de contrato nas admissões.** Não executado: no Novo CAGED, a maior parte das admissões vem com tipo de movimentação 97 (ignorado).

## Execução da janela longa (emenda 3.3, parte A, e emenda 3.4, parte F; 9/12/2026)

28. **Coleta.** RAIS de 2014 a 2018 coletada pelo GitHub Actions (`coleta-rais.yml`); até 2017, um arquivo por UF (27 por ano; o coletor passou a reconhecer esse formato); 2018 em seis arquivos regionais. Uma sonda (`sonda-rais.yml`) confirmou a leitura do formato antigo antes do fim da coleta.
29. **Painel.** `scripts/rais_admissoes_v33.py`: admissões celetistas (mês de admissão de 1 a 12, tipos de vínculo celetistas) por CBO, faixa e bloco nov-out, R15 a R21. Admissões por bloco: de 16,5 milhões (R20) a 22,6 milhões (R15). A idade é a informada na RAIS do ano, não a da data da admissão.
30. **Ponte.** Nov/2020 a out/2021: correlação de 0,98 entre RAIS e Novo CAGED por ocupação; razão RAIS/CAGED de 1,068 no Q1 e de 1,097 no Q5 (diferença de 2,7%, abaixo do limite de 5% fixado).
31. **Resultados.** Coeficiente do Q5 (referência R19): todas as idades −0,126 em R15, +0,022 em R17, −0,175 em R20; 22 a 25 anos −0,222, −0,019 e −0,201. Tendência anual de 2015 a 2019 positiva (+0,035 em todas as idades; +0,059 em 22 a 25 anos), sem significância depois de Holm, exceto 14 a 17 anos; sem 2019, um pouco maior. Cenário β − 4δ com bootstrap conjunto por família (499 réplicas, mesmo sorteio nas duas bases): de −0,21 a −0,43 entre 18 e 49 anos, intervalos excluem zero. Leitura da emenda: a tendência de 2015 a 2019 não explica a divergência.
32. **Recuperação sem P0 (3.4 F iii).** Controle por ln(R21/R19) na RAIS: −14,4% para −11,8% (todas; p 0,041) e −17,8% para −14,7% (22 a 25; Holm 0,037).
33. **Desvio.** No bootstrap, δ é reestimado sem erros agrupados (só a estimativa pontual é usada em cada réplica), o que não altera os intervalos por percentis.

## Execução da emenda 3.5 (9/12/2026)

Emenda versionada no commit `4f242e2`, antes das análises, depois da sétima rodada de revisão (cega: conversa nova, só com o artigo e o protocolo 3.4). Todas as análises são exploratórias. Script: `scripts/revisao7_v35.py`.

34. **Decis e nota contínua.** Divergência concentrada nos decis 9 e 10 (−16,6% e −12,4%); também no 3º e no 6º; 7º com sinal contrário. Nota contínua: −1,2% por 0,1 (todas; p 0,32) e −2,7% (22 a 25; p 0,019).
35. **Digitalização prévia.** O*NET 25.0 baixado de onetcenter.org (`data/raw/exposicao/onet/`). Correlação de postos ponderada entre nota da OIT e D: 0,87; com τ: 0,47; D médio de 0,28 (Q1) a 0,83 (Q5). Com D: −12,8% para −6,8% (IC −25,3 a +16,3); com D e τ: +2,6%. Leitura da emenda: parte relevante acompanha a digitalização; medidas colineares.
36. **Suporte comum.** Nota dentro de cinco faixas de τ: +3,5% por 0,1 (todas; p 0,15), +1,4% (22 a 25). Sem as faixas, mesma amostra: −0,7% e −2,4%.
37. **Decomposição.** Dentro das células: −18,4 p.p. (seção), −16,0 (região), −21,1 (escolaridade), de −15,8 no total.
38. **Células divisão × UF.** −17,3% (todas), −19,9% (22 a 25).
39. **Taxas com estoque contemporâneo.** Admissão Q5 0,487 → 0,445; Q1 0,717 → 0,668; desligamento estável. Estoque por saldo acumulado cresce 27% no Q1 e 12% no Q5, em sentido diferente do da PNAD; declarado no artigo.
40. **Previsão fora da amostra.** Tendência linear até 2017 erra 2018 e 2019 por −0,07 a −0,18 (todas e 22 a 25). Modelo cíclico: 6 pontos, R² 0,24 (todas).
41. **Camadas e agrupamentos.** Q5: 77% das admissões com correspondência exata, 16% por família. Cinco famílias somam 53% das admissões de Q1 e Q5; número efetivo de famílias: 13,6.
42. **Desvio.** Nas análises feitas só para algumas faixas, a tabela do artigo usa valores-p brutos (não há família de oito testes).

## Execução da emenda 3.6 (crédito e juros; 9/12/2026)

Emenda versionada no commit `7d2f0ae`, antes de estimar. Script: `scripts/credito_v36.py`. Insumos gravados em `data/raw/credito/` (séries do SGS do Banco Central em dez/2021 e tabela 1846 do SIDRA).

43. **Medida.** C de 0,035 (extrativas, imobiliárias) a 0,98 (eletricidade, gás e água). Estrato de alta dependência: transformação, eletricidade, construção, comércio e transporte.
44. **Resultados.** Interação por desvio-padrão: +0,026 (EP 0,031) em todas as idades; +0,028 (0,034) em 22 a 25 anos. Estrato baixo: −18,9%; alto: −11,4%; diferença +0,089 (EP 0,063; p 0,16). Trajetória crescente de P1 a P4 nos dois estratos. Leitura da emenda: a medida não dá apoio ao canal de crédito.
45. **Desvio.** A API do Banco Central recusa pedidos muito próximos; o script passou a fazer pausas e novas tentativas. Todas as séries tinham valor em dez/2021.

## Execução da emenda 3.7 (9/12/2026)

Emenda versionada no commit `5049703`, antes das análises, depois da oitava rodada (cega, GPT 6.2 em conversa temporária). Script: `scripts/revisao8_v37.py`; IBC-Br gravado em `data/raw/ciclo/`.

46. **Ciclo.** θ positivo em todas as especificações (Q5 contrata relativamente mais quando a atividade acelera). Previsão de P0 a P4 só com o ciclo: −0,014 a −0,068, isto é, 10% a 35% do observado. Com tendência estimada em 2015–2021 (inclui a pandemia): 25% a 70%; com tendência de 2015–2019: sinal contrário. Validação (θ de 2015–2019): sinal correto em 2020 e 2021; prevê de 24% a 47% da queda de 2020. Leitura da emenda: a sensibilidade cíclica, nessa forma, não explica a divergência; o modelo linear subestima choques grandes. O IBC-Br disponível vai até set/2026.
47. **Bootstrap por família.** Todas as idades: IC 95% de −0,254 a −0,036 (p 0,010), EP 0,054 (assintótico 0,047). 22 a 25: −0,321 a −0,101 (p < 0,001). Retirada de famílias: −0,112 a −0,166 (todas). Leitura: a inferência não depende de poucas famílias, segundo a regra.
48. **Diagnósticos.** Só 34,7% dos vínculos do Q5 da OIT estão no Q5 do uso observado (AEI); 49,5% no Q4. Exclusões: 0,09% a 0,25% das admissões de Q1 e Q5.

## Execução da emenda 3.8 (9/12/2026)

Emenda versionada no commit `0757459`, antes das análises, depois da nona (GPT 6.2) e da décima (Gemini Neon, esforço alto) rodadas, ambas cegas, em conversas novas e com o mesmo pedido. Pareceres em `docs/revisoes/revisao_9_cega_gpt.md` e `revisao_10_cega_gemini.md`. Script: `scripts/revisao9_v38.py`; trabalho em casa extraído por `scripts/pnad_local_trabalho.py`; apêndice por `scripts/apendice_v31.py`.

49. **Data de início (A).** Desvio: com efeitos fixos de ocupação × mês do ano, um Q5 × mês precisa sair para cada mês do ano. A primeira execução, com só um mês de referência, deixou o software retirar meses de 2025/2026 e foi descartada. A referência passou a nov/2020–out/2021, com a série centrada na média de P0 (com P0 como referência, os meses de 2022 seriam zero por construção). Resultado: todas as idades, jan–jun/2022 +0,008, jul–out/2022 −0,043, nov/2022–jan/2023 −0,055 (fração anterior ao lançamento 0,80); 22 a 25: +0,003, −0,053, −0,045 (1,17). Quebra por mínimos quadrados em nov/2021–dez/2023: mai/2022 (as duas faixas); na série inteira: abr/2023. Leitura: o início antecede o lançamento.
50. **Score bootstrap (B).** p bruto: todas 0,014 (IC por inversão −22,5% a −3,9%); 22 a 25: 0,0005 (−26,7% a −9,5%); 26 a 30: 0,002 (−25,5% a −8,6%). Holm: 14–17 0,002 (positivo), 22–25 0,004, 26–30 0,012, 31–34 e 35–40 0,10, demais > 0,7. Mudam as decisões de 31–34 e 35–40 (deixam de ser significativas) e de 14–17 (passa a ser). O artigo adota as do bootstrap. Famílias que informam o contraste: 161.
51. **Concentração (C).** Todas: três famílias levam o contraste à metade e sete a zero (37% das admissões); peso igual por família −2,4% (IC −13,2% a +9,8%); sem as 5 maiores famílias do Q1 −6,0% (n.s.); do Q5 −13,5%; das duas −6,2% (n.s.). 22 a 25: 7 e 15 famílias; peso igual −9,6% (IC −20,5% a +3,2%); sem as 5 maiores de cada lado −15,0% (IC −26,6% a −1,7%).
52. **Peso pelo estoque (D).** −15,2% (todas), −19,4% (22 a 25).
53. **Salário mínimo (E).** Mordida média ponderada: Q1 1,34; Q5 1,98. Estrato até 1,5: −14,1% / −15,9%; acima: −9,3% (p 0,058) / −28,6%. Controle: −11,8% / −17,5%.
54. **Sem Seção N (F).** −11,2% / −16,0%.
55. **Níveis (G).** Superior completo: Q1 +43,5% (base de 55 mil), Q5 −5,0%. 1.000+ empregados: Q1 +9,1%, Q5 −20,6%.
56. **Referência etária (H).** 22–25 contra 31–34 −4,3%; 41–49 −12,9% (IC −26,3% a −3,9%); 50+ −10,3% (n.s.); 31–49 −6,4% (na razão dos totais; o modelo do artigo dá −3,0%).
57. **Demografia (I).** População de 22 a 25 anos −5,7% de P0 a P4; Q5 de 22 a 25 por habitante −6,2%; Q1 +14,1%.
58. **Suporte sem linearidade (J).** Decis 9 e 10 dentro de 3 faixas de τ: −3,6% (n.s.); 5 faixas −1,6%; só τ ≥ 0,5: −5,0%.
59. **Placebos na RAIS (K).** Sete pares de blocos (3 e 4 anos): de −17,8% a +16,4% (todas); as quedas envolvem R20 ou R21.
60. **Previsão (L).** Acrescentar a nota a D e τ aumenta o erro fora da amostra em 1,5% (todos os quintis, todas as idades); 1,1% (22 a 25). Leitura: sem contribuição preditiva detectável.
61. **Trabalho em casa (M).** Empregados com carteira no domicílio: 2,7% em P0 (Q5 5,9%; Q1 0,2%), P4 5,5% e 0,1%. V4022 só é perguntado a quem não trabalha no estabelecimento; ausência tratada como "não em casa". 65% das admissões do Q5 cobertas estão em ocupações com menos de 5% em casa. Estrato: −10,5% / −14,7%; controle com variação: −6,1% (n.s.) / −8,8% (p 0,067).
62. **Estoque da RAIS por porte (N).** RAIS de 2019 a 2025 (2023 a 2025 coletadas em 9/12/2026, depois de adaptar o coletor ao formato novo: separador vírgula e nomes com "- Código"; contagens e códigos de porte e tipo de vínculo conferidos contra 2022). Razão Q5/Q1 dos estoques celetistas em 31/12, em relação a 2021: 50+ empregados, 2019 +3,9%, 2022 −2,2%, 2023 −3,0%, 2024 −3,2%, 2025 −3,1% (22 a 25: +6,0%, −0,9%, −1,4%, −2,2%, −0,9%); 100+ 2025 −2,7%; 250+ 2025 −3,0%; até 49 2025 −6,7% (mais afetados pela quebra). Estoque 50+ de 2021 a 2025: Q1 +29,1%, Q5 +25,1%. Leitura: a divergência das admissões não se traduziu em divergência comparável no estoque dos estabelecimentos maiores.
63. **Adendo das revisões 9 e 10** (`docs/revisoes/revisao_9_10_adendo_interacao.md`), recebido depois da execução da emenda 3.8. Os quatro testes que ele propõe já estavam na emenda (mensal, salário mínimo, terceirização e retirada das maiores do Q1, estoque). Diferenças: a mordida do mínimo usa o salário médio de admissão por ocupação, e não a fração de admissões até 1,10 ou 1,25 mínimo (o painel guarda médias por célula); as cinco maiores ocupações do Q1 foram escolhidas pelo total de P0 e P4, e o critério só por P0 escolhe as mesmas cinco ocupações e as mesmas cinco famílias. Identidade do estimando ponderado (item 52): com efeitos fixos de ocupação, de grupo × período e pesos fixos, o PPML de y_ot/y_o,P0 reproduz exatamente, para cada grupo e período, a média dos fatores de crescimento ponderada pelos pesos; ocupações com zero em P0 saem, zeros em P4 entram.

## Execução da emenda 3.9 (9/12/2026)

Emenda versionada no commit `16f354c`, antes da análise. Etapa `minimo39` de `scripts/revisao9_v38.py`, com os microdados MOV e FOR do Novo CAGED de nov/2021 a out/2022 (22,5 milhões de admissões com salário).

64. **Mordida do mínimo (microdados).** Admissões até 1,10 mínimo: Q1 31,0%, Q5 35,5%; até 1,25: Q1 53,4%, Q5 51,2%. Controle por fração até 1,10: −13,4% (todas), −16,8% (22 a 25); até 1,25: −13,2%, −18,3%. Estrato com mordida acima de 50%: −15,7% (p 0,018) e −18,3%; até 50%: −10,8% (p 0,052) e −17,7%. Leitura: a divergência não desaparece no estrato de mordida alta nem com o controle; a valorização do mínimo não a explica. No estrato de mordida baixa, em todas as idades, o valor-p fica no limite. Substitui no artigo o item E da 3.8 (item 53, mantido aqui).

## Execução da emenda 3.10 (9/12/2026)

Emenda versionada no commit `58a56e9`, antes das análises, depois da décima primeira (Claude Opus 5.5, esforço médio) e da décima segunda (GPT 6.2) rodadas, cegas, com artigo, protocolo 3.9 e material suplementar. Script: `scripts/revisao11_v310.py`.

65. **Início (A).** A razão dos totais mensal reproduz o PPML da emenda 3.8 (diferença máxima 3e-15). Todas as idades, B − A: referência 2021 −0,050 [−0,121; −0,005]; 2023 −0,028 [−0,082; +0,004]; 2024 −0,040 [−0,094; −0,002]. Parcela anterior: 80%, 30%, 43%. Quebra: mai/2022, nov/2022, nov/2022. 22 a 25: −0,056, −0,038 (IC inclui zero), −0,044. Leitura: a regra não se cumpre (IC inclui zero na referência de 2023); o texto passa a "a série sugere".
66. **Quebra por porte (B).** Excesso absoluto médio de 2022 e 2023: até 49 2,7%; 50+ 6,1%; 250+ 7,0%. Premissa de menor efeito nos maiores não vale; o texto deixa de usá-la.
67. **Estoques (C).** CAGED (saldo acumulado) −11,8%; RAIS todos os portes −4,9%; RAIS 50+ −3,1%; PNAD formais +4,5%. Anualizado, RAIS 50+: −0,8% ao ano em 2021–2025 e −1,9% ao ano em 2019–2021 (pandemia).
68. **Reposição e expansão (D).** Todas: Q1 +18,2% = +22,5 (reposição) −4,3 (expansão); Q5 +2,4% = +11,4 −9,0; 70% da diferença é reposição. 22 a 25: Q1 +7,6% = +12,4 −4,7; Q5 −11,5% = −0,7 −10,8; 69%.
69. **Famílias (E).** Q1: faxineiros (5143) +32,3% e alimentadores de linha (7842) +29,6% somam 65% do aumento do grupo. Q5: auxiliares de escritório (4110) +5,6%; telemarketing (4223) −17,3%; analistas de sistemas (2124) −23,0%. 22 a 25: −9,4%, −33,5%, −21,2%.
70. **Texto (G).** Trabalho em casa lido pela regra da 3.2 (base pareada −12,6%; controle −6,1%); 35 a 40 anos lido pela 3.3 B (cinco maiores do Q5 nomeadas); "pela regra fixada" retirado do estoque (a 3.8 N não fixou regra); exposição observada declarada como não prevista no protocolo; relato da versão 1 conciliado no protocolo (erro de indexação).
71. **Respostas às perguntas do parecer 11.** Score bootstrap em 14 a 17 anos: o valor-p menor que o assintótico não foi diagnosticado; o procedimento impõe a hipótese nula e usa pesos de Webb por família, sem tratamento adicional da desigualdade de tamanho entre famílias. Fica como ponto em aberto. Validação cruzada só com Q1 e Q5: erro 20,3% maior ao acrescentar a nota (14,7% entre 22 e 25), sinal de sobreajuste; passou a constar do texto. Tabelas IX e XIII: mesma amostra (ocupações com τ e D, 85% dos vínculos com nota).

## Reenquadramento do texto (9/12/2026)

72. **Mudança de texto, sem análise nova.** Depois de todos os resultados, a introdução, o resumo, a discussão e as conclusões foram reescritos em torno da pergunta de origem do estudo. O README do primeiro commit (e3683e2, 8/12/2026) registra que o estudo parte da pergunta de Brynjolfsson, Chandar e Chen aplicada ao Brasil, em forma aberta (há sinais de que a IA generativa esteja afetando o emprego formal brasileiro, conforme a exposição? Em quais grupos?). A formulação do texto, se o padrão americano aparece no Brasil e com as características que apoiam a leitura dos autores, é posterior aos resultados. As três características vêm do próprio estudo americano (concentração nos jovens, controle por teletrabalho e medida de uso), e não foram escolhidas pelos resultados brasileiros; das três comparações, a idade e a medida do AEI estavam na versão 3.1, e o controle por teletrabalho entrou na emenda 3.2, depois dos primeiros resultados, e é exploratório. A tabela de comparação mostra também os pontos em que os dois países coincidem (canal entre os jovens). A pergunta pré-especificada na versão 3.1 ficou literal no método. Fontes conferidas na versão de agosto de 2026 do estudo americano, lida integralmente no texto principal (pp. 1 a 40): hipótese na Discussão (p. 31), preocupação pública citada na introdução (p. 2), dados ideais (p. 29), números da Tabela 1 (sem controle −0,179; teletrabalhabilidade −0,173; escolaridade −0,091), canal de contratação (Fato 4) e tendência anterior (seção 4.2). Para reduzir o corpo do artigo, cinco tabelas foram para o material suplementar (S1 a S5: tendência anterior trimestral, janela longa da RAIS, emenda 3.5, decis e modelo de ciclo), sem alteração de conteúdo.

## Ponto aberto do score bootstrap em 14 a 17 anos (9/12/2026)

73. **Diagnóstico, sem análise nova.** Refeita a conta da emenda 3.8 (`scripts/revisao13_diag_score.py`, saída `resultados_v31/revisao13_diagnostico_score_bootstrap.csv`). Em 14 a 17 anos, 95% da soma dos quadrados do escore está do lado positivo e o número efetivo de famílias no escore é 4,1; a família 4110 (auxiliares de escritório e assistentes administrativos, Q5) responde por 33% dela. Sem a 4110, a divergência cai de +22,9% para +9,8%, com p de 0,49; retirar outras famílias grandes quase não muda o resultado. Com quase todos os escores do mesmo sinal e poucas famílias efetivas, a troca aleatória de sinais dos pesos de Webb raramente reproduz o valor observado, e o valor-p do bootstrap fica pequeno demais. Em todas as faixas, o número efetivo de famílias no escore fica entre 2,6 e 5,0. Texto: a inversão de 14 a 17 anos deixou de ser descrita como significativa (resultados, conclusões, legenda da Tabela III e seção 8 do material suplementar), e a limitação de inferência passou a citar o número efetivo de famílias no escore. O ponto aberto do item 71 fica encerrado.

## 13ª revisão cega (9/12/2026)

74. **Correções de texto, sem análise nova.** Parecer da 13ª rodada (GPT 6.2 Sol, esforço médio) em `docs/revisoes/revisao_13_cega_gpt_6_2_sol_medio.md`; triagem pela regra de parada em `docs/revisoes/revisao_13_triagem.md`. Duas falhas de documentação confirmadas e declaradas: a média de P4 do IBC-Br usou onze meses (o dado de out/2026 não estava divulgado), e a medida de uso da Anthropic não é dividida pelo emprego, ao contrário da usada no estudo americano. Uma conta errada no texto corrigida (queda da razão de estoque da RAIS em 2020: cerca de 6,3%, e não 2,6%). Demais mudanças de redação listadas na triagem. O diagnóstico do escore por faixa (item 73) passou ao suplemento.

## Emenda 3.11 (9/12/2026)

75. **Uso da Anthropic por trabalhador.** Emenda registrada no commit e69a681, antes de rodar. Script `scripts/emenda311_uso_por_trabalhador.py`; emprego do OEWS de maio de 2024 em `data/raw/exposicao/bls_oews/` (o site do BLS recusou o download automático, e o arquivo foi baixado manualmente). A conferência refaz a medida da versão 3.1 e reproduz o resultado antigo ($-2,6\%$ entre 22 e 25 anos). Com a medida por trabalhador: $-16,2\%$ entre 22 e 25 anos (IC 95%: $-25,9\%$ a $-5,2\%$; p 0,005) e $-14,9\%$ em todas as idades (IC: $-23,5\%$ a $-5,4\%$). 37% dos vínculos do Q5 da OIT ficam no Q5 da nova medida; 27% dos vínculos do Q1 da OIT estão em ocupações sem uso registrado, fora dos quintis. Pela regra fixada, o texto passou a dizer que, com a medida do estudo americano, a divergência também aparece. Protocolo consolidado passou à versão 3.11 (`docs/metodologia/protocolo_v3_11.tex`), com a seção da emenda; suplemento com a seção 14.

## 14ª revisão cega (9/12/2026)

76. **Correções de texto, sem análise nova.** Parecer em `docs/revisoes/revisao_14_cega_gpt_6_2_sol_medio.md` (GPT 6.2 Sol, esforço médio); triagem em `docs/revisoes/revisao_14_triagem.md`. Nenhum número do artigo mudou; corrigidas a ordem dos limites de dois intervalos e várias formulações mais fortes que a evidência. O protocolo 3.11 registra agora, no estado da execução, o desvio de 14 a 17 anos e as trocas de correspondência não executadas.

## Traduções e preprint (10/12/2026)

77. **Versões em inglês, espanhol, alemão e francês.** Data de publicação fixada em 10/12/2026 e contato em willian.wistuba@gmail.com. As traduções (`artigo/i18n/<idioma>/p1.tex` a `p4.tex`) foram feitas com Claude Opus 5.5 a partir do texto em português já fechado, sem mudança de conteúdo; `artigo/i18n/montar.py` monta `artigo/IATB-01_<idioma>.tex` e gera as tabelas traduzidas (`artigo/tabelas_<idioma>/`) a partir das mesmas saídas de `artigo/tabelas/`, trocando só rótulos e separadores numéricos. Os números de cada versão foram conferidos contra a inglesa por script. Os cinco PDFs compilam sem caixas estouradas nem referências indefinidas. O envio ao Zenodo passa a ser como *preprint*, com o protocolo 3.11 e o material suplementar anexados (userscript 1.1.0).

78. **Publicação.** Preprint publicado no Zenodo em 10/12/2026: DOI 10.5281/zenodo.25044934 (conceito 10.5281/zenodo.25044933), tipo *preprint*, CC BY 4.0, sete arquivos (cinco idiomas, protocolo 3.11 e material suplementar). O MD5 de cada arquivo no Zenodo confere com o do commit ed5a4ba.
