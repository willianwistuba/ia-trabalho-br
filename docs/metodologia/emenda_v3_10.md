# Emenda 3.10 ao protocolo (respostas à décima primeira e à décima segunda rodadas)

Data: 9/12/2026. Versionada **antes** das análises. As duas rodadas foram cegas, em conversas novas, com o artigo, o protocolo 3.9 e o material suplementar e o mesmo pedido: Claude Opus 5.5, esforço médio (décima primeira; o parecer registra que não é independente quanto ao modelo, porque o artigo foi redigido com o mesmo modelo) e GPT 6.2 (décima segunda). Pareceres em `docs/revisoes/`. Todas as análises abaixo são **exploratórias**.

## A. Data de início com outras referências e com incerteza

- A série mensal é recalculada pela razão dos totais por mês, que é idêntica ao coeficiente do PPML com efeitos fixos de ocupação × mês do ano (identidade conferida na referência original). Referências: nov/2020–out/2021 (a do artigo), nov/2022–out/2023 e nov/2023–out/2024. Em cada uma, a série é centrada na média de P0.
- Estatísticas: médias de jan–jun/2022 (A), jul–out/2022 (B) e nov/2022–jan/2023 (C); B − A; fração (B − A)/(C − A); data de quebra por mínimos quadrados em nov/2021–dez/2023. Intervalos de 95% por *bootstrap* de famílias da CBO (1.999 réplicas), todas as idades e 22 a 25 anos.
- **Leitura fixada:** o texto mantém "a divergência começa antes do lançamento" só se, nas três referências, B − A for negativo com intervalo que exclui zero. Caso contrário, passa a "a série sugere que a divergência começou antes do lançamento", com os intervalos.

## B. Diagnóstico da quebra da RAIS por porte

- Excesso da variação do estoque celetista da RAIS (31/12) sobre o saldo do Novo CAGED no mesmo ano, em % do estoque do ano anterior, por quintil (Q1, Q5) e porte do estabelecimento (até 49; 50 ou mais; 250 ou mais), em 2022, 2023, 2024 e 2025 (porte da RAIS e do CAGED, nas faixas comuns).
- **Leitura fixada:** a premissa de que os estabelecimentos com 50 ou mais empregados foram menos afetados vale se o excesso absoluto médio de 2022 e 2023 nesse porte for menor que a metade do excesso nos estabelecimentos com até 49. Se não valer, o texto não usa essa premissa.

## C. Quatro medidas de estoque lado a lado

- Variação da razão Q5/Q1: saldo acumulado do CAGED (P0 a P4), RAIS em todos os portes, RAIS com 50 ou mais empregados (2021 a 2025) e ocupados formais na PNAD (P0 a P4). Sem regra de decisão: o texto descreve a divergência entre as fontes.

## D. Reposição e expansão

- Identidade do CAGED: admissões = desligamentos + saldo. Para Q1 e Q5, em P0 e P4, a variação das admissões é decomposta na variação dos desligamentos (reposição) e na do saldo (expansão líquida), em todas as idades e entre 22 e 25 anos. Descritivo, sem teste.

## E. Contribuição das famílias, com trajetórias absolutas

- As cinco famílias do Q1 e as cinco do Q5 com mais admissões em P0: admissões em P0 e P4, variação e participação na variação do grupo. Resultado central, e não só robustez.

## F. Bases pareadas

- Toda especificação com amostra própria (trabalho em casa, salário mínimo, Seção N) é comparada com o contraste na mesma amostra, que passa a constar da tabela.

## G. Texto

- Leitura do trabalho em casa praticado pela regra da emenda 3.2 (com o controle, a estimativa cai à metade e perde significância); o estrato com menos de 5% em casa é relatado como resultado à parte.
- Retirada das cinco maiores ocupações do Q5 entre 35 e 40 anos (p de Holm 0,053): leitura da emenda 3.3 B, com as ocupações nomeadas.
- Idades: cada frase restrita ao contraste que a sustenta; os dois estimandos do teste direto (PPML e razão dos totais) explicados; as referências alternativas declaradas como escolhidas depois e sem correção de multiplicidade.
- Estoque: sem "pela regra fixada" (a emenda 3.8 N não fixou regra); comparação anualizada com 2019–2021.
- Inferência: o contraste é uma estatística da população registrada; os intervalos supõem um modelo de choques por família e são apresentados como sensibilidade inferencial.
- Data de início e persistência separadas; a persistência não é tratada como evidência da IA.
- Demais pontos de redação dos dois pareceres (14 a 17 anos, 2015, fração do ciclo por idade, taxas sobre estoque fixo, valores-p setoriais, critério da Tabela VI, generalização, definição da "exposição observada", conciliação do relato da exploração inicial).
