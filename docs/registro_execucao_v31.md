# Registro de execução da rodada definitiva (protocolo v3.1)

Protocolo congelado no commit `cde9ef5` (código) e `23184eb` (manifesto `docs/congelamento_v3.json`), em 9/12/2026, antes de qualquer estimativa da rodada definitiva. Este arquivo registra tudo o que aconteceu na execução e não estava previsto no protocolo.

## Erro nas estimativas exploratórias da versão 1 (antes do congelamento)

As estimativas exploratórias da versão 1 (cerca de −3% para 22 a 25 anos e +20% para 18 a 21 anos, nas admissões do Q5 em relação ao Q1) vieram de um erro de indexação em `scripts/analise_caged.py`. A função `periodo()` devolve uma série com índice 0..n−1, e ela foi atribuída sem `.values` a uma tabela já filtrada; o pandas alinhou pelo índice e embaralhou os períodos entre as linhas. Com os quintis da própria versão 1, o contraste correto é −19,7%. O erro foi encontrado na rodada definitiva, ao investigar a diferença entre as duas versões, e corrigido no script exploratório em 9/12/2026. Todo o código da rodada definitiva usa `.values`; a análise da PNAD da versão 1 já usava. A identidade entre o coeficiente do PPML e a razão dos totais foi verificada em todas as estimativas definitivas.

## Desvios e correções de execução

1. **Memória.** O ambiente tem 7 GB. A PNAD e a etapa de cortes estouraram a memória e derrubaram o ambiente (o que também interrompeu o bootstrap da pré-tendência). Correções sem mudança de método: leitura da PNAD só com as colunas necessárias, cálculo da variância por linearização sem listas em Python, agregação dos cortes por período dentro do DuckDB, gravação por etapa e por faixa (com retomada).
2. **PNAD, valores ausentes.** Colunas booleanas com valor ausente (`pd.NA`) impediam a classificação formal/informal; tratadas como falso (`fillna(False)`), o que corresponde a "não ocupado" ou "não informal" conforme o caso.
3. **Escolaridade nos cortes.** O painel de cortes, construído antes do congelamento, usava uma escala errada dos códigos de grau de instrução do Novo CAGED. A dimensão foi refeita dos microdados com a escala oficial (1 a 5 até fundamental completo; 6 e 7 médio; 8 superior incompleto; 9, 10, 11 e 80 superior completo ou mais) em `data/processed/painel/caged_instrucao.parquet`. Os resultados de escolaridade publicados são os desta versão corrigida.
4. **Gradientes da OIT.** O protocolo previa os gradientes como sensibilidade sem detalhar os grupos. Execução: 1 = não exposto, 2 = exposição mínima, 3 = gradiente 1, 4 = gradiente 2, 5 = gradientes 3 e 4.
5. **Validação da regra da moda.** Implementada deixando de fora a própria família: para cada família com correspondência exata, a ISCO-08 prevista é a mais frequente (ponderada pelo emprego) entre as demais famílias do mesmo subgrupo. Resultado: 32% dos vínculos testados mudariam de quintil.
6. **Salários.** A mediana usa as declarações no prazo e fora do prazo (MOV e FOR); exclusões (EXC) não são subtraídas no cálculo da mediana.
7. **Bootstrap.** 999 réplicas por faixa; na faixa de 14 a 17 anos, 4 réplicas não convergiram e foram descartadas (995 válidas).
8. **Região 9** (não identificada) não tem dados suficientes e aparece como ausente nos cortes.
9. **Alternativas das linhas M.** Só 7 das linhas de confiança M têm código alternativo explícito no arquivo; o cenário usa essas 7.
