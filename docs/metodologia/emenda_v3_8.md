# Emenda 3.8 ao protocolo (respostas à nona e à décima rodadas de revisão)

Data: 9/12/2026. Versionada **antes** das análises. As duas rodadas foram cegas, em conversas novas, só com o artigo e o protocolo 3.7, e com o mesmo pedido: GPT 6.2 (nona) e Gemini (décima). Pareceres em `docs/revisoes/`. Todas as análises abaixo são **exploratórias**.

## A. Data de início da divergência (mensal)

- PPML mensal no Novo CAGED, jan/2020 a out/2026, Q1 e Q5, todas as idades e 22 a 25 anos; efeitos fixos de ocupação × mês do ano e de mês-calendário; um coeficiente Q5 × mês, referência nov/2021 a out/2022 (P0, como no artigo). Erros por família da CBO.
- Médias dos coeficientes em jan–jun/2022, jul–out/2022 e nov/2022–jan/2023. Data de quebra por mínimos quadrados (uma quebra na média da série de coeficientes de jan/2021 a out/2026, aparando 15% em cada ponta).
- **Leitura fixada.** Se a quebra estimada cair antes de nov/2022, ou se jul–out/2022 já mostrar metade ou mais do nível de nov/2022–jan/2023 (em relação a jan–jun/2022), o início da divergência antecede o lançamento e o artigo deixa de associá-lo ao lançamento. Caso contrário, o início é compatível com o lançamento, o que continua não sendo prova de causa.
- Correção de texto: o primeiro trimestre depois da linha da Fig. 3 é out–dez/2022, com dois meses anteriores ao lançamento.

## B. Inferência por *score bootstrap* agrupado (Kline e Santos, 2012)

- Modelo de dois períodos (P0 e P4), que reproduz o contraste do artigo. Teste de H0: β = β0 pelo escore restrito, com pesos de Webb (seis pontos) por família da CBO, 9.999 réplicas. Valores-p para as oito faixas e todas as idades; Holm sobre as oito faixas. Intervalo de 95% por inversão do teste (todas e 22 a 25).
- **Leitura:** se alguma decisão de Holm mudar em relação à inferência assintótica, o artigo adota a do *bootstrap*.

## C. Concentração

- Quantas famílias, retiradas na ordem de influência, levam o contraste a metade e a zero.
- Estimando de peso igual por família: média simples, entre famílias, do log do fator de crescimento das admissões (Q5 menos Q1), com *bootstrap* por família.
- Retirada das cinco maiores ocupações do Q1; das cinco maiores famílias de cada lado; das duas coisas juntas.

## D. Peso pelo estoque

- Fator de crescimento das admissões de cada quintil como média dos fatores das ocupações ponderada pelos vínculos celetistas de 2021 (em vez das admissões de P0). *Bootstrap* por família.

## E. Salário mínimo

- Mordida por ocupação: salário médio de admissão em P0 em múltiplos do salário mínimo vigente no mês (R$ 1.100 em 2021; R$ 1.212 em 2022). É aproximação: o painel guarda médias por célula, não a distribuição individual.
- Contraste Q5 × Q1 dentro de faixas de mordida (até 1,5 mínimo; acima) e com controle por mordida × período.
- **Leitura:** se a divergência persistir nas duas faixas, a valorização do mínimo não a explica.

## F. Terceirização

- Contraste sem as admissões da Seção N da CNAE (atividades administrativas e serviços complementares). As divisões 78 e 81 não estão no painel; a Seção N inteira sai.

## G. Níveis por corte

- Crescimento das admissões do Q1 e do Q5, separadamente, em cada corte de escolaridade e porte.

## H. Faixa de referência do teste direto entre idades

- Teste direto de 22 a 25 e de 26 a 30 anos contra 31 a 34, 41 a 49 e 50 ou mais, como sensibilidade.

## I. Demografia

- População de 22 a 25 anos e de 14 anos ou mais na PNAD Contínua (soma dos pesos, média dos trimestres de cada período), de P0 a P4; queda absoluta do Q5 de 22 a 25 anos por habitante da faixa. A razão Q5/Q1 não muda, porque a população é a mesma para os dois grupos.

## J. Suporte comum sem linearidade

- Dentro de faixas de teletrabalhabilidade (efeitos fixos de faixa × período), um indicador dos decis 9 e 10 da nota em vez da nota contínua.

## K. Placebos históricos na RAIS

- Contrastes Q5 × Q1 (razão dos totais) para todos os pares de blocos R15 a R21 separados por três e por quatro anos; comparação com o contraste observado.

## L. Contribuição preditiva incremental

- Por ocupação, log do fator de crescimento das admissões (P0 a P4), ponderado pelas admissões de P0. Validação cruzada em dez partes, agrupada por família: erro com D e τ; com D, τ e a nota da OIT; com D, τ e o indicador do Q5. **Leitura:** redução do erro fora da amostra abaixo de 1% significa que a nota não acrescenta capacidade preditiva detectável a D e τ.

## M. Teletrabalho efetivamente praticado (PNAD)

- Na PNAD Contínua, parcela dos empregados com carteira que exercem o trabalho no próprio domicílio (V4022 = 4 ou 5), por ocupação COD, em P0 e em P4 (retorno ao presencial = variação).
- Passagem COD → ISCO-08 → CBO pela correspondência já usada no artigo. Contraste principal com controle por essa parcela × período e por sua variação × período; estratos.
- Limite: trabalho no domicílio não é o mesmo que teletrabalho; inclui trabalho manual em casa.

## N. Estoque da RAIS em estabelecimentos maiores

- Se a RAIS de 2023 em diante estiver disponível: vínculos celetistas ativos em 31/12, por quintil, em estabelecimentos com 50, 100 e 250 ou mais empregados, 2021 a 2024 (ou o último ano publicado). A quebra de 2022 e 2023 concentrou-se em empresas pequenas; o MTE desaconselha comparar 2023 com anos anteriores, e o resultado será lido com essa ressalva.

## O. Texto

- Resultados com controles colineares: "não separáveis com estes dados", com os intervalos, em vez de "não acrescentou informação".
- Jovens: inconclusivo em 22 a 25 anos, com a sensibilidade à faixa de referência.
- Crédito: restrito à medida usada (12 atividades).
- Ciclo: "reproduz", com o erro de validação.
- Mobilidade: resultado de contagens; com estoque estimado, as taxas quase não divergem.
- Distinguir monotonicidade, linearidade média e concentração nos extremos.
- Existem estatísticas setoriais públicas de uso de IA (PINTEC Semestral, só indústria com 100 ou mais pessoas; TIC Empresas); corrigir a frase sobre ausência de medida pública.
- 621 famílias (todas as ocupações com emprego) e 560 (as do Q1 e do Q5).
- Apêndice com as saídas pré-especificadas da versão 3.1 que estão no repositório e não no texto (Bonferroni, 90%, TOST, margem de 5%, camada 3, moda, linhas M, aprendiz, intermitente, separação).
- Índice de 2025 aplicado a todo o período; população-alvo da inferência; salários de admissão como composição dos contratados.

## Não executado, com motivo

Painel de transições da PNAD; Censo da Educação Superior; aberturas de MEI e SLU; plataformas digitais; PINTEC e TIC por setor (cobertura só da indústria com 100 ou mais pessoas, onde estão poucas admissões do Q5); simulação ampla de correspondências; auditoria externa dos commits.
