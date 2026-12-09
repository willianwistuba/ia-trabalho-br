# Parecer de avaliação científica — Economia do Trabalho

**Modelo utilizado:** GPT-6.2 (OpenAI)  
**Data:** 9 de dezembro de 2026  
**Modalidade:** revisão independente por pares, baseada nos documentos fornecidos  
**Manuscrito:** *Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026*  
**Protocolo conferido:** *Protocolo de análise, versão 3.7*  
**Recomendação editorial:** **Revisões substanciais (major revision)**

## 1. Avaliação geral

O artigo investiga se as admissões formais em ocupações potencialmente mais expostas à inteligência artificial generativa evoluíram diferentemente das menos expostas após novembro de 2022. Entre os períodos de referência, as admissões cresceram 18,2% no Q1 e 2,4% no Q5, divergência relativa de −13,4%. Entre trabalhadores de 22 a 25 anos, as admissões do Q5 diminuíram 11,5% em termos absolutos.

O principal interesse científico não está apenas na divergência: o artigo mostra que a exposição à IA está fortemente associada a características anteriores à tecnologia, especialmente digitalização e teletrabalhabilidade. Isso constitui contribuição metodológica, mas também uma dificuldade de identificação. O estudo é expressamente descritivo e não deve ser cobrado por não produzir uma estimativa causal que não prometeu.

São méritos a distinção entre fluxos e estoques, o uso de Novo CAGED, RAIS e PNAD Contínua, a documentação das alterações do protocolo e o reconhecimento de que emendas posteriores são exploratórias.

## 2. Afirmações que excedem o que os dados sustentam

### 2.1. Exposição à IA não acrescentaria informação além da digitalização

**Local:** Discussão, p. 9; Tabela XIII, p. 10. **Gravidade:** alta.

> “A classificação por exposição à IA não acrescentou, nestes dados, informação além dessas características já conhecidas das ocupações.”

O coeficiente agregado passa de −12,8% sem controles para −6,8% com digitalização, −1,0% com teletrabalho e +2,6% com ambos. O intervalo no modelo conjunto (−17,6% a +27,6%) não demonstra equivalência nem ausência de associação economicamente relevante. A correlação de postos de 0,87 entre exposição e uso de computador ainda produz colinearidade.

**Revisão:** dizer que a associação residual é imprecisa e não estatisticamente distinguível de zero. Testar contribuição preditiva incremental fora da amostra.

### 2.2. Ocupações comparáveis não teriam admissões menores

**Local:** Seção IV.N, p. 9; Conclusões, p. 11. **Gravidade:** alta.

> “Entre ocupações comparáveis nesse aspecto, as mais expostas não tiveram admissões menores.”

A estimativa de +3,5% por 0,1 ponto de exposição dentro de faixas de teletrabalhabilidade tem IC de −1,2% a +8,3%. O intervalo permite associação negativa. Além disso, a associação marginal não é o mesmo estimando que o contraste Q5–Q1.

**Revisão:** limitar a conclusão à ausência de associação negativa estatisticamente detectável nessa especificação.

### 2.3. Ciclo econômico explicaria 10% a 35% da divergência

**Local:** Resumo; Seção IV.O, pp. 9–10; Tabela XV. **Gravidade:** alta.

> “Um modelo da sensibilidade das ocupações ao ciclo econômico calibrado antes de 2022 [...] explica de 10% a 35% dela.”

Outras especificações reproduzem de 65% a 70%, e modelos anteriores à pandemia com tendência podem prever sinal oposto. A fração reproduzida por uma previsão não é uma decomposição causal.

**Revisão:** usar “reproduz quantitativamente” e apresentar intervalos de previsão e erros históricos fora da amostra.

### 2.4. Canal de crédito

**Local:** Seção IV.N, p. 9; Conclusões, p. 12. **Gravidade:** moderada.

> “A divergência não aumenta com a dependência de crédito.”

A interação é +0,026 (erro-padrão 0,031; p = 0,40) em classificação de 12 atividades. O indicador setorial não captura todos os canais de juros e demanda.

**Revisão:** restringir a conclusão à medida específica de dependência de crédito utilizada.

### 2.5. Ausência de dose–resposta

**Local:** Seção IV.N, p. 8; Tabelas XIII e XIV. **Gravidade:** moderada.

> “Não há relação de dose e resposta.”

Não há monotonicidade clara entre decis, mas entre 22 e 25 anos a especificação contínua apresenta −2,7% por 0,1 ponto (IC −4,9% a −0,4%; p = 0,019).

**Revisão:** distinguir linearidade média, monotonicidade e concentração nos extremos. Estimar splines com bandas simultâneas.

### 2.6. Menor mobilidade ocupacional

**Local:** Seção IV.D, p. 5; Seção IV.N, p. 9. **Gravidade:** alta.

> “O conjunto é compatível com menor mobilidade nas ocupações expostas: menos entradas e menos saídas voluntárias.”

O próprio artigo indica que, com estoque atualizado pelo saldo acumulado do CAGED, a taxa de admissão cai nos dois grupos e a razão praticamente não muda. Parte da divergência das contagens pode decorrer da expansão desigual do estoque, e não de menor intensidade de contratação.

**Revisão:** colocar no centro da apresentação admissões absolutas, admissões/estoque, desligamentos/estoque e crescimento líquido do estoque, explicitando as limitações do denominador estimado.

### 2.7. Divergência maior entre jovens

**Local:** Seção IV.C, p. 4. **Gravidade:** moderada.

> “Não mostra uma divergência maior entre os mais jovens.”

Entre 22 e 25 anos, a diferença adicional é −3,0% (IC −11,7% a +6,6%), sem excluir diferença negativa superior a 10%. Entre 26 e 30 anos, a equivalência tem p ajustado de 0,047, perto do limiar.

**Revisão:** preservar a distinção entre ausência de evidência e demonstração de equivalência.

## 3. Explicações alternativas não suficientemente testadas

### A. Mudança na demanda pelos serviços produzidos — alta prioridade

Autoatendimento digital, comércio eletrônico e aplicativos podem reduzir contratações em funções administrativas independentemente da IA generativa. **Teste:** CAGED por CBO e CNAE, combinado à Pesquisa Mensal de Serviços (IBGE) e indicadores setoriais de produção; comparar ocupações dentro de atividades com demanda semelhante. Se a divergência se concentrar em atividades com retração relativa de demanda, essa hipótese ganha força.

### B. Automação digital anterior à IA generativa — alta prioridade

ERP, atendimento automatizado convencional, digitalização documental e bancos digitais já modificavam tarefas administrativas. **Teste:** índice de automação convencional baseado em tarefas anteriores a 2022, com fontes auxiliares TIC Empresas/Cetic.br e PINTEC/IBGE quando disponíveis. Comparar poder preditivo incremental dos índices convencional e de IA generativa.

### C. Reorganização do teletrabalho — alta prioridade

Possibilidade técnica de teletrabalho não equivale a teletrabalho efetivo. **Teste:** suplemento de teletrabalho da PNAD Contínua de 2022 e outras estatísticas brasileiras, construindo medida de adoção efetiva prévia à difusão da IA generativa; estimar a divergência controlando separadamente possibilidade e adoção.

### D. Substituição CLT por pessoa jurídica — alta prioridade

O artigo já usa a PNAD para investigar conta própria com CNPJ, mas o agregado não identifica substituição nas mesmas ocupações. **Teste:** painéis por ocupação, região e período combinando CAGED e PNAD, distinguindo empregados com carteira, sem carteira e conta própria com CNPJ; estatísticas de MEI e Simples por CNAE podem servir como triangulação, sem equiparar CNAE a ocupação.

### E. Composição educacional e oferta de trabalho — prioridade média

Mudanças de escolaridade e de ingresso dos jovens no mercado podem alterar contagens. **Teste:** CAGED, PNAD e Censo da Educação Superior/INEP para padronizar admissões pela população potencialmente elegível, idade e escolaridade.

### F. Concentração empresarial, terceirização e serviços compartilhados — prioridade média

Centralização e terceirização administrativa podem reduzir admissões diretas sem eliminar tarefas. **Teste:** CAGED por porte, setor e região e RAIS pré-quebra para concentração por estabelecimento; observar as limitações dos microdados públicos recentes para seguir empresas.

**Princípio de desenho:** formular previsões discriminantes de cada mecanismo, em vez de apenas adicionar controles altamente correlacionados.

## 4. Problemas de método e inferência

### 4.1. Concentração em poucas famílias

**Local:** Seção IV.O, p. 9; emenda 3.7. **Gravidade:** alta.

Cinco famílias da CBO concentram 53% das admissões de Q1 e Q5; o número efetivo de famílias é 13,6, apesar das 560 famílias nominais. O bootstrap por famílias (9.999 réplicas; IC aproximado −22,4% a −3,5%) apoia o contraste agregado, mas não mostra que o padrão seja disseminado. **Exigir:** decomposição por famílias e participação acumulada no contraste (25%, 50%, 75%); apresentar análise com pesos semelhantes por família como estimando complementar.

### 4.2. Falta de suporte comum

**Local:** Seção IV.J, pp. 6–7. **Gravidade:** muito alta.

> “99,6% dos vínculos do Q5 estão em ocupações com τo ≥ 0,5, e nenhum do Q1.”

Quase não há comparabilidade entre extremos em teletrabalhabilidade. Adicionar controles pode produzir extrapolação, não identificação. **Exigir:** distribuição conjunta de exposição, digitalização e teletrabalhabilidade; tamanho da região de sobreposição; associações locais e pares ocupacionais comparáveis.

### 4.3. Ano-base e recuperação pós-pandemia

**Local:** Seção II.D, p. 2; IV.L, pp. 7–8. **Gravidade:** alta.

P0 (novembro de 2021 a outubro de 2022) antecede o ChatGPT, mas inclui recuperação pós-pandemia e alterações administrativas. Os modelos históricos têm erros de previsão comparáveis à divergência observada. **Exigir:** placebos históricos com janelas equivalentes na RAIS e distribuição de falsos contrastes antes da IA generativa.

### 4.4. Exposição de 2025 aplicada retrospectivamente

**Local:** Seção II.B, p. 2. **Gravidade:** moderada.

O índice da OIT de 2025 é aplicado a ocupações de 2021–2026. Isso é defensável para exposição potencial, mas pressupõe estabilidade das tarefas e pode incorporar conhecimento posterior. **Revisão:** discutir a hipótese e comparar com classificações anteriores a 2022.

### 4.5. Incerteza da correspondência CBO–ISCO

**Local:** Seção II.C, p. 2; IV.O, p. 9. **Gravidade:** moderada.

A cobertura de 99,50% não implica precisão homogênea: 77% das admissões do Q5 têm correspondência exata, contra 96% do Q1. O protocolo já prevê alternativas e amostras de correspondência exata. **Extensão:** simulação probabilística das correspondências ambíguas para quantificar incerteza de classificação.

### 4.6. Interpretação dos intervalos no registro administrativo

**Local:** Seção III.A, p. 2. **Gravidade:** moderada.

O CAGED é quase censitário; intervalos representam hipótese sobre trajetórias e choques entre famílias, não erro amostral convencional. Dependência entre famílias por setor, região e macroeconomia permanece possível. **Revisão:** definir população-alvo da inferência e distinguir incerteza estatística de incerteza de especificação.

### 4.7. Salários medianos de admissão

**Local:** Seção IV.F, p. 5. **Gravidade:** moderada.

Mudanças nos salários medianos dos admitidos podem refletir composição de trabalhadores, empresas e ocupações, não resposta salarial individual à IA. **Revisão:** decompor por ocupação, escolaridade, idade e região e restringir a interpretação aos novos vínculos.

## 5. Conferência documental com o protocolo v3.7

| Elemento | Situação | Avaliação |
|---|---|---|
| Pergunta e desfecho principal | Protocolo 3.1 | Conforme |
| Q1 vs. Q5, P0 vs. P4 | Protocolo 3.1 | Conforme |
| Oito idades e Holm | Correção posterior documentada | Desvio registrado |
| Comparação dentro do setor | Protocolo 3.1 | Conforme |
| Teste direto entre idades | Protocolo 3.1 | Conforme |
| Gradiente e teletrabalho | Emenda 3.2 | Exploratório |
| RAIS histórica e alternativas | Emendas 3.3 e 3.4 | Exploratório |
| Digitalização, suporte comum e decomposições | Emenda 3.5 | Exploratório |
| Crédito e juros | Emenda 3.6 | Exploratório |
| Ciclo e bootstrap concentrado | Emenda 3.7 | Exploratório |

O protocolo afirma:

> “Só a versão 3.1 é pré-especificada em relação à rodada definitiva, e ela própria foi congelada depois de uma exploração inicial.”

Essa transparência é meritória, mas impede equiparar o congelamento a um pré-registro anterior ao primeiro contato com os dados. Holm controla multiplicidade nas famílias definidas, não toda a seleção adaptativa de perguntas. O artigo documenta três desvios de execução: família de testes de Holm, exclusões posteriores nas estatísticas de salários e abrangência das correspondências alternativas. A conferência aqui é **documental**: não houve reexecução dos scripts, verificação independente dos commits ou replicação dos microdados.

## 6. Prioridades de revisão

| Prioridade | Exigência |
|---|---|
| Essencial | Recalibrar conclusões sobre ausência de associação após controles |
| Essencial | Dar centralidade às taxas de admissão com estoque atualizado |
| Essencial | Diagnosticar e explicitar suporte comum |
| Essencial | Quantificar concentração por famílias |
| Essencial | Separar resultados pré-especificados e exploratórios |
| Muito desejável | Placebos históricos com RAIS |
| Muito desejável | Comparar IA com automação digital convencional |
| Desejável | Refinar substituição CLT–CNPJ |
| Desejável | Testar não linearidades da exposição |

## 7. Recomendação editorial

**Decisão: revisões substanciais (*major revision*), com nova avaliação por pares.**

| Dimensão | Nota qualitativa (0–10) |
|---|---:|
| Relevância da pergunta | 9 |
| Qualidade e diversidade dos dados | 8 |
| Transparência metodológica | 9 |
| Qualidade da análise descritiva | 8 |
| Identificação dos mecanismos | 5 |
| Calibração das conclusões | 7 |
| Contribuição potencial | 8 |

Essas notas são avaliações qualitativas, não uma rubrica oficial de revista.

A contribuição descritiva é documentar a divergência das admissões entre extremos de exposição. A contribuição metodológica potencialmente mais original é demonstrar que índices de IA podem funcionar também como indicadores de digitalização e trabalho de escritório anteriores à tecnologia. Contudo, a correlação elevada não prova redundância: são necessários testes incrementais independentes.

O maior problema ainda não resolvido é a combinação de (i) divergência expressiva nas contagens; (ii) pouca mudança na razão das taxas de admissão quando se atualiza o estoque; e (iii) falta de sobreposição em teletrabalhabilidade entre Q1 e Q5. O artigo pode estar documentando principalmente expansão desigual do emprego de escritório e presencial, e não alteração específica da propensão a contratar trabalhadores expostos à IA.

## 8. Parecer conclusivo aos editores

O manuscrito apresenta investigação relevante sobre as admissões formais brasileiras entre 2022 e 2026, com registros administrativos extensos e classificação de exposição potencial à IA generativa. A análise distingue associação de causalidade e documenta cuidadosamente protocolo, alterações e limitações.

A divergência entre extremos é convincente como descrição das contagens agregadas. Sua interpretação econômica, entretanto, é limitada pela concentração ocupacional, pela ausência de suporte comum em teletrabalhabilidade e pela sensibilidade ao uso de taxas em vez de contagens absolutas.

Os testes de explicações alternativas avançam a discussão, mas não excluem suficientemente reorganização pós-pandemia, automação convencional, mudanças de demanda e transformação contratual. Os modelos de ciclo apresentam capacidade histórica limitada; a atenuação após controles correlacionados não demonstra ausência de associação residual economicamente relevante.

Recomendo revisões substanciais concentradas na interpretação dos estimandos, suporte comum, distinção entre expansão do emprego e intensidade de contratação e falsificações históricas. Não exijo identificação causal de um estudo que se apresenta como descritivo. Exijo que as conclusões permaneçam proporcionais ao desenho.

**Decisão recomendada: major revision.**

---

**Escopo e limitações deste parecer:** revisão científica e confronto documental com o protocolo v3.7, sem replicação computacional independente. Os testes sugeridos com fontes públicas dependem da disponibilidade e granularidade dos dados. Parecer produzido com auxílio do modelo **GPT-6.2 (OpenAI)**.
