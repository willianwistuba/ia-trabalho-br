# Emenda 3.5 ao protocolo (respostas à sétima rodada de revisão)

Data: 9/12/2026. Versionada **antes** das análises descritas aqui. A sétima rodada foi uma leitura cega (conversa nova, só com o artigo e o protocolo 3.4), guardada em `docs/revisoes/revisao_7_cega_independente.md`. Ela recomendou revisão substancial.

**Estatuto.** Todas as análises das emendas 3.2 a 3.5 são **exploratórias**: foram definidas depois de conhecidos os resultados da rodada definitiva. Registrar a especificação antes de rodar evita a escolha de resultados, mas não as torna confirmatórias. Confirmatório é só o que consta da versão 3.1, e mesmo ela foi congelada depois de uma exploração inicial dos dados. O artigo passa a dizer isso.

## 1. Mudanças de texto (sem análise nova)

Reformular a contribuição (trajetórias segundo exposição potencial, não efeito da IA); tratar a falta de suporte comum com o teletrabalho como limitação estrutural e central; moderar as frases sobre tendência anterior, composição setorial, CNPJ, rotatividade, jovens e automação; separar exploração inicial, congelamento, rodada definitiva e emendas; declarar a fonte de aleatoriedade da inferência e a margem de equivalência em logaritmo (ln 0,9 e ln 1,1); quadro de estimandos por fonte.

## 2. Análises novas (exploratórias)

**A. Nota contínua e decis.** (i) Dez grupos de mesma massa de vínculos de 2021 (blocos de notas iguais), coeficiente de cada decil contra o primeiro em P4. (ii) Nota contínua: nota × período, coeficiente por 0,1 de nota. Todas as idades e 22 a 25 anos. Descritivo: mostra onde a divergência se concentra e se depende do corte entre Q4 e Q5.

**B. Digitalização anterior à IA generativa.** Índice $D_o$: importância da atividade "Interacting With Computers" (O*NET 25.0, agosto de 2020, escala de importância de 1 a 5, reescalada para 0 a 1), levado à CBO pela mesma cadeia SOC 2010 → ISCO-08 → CBO. Modelos, na mesma amostra: sem controle; com $D_o$ × período; com $\tau_o$ × período; com os dois. **Leitura:** a mesma regra do teletrabalho (perda de significância e queda de pelo menos metade = parte relevante da divergência acompanha a digitalização prévia). Diagnóstico: correlações de postos ponderadas entre nota da OIT, $\tau_o$ e $D_o$. Se as três forem fortemente colineares, a conclusão é que o desenho não as separa.

**C. Suporte comum como novo estimando.** Nota contínua da OIT × período com efeitos fixos de faixa de $\tau_o$ × período (cinco faixas: 0; (0; 0,25]; (0,25; 0,5]; (0,5; 0,75]; (0,75; 1]; sensibilidade com três). Publicar ocupações, famílias e vínculos por faixa, e a amplitude da nota dentro de cada uma. O estimando deixa de ser Q5 contra Q1: é a associação entre nota e admissões entre ocupações de teletrabalhabilidade semelhante.

**D. Decomposição contábil.** (i) Contribuição de cada ocupação ao crescimento do seu quintil. (ii) Decomposição simétrica da diferença de crescimento entre Q5 e Q1 em parte "dentro das células" e parte "composição", por seção da CNAE, região e escolaridade. É contábil, não causal.

**E. Células finas.** Q1 e Q5, P0 e P4; unidade ocupação × divisão da CNAE × UF; efeitos fixos da unidade e de divisão × UF × período. Todas as idades e 22 a 25 anos.

**F. Taxas com estoque contemporâneo.** Estoque de cada ocupação = vínculos celetistas em 31/12/2021 (RAIS) + saldo acumulado do Novo CAGED até o mês central do período. Taxas de admissão e de desligamento e rotatividade (mínimo entre as duas) por quintil, P0 e P4, todas as idades. Descritivo.

**G. Previsão fora da amostra na RAIS.** Série de ln(A5/A1) por bloco. Tendência linear ajustada em R15 a R17 prevendo R18 e R19, e em R15 a R18 prevendo R19; erros de previsão. Modelo cíclico: variação de ln(A5/A1) contra a variação do logaritmo das admissões totais, entre blocos consecutivos de R15 a R21; previsão da variação de P0 a P4 dada a variação total observada. Poucos pontos: descritivo.

**H. Correspondência por camada.** Participação das admissões de P0 e P4, por quintil, em cada camada da correspondência CBO–ISCO.

**I. Concentração dos agrupamentos.** Parcela das admissões de Q1 e Q5 nas maiores famílias e número efetivo de famílias.

## 3. Não executado, com motivo

- **Crédito como canal:** exige medida setorial prévia de dependência de crédito e sua correspondência à CNAE; não há fonte já coletada. Trabalho futuro.
- **Início de carreira por experiência (em vez de idade):** no Novo CAGED o tipo de admissão vem quase todo como ignorado; a RAIS tem tempo de emprego e primeiro emprego, mas a quebra de 2022 impede o uso em P4.
- **Transições no painel da PNAD, bootstrap "wild", simulação ampla de correspondências e auditoria externa dos commits:** trabalho futuro ou de terceiros.
