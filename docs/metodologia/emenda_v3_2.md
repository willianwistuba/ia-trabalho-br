# Emenda 3.2 ao protocolo (análises complementares)

Data: 9/12/2026. Esta emenda é versionada **antes** de rodar as análises novas que ela descreve. O protocolo 3.1 e a rodada definitiva ficam como estão; o que vem daqui é complementar e aparece no artigo como tal.

## Motivação

Depois da quinta rodada de revisão, ficaram duas objeções que podem ser enfrentadas com os dados já coletados, sem mudar o desenho:

1. **A divergência acompanha a nota de exposição?** O artigo compara só os extremos (Q5 e Q1). Se a exposição importa, os grupos intermediários deveriam ficar entre os dois.
2. **O grupo mais exposto é, em grande parte, trabalho de escritório.** O ano-base (nov/2021 a out/2022) pega a retomada pós-pandemia. Se o que diferencia o Q5 é ser trabalho que pode ser feito em casa, a divergência pode refletir o ciclo do trabalho de escritório, e não a exposição à IA.

## A. Gradiente do Q1 ao Q5 (descritivo)

- Fonte: coeficientes $\hat\beta_{q,\mathrm{P4}}$, $q = 2, \dots, 5$, já estimados na rodada definitiva (`resultados_v31/coefs_principal_setor_idade.csv`), com os mesmos erros-padrão.
- Declaração: esses coeficientes foram gravados na rodada definitiva, mas não tinham sido examinados nem publicados. Foram vistos ao preparar esta emenda, antes de ela ser versionada. Por isso, o gradiente é **descritivo**: nenhuma regra de decisão é aplicada a ele, e ele é publicado qualquer que seja o padrão.
- Publicação: tabela com $\hat\beta_{q,\mathrm{P4}}$ (variação em %) e intervalo de 95% para todas as idades e para 22 a 25 anos.

## B. Controle por teletrabalho (teste de explicação alternativa)

**Medida.** Índice de Dingel e Neiman (2020), indicador 0/1 de ocupação que pode ser exercida em casa, por O*NET-SOC (taxonomia 2010), arquivo `occ_onet_scores/output/occupations_workathome.csv` do repositório público dos autores. Cadeia: O*NET-SOC → SOC 2010 (média simples) → ISCO-08 (média simples, tábua BLS já usada para Eloundou e AEI) → CBO 2002 (correspondência principal do artigo). Resultado: $\tau_o \in [0, 1]$, a parcela teletrabalhável da ocupação.

**Especificação principal.** O modelo principal, acrescido de interações da parcela teletrabalhável com cada período:
$$\mathbb{E}[y_{o,t}] = \exp\Big(\alpha_o + \gamma_t + \sum_{q,t\neq \mathrm{P0}} \beta_{q,t}\,\mathbb{1}\{q(o)=q\}\mathbb{1}\{t\} + \sum_{t\neq \mathrm{P0}} \theta_t\, \tau_o\, \mathbb{1}\{t\}\Big).$$
Mesmos períodos, faixas, erros por família da CBO e Holm sobre as oito faixas.

**Sensibilidade.** Em vez da interação contínua, efeitos fixos de (quartil de $\tau_o$ ponderado pelos vínculos de 2021) × período.

**Amostra.** Ocupações sem $\tau_o$ ficam fora; o modelo sem controle é reestimado na mesma amostra, e os dois são publicados lado a lado.

**Leitura fixada antes de rodar.**
- Se $\hat\beta_{5,\mathrm{P4}}$ com controle continuar significativo (Holm) nas faixas em que era significativo sem controle, o artigo dirá que a divergência **não se explica pela parcela teletrabalhável** da ocupação (no formato linear testado).
- Se perder a significância e cair pela metade ou mais, o artigo dirá que **parte relevante da divergência acompanha o teletrabalho**, e a conclusão principal passa a mencioná-lo.
- Casos intermediários são descritos com os números, sem rótulo.
- Diagnóstico publicado: correlação de postos ponderada entre $\tau_o$ e a nota da OIT.

## C. Literatura

Revisão das referências centrais que faltam (estudos com dados administrativos de outros países, acompanhamento de mercado de trabalho nos EUA, anúncios de vagas e índice brasileiro de exposição), cada uma conferida na fonte antes de entrar no texto.

## Fora desta emenda

Ficam como trabalho futuro, declarado no artigo: tendência anterior com o CAGED antigo e com a RAIS (quebras de série em 2020 e em 2022), transições individuais com o painel da PNAD e análise de sensibilidade de Rambachan e Roth.
