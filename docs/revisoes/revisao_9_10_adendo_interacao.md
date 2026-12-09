# Adendo ao parecer de revisão por pares — interação crítica entre modelos

**Manuscrito:** *Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026*  
**Protocolo:** *Protocolo de análise, versão 3.7*  
**Data:** 9 de dezembro de 2026  
**Natureza:** adendo metodológico à revisão independente, preparado para apreciação por um terceiro parecerista.  
**Modelos e atribuição:** **GPT-6.2 (OpenAI)** — parecer original, crítica ao parecer externo, avaliação da réplica e redação deste adendo; **4 Neon Alto** — identificação declarada no cabeçalho do parecer externo enviado pelo usuário, referido na conversa como **Gemini**. **Claude** é apenas o destinatário pretendido; não participou desta interação.  
**Recomendação editorial mantida:** **revisão maior (major revision)**.

> **Nota de proveniência:** este documento sintetiza uma troca de críticas entre pareceres produzidos por modelos de IA. Não representa revisão humana independente, reexecução do código ou certificação de disponibilidade de todas as séries sugeridas. As afirmações sobre saídas ausentes do artigo são críticas de reporte documental, sujeitas à checagem de apêndices e repositório.

## 1. Objetivo do adendo

Registrar os achados novos do parecer do 4 Neon Alto, as correções técnicas feitas pelo GPT-6.2, as objeções subsequentes apresentadas na réplica atribuída ao Gemini e a avaliação final do GPT-6.2. O propósito é distinguir: **(a)** críticas verificáveis no manuscrito e no protocolo; **(b)** hipóteses econômicas plausíveis, ainda não testadas; **(c)** sugestões de especificação que exigem cuidado; e **(d)** decisões a congelar antes de uma eventual Emenda 3.8. **A motivação declarada do autor para novas análises é testar explicações concorrentes e reforçar a metodologia, inclusive quando os achados contrariam a hipótese inicial.** Não há fundamento, nesta interação, para imputar ao autor intenção de divulgar apenas uma versão, ocultar resultados ou escolher uma narrativa favorável.

## 2. Convergências relevantes entre os pareceres

### 2.1. Interpretação dos controles de digitalização e teletrabalho

A alta correlação entre exposição à IA e digitalização anterior (0,87), somada à quase ausência de sobreposição entre Q1 e Q5 em teletrabalhabilidade, limita a capacidade de separar estatisticamente explicações concorrentes. A perda de significância dos coeficientes ajustados **não demonstra efeito nulo, equivalência ou ausência de informação incremental**. A redação mais defensável é que, *nas especificações testadas, a associação residual não é estimada com precisão suficiente para distinguir hipóteses rivais*. A afirmação categórica de que a exposição à IA “não acrescenta informação” deve ser substituída ou apoiada por avaliação preditiva fora da amostra com definição explícita do ganho incremental.

### 2.2. Idade, crédito e ciclo econômico

O teste de diferença entre jovens e adultos de referência, quando impreciso, não sustenta a frase categórica “não é maior entre jovens”. O indicador de crédito construído a partir de 12 atividades é um proxy imperfeito da transmissão monetária em serviços e tecnologia; resultado não significativo não exclui o canal. O intervalo “10% a 35% explicado pelo ciclo” depende de especificações sensíveis à tendência e de validação histórica limitada; deve ser descrito como resultado de cenários, não decomposição causal identificada.

### 2.3. Concentração e cobertura ocupacional

O número efetivo de famílias ocupacionais (13,6) e a concentração de admissões em poucas famílias recomendam análise de influência, diagnóstico de alavancagem e cautela na inferência. A assimetria de qualidade do mapeamento CBO–ISCO entre Q1 e Q5 merece análise direcionada. Nenhum procedimento de bootstrap isolado é garantia de validade sob clusters muito desbalanceados.

### 2.4. Compromissos do protocolo

O parecer externo aponta resultados aparentemente prometidos na versão 3.1 que não estão suficientemente relatados ou referenciados no artigo, como diagnóstico de estoque/RAIS, alguns testes TOST/Bonferroni, saídas de correspondência ocupacional e explicação da diferença entre 621 e 560 famílias. A crítica editorial **permanece mesmo se arquivos existirem no repositório**: o manuscrito deve apresentar os resultados centrais ou remeter a apêndice/arquivo identificável. Contudo, a classificação definitiva como “desvio não declarado” depende de confrontar cada compromisso, sua regra de execução e seu estado documentado no protocolo.

## 3. Contribuições novas e prioritárias do parecer externo

**A. Temporalidade de 2022T4.** O ponto trimestral de outubro–dezembro de 2022 já exibe divergência importante, embora o ChatGPT tenha sido lançado em 30/11/2022. Isso torna prioritária uma análise mensal que discrimine divergência prévia, choque concentrado no fim de 2022 e evolução gradual posterior. A mera coincidência temporal não identifica causa.

**B. Salário mínimo.** A valorização real do salário mínimo pode afetar mais fortemente admissões, salários e rotatividade nas ocupações do Q1. Testar a *mordida do mínimo* (*minimum-wage bite*) medida em P0, por CBO, com faixas pré-definidas (por exemplo, admissões até 1,10 e 1,25 salário mínimo). O padrão atual é **compatível** com a hipótese, não sua demonstração.

**C. Terceirização e rotatividade no Q1.** O crescimento da Seção N e a influência de ocupações de limpeza/apoio podem inflar fluxos de admissões sem crescimento proporcional de pessoas ocupadas. Testar exclusão da Seção N, divisões pertinentes e retirada simétrica das maiores ocupações de Q1, reportando separadamente os totais de Q1 e Q5. A exclusão altera o universo e o estimando; não deve ser descrita como simples “correção” da estimativa principal.

**D. Comparabilidade CAGED–PNAD–RAIS.** Harmonizar períodos, definições de vínculo, classificação CBO/COD, cobertura de estabelecimentos e natureza de fluxo versus estoque antes de qualificar diferenças numéricas como contradições. Restrição a estabelecimentos privados maiores na RAIS é uma sensibilidade útil, mas **não assegura imunidade** à transição do eSocial.

**E. Digitalização anterior, juros e adoção de IA.** Separar tecnologias pré-LLM de adoção posterior de IA; examinar a sensibilidade a choques de financiamento de 2022. Dados agregados de adoção por setor/porte podem ser úteis, mas é necessário verificar comparabilidade temporal, granularidade e acesso efetivo às séries antes de especificar o teste.

## 4. Correções técnicas produzidas pela interação

### 4.1. Offset fixo no PPML com efeitos fixos de ocupação

O parecer externo sugeriu usar `offset = log(E_o,2021)` para reduzir a ponderação implícita por admissões iniciais. **Correção do GPT-6.2, aceita na réplica:** se o modelo contém um efeito fixo irrestrito para cada ocupação, esse offset é constante em `t` e é absorvido por tal efeito fixo; por si só, **não altera** os coeficientes de interesse. É preciso definir um estimando alternativo e uma forma de ponderação coerente.

A réplica propôs estimar PPML sobre `z_ot = y_ot/y_o,P0`, ponderado pelo estoque inicial `E_o,2021`, ou MQO em `log(y_ot)` ponderado por estoque. **Ressalva adicional do GPT-6.2:** a alegação de equivalência *exata* entre a condição de primeira ordem desse PPML e uma razão específica de taxas médias de crescimento só é válida sob hipóteses explícitas sobre especificação, efeitos fixos, suporte e pesos. O MQO em log exige tratar zeros e muda a população analisada. Recomenda-se publicar, com fórmulas completas, tanto o estimando principal de **fluxos agregados** quanto um estimando complementar de **crescimento ocupacional ponderado pelo estoque**, sem afirmar que medem o mesmo objeto.

### 4.2. O que se pode concluir sobre 2022T4

**Crítica do 4 Neon Alto:** como outubro e novembro precedem a disponibilidade do ChatGPT e dezembro é sazonalmente mais fraco, seria economicamente implausível atribuir toda a divergência trimestral à adoção da ferramenta em dezembro.

**Ressalva do GPT-6.2:** isso é um argumento de plausibilidade forte, mas o cálculo de uma queda mensal necessária de “25% a 35%” depende de pesos, sazonalidade, contrafactual e da normalização do coeficiente trimestral. Um coeficiente de `−0,10` em estudo de eventos pode representar diferença relativa a uma base anterior, **não necessariamente uma queda integral surgida dentro de 2022T4**. Portanto, o diagnóstico mensal é prioritário; a origem exata da divergência não está estabelecida pelos números trimestrais.

### 4.3. Adoção de IA na PINTEC/TIC: controle versus interação

**Correção da réplica atribuída ao Gemini:** a proposta original não era incluir adoção de IA em 2024 como simples variável de controle para “anular” o coeficiente de exposição; era **interagir** a exposição ocupacional, o período e a adoção setorial como teste de heterogeneidade/mecanismo.

**Resposta do GPT-6.2:** a distinção é procedente; a crítica anterior atribuiu ao parecer externo uma intenção não formulada. Entretanto, a interação com adoção medida após 2022 pode refletir seleção, causalidade reversa e fatores setoriais comuns. Deve ser rotulada **heterogeneidade descritiva associada à adoção**, não identificação causal de mecanismo. Variáveis pré-tratamento e pós-tratamento devem ser separadas explicitamente.

### 4.4. Bootstrap e concentração de clusters

**Correção aceita:** recomendar genericamente *wild cluster bootstrap* como solução obrigatória para PPML foi excessivo. Métodos baseados em *score* podem ser considerados, mas requerem diagnóstico de tamanho e influência dos clusters, especificação adequada e estudo de sensibilidade; não são “bala de prata”. Os resultados principais devem informar robustez e limitações inferenciais sem confundir valor-p com estabilidade substantiva.

### 4.5. Protocolo e repositório

A réplica corretamente observa que, **para um parecer editorial**, não basta que o CSV exista: o artigo precisa relatar ou referenciar saídas exigidas pelo protocolo. O GPT-6.2 mantém a cautela adicional: antes de qualificar cada caso como descumprimento, deve-se verificar se o protocolo o marca como executado, inviável ou não executado com justificativa, e se há remissão suficiente no manuscrito.

## 5. Proposta delimitada de Emenda 3.8 — a congelar antes da execução

| Ordem | Análise | Desenho mínimo a pré-especificar | Principal risco interpretativo |
|---|---|---|---|
| 1 | **Estudo mensal da divergência** | Série Q5/Q1 mensal; janela, base, sazonalidade, tratamento de declarações tardias, períodos e intervalos definidos previamente | Confundir nível relativo à base com ruptura no mês; atribuir causalidade ao lançamento |
| 2 | **Mordida do salário mínimo** | Fração de admissões de P0 até 1,10 e 1,25 SM; CBO, pesos e interações definidos; resultados por Q1/Q5 | Mudanças setoriais e composição ocupacional correlacionadas ao *bite* |
| 3 | **Terceirização e influência do Q1** | Excluir Seção N; sensibilidade nas divisões relevantes; retirar as cinco maiores ocupações do Q1 por critério fixado em P0; reportar totais | Alteração do universo e seleção de ocupações após conhecer resultados |
| 4 | **Reconciliação e ponderação por estoque** | Tabela de universos CAGED/PNAD/RAIS; RAIS privada por porte como sensibilidade; estimando alternativo ponderado por estoque, com tratamento de zeros | Comparar conceitos não equivalentes ou apresentar mudança de estimando como refutação |

**Regras gerais propostas:** (i) registrar fórmulas, janelas, exclusões, métricas e regras de leitura em commit identificável **antes** de rodar; (ii) distinguir resultados confirmatórios da versão 3.1, emendas exploratórias 3.2–3.7 e novos testes exploratórios 3.8; (iii) publicar todos os resultados, inclusive nulos e contrários à narrativa; (iv) não transformar significância de um teste de heterogeneidade em prova causal; (v) não acrescentar especificações sucessivas sem registrar sua motivação e caráter pós-hoc; (vi) manter auditoria de reporte do protocolo 3.1 em apêndice separado, sem contá-la como quinta hipótese nova.

## 6. Recomendação ao terceiro parecerista (Claude)

Solicita-se avaliar especialmente:

1. Se a série mensal pode discriminar hipóteses temporais sem confundir coeficientes relativos à base com choques de um único mês.
2. Se a proposta de PPML normalizado e ponderado por estoque identifica exatamente o estimando anunciado; fornecer derivação algébrica e tratamento dos zeros.
3. Se a interpretação da interação com adoção setorial posterior respeita a distinção entre heterogeneidade e mecanismo causal.
4. Se os compromissos da versão 3.1 estão efetivamente omitidos, justificados ou disponíveis por remissão suficiente; separar falha de reporte de desvio de execução.
5. Se a Emenda 3.8 delimita adequadamente os estimandos, as especificações e as regras de interpretação dos quatro testes propostos.
6. Se a conclusão editorial continua proporcional ao caráter **descritivo**, e não causal, do artigo.

**Conclusão do GPT-6.2:** manter a recomendação de **revisão maior**. O parecer do 4 Neon Alto acrescentou hipóteses econômicas brasileiras relevantes e uma objeção temporal prioritária; a réplica corrigiu adequadamente o problema do offset e o excesso de confiança em certas soluções. Persistem ressalvas sobre a aritmética de 2022T4, a identificação de mecanismos por adoção posterior e a exatidão de equivalências propostas para modelos ponderados. A próxima etapa mais defensável é congelar um protocolo enxuto, executar os testes com registro transparente de eventuais alterações e revisar o texto à luz do conjunto completo de resultados.

---
**Documentos de referência:** manuscrito PDF; *Protocolo de análise v3.7*; parecer original GPT-6.2; parecer externo identificado como *4 Neon Alto*; réplica e avaliação subsequente transcritas na conversa.  
**Identificação dos modelos:** GPT-6.2 (OpenAI) e 4 Neon Alto (identificação constante do documento externo, referido pelo usuário como Gemini). Nenhum resultado é atribuído ao Claude nesta etapa.
