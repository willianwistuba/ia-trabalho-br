# Emenda 3.3 ao protocolo (janela anterior longa e explicações alternativas)

Data: 9/12/2026. Versionada **antes** de coletar os dados novos e de rodar as análises descritas aqui. Tudo o que vem desta emenda é complementar ao protocolo 3.1 e aparece no artigo como tal.

## Motivação

Depois da emenda 3.2, ficaram duas fragilidades: (i) a janela anterior ao ChatGPT tem só sete trimestres no Novo CAGED, em parte na pandemia; (ii) há explicações alternativas plausíveis não testadas. Esta emenda trata das que os dados públicos permitem testar.

## A. Janela anterior longa com a RAIS (2014 a 2021)

**Por que a RAIS.** A RAIS de cada ano traz todos os vínculos que existiram no ano, com o mês de admissão, a CBO 2002, a idade e o tipo de vínculo. As admissões celetistas de cada mês podem ser contadas desde muito antes de 2020, com a mesma classificação de ocupações e o mesmo quintil de exposição. A série da RAIS é estável até 2021; a quebra conhecida é a de 2022 e 2023 (migração das pequenas empresas para o eSocial). O CAGED antigo (até 2019) não é usado: a mudança para o Novo CAGED em 2020 quebra a série, e a RAIS cobre o mesmo período sem essa quebra até 2021.

**Dados.** RAIS vínculos de 2014 a 2021 (2019 a 2021 já coletados; 2014 a 2018 coletados agora pelo mesmo procedimento). Admissão: vínculo com mês de admissão de 1 a 12 no ano da RAIS e tipo de vínculo celetista (mesma lista de tipos usada para os pesos). Contagem por CBO, faixa etária e mês de admissão.

**Períodos.** Blocos de 12 meses de novembro a outubro, como no artigo: R15 = nov/2014 a out/2015, R16, R17, R18, R19 = nov/2018 a out/2019 (último ano antes da pandemia, **referência**), R20 = nov/2019 a out/2020, R21 = nov/2020 a out/2021. (O bloco P0 do artigo, nov/2021 a out/2022, depende da RAIS de 2022, que tem a quebra; ele não entra.)

**Modelo.** PPML com efeitos fixos de ocupação e de bloco e interações quintil × bloco (referência R19), oito faixas e todas as idades, erros por família da CBO, mesmo quintil e mesmos pesos do artigo.

**Estatísticas fixadas antes de rodar.**
1. Coeficientes $\hat\beta_{5,b}$ de cada bloco (estudo de evento anterior ao ChatGPT).
2. Tendência pré-pandemia: inclinação anual $\hat\delta_R$ da razão Q5/Q1, estimada com os blocos R15 a R19 (efeito fixo de ocupação e de bloco, Q5 × tempo linear; só Q1 e Q5).
3. Cenário: $\hat\beta_{5,\mathrm{P4}} - 4\,\hat\delta_R$ (P4 fica quatro anos depois de P0). O intervalo combina as duas variâncias, tratando as estimativas como independentes (bases e anos diferentes).
4. Ciclo de juros: variação de $\hat\beta_5$ entre R15 e R17 (recessão de 2015 e 2016, Selic de 14,25%), descritiva.

**Leitura fixada antes de rodar.**
- Se $\hat\delta_R$ for pequeno e não significativo e o intervalo do cenário excluir zero nas faixas em que a divergência é significativa, o artigo dirá que **a tendência de 2015 a 2019 não explica a divergência**.
- Se $\hat\delta_R$ for negativo e significativo e o cenário incluir zero, o artigo dirá que **uma tendência anterior de longo prazo pode explicar a divergência**.
- Casos intermediários: descritos com os números.

**Ponte entre as bases.** Nos anos em que as duas existem sem quebra (nov/2019 a out/2021), comparar as admissões da RAIS e do Novo CAGED por ocupação: correlação e razão RAIS/CAGED no Q1 e no Q5. Se a razão diferir mais de 5% entre Q1 e Q5, isso será declarado como limite da comparação.

## B. Influência de ocupações individuais

Como o coeficiente reproduz a razão dos totais, o efeito de retirar uma ocupação pode ser calculado exatamente. Para todas as idades e para 22 a 25 anos: $\hat\beta$ sem cada ocupação, uma por vez; publicar o mínimo, o máximo e as cinco ocupações cuja retirada mais move o resultado. Além disso, PPML completo (com inferência) (a) sem a família 4223 (operadores de telemarketing) e (b) sem as cinco maiores ocupações do Q5 em vínculos de 2021.
**Leitura:** se alguma retirada isolada levar $|\hat\beta|$ abaixo da metade do original, ou se (a) ou (b) perderem a significância de Holm nas faixas de 22 a 40 anos, o artigo dirá que o resultado **depende de poucas ocupações** e quais são.

## C. Contratação como pessoa jurídica (PNAD)

Na PNAD, com o mesmo contraste e a mesma inferência do artigo (Q5 contra Q1, P0 a P4), duas novas contagens de ocupados: (a) empregados do setor privado com carteira; (b) empregadores e trabalhadores por conta própria **com CNPJ**.
**Leitura:** se (b) crescer significativamente mais no Q5 que no Q1 enquanto (a) não crescer, o artigo dirá que os dados são **compatíveis com substituição de carteira por CNPJ**. Caso contrário, que essa explicação não encontra apoio na PNAD.

## D. Volta ao normal depois da recuperação pós-pandemia

Medida: crescimento das admissões da ocupação no ano-base em relação ao ano anterior, $g_o = \ln(A_{o,\mathrm{P0}}/A_{o,\mathrm{Pm1}})$, com Pm1 = nov/2020 a out/2021 (Novo CAGED). Modelo principal acrescido de $g_o$ × período, como no controle de teletrabalho, na mesma amostra (ocupações com admissões nos dois anos).
**Leitura:** a mesma regra do teletrabalho (perda de significância e queda de pelo menos metade = parte relevante da divergência acompanha a volta ao normal). Declarado de antemão: $g_o$ usa P0, o que cria correlação mecânica com a variação seguinte (regressão à média); por isso o resultado é lido como limite, não como teste definitivo.

## Fora desta emenda

Juros e crédito como canal direto (exigiria medidas de sensibilidade setorial ao crédito) e transições individuais no painel da PNAD continuam como trabalho futuro. A digitalização anterior à IA generativa é coberta indiretamente pela tendência de 2015 a 2019 (parte A).
