# Emenda 3.4 ao protocolo (respostas à sexta rodada de revisão)

Data: 9/12/2026. Versionada **antes** das análises novas descritas aqui. A sexta rodada foi pedida como revisão cega do artigo e do protocolo 3.3. **Correção posterior (9/12/2026):** ela foi feita com o mesmo modelo das rodadas anteriores (GPT 6.2 Sol Médio) e na mesma conversa, e por isso não é independente.

## 1. Correções de texto (sem análise nova)

- "a divergência desaparece" passa a "a divergência estimada diminui"; a tabela de teletrabalho ganha intervalos de 95% e a descrição da sobreposição entre quintis.
- A frase de que o controle "absorve o próprio efeito" passa a hipótese, ao lado das outras leituras possíveis; o coeficiente do teletrabalho não é lido como efeito do teletrabalho praticado.
- O resumo passa a distinguir 22 a 25 anos (inconclusivo, intervalo admite divergência adicional relevante) de 26 a 30 anos (equivalência na margem de 10%).
- "razão entre as taxas" passa a "razão entre os fatores de crescimento" (1,024/1,182 − 1).
- As taxas de admissão por vínculo usam o estoque fixo de 2021: o texto diz isso.
- A frase sobre o ajuste "sobretudo pelo número de admissões" e a explicação pelas tarefas dos graduados passam a descrição e hipótese.
- Os resultados das partes B, C e D da emenda 3.3 entram no artigo.

## 2. Análises novas

**A. Dependência do Q1 como referência.**
(i) Admissões em nível, crescimento de P0 a P4 e contribuição de cada quintil, em número de admissões, para o crescimento total; também por seção da CNAE e por região, para identificar o que puxou o Q1. (ii) Contraste Q5 contra **Q3**, fixado agora como grupo intermediário de comparação, no mesmo modelo (o Q3 vira a referência). **Leitura:** se o contraste Q5 × Q3 for significativo e de magnitude parecida, a divergência não depende do Q1; se for pequeno e não significativo, o resultado principal depende do crescimento do Q1, e o texto diz isso.

**B. Teletrabalho: sobreposição e comparação dentro de grupos de trabalho semelhantes.**
(i) Distribuição de τ por quintil (vínculos de 2021). (ii) Dentro de dois estratos fixados agora, τ = 0 e τ ≥ 0,5, comparar as ocupações de nota da OIT acima e abaixo da mediana do estrato (ponderada pelos vínculos de 2021), com o mesmo modelo e inferência. Publicar os vínculos em cada estrato e a divergência. **Leitura:** se a diferença por exposição aparecer dentro dos estratos, a exposição tem papel além do teletrabalho; se não aparecer, a amostra não separa as duas coisas, e o texto diz que o suporte é limitado.

**C. Teste direto entre idades sem aprendizes.** O mesmo teste direto do protocolo (Q1 e Q5, P0 e P4, referência 31 a 49), só com admissões de não aprendizes. Responde quanto a aprendizagem explica do +45% em 14 a 17 anos, no mesmo estimando.

**D. Comparação dentro da divisão da CNAE (2 dígitos).** Igual à comparação dentro da seção, com unidade ocupação × divisão, efeitos fixos de ocupação × divisão e de divisão × período, suporte comum (divisões com ao menos mil admissões de Q1 e de Q5 no ano-base).

**E. Reclassificação entre ocupações próximas.** Repetir o contraste agregando as admissões por **família da CBO** (4 dígitos), com a nota da família igual à média ponderada das notas das ocupações (vínculos de 2021) e os mesmos limiares de quintil. Se a migração entre códigos próximos explicasse a divergência, ela encolheria nesse nível.

**F. Janela longa (ajustes à parte A da emenda 3.3).** (i) Inclinação $\hat\delta_R$ também sem o bloco R19 (R15 a R18), por causa da mudança de captação via eSocial em 2019. (ii) Intervalo do cenário $\hat\beta - 4\hat\delta_R$ por *bootstrap* por família da CBO (499 réplicas), com o **mesmo sorteio de famílias** nas duas bases, no lugar da soma de variâncias. (iii) Controle de recuperação sem P0: $g'_o = \ln(A^{RAIS}_{o,\mathrm{R21}}/A^{RAIS}_{o,\mathrm{R19}})$, com a mesma leitura do controle de teletrabalho.

## 3. Não executado, com motivo

- **Tipo de contrato nas admissões.** No Novo CAGED, quase todas as admissões vêm com tipo de movimentação 97 ("tipo ignorado"); a separação entre prazo determinado e indeterminado não é possível com os microdados públicos. Os desligamentos por término de contrato a prazo já estão no artigo.
- **Teletrabalho efetivamente praticado (módulo da PNAD de 2022).** Exige coleta de um suplemento ainda não baixado; fica como trabalho futuro.
- **Crédito como canal (dependência de financiamento por atividade).** Exige medida externa prévia; fica como trabalho futuro.
