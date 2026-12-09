# Plano de análise, versão 1 (substituída)

> **Substituído pela versão 3.1**, em `docs/metodologia/protocolo_v3_1.pdf` (fonte em `protocolo_v3_1.tex`; as versões 2 e 3 ficam ao lado): protocolo congelado após exploração inicial e antes da rodada definitiva, com o registro completo das versões 0, 1 e 2. O texto abaixo fica preservado como histórico.

Registrado em 8 de dezembro de 2026, antes de calcular qualquer comparação entre grupos de exposição. Mudanças posteriores ficam anotadas no fim, com data e motivo.

## Pergunta

Há sinais de que a IA generativa esteja afetando o emprego no Brasil, conforme a exposição de cada ocupação à IA? Se há, em quais grupos de trabalhadores?

Nenhum grupo é presumido como o mais afetado. Idade, sexo, escolaridade, região, setor, porte da empresa, aprendizagem e contrato intermitente são cortes com o mesmo peso.

## Marco temporal

* Lançamento do ChatGPT: 30/11/2022. Período de referência: **novembro de 2022** para séries mensais (índice = 1), **31/12/2022** para estoques anuais e **4º trimestre de 2022** para a PNAD.
* Janela pré-tratamento para checar tendências anteriores: jan/2021 a nov/2022 (2020 fica fora por causa da pandemia, salvo nos gráficos descritivos).
* Janela pós: dez/2022 até o último mês disponível (out/2026 no CAGED; RAIS até o último ano publicado; PNAD até o 3º trimestre de 2026).

## Exposição

* **Medida principal:** índice da OIT 2025 (média por ISCO-08), levado à CBO 2002 pela tábua oficial do MTE e pela ponte de Ganzeboom e Treiman.
* **Alternativas (robustez):** Eloundou et al. β (GPT-4) e uso no Anthropic Economic Index.
* **Automação x complementação (Fato 5):** entre ocupações com uso acima da mediana no Anthropic Economic Index, separar pelo tercil superior da parcela de automação e pelo tercil superior da parcela de complementação.
* **Quintis:** calculados sobre as ocupações CBO, ponderados pelo emprego formal em 31/12/2022 (RAIS), de modo que cada quintil reúna cerca de 20% dos vínculos. Ocupações sem medida ficam fora e seu peso no emprego é informado.
* PNAD: mesmo índice por ISCO-08, a partir do código COD; quintis ponderados pelos ocupados do 4º trimestre de 2022.

## Faixas etárias

14-17, 18-21, 22-25, 26-30, 31-34, 35-40, 41-49, 50 ou mais. As faixas de 22 a 50+ seguem o paper de Stanford; 14-17 e 18-21 entram porque, no Brasil, a entrada no emprego formal começa antes (aprendizagem e ensino médio).

## Resultados medidos

1. **Estoque formal anual (RAIS):** vínculos ativos em 31/12, por CBO e faixa etária.
2. **Fluxos mensais (Novo CAGED):** admissões e desligamentos por CBO e idade, pela competência da movimentação (MOV + FOR − EXC). Para tirar a sazonalidade, somas móveis de 12 meses.
3. **Taxas:** admissões e desligamentos divididos pelo estoque RAIS de 31/12 do ano anterior, na mesma célula.
4. **PNAD Contínua:** ocupados (total, com carteira ou estatutário, informal e conta própria), taxa de ocupação na população da faixa e rendimento habitual real.
5. **Salário de admissão real (CAGED):** mediana por célula, deflacionada pelo IPCA.

## Modelo

Para cada faixa etária `a`, Poisson com efeitos fixos (PPML), como no paper:

`E[y_{o,t}] = exp( α_o + γ_t + Σ_{q=2..5} Σ_{t≠ref} β_{q,t} · 1{quintil(o)=q} · 1{t} )`

* `y`: estoque, admissões ou desligamentos da ocupação `o` no período `t`;
* `α_o`: efeito fixo de ocupação; `γ_t`: efeito fixo de período;
* `β_{q,t}`: diferença logarítmica do quintil `q` em relação ao quintil 1, no período `t`, relativa ao período de referência;
* erros-padrão agrupados por família ocupacional da CBO (4 dígitos).

Variante com setor: efeitos fixos `seção CNAE × período` no painel de cortes, para absorver choques setoriais (substitui, de forma parcial, os efeitos fixos de empresa do paper, que exigem a RAIS identificada).

## Inferência

* Intervalos de **95%** em toda estimativa publicada.
* Teste principal: média de `β_{5,t}` nos 12 últimos meses disponíveis, por faixa etária. Correção de **Holm** sobre as 8 faixas.
* Pré-tendências: teste conjunto de `β_{q,t} = 0` na janela pré, por faixa; se rejeitado, o resultado vem com essa ressalva no texto.
* Cortes (sexo, instrução, região, setor, porte, aprendiz, intermitente): Holm dentro de cada dimensão.

## Robustez

1. Medidas alternativas de exposição.
2. Excluir ocupações de TI (CBO 2124, 2123, 3171, 3172) e a seção J da CNAE.
3. Excluir aprendizes e contratos intermitentes.
4. Controlar a escolaridade (efeitos fixos instrução × período).
5. Repetir com a PNAD, incluindo os informais.
6. Retirar as ocupações cuja correspondência com a ISCO-08 só chega a um grupo agregado.

## Critério para afirmar efeito

Só se afirma divergência quando o intervalo de 95% do teste principal exclui zero depois da correção de Holm **e** a janela pré não mostra tendência no mesmo sentido. Fora disso, o texto descreve o padrão como compatível com ausência de efeito, ou como inconclusivo, sem forçar interpretação. Resultados nulos também são publicados.

## Registro de alterações

* **8/12/2026, antes de qualquer resultado definitivo.** Os modelos trimestrais com efeitos fixos de ocupação × trimestre do ano deixavam os coeficientes de quintil × período sem identificação completa (parte deles caía por colinearidade), e a base num 4º trimestre misturava sazonalidade com tendência. Passamos a usar **períodos de 12 meses, de novembro a outubro** (Pm1 = nov/2020 a out/2021; P0 = nov/2021 a out/2022, base; P1 a P4, este de nov/2025 a out/2026), e na PNAD períodos de quatro trimestres do 4º ao 3º (P0 = 2021T4 a 2022T3). O teste principal passa a ser o coeficiente do quintil 5 em P4; o de pré-tendência, o coeficiente em Pm1. As séries mensais descritivas continuam com índice nov/2022 = 1.
