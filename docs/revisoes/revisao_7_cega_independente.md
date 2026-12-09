# Parecer de revisão por pares

**Manuscrito:** *Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026*  
**Documentos examinados:** artigo de pesquisa, versão 1, de 9 de dezembro de 2026, e Protocolo de Análise v3.4.  
**Área:** Economia do trabalho, mudança tecnológica e econometria aplicada.  
**Critério:** revisão independente, sem presumir a validade das interpretações ou escolhas metodológicas.

## 1. Avaliação geral

O artigo investiga se as admissões celetistas em ocupações com elevada exposição potencial à inteligência artificial generativa tiveram evolução diferente daquelas em ocupações pouco expostas, entre 2022 e 2026.

O resultado agregado é expressivo: crescimento de 18,2% nas admissões do quintil menos exposto (Q1), contra 2,4% no mais exposto (Q5), produzindo divergência relativa de −13,4%. Entre trabalhadores de 22 a 25 anos, a divergência estimada é de −17,8%.

Entretanto, **a existência estatística de uma divergência não estabelece sua origem econômica**. Os grupos ocupacionais diferem em características capazes de produzir trajetórias distintas mesmo na ausência de IA generativa.

O próprio artigo reconhece uma dificuldade central: ao controlar a possibilidade de teletrabalho, a divergência diminui e perde significância estatística. Isso não invalida o resultado descritivo, mas restringe sua interpretação.

A questão decisiva é verificar se a divergência está adequadamente identificada e estimada e quanto o artigo acrescenta ao conhecimento sobre IA, em comparação com uma descrição de mudanças na composição ocupacional do emprego formal brasileiro.

O congelamento da versão 3.1 antes da estimação definitiva é positivo. Contudo, as emendas posteriores 3.2, 3.3 e 3.4 devem ser distinguidas dos testes originalmente especificados. Registrar previamente uma análise adicional não a transforma retroativamente em hipótese confirmatória inicial.

## 2. Afirmações que ultrapassam o que os dados sustentam

### 2.1. A tendência anterior não foi suficientemente descartada

**Problema importante.**

**Trecho:** seção VI, Conclusões, p. 9:

> “A divergência não vem de uma tendência anterior: na RAIS de 2015 a 2019, a razão entre as admissões dos grupos subia.”

A afirmação é mais forte do que os testes permitem. A seção IV.M apresenta inclinações positivas entre 2015 e 2019, mas informa que elas não são estatisticamente significativas após a correção de Holm. Além disso, a série histórica mostra que as ocupações de Q5 tiveram desempenho relativamente inferior nas crises de 2015 e 2020.

O estudo demonstra que uma extrapolação linear da trajetória de 2015–2019 não reproduz a divergência observada depois de 2022. Isso não equivale a descartar tendências anteriores em sentido amplo.

Permanecem abertas uma tendência não linear associada ao ciclo econômico, uma mudança estrutural anterior a novembro de 2022 e uma mudança na composição ocupacional iniciada durante a pandemia.

**Teste recomendado:** estimar previsão contrafactual com dados anteriores a 2022, avaliando tendências lineares, quadráticas e interações entre exposição e condições macroeconômicas. Verificar desempenho fora da amostra, por exemplo treinando até 2017 e prevendo 2018–2019. A ligação RAIS–Novo CAGED exige tratamento das diferenças de captação.

**Redação sugerida:**

> A trajetória das admissões entre 2015 e 2019 não oferece evidência de uma tendência linear negativa anterior de magnitude suficiente para explicar a divergência posterior. Entretanto, padrões históricos de sensibilidade ao ciclo econômico e mudanças estruturais não lineares permanecem explicações possíveis.

### 2.2. A análise setorial não elimina a composição econômica como explicação

**Trecho:** seção IV.B, pp. 3–4:

> “A divergência, portanto, não se explica pela composição setorial, como um ano ruim para o comércio ou um ano bom para a construção.”

O controle por seção CNAE × período retira choques comuns às ocupações de uma seção, mas não choques que afetem diferentemente ocupações dentro dela. Funções de atendimento, processamento documental, suporte tecnológico e gestão podem apresentar trajetórias distintas por razões independentes da IA generativa.

**Teste recomendado:** comparações dentro de células CNAE divisão × município ou microrregião × período, acompanhadas de diagnósticos de suporte comum e tendências anteriores.

A conclusão aceitável é que a divergência não se explica *apenas por choques comuns aos setores nas classificações utilizadas*.

### 2.3. A interpretação da contratação por CNPJ é prematura

**Trecho:** seção IV.E, p. 4:

> “Isso é compatível com a substituição de parte da contratação com carteira por contratação de pessoa jurídica.”

O crescimento relativo de 17,1% dos empregadores e trabalhadores por conta própria com CNPJ no Q5 é interessante, mas não estabelece substituição de vínculos celetistas. Pode refletir empreendedorismo, formalização, mudanças tributárias ou expansão de atividades independentes.

**Teste recomendado:** explorar o painel rotativo da PNAD Contínua para estimar transições entre emprego com carteira, conta própria com CNPJ, conta própria sem CNPJ e empregadores, por ocupação, idade e período, respeitando pesos e limitações da vinculação longitudinal.

### 2.4. Menos pedidos de demissão não demonstram menor rotatividade efetiva

**Trecho:** seção IV.D, p. 4:

> “O conjunto é compatível com menor rotatividade nas ocupações expostas.”

As taxas apresentadas utilizam estoque fixo de vínculos de 2021, não denominadores contemporâneos. Menos pedidos de demissão também podem refletir redução de oportunidades externas, insegurança ou alterações na composição dos contratos.

**Teste recomendado:** calcular taxas anuais com estoques contemporâneos harmonizados e indicadores de rotatividade que combinem entradas e saídas, com sensibilidades para as quebras da RAIS.

### 2.5. O resultado para jovens exige interpretação mais cuidadosa

**Trecho:** seção IV.C, p. 4:

> “Não há evidência de que a divergência brasileira seja maior entre os que estão entrando no mercado.”

A ausência de significância não equivale a evidência de ausência. Entre 22 e 25 anos, o contraste direto é −3,0%, com intervalo de −11,7% a +6,6%, que admite diferença adicional economicamente relevante. Além disso, idade cronológica não equivale a início de carreira.

**Teste recomendado:** utilizar tempo desde o primeiro vínculo formal observável, tempo de emprego e experiência ocupacional na RAIS; na PNAD, experiência potencial e escolaridade, explicitando suas limitações.

### 2.6. Automação versus complementação não identifica mecanismos

**Trecho:** seção IV.H, p. 5:

> “Entre as ocupações com uso da IA acima da mediana, as do terço superior em automação tiveram queda relativa de 15% [...] e as do terço superior em complementação, praticamente nenhuma.”

Padrões de uso de um modelo específico em 2025 não medem adoção efetiva pelas empresas brasileiras nem substituição de trabalhadores. Os grupos podem diferir em setor, qualificação, teletrabalho e composição ocupacional.

**Teste recomendado:** comparar automação e complementação dentro de faixas comparáveis de teletrabalho, setor, escolaridade e características anteriores à IA, avaliando suporte comum.

## 3. Problema central: teletrabalho, exposição e identificação

**Principal restrição à interpretação.**

A Tabela VIII é uma das evidências mais importantes do artigo:

| Grupo | Sem controle | Controlando teletrabalho |
|---|---:|---:|
| Todas as idades | −12,8% | −1,0% |
| 22–25 anos | −18,3% | −8,2% |
| 26–30 anos | −17,7% | −7,2% |
| 31–34 anos | −13,5% | +0,3% |
| 35–40 anos | −12,3% | +2,8% |

O artigo informa que 99,6% dos vínculos de Q5 pertencem a ocupações com parcela teletrabalhável de pelo menos 50%, enquanto nenhum vínculo de Q1 satisfaz essa condição. Isso cria um problema grave de suporte comum.

Acrescentar teletrabalho como controle não isola automaticamente a exposição à IA: o modelo pode depender de extrapolação funcional e de ocupações pouco comparáveis.

Duas interpretações permanecem possíveis: (i) a divergência original reflete características estruturais das ocupações teletrabalháveis; ou (ii) teletrabalho captura parte das mesmas características pelas quais a IA pode produzir efeitos, retirando variação substantivamente relevante. A análise atual não distingue as duas.

**Recomendação prioritária:** tratar Q5 versus Q1 como contraste descritivo e construir uma análise adicional entre ocupações de teletrabalhabilidade semelhante e exposição diferente à IA, com diagnóstico formal de sobreposição. A ausência de significância em estratos não prova ausência de efeito.

## 4. Explicações alternativas não suficientemente testadas

| Hipótese | Mecanismo possível | Teste e fontes públicas brasileiras |
|---|---|---|
| Sensibilidade diferencial aos juros | Ocupações administrativas e qualificadas respondem à restrição de crédito e ao adiamento de investimentos. | Exposição prévia ao crédito por setor × Selic; Novo CAGED, RAIS, Banco Central, IBGE. |
| Recuperação pós-pandemia do escritório | Contratação excepcional em 2021–2022 seguida de normalização. | Estudo de eventos mensal; CAGED, RAIS e PNAD. |
| Prestação de serviços via CNPJ | Demanda por trabalho deixa de aparecer como vínculo celetista. | Transições na PNAD por condição na ocupação e CNPJ; estatísticas empresariais do IBGE. |
| Digitalização anterior à IA generativa | Sistemas de gestão e automação convencional já alteravam admissões administrativas. | Índice de intensidade digital pré-2022; RAIS, CAGED, TIC e PINTEC, com ressalvas de cobertura. |
| Terceirização e reorganização | Redução de contratação direta sem redução equivalente da demanda total. | Deslocamentos entre divisões CNAE e ocupações; CAGED e RAIS. |
| Composição educacional | Mudanças no perfil dos candidatos e na escolaridade afetam admissões. | Decomposição shift-share; CAGED, PNAD e Censo da Educação Superior. |
| Trabalho por plataformas | Trabalhadores ou empresas substituem modalidades de contratação. | PNAD por conta própria, ocupação e atividade; estatísticas experimentais do IBGE. |
| Barganha e mobilidade | Menos oportunidades externas reduzem demissões voluntárias e admissões. | Pedidos de demissão/admissões, salários e desemprego local; CAGED e PNAD. |

### Três testes de maior retorno científico

**1. Juros e crédito.** O período coincide com mudanças nas condições financeiras. A maior divergência entre estabelecimentos grandes e admitidos com ensino superior não distingue IA de choques de demanda por trabalho qualificado. Interagir exposição ocupacional com dependência prévia de crédito dos setores seria informativo.

**2. Decomposição por ocupação e setor.** Excluir ocupações individualmente não revela quais conjuntos de atividades geram o contraste agregado. Recomenda-se decompor Q5/Q1 por CBO, CNAE, região e escolaridade, separando composição e mudanças nas taxas dentro das células.

**3. Digitalização preexistente.** Teletrabalho pode ser uma aproximação imperfeita de intensidade digital, trabalho cognitivo e tarefas informacionais. Se um índice de digitalização pré-2022 explicar a mesma divergência, a interpretação específica de IA generativa enfraquece.

As análises novas devem ser declaradas exploratórias e suas especificações registradas antes da execução, sem seleção oportunista de resultados.

## 5. Problemas de método e inferência

### 5.1. PPML principal e razão dos totais

O protocolo reconhece que, nas condições estabelecidas:

$$
e^{\hat\beta_{5,P4}}=\frac{A_{5,P4}/A_{5,P0}}{A_{1,P4}/A_{1,P0}}.
$$

Isso é um mérito de transparência. Porém, o modelo nacional reproduz o contraste dos totais observados e acrescenta inferência; não ajusta a divergência agregada por diferenças de composição ocupacional. O principal valor analítico precisa vir de comparações condicionais, decomposições e explicações alternativas.

### 5.2. Incerteza estatística

Os erros são agrupados por família CBO (560 famílias na amostra efetiva). Choques podem estar correlacionados entre famílias distintas que compartilham exposição, intensidade digital ou condições de demanda. Como o CAGED cobre quase o universo das movimentações, os intervalos de confiança dependem de uma interpretação da geração dos choques, não principalmente de erro amostral sobre os registros.

**Recomendação:** explicitar a fonte de aleatoriedade pressuposta e testar estruturas adicionais de dependência entre grupos ocupacionais, além da sensibilidade por ISCO-08.

### 5.3. Gradiente irregular

A Tabela VII mostra Q2 = −9,2%, Q3 = −2,3%, Q4 = +11,8% e Q5 = −13,4% em relação a Q1, todas as idades. Não há monotonicidade. Isso não refuta efeitos concentrados no extremo superior, mas impede falar em dose-resposta geral.

**Teste recomendado:** nota contínua da OIT com funções flexíveis e análise da robustez da aparente descontinuidade Q4–Q5 aos pontos de corte.

### 5.4. Cobertura CBO–ISCO versus validade

A cobertura de 99,50% é positiva, mas 16,22% dos vínculos dependem de prefixos e 4,56% de correspondência complementar. O exemplo do supervisor de vendas comercial, que pode mudar entre Q3, Q4 e Q5, demonstra incerteza substantiva.

**Teste recomendado:** simular alternativas para conjunto mais amplo de ocupações ambíguas, inclusive as classificadas por prefixos, e reportar a distribuição dos coeficientes, não apenas sensibilidades pontuais.

### 5.5. Seleção nos salários de admissão

A mediana salarial observa apenas os admitidos; alterações de composição podem mudar a mediana sem alterar salários oferecidos a trabalhadores comparáveis. O protocolo registra ainda que declarações posteriormente excluídas não foram descontadas.

**Recomendação:** decompor por ocupação, escolaridade, idade, jornada e região e quantificar o efeito das exclusões. Manter o resultado como secundário.

### 5.6. Inferência temporal na PNAD

A PNAD possui amostras parcialmente sobrepostas entre trimestres. É necessário demonstrar como a implementação preserva a dependência longitudinal e o desenho amostral nas comparações de médias de quatro trimestres. Reportar tamanhos efetivos das células por quintil, idade e condição ocupacional.

## 6. Auditoria do pré-registro: v3.4 versus artigo

É preciso distinguir documentação anterior à estimação, execução fiel e independência das hipóteses em relação aos resultados previamente vistos.

| Componente | Situação | Avaliação |
|---|---|---|
| Admissões como desfecho principal | v3.1 congelada | Conforme |
| Q5 × Q1, P4 × P0, oito idades | v3.1 | Conforme |
| Holm | Execução corrigida depois | Desvio documentado |
| Comparação dentro do setor | v3.1 | Conforme |
| Teste direto entre idades | v3.1 | Conforme |
| Gradiente Q2–Q5 | Emenda 3.2 após resultados | Exploratório |
| Controle por teletrabalho | Emenda 3.2 | Posterior documentado |
| Janela longa RAIS | Emenda 3.3 | Posterior documentado |
| Contratação por CNPJ | Emenda 3.3 | Posterior documentado |
| Comparação com Q3 e decomposição | Emenda 3.4 | Posterior documentado |
| Heterogeneidade direta | Após congelamento | Exploratório |
| Salários de admissão | Exclusões não descontadas | Execução parcialmente divergente |

### 6.1. Exploração antes do congelamento

A seção 18 registra que uma especificação preliminar produziu resultados negativos, outra deixou de produzir a divergência e depois o desenho foi reformulado. Exploração inicial não é irregularidade em si, mas o congelamento ocorreu após observar resultados da própria base. O teste principal foi pré-especificado em relação à rodada definitiva, não independente de toda exploração anterior. Isso limita a interpretação estritamente confirmatória dos valores-p.

**Recomendação:** descrever separadamente exploração inicial, congelamento, execução definitiva e emendas posteriores, evitando “cada análise foi registrada antes de rodar” sem qualificação.

### 6.2. Particularidade da emenda 3.2

Os coeficientes intermediários já haviam sido estimados e vistos na preparação da emenda do gradiente. Logo, o gradiente é descritivo/exploratório, não hipótese anterior a qualquer conhecimento do resultado.

### 6.3. Emenda 3.4 não equivale a revisão independente

Os testes foram solicitados numa sexta rodada com o mesmo modelo de IA das rodadas anteriores. Isso pode melhorar a pesquisa, mas não substitui avaliação independente.

### 6.4. Auditoria externa ainda pendente

A comparação documental não certifica a cronologia real dos commits, a integridade dos hashes nem a reprodução numérica. É necessária auditoria do repositório, arquivos de entrada, manifesto e scripts. Isso não implica inconsistência: a reprodutibilidade está documentada, mas não foi verificada neste parecer.

## 7. O que o artigo demonstra

**Bem sustentado pelo desenho apresentado:** houve divergência relativa nas admissões celetistas entre Q5 e Q1, inclusive nas comparações setoriais utilizadas; não depende exclusivamente de uma única grande ocupação.

**Sustentado com ressalvas:** a divergência foi detectada estatisticamente em várias idades, sem demonstração de concentração específica nos jovens em início de carreira; fluxos são compatíveis com menor mobilidade, sem identificação de transições individuais.

**Não demonstrado:** causalidade da IA generativa; automação como mecanismo principal; substituição efetiva CLT–CNPJ; descarte de explicações macroeconômicas e estruturais anteriores à IA.

## 8. Recomendação editorial

**Decisão: Revisões substanciais (Major Revision).** Não recomendo aceitação na versão atual, mas tampouco rejeição imediata.

O artigo apresenta contribuição empírica potencialmente publicável, utiliza fontes relevantes e demonstra transparência e preocupação com reprodutibilidade.

Quatro revisões são prioritárias:

1. **Reformular a contribuição científica:** investigação de trajetórias ocupacionais segundo exposição potencial, não evidência de efeitos causais da IA.
2. **Fortalecer explicações alternativas:** priorizar digitalização prévia, crédito e reorganização pós-pandemia do trabalho administrativo.
3. **Centralizar a ausência de suporte comum:** o teletrabalho é uma limitação estrutural do desenho, não apenas mais uma robustez.
4. **Reorganizar inferência e pré-registro:** separar testes confirmatórios, emendas posteriores e exploração; esclarecer a interpretação do PPML e da incerteza estatística.

### Avaliação qualitativa (1 a 5)

| Dimensão | Nota | Avaliação |
|---|---:|---|
| Relevância da pergunta | 5 | Muito alta |
| Qualidade e amplitude dos dados | 4 | Alta |
| Transparência metodológica | 4 | Alta, com ressalvas |
| Inferência descritiva | 4 | Boa |
| Identificação dos mecanismos | 2 | Insuficiente |
| Originalidade | 3 | Promissora |
| Prontidão para publicação | 3 | Exige revisão substancial |

*Notas qualitativas do parecerista, sem caráter de classificação oficial.*

## 9. Consideração final ao editor

A principal virtude do manuscrito também é sua maior dificuldade interpretativa: documenta divergência relevante entre grupos ocupacionais, mas mostra que a característica usada para defini-los está fortemente associada a outras características estruturais do trabalho.

O −13,4% é importante como descrição, mas não permite distinguir adoção tecnológica, reorganização pós-pandemia, condições macroeconômicas ou mudanças anteriores na demanda por trabalho administrativo.

Não é adequado exigir identificação causal plena de um artigo explicitamente descritivo. Por outro lado, uma contribuição à economia do trabalho precisa mostrar que a classificação de exposição acrescenta conhecimento substantivo além de características ocupacionais conhecidas.

**Recomendo convidar a submissão de versão substancialmente revisada, com nova rodada de pareceres e verificação independente da reprodutibilidade.** O objetivo da revisão deve ser descobrir quais interpretações sobrevivem aos testes alternativos, não tornar resultados mais significativos. Mesmo que a divergência se explique predominantemente por transformações anteriores à IA, isso poderá constituir contribuição científica relevante.

---

*Escopo: leitura crítica do artigo e protocolo anexados. Não houve reestimação, inspeção dos microdados nem auditoria dos commits. Os testes sugeridos são recomendações, não resultados empíricos adicionais.*

---

# Anexo técnico ao parecer — especificações, testes e critérios de avaliação

**Natureza deste anexo.** Os números e procedimentos identificados como *relatados* foram extraídos do artigo e do Protocolo v3.4. As especificações a seguir são **propostas do parecerista**, não análises já executadas. Referências a páginas e tabelas dizem respeito aos PDFs submetidos. O objetivo é tornar as objeções auditáveis e as revisões executáveis, sem converter um estudo descritivo em uma exigência artificial de identificação causal.

## A1. Estimando, escala e interpretação

Seja $A_{q,t}$ o total de admissões no quintil $q$ no período $t$. O contraste principal relatado é

$$
\Delta_{51}=\frac{A_{5,P4}/A_{5,P0}}{A_{1,P4}/A_{1,P0}}-1=\exp(\widehat\beta_{5,P4})-1.
$$

No agregado, $1{,}024/1{,}182-1\approx-0{,}134$. Isso corresponde a **13,4% menos crescimento relativo**, não a 13,4 pontos percentuais a menos de admissões nem a uma redução absoluta de 13,4% no emprego. A diferença entre taxas de crescimento é de **15,8 pontos percentuais** (2,4% menos 18,2%). A distinção deve permanecer uniforme no resumo, nas figuras e na conclusão (artigo, resumo, p. 1; seção IV.A, p. 3).

A identidade entre o PPML nacional e a razão de totais depende das condições descritas no protocolo, seção 6: painel balanceado na amostra efetiva, zeros preenchidos, ausência de pesos adicionais e ausência de offset. Solicito que a replicação publique, para cada faixa etária, os quatro totais $A_{1,P0},A_{1,P4},A_{5,P0},A_{5,P4}$, a contagem de células com zero e as observações excluídas por separação. Se o conjunto efetivo variar entre modelos, não se deve comparar coeficientes como se fossem estimados na mesma população.

## A2. Teletrabalho: falta de suporte comum e especificação funcional

O artigo relata, na seção IV.J e Tabela VIII (pp. 6–7), que a amostra coberta pelo índice de teletrabalho representa 85% dos vínculos com nota, que a parcela teletrabalhável média é 80% em Q5 e 1% em Q1 e que **99,6% dos vínculos de Q5**, mas **nenhum de Q1**, têm $\tau_o\geq0{,}5$. Na mesma amostra, o contraste agregado passa de −12,8% para −1,0% ao incluir $\tau_o\times$ período; entre 22–25 anos, passa de −18,3% para −8,2%, com IC de −19,8% a +5,0%. Portanto, **perda de significância não equivale a equivalência estatística ou ausência de associação**.

Recomendo publicar: (i) histogramas ou densidades ponderados de $\tau_o$ por quintil; (ii) participação do emprego em regiões comuns de $\tau_o$; (iii) dispersão da nota OIT contra $\tau_o$ com pesos de 2021; (iv) número de ocupações e famílias em cada estrato; (v) estimativas em uma amostra explicitamente aparada para suporte comum. Como Q1 e Q5 praticamente não se sobrepõem no limiar informado, a comparação restrita não pode simplesmente conservar o estimando Q5–Q1 original: deve ser apresentada como **novo estimando**, entre ocupações com teletrabalhabilidade semelhante.

Uma alternativa exploratória é estimar, dentro de faixas estreitas de $\tau_o$, um contraste entre notas OIT altas e baixas, com efeitos fixos de estrato × período, e depois agregar apenas estratos com suporte e tamanho suficientes. É indispensável divulgar a sensibilidade à largura dos estratos e à escolha de ponderações. A emenda 3.4, seção 15.B, **já prevê e executa** comparações em $\tau_o=0$ e $\tau_o\geq0{,}5$; portanto, a recomendação não é repetir o teste, mas aprofundar seus diagnósticos de suporte e precisão.

## A3. Tendências anteriores: hipótese linear versus história contrafactual

A janela trimestral do Novo CAGED (2021T1–2022T3) contém somente sete trimestres anteriores ao lançamento e está próxima da transição de cobertura do eSocial. Para 22–25 anos, o artigo informa $\widehat\delta=-0{,}006$ por trimestre (EP 0,009), com extrapolação de 16 trimestres e cenário $\widehat\beta-16\widehat\delta=-0{,}100$, IC [−0,319; +0,169] (seção IV.L; Tabela X, p. 7). **Esse intervalo não descarta que a tendência anterior explique parcela importante do contraste.**

A análise RAIS 2015–2019 (seção IV.M; Tabela XI) acrescenta horizonte, mas testa essencialmente extrapolação de inclinações médias, e não toda a classe de trajetórias possíveis. Recomendo uma avaliação de previsão fora da amostra: ajustar modelos a 2015–2017, prever 2018–2019 e comparar erros por quintil; repetir com 2015–2018 para prever 2019; examinar modelos com tendência linear, tendência segmentada e interação com indicadores de ciclo. O objetivo não é escolher retrospectivamente a curva que melhor explique 2026, mas testar se uma família de modelos reproduz adequadamente padrões anteriores conhecidos.

**Ressalva importante:** a RAIS de vínculos com mês de admissão não é automaticamente equivalente ao fluxo consolidado do Novo CAGED. Qualquer ligação deve documentar universo, definições de vínculo, diferenças de cobertura e eventuais descontinuidades. Não se recomenda estimar uma única série contínua sem diagnóstico explícito de ponte.

## A4. Choques macroeconômicos e demanda ocupacional

A emenda 3.4 (seção 15, item 'Não executado') declara que o canal de **crédito** não foi testado por exigir medida externa prévia. Proponho uma medida **predeterminada** de exposição setorial ao crédito, construída antes de 2022, a partir de estatísticas públicas do Banco Central e, quando comparáveis, contas econômicas setoriais do IBGE. Uma especificação ilustrativa seria:

$$
E[A_{ost}]=\exp\left(\alpha_{os}+\lambda_{st}+\beta_t\,Q5_o+\theta_t\,C_s\,Q5_o\right),
$$

em que $o$ denota ocupação, $s$ setor, $t$ período e $C_s$ exposição setorial predeterminada ao crédito. O termo $\lambda_{st}$ absorve choques comuns ao setor; $\theta_t$ testa se a divergência entre ocupações expostas varia com a sensibilidade financeira setorial. **Não é uma identificação causal automática**: $C_s$ pode capturar outros atributos setoriais, e a construção de correspondências deve ser publicada. Como alternativa descritiva mais simples, reportar resultados por estratos pré-fixados de dependência de crédito, com intervalos e testes diretos entre estratos.

A interpretação exige especial cuidado com o nível de agregação: o CAGED permite ocupação × setor, mas não se deve afirmar controle por **firma** quando o microdado público não oferece identificador de empresa utilizável. O artigo já controla seção e divisão CNAE; isso não elimina choques diferenciados por ocupação dentro dessas células.

## A5. Digitalização anterior à IA generativa

O protocolo v3.4 registra que digitalização prévia foi abordada **indiretamente** pela análise da janela longa (seção 14 e observação anterior à seção 15). Isso não equivale a medir digitalização ocupacional preexistente. Proponho construir uma medida separada, fixada antes de 2022, de intensidade de tarefas digitais/informacionais ou de adoção setorial de TIC, documentando fonte, cobertura e correspondência à CBO. Possíveis fontes para investigar incluem TIC Empresas (Cetic.br), PINTEC/IBGE e características de ocupação da CBO; a disponibilidade e comparabilidade exatas precisam ser verificadas antes de operacionalizar o índice.

Testar o valor explicativo incremental da nota OIT após condicionar a esse índice e à teletrabalhabilidade, **somente no suporte comum**. Comparar estabilidade de sinais, amplitudes dos intervalos e capacidade preditiva fora da amostra. Não usar variações de $R^2$ de modelos incompatíveis como prova de mecanismo causal. Se as três medidas forem fortemente colineares, a conclusão correta pode ser simplesmente que o desenho não as separa.

## A6. Decomposição contábil da divergência e pesos

O artigo, seção IV.K e Tabela IX, já testa Q5 versus Q3, exclusão do telemarketing, exclusão das cinco maiores ocupações de Q5, retirada de uma ocupação por vez e agregação por família CBO. Esses testes reduzem a preocupação com dominância de uma ocupação específica, mas não mostram a **contribuição contábil** de cada componente ao contraste.

Proponho divulgar uma tabela com $A_{q,P0}$, $A_{q,P4}$, variação absoluta, variação percentual e participação na variação total, por ocupação, divisão CNAE, região e escolaridade. Para evitar atribuições dependentes da ordem, explicitar a identidade de decomposição escolhida e, se houver componentes de composição e de taxas, usar uma decomposição simétrica ou Shapley, com definição transparente dos pesos. A análise deve distinguir mudanças na **participação das células no total** de mudanças **dentro das células**. Não interpretar automaticamente uma decomposição contábil como decomposição causal.

## A7. Testes de equivalência e multiplicidade

O protocolo, seção 7, fixa margem de equivalência de ±10% e procedimento TOST, com correção de Holm. Em escala logarítmica, a margem deve ser especificada de maneira consistente: se a interpretação for *razão entre 0,90 e 1,10*, os limites são $\log(0{,}90)$ e $\log(1{,}10)$, que não são simétricos. Se a margem for ±0,10 **log ponto**, os limites percentuais correspondentes são aproximadamente −9,52% e +10,52%. Recomendo declarar qual definição foi usada no código e no artigo e evitar alterná-las.

A Tabela III relata, para 26–30 anos, equivalência com p ajustado de 0,047; trata-se de conclusão **limítrofe**, sensível a escolhas de margem, agrupamento e correção. Publicar o intervalo apropriado ao TOST, além do IC pontual de 95%, e verificar se os dois testes unilaterais foram ajustados de modo coerente com a família de hipóteses declarada. Para 22–25 anos, o IC [−11,7%; +6,6%] não permite excluir uma diferença adicional negativa maior que 10%.

Os testes pós-emenda devem manter identificação explícita de seu caráter exploratório. Ajustar p-valores dentro de famílias não corrige, por si só, a seleção de perguntas após observação dos resultados.

## A8. Inferência com registros administrativos

O uso de 560 famílias CBO como clusters (artigo, seção III.A) merece uma justificativa em termos de **dependência de choques**, não apenas de quantidade de clusters. Famílias podem compartilhar notas ISCO, exposição setorial e choques macroeconômicos. Recomendo publicar: (i) distribuição do número de ocupações e admissões por cluster; (ii) concentração do peso nos maiores clusters; (iii) erros agrupados por família CBO e ISCO-08, já testados no artigo; (iv) sensibilidade com wild cluster bootstrap quando tecnicamente aplicável, deixando claro que poucos clusters efetivos ou grupos de tratamento muito concentrados podem limitar a aproximação.

Como o CAGED é administrativo, o IC não representa primordialmente erro de amostragem dos registros observados. O manuscrito deve explicitar se a inferência se refere a choques hipotéticos repetidos, a uma superpopulação de períodos/ocupações ou a outro mecanismo. Sem essa explicitação, p-valores podem ser interpretados indevidamente como uma probabilidade de a IA ter produzido o resultado.

## A9. RAIS, CAGED e PNAD: harmonização e unidades de análise

O artigo corretamente distingue **admissões** de **pessoas**: uma pessoa pode ter múltiplas admissões no mesmo ano (introdução, p. 1). Também distingue fluxos CAGED e estoque PNAD (seção IV.E). Recomendo acrescentar um quadro de estimandos:

| Fonte | Unidade observada | Resultado que pode sustentar | Inferência que não sustenta isoladamente |
|---|---|---|---|
| Novo CAGED | Movimentação/vínculo | Evolução de admissões e desligamentos CLT | Número de pessoas que perderam oportunidades; adoção de IA |
| RAIS | Vínculo formal registrado | Estoque e admissões retrospectivas, com cautela de cobertura | Série homogênea automática em 2022–2023 |
| PNAD Contínua | Pessoa/domicílio amostrado | Ocupação por posição, formalidade e CNPJ | Substituição contratual em uma mesma empresa |

Na PNAD, médias anuais de quatro trimestres e comparações entre janelas exigem tratamento explícito da dependência amostral e da estrutura de rotação. Recomendo detalhar unidades primárias, estratos, pesos, graus de liberdade e método de variância entre períodos, além de tamanhos de célula não ponderados e efetivos. A possibilidade de investigar transições com o painel rotativo é **proposta**, não análise realizada; requer procedimentos próprios de pareamento e tratamento da atrição, e não deve ser confundida com acompanhamento administrativo individual.

## A10. Robustez da correspondência ocupacional

O protocolo, seção 4, registra 78,11% dos vínculos com correspondência exata, 16,22% por prefixos, 0,61% por correção de destino e 4,56% por correspondência complementar. Cobertura de 99,50% é cobertura de atribuição, não garantia de acerto da classificação. A seção 4.5 já prevê alternativas para linhas de confiança M e retirada dos códigos de embalagem; o artigo relata uma sensibilidade com sete ocupações alternativas (Tabela VI).

Recomendo ampliar o diagnóstico para a **matriz de transição de quintis** por camada de correspondência, ponderada pelos vínculos de 2021, e relatar o percentual de admissões P0/P4 exposto a cada camada. Para correspondências por prefixo, selecionar amostra estratificada de ocupações com maior contribuição aos contrastes e realizar revisão sem conhecimento do resultado econométrico. Se for simulada incerteza classificatória, explicitar conjunto de destinos plausíveis e regra de sorteio; não apresentar simulação arbitrária como distribuição probabilística validada.

## A11. Robustez salarial e composição dos admitidos

A seção IV.F do artigo relata diferenças nas medianas reais de salário de admissão, mas o próprio registro de execução informa que as exclusões posteriores não foram descontadas da análise salarial (seção III.E). Solicito quantificar a participação das exclusões no universo salarial, por quintil e período, e estimar limites de sensibilidade caso a reconstrução completa não seja possível.

Para distinguir mudança salarial de mudança de composição, reportar medianas e quantis condicionais por CBO, idade, escolaridade, jornada e região; explorar decomposição reponderada com pesos predeterminados. A interpretação deve continuar restrita ao **salário dos admitidos**, não à remuneração média de todos os empregados ou ao retorno salarial causal da exposição à IA.

## A12. Roteiro de replicação mínima para uma revisão editorial

1. **Integridade:** verificar commits, hashes SHA-256, manifesto de congelamento e data relativa das emendas; reconstruir tabelas com os scripts depositados.
2. **Universo:** reproduzir 40.181.730 vínculos RAIS 2021, cobertura 39.981.220 e participações dos quintis; registrar filtros e tipos de vínculo.
3. **CAGED:** reconciliar MOV/FOR/EXC por competência, conferindo admissões e desligamentos separadamente; verificar janelas de maturação de nove meses.
4. **Estimando:** reproduzir os totais Q1/Q5 e a identidade do PPML para cada faixa, com relatório de zeros, separação e amostra efetiva.
5. **Inferência:** reproduzir ICs e p-valores brutos/ajustados, incluindo definição exata da margem TOST e famílias Holm.
6. **Alternativas:** reconstruir Tabelas VIII–XI, publicar diagnóstico de suporte comum e conferir que comparações sem/com controle usam a mesma amostra.
7. **Limitações:** registrar explicitamente quais testes continuam inviáveis com os microdados públicos e quais exigem fontes externas ou aproximações.

### Critério de suficiência para a nova rodada

Não condicionaria a publicação a que as novas regressões tornem a associação com IA estatisticamente significativa. Consideraria a revisão satisfatória se: (a) os números principais forem reproduzíveis; (b) as limitações de suporte comum e de pré-registro forem expostas com precisão; (c) as principais alternativas forem testadas ou justificadamente delimitadas; (d) afirmações de causalidade, substituição e ausência de tendências anteriores forem proporcionais aos testes realizados; e (e) resultados nulos e inconclusivos receberem o mesmo destaque que os significativos.

**Conclusão técnica:** o artigo já documenta um contraste ocupacional descritivo relevante. A principal lacuna não é a falta de mais testes de significância, mas a dificuldade de distinguir exposição potencial à IA de teletrabalhabilidade, digitalização anterior e choques de demanda ocupacional. A recomendação de **Major Revision** permanece.
