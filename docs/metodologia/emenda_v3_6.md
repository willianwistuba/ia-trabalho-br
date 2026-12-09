# Emenda 3.6 ao protocolo (crédito e juros)

Data: 9/12/2026. Versionada **antes** de estimar. Análise **exploratória**, pedida na sétima rodada de revisão e declarada como não executada na emenda 3.5.

## Pergunta

A divergência entre ocupações mais e menos expostas é maior nos setores que dependem mais de crédito? Se for, isso é compatível com um canal de juros (a Selic subiu de 2% em 2021 para 13,75% em 2022 e ficou alta), e não com a exposição à IA em si.

## Medida, fixada antes de 2022

Dependência de crédito do setor: $C_s$ = saldo das operações de crédito por atividade econômica em dezembro de 2021 (Banco Central, SGS) dividido pelo valor adicionado do setor em 2021 (IBGE, Contas Nacionais Trimestrais, tabela 1846 do SIDRA, soma dos quatro trimestres a preços correntes). Doze atividades, com esta correspondência às seções da CNAE:

| Atividade | Séries SGS | Seções CNAE |
|---|---|---|
| Agropecuária | 22027 | A |
| Extrativas | 27749 | B |
| Transformação | 22043 − 22030 − 22034 − 27749 | C |
| Eletricidade, gás, água | 22034 | D, E |
| Construção | 22030 | F |
| Comércio | 22036 | G |
| Transporte | 22037 | H |
| Informação e comunicação | 27739 | J |
| Financeiras | 27742 | K |
| Imobiliárias | 27738 | L |
| Outros serviços | 27740 + 27741 | I, M, N, P, Q, R, S, T |
| Administração pública | 22039 | O |

Se alguma série não tiver valor em dez/2021, usa-se o mês disponível mais próximo e isso é registrado. O crédito é o tomado pelas empresas do setor; o indicador mede dependência de crédito bancário, não sensibilidade a juros em geral.

## Modelos (admissões, Q1 e Q5, todas as idades e 22 a 25 anos)

Unidade: ocupação × seção da CNAE; efeitos fixos da unidade e de seção × período (o que absorve o choque comum de cada setor); erros por família da CBO.

1. **Interação contínua (P0 e P4):** $\mathbb{1}\{Q5\}\mathbb{1}\{P4\}$ e $\mathbb{1}\{Q5\}\mathbb{1}\{P4\} \times z_s$, com $z_s$ = $C_s$ padronizado (média e desvio ponderados pelas admissões de Q1 e Q5 em P0). O coeficiente $\theta$ diz quanto a divergência muda a cada desvio-padrão de dependência de crédito.
2. **Dois estratos:** setores acima e abaixo da mediana de $C_s$ (ponderada pelas admissões de P0); divergência estimada em cada um e diferença entre elas (interação).
3. **Trajetória (descritiva):** coeficiente do Q5 em P1, P2, P3 e P4 em cada estrato, para ver se a diferença acompanha o período de juros altos.

## Leitura fixada antes de rodar

- $\theta$ negativo e significativo a 5%, com divergência maior no estrato de alta dependência: os dados são **compatíveis com um canal de crédito**; o artigo dirá isso e que a divergência não é uniforme entre setores.
- $\theta$ próximo de zero e não significativo, com divergências parecidas nos dois estratos: **a medida não dá apoio ao canal de crédito**; como são só doze atividades, isso não o descarta.
- $\theta$ positivo e significativo: a divergência é maior onde há menos crédito, o que contraria o canal.

Limites declarados: doze atividades (pouca variação e pouco poder); $C_s$ pode captar outros atributos do setor (capital por trabalhador, porte); o controle é por setor, e não por empresa.
