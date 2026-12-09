# Emenda 3.7 ao protocolo (respostas à oitava rodada de revisão)

Data: 9/12/2026. Versionada **antes** das análises. A oitava rodada foi cega (GPT 6.2 em conversa temporária, só com o artigo e o protocolo 3.6), com uma nota explicativa do revisor. Ambas em `docs/revisoes/`. Todas as análises abaixo são **exploratórias**.

## A. Modelo de ciclo calibrado antes de 2022 (teste prioritário)

Pergunta: um modelo que aprende, só com dados anteriores ao ChatGPT, como a razão entre as admissões do Q5 e do Q1 responde ao ciclo econômico prevê a divergência de P0 a P4?

- **Dados de estimação:** admissões celetistas mensais da RAIS (mês de admissão), por ocupação, jan/2015 a dez/2021, Q1 e Q5, todas as idades e 22 a 25 anos.
- **Indicador de ciclo $C_t$, fixado agora:** variação em 12 meses do logaritmo do IBC-Br sem ajuste sazonal (Banco Central, SGS 24363). Sensibilidade: variação em 12 meses do logaritmo das admissões celetistas totais (todos os quintis) da mesma base.
- **Modelo:** PPML com efeitos fixos de ocupação × mês do ano e de mês-calendário, e o termo $\theta\,\mathbb{1}\{Q5\}\,C_t$. Erros por família da CBO. Duas janelas de estimação: 2015 a 2019 (sem pandemia) e 2015 a 2021.
- **Previsão:** divergência prevista de P0 a P4 = $\theta\,(\bar C_{P4} - \bar C_{P0})$, com $\bar C$ a média do indicador nos meses do período (o IBC-Br vai até set/2026). Intervalo pela variância de $\theta$. Comparação com o observado ($\hat\beta_{5,P4}$ = −0,144 em todas as idades; −0,196 em 22 a 25).
- **Validação fora da amostra:** com $\theta$ estimado em 2015 a 2019, prever a variação da razão de 2019 para 2020 (pandemia) e de 2020 para 2021, e comparar com o observado na RAIS.
- **Variante com tendência:** acrescentar $\mathbb{1}\{Q5\} \times t$ (linear) na estimação e na previsão.

**Leitura fixada.** Se a divergência prevista cobrir metade ou mais da observada e o modelo acertar o sinal e a ordem de grandeza da pandemia na validação: a sensibilidade cíclica anterior explica parte relevante da divergência (cenário A do revisor). Se a prevista for pequena, de sinal contrário ou com intervalo que exclui o observado: a dinâmica cíclica anterior, nesta forma, não explica a divergência (cenário B). Casos intermediários: descritos.

## B. Inferência sob concentração ocupacional

- **Bootstrap por família da CBO** do contraste principal (razão dos totais, igual ao PPML), 9.999 réplicas, sorteando famílias com reposição; intervalo por percentis; todas as idades e 22 a 25 anos.
- **Retirada de uma família inteira por vez:** mínimo, máximo e as cinco famílias que mais movem o contraste; erro-padrão por *jackknife* de famílias.
- **Leitura:** se o intervalo por bootstrap incluir zero onde o intervalo assintótico não inclui, ou se alguma retirada levar o contraste a menos da metade, o texto dirá que a inferência depende de poucas famílias.

## C. Diagnósticos

- Matriz de transição entre o quintil da OIT e o da medida de uso observado do AEI, ponderada pelos vínculos de 2021.
- Participação das declarações excluídas (EXC) nas admissões do Q1 e do Q5 em P0 e P4, para dimensionar o efeito de não descontá-las nos salários.

## D. Texto

Apresentar o achado sobre os índices de exposição (que ordenam as ocupações quase como características anteriores à IA) como resultado, e não só como limitação; "confirmatório" passa a "pré-especificado em relação à rodada definitiva, depois da exploração inicial"; a frase da introdução sobre os jovens passa a hipótese; distinguir disponibilidade, adoção e uso; CNPJ como mudança de composição, com a pejotização como hipótese; justificar a margem de equivalência.
