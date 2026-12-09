# Parecer científico independente

**Área:** Economia do Trabalho  
**Manuscrito:** *Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026*  
**Documentos examinados:** artigo de pesquisa (9 de dezembro de 2026, 12 páginas) e *Protocolo de análise*, versão 3.6 (18 páginas).  
**Modelo utilizado na análise:** **OpenAI GPT-6.2** (ChatGPT; avaliação realizada nesta conversa).  
**Natureza:** parecer metodológico independente, baseado na leitura dos documentos; sem reexecução do código ou auditoria dos microdados.

## Recomendação editorial: revisões substanciais (*major revision*)

O artigo documenta uma divergência nas admissões formais brasileiras entre grupos ocupacionais classificados por exposição potencial à IA generativa. Utiliza bases administrativas de ampla cobertura, explicita as regras de construção dos grupos e realiza verificações de robustez. Entretanto, a dificuldade central é a interpretação econômica: exposição à IA está fortemente associada a características anteriores à difusão da tecnologia, particularmente uso de computadores e teletrabalhabilidade. O próprio artigo informa correlação de 0,87 com uso anterior de computadores e redução da divergência quando essas características são consideradas.

A validade descritiva é predominantemente favorável, condicionada à replicação. A validade inferencial exige testes adicionais. A atribuição específica à IA permanece não identificada.

## 1. Afirmações além do que os dados sustentam

### 1.1. Marco do ChatGPT e trabalhadores jovens

**Trecho (Introdução, p. 1):** “onde um efeito sobre os mais jovens deveria aparecer primeiro.”

A frase pressupõe um mecanismo que não é necessário: a IA também pode afetar trabalhadores experientes, funções intermediárias ou a composição das tarefas. O lançamento do ChatGPT não equivale à adoção efetiva nas empresas. **Revisão:** apresentar como hipótese motivadora e distinguir disponibilidade, adoção e intensidade de uso.

### 1.2. Divergência descritiva não é efeito específico da IA

**Trecho (Resumo, p. 1):** “as admissões cresceram 18,2% no quintil menos exposto e 2,4% no mais exposto”.

A divergência relativa de −13,4% é aritmeticamente coerente, mas também pode representar diferenças entre ocupações intensivas em computadores e ocupações operacionais, ou entre ocupações teletrabalháveis e presenciais. **Revisão:** tratar atribuição à IA como hipótese não identificada.

### 1.3. Robustez entre medidas de exposição

**Trecho (Resultados, IV.I, p. 6):** “robusto às medidas de potencial de exposição, mas não à de uso observado.”

Entre 22–25 anos, os contrastes são OIT −17,8%, Eloundou −14,3%, gradientes OIT −15,1%, exposição observada AEI −21,2% e uso observado AEI −2,6%. A diferença é substantiva. **Teste:** matriz de transição dos quintis, composição dos vínculos reclassificados e comparação com amostra ocupacional idêntica.

### 1.4. Teletrabalho como explicação

**Trecho (Resultados, IV.J, p. 6):** “parte relevante da divergência acompanha o teletrabalho”.

Na mesma amostra, o contraste agregado passa de −12,8% para −1,0% ao controlar teletrabalhabilidade; entre 22–25 anos, de −18,3% para −8,2%. Atenuação do coeficiente não demonstra mecanismo causal; pode refletir confundimento ou colinearidade. **Teste:** documentar variação residual, suporte comum e precisão condicional.

### 1.5. Pessoa jurídica e substituição contratual

**Trecho (Resultados, IV.E, p. 5):** “compatível com a substituição de parte da contratação com carteira por contratação de pessoa jurídica”.

O crescimento relativo de 17,1% de conta própria e empregadores com CNPJ no Q5 não identifica substituição de contratos CLT. Formalização, empreendedorismo e mudanças tributárias também explicam o padrão. **Revisão:** falar em mudança da composição ocupacional e tratar pejotização como hipótese.

### 1.6. Desligamentos e mobilidade

**Trecho (Resultados, IV.D, p. 4):** “O conjunto é compatível com menor mobilidade nas ocupações expostas”.

Menos desligamentos a pedido podem decorrer de mudança no estoque de vínculos e na composição dos trabalhadores, sem redução da propensão individual a sair. **Teste:** taxas de desligamento com denominadores contemporâneos e separação entre composição e propensão.

### 1.7. Tendência anterior

**Trecho (Resultados, IV.M, p. 8):** “uma tendência linear de 2015 a 2019 não explica a divergência.”

Isso vale para a extrapolação linear especificada, não para todas as dinâmicas históricas. Quedas relativas de Q5 em crises anteriores sugerem sensibilidade cíclica diferencial. **Revisão:** tratar a hipótese como explicação concorrente central.

## 2. Explicações alternativas e testes com dados públicos brasileiros

| Hipótese | O que ainda falta | Dados e teste sugeridos | Prioridade |
|---|---|---|---|
| Sensibilidade cíclica diferencial | Modelo histórico de ciclo | RAIS 2014–2021, CAGED, PIB trimestral, PIM e PMS do IBGE; estimar sensibilidade pré-2022 e validar previsões fora da amostra | Alta |
| Reorganização pós-pandemia do escritório | Adoção efetiva de teletrabalho | Suplementos de teletrabalho da PNAD, quando disponíveis; comparar intensidade observada e exposição | Alta |
| Composição da demanda setorial | Decomposição econômica detalhada | CAGED por divisão CNAE, UF e porte; decompor mudança dentro/entre atividades | Alta |
| Rotatividade versus demanda líquida | Denominadores contemporâneos | CAGED, RAIS e PNAD; taxas de admissão, desligamento, reposição e variação de estoque | Alta |
| Digitalização anterior à IA | Separação de mecanismos | Indicadores de uso de computador e automação; estimativas condicionais com suporte comum | Alta |
| Pejotização e formalização | Transições e contrafactual | PNAD com CNPJ, Mapa de Empresas e dados públicos da Receita; triangulação por atividade e região | Média |
| Oferta de trabalhadores qualificados | Dinâmica da oferta | PNAD e Censo da Educação Superior/Inep por formação, idade e região | Média |
| Juros e crédito | Sensibilidade dinâmica | Banco Central e IBGE; estimar sensibilidade histórica ao aperto monetário | Média |
| Reorganização/codificação ocupacional | Mudanças de tarefas e composição | CAGED por CBO, CNAE, UF e porte; matrizes de composição e concentração | Média |

### 2.1. Teste prioritário: ciclo econômico

Estimar, com dados anteriores a 2022, a sensibilidade das admissões de cada ocupação a choques de atividade econômica. Uma especificação possível é:

\[
\log E[A_{ot}]=\alpha_o+\gamma_t+\theta(E_o\times C_t)+\beta(E_o\times Pós_t).
\]

Aqui, \(E_o\) é a exposição ocupacional e \(C_t\) representa o ciclo. O teste relevante é saber quanto da divergência pós-2022 um modelo calibrado antes da difusão da IA conseguiria prever. O coeficiente pós-2022 continuaria associativo, não causal.

### 2.2. Teste prioritário: teletrabalho observado

A possibilidade técnica de teletrabalho não é a sua utilização efetiva. Construir indicadores observados por ocupação e comparar as trajetórias dentro de suporte comum de teletrabalhabilidade, digitalização, setor e qualificação.

### 2.3. Teste prioritário: fluxos versus estoques

Decompor admissões em reposição de desligamentos e crescimento líquido do emprego, usando estoques contemporâneos com ressalvas sobre diferenças de cobertura das bases. Isso ajuda a distinguir menor rotatividade de menor demanda líquida.

### 2.4. Crédito e juros: teste existente não é definitivo

A emenda 3.6 testa dependência de crédito em 12 atividades. A interação relatada (+0,026 por desvio-padrão; EP 0,031; p = 0,40) não sustenta a hipótese simples, mas não descarta efeitos heterogêneos de juros por porte, endividamento ou capital de giro. Estimar sensibilidades históricas seria mais informativo.

## 3. Problemas de método e inferência

### 3.1. Concentração de famílias ocupacionais — problema maior

**Trecho (Resultados, IV.N, p. 9):** “cinco famílias da CBO respondem por 53%”.

Embora os erros sejam agrupados em 560 famílias, o artigo informa número efetivo de apenas 13,6 famílias. Isso ameaça a confiabilidade da aproximação assintótica. **Exigir:** bootstrap adequado a agrupamentos influentes, exclusão de uma família inteira por vez, contribuições à estimativa e à variância e comparação de intervalos e decisões.

### 3.2. PPML nacional e identificação

**Trecho (Método, III.A, p. 2):** “O modelo nacional, portanto, não ajusta nada”.

O modelo reproduz a razão dos totais de admissões, dadas as condições declaradas. Efeitos fixos não eliminam choques ocupacionais variáveis no tempo. Apresentar a razão como estimativa descritiva primária; reservar a expressão “ajustada” às especificações com controles adicionais.

### 3.3. Falta de suporte comum

O artigo informa que 99,6% dos vínculos Q5 estão em ocupações com teletrabalhabilidade ≥0,5, e nenhum vínculo Q1 está nesse grupo. Assim, os extremos são estruturalmente diferentes. A análise contínua por faixas da emenda 3.5 muda o estimando. É necessário mostrar suporte comum multidimensional e a variação residual efetivamente disponível.

### 3.4. Ausência de dose–resposta

**Trecho (Resultados, IV.N, p. 8):** “Não há relação de dose e resposta.”

O Q4 tem contraste positivo e Q5 negativo. Isso não refuta um efeito de IA, mas enfraquece uma interpretação monotônica. Recomenda-se modelagem contínua flexível, como splines, e investigação da composição do Q5.

### 3.5. Erro de classificação ocupacional

A cobertura CBO–ISCO de 99,50% é elevada, mas 78,11% decorrem de correspondência exata e 16,22% de regras por prefixo. Cobertura não é validade. Simular conjuntos plausíveis de correspondências e avaliar sua influência no contraste.

### 3.6. Seleção composicional nos salários

Menor crescimento da mediana salarial de admissão pode refletir mudança na composição dos admitidos, não salários menores para trabalhadores comparáveis. Corrigir também o tratamento de declarações excluídas reconhecido no artigo e padronizar por características observáveis.

### 3.7. PNAD versus CAGED

O CAGED mede fluxos de vínculos; a PNAD, pessoas ocupadas. A divergência negativa das admissões Q5 e o crescimento relativo positivo do estoque ocupado Q5 exigem reconciliação conceitual. Comparar subconjuntos populacionais próximos, sem presumir equivalência.

### 3.8. Pré-registro e seleção de hipóteses

O protocolo v3.1 foi congelado após exploração inicial. As emendas 3.2–3.6 foram registradas antes de sua execução, mas propostas após conhecimento de resultados e críticas. Holm controla testes dentro de famílias definidas, não a seleção das perguntas após exploração. Qualificar “confirmatório” como “pré-especificado em relação à rodada definitiva, após exploração”.

### 3.9. Equivalência

A margem de ±10% na razão de crescimento requer justificativa econômica. Não significância não equivale a ausência de divergência; o manuscrito reconhece isso, e deve preservar essa distinção.

## 4. Conferência do protocolo v3.6

| Elemento | Registro no protocolo | No artigo | Parecer |
|---|---|---|---|
| Admissões CAGED como desfecho | v3.1, seção 2 | Seções II e IV | Conforme textualmente |
| Q5 versus Q1, P0–P4 | v3.1, seções 5–7 | Tabela III | Conforme |
| Holm nas oito faixas | v3.1, seção 7 | Tabela III | Conforme na descrição final |
| Comparação dentro do setor | v3.1, seção 8.2 | Tabela III | Conforme |
| Teste direto entre idades | v3.1, seção 8.3 | Tabela IV | Conforme |
| Teletrabalho | Emenda 3.2 | Tabela IX | Exploratório |
| Janela RAIS histórica | Emenda 3.3 | Tabela XII | Exploratório |
| Divisão CNAE e suporte | Emendas 3.4–3.5 | Tabelas X e XIII | Exploratório |
| Digitalização O*NET | Emenda 3.5 | Seção IV.N | Exploratório |
| Crédito e juros | Emenda 3.6 | Seção IV.N | Exploratório |

Não identifiquei na comparação textual substituição silenciosa do desfecho ou da hipótese central após a v3.1. A autenticação dos commits, hashes e resultados exige auditoria independente. A correção posterior das famílias de Holm deve ser acompanhada de saídas reproduzíveis; a análise salarial deve corrigir a exclusão de declarações.

## 5. Exigências prioritárias de revisão

1. **Reavaliar inferência sob concentração ocupacional:** número efetivo de 13,6 famílias, influência e bootstrap.
2. **Separar exposição à IA de digitalização e teletrabalho:** suporte comum e precisão condicional.
3. **Testar a sensibilidade cíclica:** modelos calibrados antes de 2022 e previsão fora da amostra.
4. **Reconciliar fluxos e estoques:** admissões, desligamentos, taxas e resultados da PNAD.
5. **Auditar reprodução e desvios:** hashes, commits, tabelas, Holm e salários.

## 6. Recomendação editorial

**Revisões substanciais (*major revision*), com nova rodada de avaliação.**

Para revista que aceite estudos descritivos, há perspectiva favorável se as verificações forem satisfatórias. Para revista que exija identificação causal de efeitos tecnológicos, seria necessária reformulação do objeto como análise descritiva ou um novo desenho de identificação.

### Avaliação qualitativa

| Dimensão | Nota (0–10) |
|---|---:|
| Relevância da pergunta | 8,5 |
| Transparência e documentação | 9,0 |
| Construção e exploração dos dados | 8,0 |
| Qualidade da inferência | 6,0 |
| Identificação dos mecanismos | 4,0 |
| Calibração das conclusões | 8,0 |

**Nota global indicativa: 7,5/10.** Não constitui rubrica editorial oficial nem auditoria dos microdados.

## 7. Conclusão

A contribuição mais defensável é que ocupações brasileiras classificadas como altamente expostas à IA generativa tiveram evolução distinta das admissões formais entre 2022 e 2026, mas essa divergência não pode ser separada, com o desenho atual, de características ocupacionais anteriores à IA.

Uma contribuição potencialmente ainda mais interessante é que os índices de exposição à IA podem estar identificando ocupações com características estruturais e dinâmicas econômicas anteriores à própria tecnologia. Isso merece desenvolvimento como resultado científico, não apenas como limitação.

**Decisão sugerida: revisão substancial, sem garantia de aceitação.**

---

### Nota de escopo e identificação do modelo

Parecer produzido nesta conversa com **ChatGPT, modelo OpenAI GPT-6.2**, em 9 de dezembro de 2026, a partir do artigo e do protocolo v3.6 fornecidos pelo autor. A avaliação é uma leitura crítica de documentos, não uma revisão humana independente. Não houve reexecução dos códigos, auditoria dos microdados ou autenticação dos registros de versionamento. As hipóteses alternativas e os testes adicionais propostos são inferências e recomendações analíticas do parecer, não resultados observados no artigo.
