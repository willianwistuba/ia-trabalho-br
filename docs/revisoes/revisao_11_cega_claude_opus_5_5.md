Parecer
1. Identificação

Manuscrito: "Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026"
Tipo: artigo empírico quantitativo, declaradamente descritivo, com protocolo de análise e emendas
Materiais examinados:

artigo, versão 1, 15 p.
protocolo de análise, versão 3.9, 19 p.
material suplementar (apêndice de resultados v3.1), 10 p.

Data: 9 de dezembro de 2026

2. Síntese do manuscrito

O artigo compara a evolução das admissões celetistas (Novo CAGED) em ocupações do quintil mais exposto (Q5) e do menos exposto (Q1) ao índice de exposição potencial da OIT. A comparação vai de nov/2021–out/2022 (P0) a nov/2025–out/2026 (P4), em oito faixas etárias, com PPML e erros agrupados por família da CBO.

O contraste principal é de -13,4% em todas as idades e de -17,8% entre 22 e 25 anos, e persiste dentro de setores. Uma longa série de análises exploratórias, registradas em emendas, conclui três coisas:

a divergência começa antes do lançamento do ChatGPT;
no agregado, ela depende de poucas famílias manuais do Q1;
ela não se separa da digitalização prévia e da teletrabalhabilidade.

O artigo conclui que há um fato descritivo cuja origem os dados não identificam, e que a divergência está nos fluxos, e não no emprego.

3. Avaliação geral

O manuscrito tem méritos raros:

separa com cuidado o fato descritivo da atribuição causal;
verifica a identidade entre o coeficiente do PPML e a razão dos totais;
relata testes de equivalência e efeitos mínimos detectáveis;
publica resultados que enfraquecem a própria narrativa: concentração em poucas famílias, data de início, colinearidade com digitalização e teletrabalho, e a medida de uso observado.

Refiz as contas centrais e elas conferem:

crescimento total: 1,024/1,182 - 1 = -13,4%;
queda do Q5 entre 22 e 25 anos: 692/782 - 1 = -11,5%;
razão Q5/Q1 entre 22 e 25 anos: 0,885/1,076 - 1 = -17,8%;
valores por habitante: -6,2% e +14,1%;
cenários das Tabelas XI e XII: por exemplo, -0,196 - 4 × 0,059 = -0,432;
frações da Tabela XV;
soma das camadas da Tabela II: 94,33%.

Não encontrei problema estrutural. O desenho sustenta o que o artigo diz querer estabelecer.

O problema mais importante é de calibração. Algumas afirmações que vão ao resumo e às conclusões são mais firmes do que as análises que as apoiam. Isso vale para:

a data de início;
a tese "fluxos e não emprego";
a comparação entre idades.

Além disso, as regras de leitura fixadas nas emendas foram aplicadas de modo desigual em dois casos. Tudo isso é reparável com reanálises pontuais e nova redação.

Não precisam ser alterados: o modelo principal, a correspondência CBO–ISCO, a estratégia de inferência com bootstrap e a moldura descritiva geral.

4. Problemas principais reparáveis

1. A data de início depende de uma referência que o próprio protocolo considerou pouco confiável.

Localização: Resumo; seção IV.L; Fig. 3; segunda conclusão; apêndice, "Série mensal".

O problema:

Na série mensal, cada mês é comparado com o mesmo mês de nov/2020–out/2021.
Esse é o período que o protocolo excluiu do modelo principal pela transição de cobertura do CAGED (seções 2.2 e 5.3). É também o ano da recuperação pós-pandemia, visível no bloco R21 da RAIS.
Com efeitos fixos de ocupação × mês do ano, uma recuperação forte do Q5 no segundo semestre de 2021 faria jul–out/2022 parecer baixo por causa da referência, e não da dinâmica de 2022.
Não há medida de incerteza para as médias por período, para a fração "80%" nem para a data de quebra (maio de 2022), nem no texto nem no apêndice. Os erros-padrão mensais vão de 0,03 a 0,09, e a diferença entre as médias de jan–jun e jul–out/2022 é de cerca de 0,05.

Recálculo:

todas as idades: (-0,043 - 0,008)/(-0,055 - 0,008) = 0,81;
22 a 25 anos: (-0,053 - 0,003)/(-0,045 - 0,003) = 1,17.

O "todo ele" de 22 a 25 anos repousa sobre um denominador de 0,048.

Consequência: uma das afirmações do resumo, "começa antes do lançamento", depende de escolhas de referência não testadas.

Correção: reestimar a série com referência num ano posterior à transição, por exemplo comparando cada mês de 2022 com o mesmo mês de 2023 ou de 2024. Os dados já estão em mãos. Também é preciso relatar intervalos, por bootstrap de famílias, para as médias, para a fração e para a data de quebra. Até lá, sugiro a redação "a série sugere que a divergência começou antes do lançamento".

Tipo: robustez recomendável, mais correção necessária de redação.

2. A tese "a divergência está nos fluxos, e não numa redução do emprego" escolhe uma entre quatro medidas de estoque que divergem.

Localização: Resumo; IV.N, "Taxas com estoque do período"; IV.P, "Estoque nos estabelecimentos maiores"; Discussão; quinta conclusão; apêndice, seções 9 e 10.

O problema: as medidas de estoque formal relativo apontam em direções diferentes.

Fonte	Variação da razão Q5/Q1	Período
Saldo acumulado do CAGED	-11,8% (1,12/1,27 - 1)	P0 a P4
RAIS, todos os portes	-4,9%	2021 a 2025
RAIS, 50 ou mais empregados	-3,1%	2021 a 2025
PNAD, ocupados formais	+4,5%	P0 a P4
A conclusão adota a RAIS de estabelecimentos com 50 ou mais empregados. A premissa de que eles foram menos afetados pelo eSocial não é demonstrada com os dados.
O diagnóstico da quebra no apêndice (seção 9) é só por quintil. Ele mostra excesso, em 2022, de +3,9 pontos no Q1 e de +3,0 no Q5. A própria quebra move a razão em cerca de 0,9 ponto, quase um terço do efeito de 3% discutido.
O protocolo (seção 10) prometia decompor a quebra por porte, faixa, seção e regime, e aplicar uma regra de leitura. Não localizei nenhuma das duas coisas.
A expressão "ritmo parecido com o de 2019 a 2021" não confere. A queda de 3,8% de 2019 a 2021 ocorreu em dois anos e atravessa a pandemia: a razão caiu 2,6% em 2020 e subiu 2,7% de 2020 para 2021. A queda de 3,1% de 2021 a 2025 levou quatro anos. Em termos anuais, são cerca de 1,9% contra 0,8%, e a primeira não é tendência.

Correção: apresentar as quatro medidas lado a lado, reportar o diagnóstico por porte previsto no protocolo e reescrever a conclusão. Uma redação possível: "as fontes de estoque divergem; nos estabelecimentos maiores da RAIS e na PNAD, não há sinal de perda relativa comparável à das admissões".

Tipo: correção necessária na redação; robustez recomendável no diagnóstico por porte.

3. Duas regras de leitura fixadas antes de rodar foram aplicadas de modo desigual.

Localização: IV.K; IV.P, "Trabalho em casa praticado"; Tabela XVI; apêndice, seção 11.

(a) Trabalho em casa praticado.

Na amostra própria, o contraste-base é de -12,6%. Com o controle pela parcela em casa e sua variação, cai a -6,1% (p = 0,18). Em logaritmos, vai de -0,135 a -0,063, uma redução de 53%.
Só com a parcela em P0, cai a -4,8% (p = 0,28).
Entre 22 e 25 anos, vai de -17,4% a -8,8% (p = 0,067), uma redução de 52%.
Pelo critério da emenda 3.2 ("perde significância e cai à metade ou mais"), a leitura seria a mesma do teletrabalho potencial. O artigo, porém, conclui que "o teletrabalho praticado não explica a divergência", apoiado no estrato com menos de 5% em casa.
A Tabela XVI compara o controle implicitamente com a base de -13,4%, e não com a base pareada de -12,6%.

(b) Retirada das cinco maiores ocupações do Q5. Entre 35 e 40 anos, o valor-p ajustado é de 0,053. A emenda 3.3 B fixa que, nesse caso, "o texto diz" que o resultado depende de poucas ocupações e quais são. O artigo relata o número, mas não a leitura.

Correção: aplicar as regras como fixadas, ou justificar expressamente o desvio. Se o texto integral da emenda 3.8 trouxer outra regra para o item M, citá-la.

Tipo: correção necessária.

4. As conclusões sobre idade vão além dos testes e dependem do estimando.

Localização: IV.C; Tabela IV; Discussão; nona conclusão; apêndice, "Teste direto entre idades com outras referências".

O que o artigo afirma que os testes não sustentam:

"Os jovens divergem mais que os trabalhadores de 41 anos ou mais": contra 50 anos ou mais, o resultado é -10,3%, com IC de -29,9% a +2,9%, que inclui zero. Só o contraste contra 41–49 exclui zero.
"Não mais que os de 31 a 40": a faixa 35–40 nunca foi referência isolada, e não rejeitar a hipótese contra 31–34 não demonstra igualdade.

Os dois estimandos do mesmo contraste divergem:

Contraste	Tabela IV (PPML)	Razão dos totais (bootstrap)
22–25 contra 31–49	-3,0%	-6,4%
26–30 contra 31–49	-4,9%, IC [-9,2; -0,4]	-6,8%, IC [-12,8; -3,4]

Pelo segundo estimando, o contraste de 26 a 30 anos exclui zero e inclui -10%. Isso inverte a conclusão de que "os dados descartam diferenças de 10% ou mais".

Correção: restringir as frases ao que cada contraste mostra, explicar a diferença entre os estimandos e declarar que a equivalência de 26 a 30 anos depende do estimando. As referências alternativas foram escolhidas depois e sem correção de multiplicidade, o que também deve ser dito.

Tipo: correção necessária.

5. Problemas secundários

5. Medida "Exposição observada (AEI)" sem definição. Ela não aparece nos métodos (II.B lista só o uso observado) nem no protocolo (seção 3). Mesmo assim, o apêndice (seção 5) a lista entre as "Sensibilidades pré-especificadas", e a Tabela VII a usa como limite do intervalo de robustez (-21,2%). É preciso defini-la e informar quando foi especificada.

6. "Queda" de 2015 inferida de um nível. R15 é o primeiro bloco da série. O coeficiente de -0,13 em relação a R19 mostra um nível baixo, e não uma queda observada. A Discussão ("já caiu dessa ordem de grandeza em 2015") contradiz o resumo ("só ocorreram em torno da pandemia").

7. "Só chega a 65% a 70%" vale apenas para todas as idades. Entre 22 e 25 anos, as frações com tendência e pandemia são de 28% e 25% (Tabela XV).

8. Taxas sobre o estoque fixo de 2021 são reescalonamento. A razão é idêntica por construção: (0,61/0,69)/(1,12/1,04) - 1 = -17,9%, praticamente igual à razão das contagens (-17,8%). Convém dizer isso para não sugerir evidência adicional.

9. Resultado de 14 a 17 anos ausente do resumo e das conclusões. Pela regra adotada na emenda 3.8, esse resultado pré-especificado passa a ser divergência significativa e positiva (Holm 0,002). Além disso, a frase "os valores-p ficam maiores" com o score bootstrap não vale para essa faixa.

10. Valores-p da comparação setorial omitidos. A coluna "Setor" da Tabela III não traz valores-p. No apêndice, a faixa de 50 anos ou mais é significativa dentro do setor (-13,5%, Holm 0,031), embora seja inconclusiva no contraste nacional. Isso é relevante para a pergunta sobre os jovens.

11. Relatos divergentes da exploração inicial. O artigo, nas limitações, atribui a ausência de divergência na exploração inicial a um erro de indexação. O registro do protocolo (versão 1, seção 23) atribui o desaparecimento do efeito à mudança de especificação. É preciso conciliar os dois relatos.

12. Critério de escolha dos contrastes da Tabela VI. Os contrastes 1.000+ e 500+ contra 1 a 9 empregados e Sudeste contra demais parecem escolhidos depois da Tabela V. Convém declarar o critério.

13. Alcance da generalização. A frase "estudos ... aqui ou em outros países" estende a outros países uma colinearidade medida só com o emprego brasileiro. Sugiro "pelo menos no Brasil".

14. Densidade do texto. São 16 tabelas e o detalhamento de oito emendas no corpo do artigo, o que dilui a mensagem central. Sugiro levar parte das emendas ao suplemento.

6. Aderência ao protocolo

O núcleo pré-especificado foi cumprido:

teste principal, comparação setorial e teste entre idades;
os desvios foram declarados (Holm da rodada; sete ocupações M; referência da série mensal).

Compromissos não localizados ou problemáticos:

Compromisso (seção do protocolo)	Situação
Coeficientes trimestrais de 2021T1 a 2021T3 com intervalos, e diagnóstico da PNAD de 2019 (7.3)	não localizados no artigo nem no apêndice
Vínculos que mudam de quintil em cada variante de correspondência; as dez maiores linhas M uma a uma (4.5)	alterado e declarado (sete ocupações); contagens não localizadas
Diagnóstico da quebra da RAIS por faixa, porte, seção e regime, com regra de leitura (10)	parcial: só por quintil, no apêndice; regra não aplicada no texto
Admissões em células com estoque zero (9.2)	não localizado
Células e famílias excluídas por separação (6)	parcial: ocupações e vínculos, no apêndice
"Exposição observada (AEI)" como sensibilidade pré-especificada	rotulada assim sem previsão no protocolo (problema 5)
Regras de leitura das emendas	aplicadas, exceto os dois casos do problema 3

Esses itens podem estar no repositório, que não examinei. Os itens não localizados podem ser falha de reporte, e não de execução.

7. Perguntas aos autores
Por que o score bootstrap dá, entre 14 e 17 anos, valor-p menor que o assintótico (menos de 0,001 contra 0,026), ao contrário das demais faixas? O procedimento impõe a hipótese nula e lida com a forte desigualdade de tamanho entre famílias?
Na validação cruzada com Q1 e Q5, acrescentar a nota aumenta o erro em 20,3% (14,7% entre 22 e 25 anos), enquanto o texto relata só os 1,5% da amostra completa. Isso indica sobreajuste com poucas famílias, e por que esses números ficaram fora do texto?
Onde está a "regra fixada" para o estoque nos estabelecimentos maiores (emenda 3.8 N)? O trecho do protocolo não a traz.
Por qual mecanismo a valorização do mínimo favoreceria as contratações das ocupações com salários perto dele?
As amostras das Tabelas IX e XIII são idênticas, dado que os valores sem controle coincidem?
8. Recomendação

Revisão maior. Não há problema estrutural. Mas três afirmações do resumo e das conclusões (data de início, fluxos contra estoque, idades) precisam de reanálise pontual ou de reformulação, e duas regras de leitura precisam ser reaplicadas. Nada disso exige novos dados.

Prioridades:

Reformular a tese de estoque e as conclusões sobre idade (problemas 2 e 4). Correção necessária.
Aplicar as regras de leitura de forma uniforme (problema 3). Correção necessária.
Refazer a série mensal com referência fora da transição e com intervalos (problema 1). Robustez recomendável.
Fazer o diagnóstico da quebra da RAIS por porte (problema 2). Robustez recomendável.
Definir a "exposição observada" e reportar os itens da seção 6. Correção necessária.

Extensões futuras, que não pesam na decisão: painel de transições da PNAD e suplemento de teletrabalho, ambos já declarados.

9. Limitações desta avaliação

Material não examinado:

o repositório não foi aberto, nem os arquivos citados (texto integral da emenda 3.8, registro de execução, CSVs);
as figuras foram lidas a partir do texto extraído;
não houve pesquisa externa, de modo que referências, novidade e normas de revista não foram checadas;
a cronologia dos commits é declaração, não verificação.

Dimensões examinadas sem problema material:

correspondência de classificações;
identidade do PPML;
cálculos de crescimento;
cenários de tendência;
decomposições por escolaridade e porte;
tratamento do CNPJ na PNAD.

Pendências e uma ressalva sobre a independência (fora do parecer):

Pendências: não houve formulário nem categorias de revista, nem acesso ao repositório. Os pontos da seção 6 só podem ser confirmados lá.
Ressalva: a nota de transparência do artigo diz que o código e a primeira redação foram produzidos com o Claude Opus 5.5, que é o modelo que fez este parecer. A avaliação foi cega quanto à identidade do autor e independente de pareceres anteriores, mas não é independente quanto ao modelo. Vieses compartilhados com quem redigiu o texto podem ter passado despercebidos. Para uma rodada realmente independente, convém combiná-la com um parecerista humano ou com um modelo de outra família.