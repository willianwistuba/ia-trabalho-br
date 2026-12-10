# Parecer de revisão cega

**Recomendação de revisão maior. Nota 7,5/10.** O artigo documenta uma diferença importante nas admissões celetistas e mostra por que ela é difícil de atribuir à IA generativa. Para publicação, o resultado descritivo precisa ganhar precedência sobre a comparação com Stanford, e a inferência precisa refletir a concentração dos dados em poucas famílias ocupacionais.

## 1. Identificação

**Título** — *Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026*. **Tipo** — artigo empírico descritivo em economia do trabalho.

**Documentos examinados** — artigo, 17 páginas, Artigo - Ocupacoes expostas a IA generativa e o emprego formal no Brasil (5).pdf, protocolo v3.11, 20 páginas, Protocolo de analise v3.11.pdf, e apêndice de resultados, 15 páginas, Material suplementar - Apendice de resultados (2).pdf. As páginas citadas seguem a numeração dos PDFs. Os arquivos identificam a autoria. A avaliação se restringiu ao material entregue e às fontes públicas citadas, sem recorrer a versões ou pareceres anteriores. A conferência numérica é documental e aritmética, sem reestimação dos modelos a partir dos microdados.

## 2. Síntese

O artigo investiga se as admissões celetistas evoluíram de forma diferente entre ocupações com maior e menor exposição potencial à IA generativa e se a diferença foi mais intensa entre jovens. Usa o Novo CAGED para fluxos, a RAIS para ponderação e estoque e a PNAD Contínua para ocupação e formalidade. Compara quintis do índice da OIT por meio de razões de crescimento e modelos Poisson com efeitos fixos. Entre os dois períodos de 12 meses, o quintil menos exposto cresceu 18,2% e o mais exposto, 2,4%, um contraste relativo de −13,4%. Entre 22 e 25 anos, o contraste foi de −17,8%, mas o teste direto com adultos foi inconclusivo. Concentração ocupacional, pouco suporte comum de teletrabalhabilidade, sinais de divergência anterior ao ChatGPT e resultados discordantes de estoque limitam a interpretação.

## 3. Avaliação geral

O melhor resultado é a distinção entre **o que aconteceu com as admissões** e **o que se consegue inferir sobre a origem da diferença**. O artigo explica que o PPML nacional reproduz os totais, compara diretamente as idades, documenta a influência de famílias ocupacionais e mostra estimativas em amostras pareadas quando introduz controles. A ausência de um gradiente monotônico e a correlação de 0,87 entre exposição à IA e importância de interagir com computadores merecem o espaço que recebem. O protocolo e o suplemento também permitem identificar quais análises surgiram depois da exploração inicial.

A fragilidade aparece quando resultados formalmente distintos recebem uma mesma interpretação. O contraste observado no cadastro é preciso como descrição dos registros processados. Já o intervalo depende de um modelo de choques ocupacionais com poucas unidades efetivas. A decomposição dos fluxos é contábil. A comparação com os EUA envolve estoques e taxas em uma amostra de folha de pagamento, enquanto a evidência brasileira mais sólida está nas contagens de admissões. O corpo do artigo reconhece boa parte dessas distinções. O resumo e trechos da discussão ainda as comprimem demais.

## 4. Problemas principais, em ordem de gravidade

### 1. A inferência principal depende de pouquíssimas famílias efetivas

**Localização** — artigo, pp. 3–5, §III.A, §IV.B e Tabela III, e pp. 10–14, §§IV.N–Q e limitações. Protocolo, §§18.B e 19.B. Apêndice, §8, pp. 5–6.  
**Tipo e gravidade** — problema de inferência. Enfraquece as conclusões de significância e precisão, sobretudo no resumo.

Há 161 famílias nos quintis extremos, mas apenas 2,6 a 5,0 famílias efetivas no escore. A concentração que leva o artigo a deixar de adotar o teste de 14–17 anos também merece exame nos resultados destacados. Nessa faixa, 95% da soma dos quadrados dos escores está do lado positivo. Entre 22–25 e 26–30, 97% está do lado negativo. Isso, por si só, não prova o mesmo grau de distorção. Mostra, porém, que a assimetria do escore não é exclusiva do resultado descartado. A retirada de famílias e o bootstrap por pares ajudam a avaliar sensibilidade, mas ambos continuam sujeitos à dependência entre ocupações atingidas pelos mesmos choques. A fragilidade se estende à comparação setorial e ao teste direto por idade, cujos resultados destacados usam inferência assintótica.

**Correção — texto e análise nova.** Apresentar o contraste observado antes dos intervalos, qualificados como condicionais ao modelo de choques. Aplicar um diagnóstico comum de influência a todas as faixas e aos estimandos centrais. Mostrar o quanto as conclusões mudam sob uma estrutura plausível de dependência mais ampla, por exemplo por grandes grupos de ocupações, com justificativa para a unidade escolhida. Se os dados não comportarem inferência confiável nessa escala, manter o resultado como descrição e reduzir o peso dos valores-p no resumo.

### 2. A comparação com Stanford aproxima resultados de naturezas diferentes

**Localização** — artigo, p. 1, resumo e introdução, pp. 13–14, discussão e Tabela XIV, e p. 15, conclusões. Protocolo, §12, p. 13, e §22, p. 18.  
**Tipo e gravidade** — afirmação mais forte do que a evidência. Enfraquece a conclusão comparativa central.

Nos EUA, os 19% dizem respeito ao **estoque de empregados de 22 a 25 anos** em relação a uma trajetória de referência. No Brasil, os −17,8% dizem respeito à **razão entre fatores de crescimento das admissões**. A distinção é substantiva: as estimativas brasileiras de estoque divergem, e o teste direto para 22–25 versus 31–49 anos vai de −11,7% a +6,6%. Para 26–30, a conclusão depende do estimando. A frase da discussão segundo a qual os experientes “não funcionam [...] como grupo de comparação” vai além do teste. O que está em aberto é se houve uma divergência adicional entre jovens e qual seria sua magnitude. No caso do AEI, o artigo transporta a normalização pelo emprego do BLS, mas usa pesos brasileiros, converte classificações e exclui ocupações com uso abaixo do limiar de registro. O −16,2% é evidência descritiva com uma ordenação alternativa.

**Correção — texto.** Especificar qual padrão se repete: crescimento relativo menor num contraste exploratório de admissões construído com uso por trabalhador. Reservar conclusões sobre concentração etária para os testes diretos, com seus intervalos. Se o artigo quiser testar uma replicação mais próxima, será necessária **análise nova** com população, janela, desfecho e escala mais comparáveis.

### 3. O saldo acumulado do CAGED precisa de uma validação própria como estoque

**Localização** — artigo, pp. 5–6, §IV.D, p. 10, §IV.N, e p. 12, §IV.Q. Protocolo, §§9.2, 10–11, 16.F e 21.B–C. Apêndice, §§9–10 e 12.

**Tipo e gravidade** — problema de método e omissão. Enfraquece as conclusões sobre estoque e taxas.

Há uma razão contábil para o estoque acumulado acompanhar os fluxos que entram em sua construção. Há também uma diferença de mensuração: o saldo por CBO não captura, de forma geral, mudanças de ocupação dentro de um vínculo que continua ativo. Se o cálculo for feito por idade, envelhecer para dentro ou para fora da faixa gera outro descompasso, reconhecido no protocolo. Além disso, a afirmação de que acumular saldo “tende a superestimar o emprego” não é estabelecida pela comparação apresentada. Uma razão Q5/Q1 menor pode refletir erro em qualquer um dos grupos, e a PNAD conta pessoas em janelas diferentes. Na RAIS, o próprio diagnóstico por porte contraria a premissa de que estabelecimentos maiores ofereceriam uma série menos afetada.

**Correção — texto e análise nova para sustentar a interpretação sobre taxas.** Explicitar a data de ancoragem, a janela de cada denominador e quais mudanças de classificação o cálculo deixa de captar. Mostrar estoques absolutos por quintil em datas comparáveis, com reconciliação entre saldo e estoque quando possível. Até lá, tratar os quatro resultados como medidas diferentes e evitar concluir a direção do viés.

### 4. A evidência de uma queda anterior é mais forte que a evidência sobre sua data

**Localização** — artigo, pp. 8–9, §IV.L, Fig. 3 e Tabela XI, p. 9, §IV.M e Fig. 4, e pp. 14–15, limitações e conclusões. Protocolo, §§7.3, 19.A e 21.A. Apêndice, §§11–12 e Tabelas S1–S2.  
**Tipo e gravidade** — problema de método e afirmação mais forte do que a evidência. Enfraquece a leitura sobre o início da divergência.

Com a referência sazonal anterior, a quebra pontual é maio de 2022. Com as duas referências posteriores, é novembro. A estimativa pré-lançamento tem sinal negativo nas três, mas um dos intervalos cruza zero, e a fração supostamente já observada antes do lançamento tem intervalos de centenas de pontos percentuais quando o denominador se aproxima de zero. A RAIS tampouco resolve essa datação. A frase de que a razão “não vinha caindo antes do ChatGPT” estende a inclinação positiva de 2015–2019 até um evento que a série da RAIS usada nessa análise sequer alcança. O apêndice registra quedas nas janelas que atravessam a pandemia.

**Correção — texto para delimitar a conclusão.** Dar prioridade à diferença jul–out versus jan–jun e ao intervalo em cada referência. Qualificar maio e novembro como quebras estimadas sob normalizações diferentes. Restringir a conclusão da RAIS à tendência linear de 2015–2019. Uma datação mais firme exigiria **análise nova** com sazonalidade estimada em uma janela prévia mais longa ou uma série harmonizada que atravesse 2022.

### 5. Algumas passagens transformam identidades e atenuações em explicações

**Localização** — artigo, pp. 7–8, §IV.J e Tabela IX, pp. 10–13, §§IV.N, P, Q e discussão. Apêndice, §12 e Tabela S3.  
**Tipo e gravidade** — afirmação mais forte do que a evidência. Enfraquece a interpretação dos mecanismos.

Os 70% são uma decomposição da diferença, em pontos percentuais, das taxas de crescimento das admissões. A frase da discussão “vem sobretudo de mais reposição” atribui o movimento a vagas efetivamente repostas. O resultado sustenta que a maior parte da diferença contábil está na variação dos desligamentos. Admissões e desligamentos podem crescer juntos com expansão de empregadores, contratos de curta duração e mudanças na composição dos vínculos, inclusive quando ninguém está sendo contratado para a mesma vaga.

A atenuação após controle por teletrabalhabilidade também é real como mudança da estimativa. Atribuir-lhe uma parcela da divergência é mais difícil: 99,6% dos vínculos do Q5 e nenhum do Q1 estão em ocupações com teletrabalhabilidade ≥0,5. O ajuste depende de extrapolação. A medida de digitalização também é a importância ocupacional de interagir com computadores no O*NET de 2020, transposta ao Brasil. “Uso de computador” pode ser lido como uma frequência observada entre trabalhadores brasileiros.

**Correção — texto.** Usar a descrição contábil do resumo também na discussão. Apresentar o teletrabalho como sensibilidade da estimativa ao controle e a digitalização como índice ocupacional importado. Para identificar reposição ou separar os canais, seria necessária **análise nova** com dados que observem vínculos ou vagas ao longo do tempo, ou comparações com sobreposição efetiva.

### 6. Testes viáveis para explicações alternativas ainda abertas

**Localização** — artigo, pp. 6–7, §§IV.E–H, pp. 8–12, §§IV.K–Q, e pp. 14–15, discussão e limitações.  
**Tipo e gravidade** — omissão. Enfraquece a interpretação dos mecanismos. Os testes abaixo têm prioridade diferente conforme a conclusão que o artigo quiser preservar.

| Explicação alternativa | O que a distinguiria nos dados |
|---|---|
| **Mudança de código ou de forma de contratação nas atividades de atendimento.** A queda do telemarketing pode refletir migração para códigos de atendimento digital, terceirização fora da Seção N ou contratação PJ. Excluir uma família ou uma seção não testa o destino da atividade. | Traçar a evolução de um conjunto pré-definido de ocupações substitutas nas mesmas divisões e UFs. Ver se a queda do código original persiste no total do conjunto. Usar transições da PNAD, se houver amostra, para avaliar a hipótese de mudança para conta própria com CNPJ. |
| **Oferta de novos trabalhadores e composição das coortes.** A queda da população de 22–25 anos é comum aos dois quintis no denominador, mas a composição de escolaridade e o tempo desde a conclusão do curso podem ter mudado de forma desigual. | Padronizar admissões por idade simples, escolaridade e UF usando a composição de P0. Confrontar os resultados com concluintes por área e UF no Censo da Educação Superior. Isso testa uma mudança na oferta de candidatos às ocupações de entrada. |
| **Mudança de composição por duração do emprego.** Mais contratos curtos, intermitência ou recontratações podem elevar o fluxo no Q1 sem exigir aumento proporcional no número de pessoas contratadas. | Decompor **desligamentos** por duração do vínculo e motivo, por quintil e faixa etária. Usar, se disponível, o tempo de emprego para distinguir aumento de vínculos curtos de maior saída de trabalhadores já estabelecidos. A ausência de identificação individual limita o teste de recontratação. |

Entre as três, a primeira tem maior retorno imediato. Ela verifica se parte da queda observada corresponde a uma atividade que mudou de classificação ou de regime de contratação, um problema diretamente ligado à unidade de análise do artigo.

## 5. Conferência numérica e de execução

Os totais do apêndice, §12, p. 12, reproduzem **+18,212% no Q1, +2,394% no Q5 e −13,382% na razão de crescimento**. Entre 22 e 25 anos, reproduzem **+7,633%, −11,542% e −17,815%**. A diferença agregada de 15,8 pontos percentuais e os 11,1 pontos do componente de desligamentos reproduzem os 70%. A margem de 10% equivale a 84.147 admissões para 22–25 anos, como no apêndice, p. 1. O IC agregado do resumo é a mesma informação do IC com sinal da Tabela XIII e do apêndice, §8, pois o resumo reporta a magnitude. Os números da medida AEI por trabalhador e os contrastes centrais entre idades também coincidem com o apêndice.

| Confronto | Divergência ou lacuna encontrada |
|---|---|
| **Artigo, Tabela XIV, p. 14 × Stanford, Tabela 1, painéis A, D e E** | Os valores americanos −0,179, −0,173 e −0,152 conferem. A legenda põe lado a lado unidades diferentes sem explicitá-las. A regressão americana compara mudanças percentuais de estoque em escala de diferença, enquanto a brasileira apresenta variação relativa na razão dos fatores de crescimento. O indicador de Lambert e Schindler se baseia em anúncios que oferecem trabalho remoto ou híbrido. “Trabalho em casa” pode ser lido como prática observada. [digitaleconomy.stanford.edu](https://digitaleconomy.stanford.edu/app/uploads/2026/08/Canaries_August2026.pdf?utm_source=chatgpt.com#page=1) |
| **Artigo, pp. 3–4, §§III.A e IV.B × protocolo, §19.B × apêndice, §§1 e 8** | O protocolo manda adotar o *score bootstrap* quando a decisão mudar. Para 14–17, ele dá Holm 0,002, contra 0,102 assintótico, mas o artigo mantém a leitura de inconclusão após diagnóstico de influência. O desvio está declarado no artigo e no apêndice. Falta incorporá-lo explicitamente ao estado de execução do protocolo, §23, e indicar na própria Tabela III como ler essa célula. |
| **Artigo, p. 3, §III.A × protocolo, §6, p. 9 × apêndice, §7** | 621 famílias com emprego em 2021, 560 na amostra de estimação e 161 nos quintis extremos são denominadores distintos. O artigo e o apêndice os conciliam, mas o protocolo ainda informa 621 ao descrever o agrupamento da estimação. |
| **Protocolo, §4.5, p. 7 × artigo, §IV.I e Tabela VII, p. 7 × apêndice, §5, p. 4** | O protocolo prevê trocar todas as linhas de confiança M, as dez maiores separadamente e publicar quantos vínculos mudam de quintil. Os resultados mostram uma troca conjunta de sete códigos com alternativa explícita e duas opções para o supervisor de vendas. Os três documentos não demonstram a execução das demais trocas individuais nem informam o número de vínculos reclassificados por variante. |
| **Protocolo, §§2.2, 7.3, 8.2 e 9, pp. 4 e 10–11 × artigo, pp. 2–5, e apêndice, §§2, 6 e Tabela S1** | Faltam nos PDFs as saídas das validações separadas de admissões e desligamentos por mês e grande grupo ocupacional, os três coeficientes trimestrais anteriores à base com intervalos e a contagem de admissões excluídas das taxas por estoque igual a zero. O número de +135.495 em nov/2022 confere com a publicação oficial, mas valida somente o saldo divulgado. O contraste setorial em amostra pareada aparece no texto para todas as idades, sem os pares por faixa na tabela suplementar. Vincular cada saída depositada ao arquivo correspondente ou publicá-la no apêndice. [Ministério do Trabalho e Emprego](https://www.gov.br/trabalho-e-emprego/pt-br/noticias-e-conteudo/2022/dezembro/brasil-tem-novo-recorde-historico-de-empregos-formais-gerados-no-pais-43-1-milhoes-1/?utm_source=chatgpt.com) |
| **Artigo, p. 15, conclusões × apêndice, Tabela S5, p. 15** | A faixa de 10% a 35% confere para os modelos **sem** tendência. Com tendência, há estimativas agregadas de 65% e 70%, além de previsões de sinal contrário. O corpo do artigo distingue as especificações. A conclusão omite essa condição. |
| **Artigo, p. 10, §IV.N × apêndice, Tabela S3, p. 14** | Com digitalização, a magnitude agregada passa de 12,8% a 6,8%, redução de cerca de 47%. “Cai pela metade” é uma aproximação razoável em linguagem comum, mas a regra do protocolo usa um limiar de pelo menos metade. Em 22–25, a redução de 18,3% a 9,1% fica em torno de 50%. Aplicar a regra aos coeficientes sem arredondamento e dizer qual faixa a satisfaz. |
| **Artigo, p. 10, §IV.N, e p. 5, Tabela III × apêndice, §§1, 8 e 11** | O texto escreve os ICs do bootstrap por pares com os limites na ordem inversa. Em ordem crescente, são [−22,4%; −3,5%] e [−27,4%; −9,6%]. Os limites de −21,0% e −21,1% para o IC assintótico agregado aparecem, respectivamente, na amostra principal e nas bases pareadas dos testes da Seção N e do mínimo. Os rótulos indicam comparações diferentes. Informar os tamanhos das amostras pareadas esclareceria a diferença. |

## 6. Afirmações e evidência

| Afirmação | Julgamento |
|---|---|
| **O Q5 cresceu menos que o Q1 nas admissões, com queda absoluta do Q5 entre 22 e 25 anos.** Resumo, §IV.A e §VI. | **Sustenta.** Os totais reproduzem os contrastes. Os intervalos são condicionais ao modelo de choques ocupacionais. |
| **O padrão americano aparece em parte, inclusive com uso por trabalhador.** Resumo, Tabela XIV e §VI. | **Sustenta em parte.** Há correspondência direcional no contraste exploratório. Desfecho, grupos e testes de concentração etária diferem. |
| **O teste direto não demonstra divergência adicional entre jovens, embora ela permaneça possível.** Resumo, Tabela IV e §VI. | **Sustenta** para 22–25 versus 31–49. Para 26–30, apresentar a conclusão por estimando. |
| **O controle por teletrabalhabilidade reduz a estimativa à metade ou mais.** Resumo e Tabela IX. | **Sustenta** como resultado da especificação pareada para o agregado e para 22–25. A interpretação como mecanismo é indeterminada. |
| **Cerca de 70% da diferença acompanha o componente de desligamentos, e poucas famílias manuais pesam no agregado.** Resumo, §IV.P, Tabelas XII–XIII e §VI. | **Sustenta.** A inferência de que foram vagas efetivamente repostas seria mais forte do que a evidência. |
| **A série mensal sugere divergência anterior ao lançamento.** Resumo, Tabela XI e §VI. | **Sustenta em parte.** As três referências dão queda pontual anterior. A data e a parcela prévia são sensíveis à normalização. |
| **Na PNAD e na RAIS de estabelecimentos maiores, as estimativas de estoque são menores em magnitude que as diferenças nas admissões.** Resumo, §IV.Q e §VI. | **Sustenta em parte.** Os pontos estimados dão esse quadro. A quebra da RAIS e a falta de uma comparação harmonizada impedem uma conclusão firme sobre o tamanho da diferença entre fluxos e estoque. |
| **Os dados brasileiros não permitem atribuir a divergência à IA.** Resumo e §VI. | **Sustenta.** O desenho observa exposição ocupacional potencial, e a colinearidade limita até a separação das associações descritivas. |

## 7. Comparação com a literatura

- **Stanford [1], introdução e Tabela XIV.** Os 19%, a interpretação descritiva, a atenuação ao controlar por escolaridade e as tendências diferenciais anteriores estão representados corretamente. A Fig. 5A confirma a divisão das consultas pelo emprego do BLS e a categoria separada abaixo do limiar de registro. O contraste brasileiro de automação usa dois grupos entre ocupações com uso acima da mediana. Stanford apresenta perfis por categorias e uma regressão conjunta de automação, complementação e uso. A semelhança é direcional. Na linha sobre o canal dos jovens, explicitar que Stanford acompanha **taxas** de admissão e desligamento, enquanto o Brasil destaca a decomposição da **variação dos fluxos**. [digitaleconomy.stanford.edu](https://digitaleconomy.stanford.edu/app/uploads/2026/08/Canaries_August2026.pdf?utm_source=chatgpt.com#page=1)
- **Duque [2] e Barbosa Filho, Feijó e Peruchetti [7], pp. 1 e 14.** A caracterização confere. Duque usa a PNAD, constrói uma exposição predita e concentra os resultados em 18–29 anos. O outro trabalho mapeia exposição potencial com o índice da OIT. Na discussão de Duque, “estimativas” ou “associações estimadas” comunica melhor o estatuto da evidência do que “efeitos”. [blogdoibre.fgv.br](https://blogdoibre.fgv.br/posts/inteligencia-artificial-generativa-e-mercado-de-trabalho-no-brasil-evidencias-iniciais-sobre?utm_source=chatgpt.com)
- **Acemoglu et al. [3], p. 1.** Confere o resultado sobre vagas em funções alheias à IA e a ausência de efeito agregado detectável. Como a fonte principal são anúncios on-line, convém dizer “redução de vagas anunciadas” ao descrever a margem diretamente observada. [journals.uchicago.edu](https://www.journals.uchicago.edu/doi/full/10.1086%2F718327?utm_source=chatgpt.com)
- **Humlum e Vestergaard [4–5], p. 1.** A síntese confere para a janela e as ocupações dinamarquesas estudadas, com nulos precisos para rendimentos e horas registradas. A análise separada por adoção também sustenta a afirmação de que as empresas adotantes não estavam conduzindo a queda agregada dos empregos de entrada nas ocupações examinadas. Registrar a versão consultada do working paper, cujo título atual difere do título de 2025 na bibliografia. [nber.org](https://www.nber.org/papers/w33777?trk=article-ssr-frontend-pulse_x-social-details_comments-action_comment-text\&utm_source=chatgpt.com)
- **Yale [6], p. 1.** A atribuição é fiel ao monitoramento publicado em 1º de outubro de 2025, que não detectava relação com alterações agregadas de emprego ou desemprego naquela janela. A formulação deve ficar vinculada a esse recorte temporal. [The Budget Lab](https://budgetlab.yale.edu/research/evaluating-impact-ai-labor-market-current-state-affairs?utm_source=chatgpt.com)
- **Medidas de exposição [12–14, 23, 28], pp. 2–3 e 7–8.** O uso da OIT e de Eloundou como medidas de capacidade potencial, do AEI como registro de interações do Claude e de Dingel–Neiman como viabilidade de trabalho remoto é compatível com as fontes. A exposição observada da Anthropic combina capacidade com uso e pondera mais o uso profissional e de automação. Na p. 2, “quanto das tarefas [...] poderia realizar” sugere uma fração diretamente interpretável. O artigo usa uma **nota média de exposição** e precisa distingui-la dessa leitura. Nos dados AEI, “sem uso registrado” é o rótulo adequado ao limiar da fonte. [ilo.org](https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf?utm_source=chatgpt.com#page=1)

## 8. Problemas menores

- **Artigo, p. 4, §III.E.** “Registrar [...] impede a escolha de resultados” é categórico. O registro permite verificar escolhas e desvios posteriores. A publicação integral das saídas previstas é o que sustenta a alegação de transparência.
- **Artigo, Figs. 2–4, pp. 5 e 8–9.** Identificar nas legendas o procedimento dos intervalos e a escala logarítmica. No apêndice, o §14 antecede o §13. A nota inicial sobre Holm deveria especificar quais tabelas usam oito testes e quais têm famílias próprias.
- **Artigo, p. 4, §IV.A, e p. 15, conclusão.** Identificar a janela da PNAD ao reportar a queda populacional e o cálculo por habitante. As janelas trimestrais do protocolo terminam em setembro, enquanto as do CAGED terminam em outubro.
- **Artigo, p. 7, §IV.J.** O coeficiente −0,157 corresponde a aproximadamente −14,5% para uma diferença de **um ponto inteiro** no índice de teletrabalhabilidade, condicional ao modelo. Essa leitura é mais precisa que “inteiramente teletrabalháveis [...] que as demais”.
- **Preferência editorial.** Condensar o histórico de rodadas nas pp. 3–4 e 15–16 em uma nota de transparência. O espaço do corpo do artigo seria mais bem usado para expor a amostra efetiva e a precisão de cada comparação central.

## 9. Decisão editorial

**Revisão maior, 7,5/10.** O contraste brasileiro de admissões já sustenta uma contribuição descritiva. A revisão deve concentrar-se em três pontos que afetam a leitura do resultado: o peso dado aos intervalos com poucas famílias efetivas, a validação das medidas de estoque e a precisão da comparação com Stanford. Uma identificação causal do efeito da IA seria uma pergunta adicional, dispensável para publicar a contribuição descritiva deste estudo.