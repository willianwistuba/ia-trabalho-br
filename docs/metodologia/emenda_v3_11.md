# Emenda 3.11: medida de uso da Anthropic por trabalhador

Registrada em 9/12/2026, antes de qualquer estimativa com a medida descrita aqui. Exploratória, como as emendas 3.2 a 3.10.

## Motivo

A 13ª revisão cega apontou, e o código confirmou, que a medida de uso do Anthropic Economic Index usada desde a versão 3.1 (`aei_uso`) é a parcela das conversas ligada às tarefas de cada ocupação, sem divisão pelo emprego. O estudo de Brynjolfsson, Chandar e Chen (versão de agosto de 2026, Fig. 5 e Fig. F.1) define os quintis de uso pela parcela das conversas ligada a cada ocupação dividida pelo emprego da ocupação no BLS, e trata como categoria à parte as ocupações cujas tarefas ficam todas abaixo do mínimo de conversas para aparecer nos dados. Esta emenda constrói a medida nesse formato, para que a comparação com o estudo americano use a mesma definição.

## Dados

- Uso: Anthropic Economic Index, release de 27/03/2025 (`task_pct_v2.csv`), o mesmo da versão 3.1, com a mesma regra para tarefas presentes em várias ocupações (divisão igual).
- Emprego: BLS, Occupational Employment and Wage Statistics, estimativas nacionais de maio de 2024 (`oesm24nat.zip`), emprego total por código SOC 2018 detalhado. Arquivo guardado em `data/raw/exposicao/bls_oews/`.

## Construção

1. Uso por código O*NET-SOC 2010 (taxonomia do AEI), como em `build_exposicao_cbo.py`.
2. Passagem para O*NET-SOC 2019 e SOC 2018 pelas tábuas já usadas no projeto; quando um código se liga a vários, o uso se divide igualmente.
3. Uso por trabalhador de cada SOC 2018: uso do SOC dividido pelo emprego do SOC no OEWS. SOC sem emprego no OEWS ficam fora.
4. Passagem para ISCO-08 pela tábua SOC 2010 × ISCO-08 já usada: em cada grupo ISCO, soma do uso dividida pela soma do emprego dos SOC ligados (o emprego e o uso de um SOC ligado a vários ISCO se dividem igualmente). Depois, para a CBO, pela mesma correspondência da medida principal.
5. Ocupações com uso zero formam a categoria à parte e ficam fora dos quintis, como no estudo americano. Os quintis são formados entre as demais, com os pesos de vínculos de 2021, pela mesma função da versão 3.1 (`quintis_blocos`).

## Estimação e relato

Mesmo modelo da sensibilidade `medida_aei_uso` da versão 3.1 (PPML, Q5 em relação a Q1, P0 a P4, erros agrupados por família da CBO), em todas as idades e entre 22 e 25 anos. Relatam-se a variação, o IC 95% assintótico e o valor-p bruto, a parcela dos vínculos do Q5 da OIT que fica no Q5 da nova medida e a parcela de vínculos na categoria de uso zero.

## Regra de leitura (fixada antes de rodar)

- Se o IC 95% de 22 a 25 anos excluir zero com sinal negativo: o texto diz que, com a medida de uso por trabalhador do estudo americano, a divergência também aparece.
- Se o IC incluir zero: o texto diz que a medida por trabalhador não confirma a divergência, sem afirmar ausência de diferença, e informa a largura do intervalo.
- Em qualquer caso, o resultado fica entre as análises exploratórias, ao lado das duas medidas da Anthropic já relatadas, e não altera o teste principal.
