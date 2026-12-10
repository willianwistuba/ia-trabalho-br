# ia-trabalho-br

Estudos sobre os efeitos da inteligência artificial generativa no mercado de trabalho brasileiro, com dados públicos e código aberto.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25044934.svg)](https://doi.org/10.5281/zenodo.25044934)

## Artigo publicado (preprint)

CUNHA, Willian Wistuba Melo da. *Ocupações expostas à IA generativa e o emprego formal no Brasil: admissões e desligamentos de 2022 a 2026*. Preprint, versão 1, 10 dez. 2026. Zenodo. DOI: [10.5281/zenodo.25044934](https://doi.org/10.5281/zenodo.25044934). Não revisado por pares.

Versões em português, inglês, espanhol, alemão e francês (`artigo/IATB-01_<idioma>.pdf`), com o protocolo 3.11 e o material suplementar. O DOI de conceito, que aponta sempre para a versão mais recente, é [10.5281/zenodo.25044933](https://doi.org/10.5281/zenodo.25044933).

O primeiro estudo parte da pergunta de Brynjolfsson, Chandar e Chen, *Canaries in the Coal Mine? Six Facts about the Recent Employment Effects of Artificial Intelligence* (Stanford Digital Economy Lab, versão de agosto de 2026), aplicada ao Brasil:

> Há sinais de que a IA generativa esteja afetando o emprego formal brasileiro, conforme a exposição de cada ocupação à IA? Se há, em quais grupos de trabalhadores?

A pergunta é aberta de propósito. Idade, sexo, escolaridade, faixa salarial, região, setor e porte da empresa são cortes da análise, e nenhum grupo é presumido como o mais afetado.

## Dados

| Base | O que traz | Onde fica |
|---|---|---|
| Novo CAGED (MTE) | Toda admissão e desligamento CLT, mês a mês, com CBO, idade, sexo, escolaridade, salário, CNAE, município e porte | Release `dados-caged` (Parquet por mês), gerada pelo workflow *Coleta Novo CAGED* |
| RAIS vínculos (MTE) | Estoque anual de vínculos formais, inclusive estatutários, com remuneração | Release `dados-rais`, workflow *Coleta RAIS* |
| PNAD Contínua (IBGE) | Pesquisa domiciliar trimestral, com informais e conta própria, ocupação em COD (base ISCO-08) | Release `dados-pnad`, workflow *Coleta PNAD Contínua* |
| Exposição à IA | OIT 2025 (ISCO-08), Eloundou et al. 2024 (GPT-4 β), Anthropic Economic Index (uso, automação e complementação) | `data/raw/exposicao/` |
| Correspondências | CBO 2002 → ISCO-88 → ISCO-08; ISCO-08 ↔ SOC 2010; O\*NET-SOC 2010 ↔ 2019 ↔ SOC 2018 | `data/raw/correspondencias/` |

Os microdados (dezenas de GB) não vão para o git. Ficam como anexos das releases do próprio repositório, gerados pelos workflows em `.github/workflows/`. A origem, a licença e a forma de citar cada fonte estão em [`docs/fontes.md`](docs/fontes.md).

## Tabelas prontas

* `data/processed/exposicao_cbo2002.csv`: as 2.777 ocupações da CBO 2002 usadas no Novo CAGED, cada uma com o código ISCO-08 correspondente, o grau de precisão da correspondência e todas as medidas de exposição.
* `data/processed/exposicao_isco08.csv`: as mesmas medidas por grupo de base da ISCO-08.
* `data/processed/oit_isco08_2025.csv`: Tabela A1 do ILO Working Paper 140, extraída do PDF.
* `data/processed/cbo2002_isco08.csv`: a correspondência CBO 2002 → ISCO-08, linha a linha.

## Como reproduzir

```bash
pip install -r requirements.txt

# exposição e correspondências (rodam com os arquivos já versionados em data/raw)
python scripts/parse_oit_wp140.py data/raw/exposicao/oit/wp140.txt data/processed/oit_isco08_2025.csv
python scripts/build_cbo2002_isco08.py
python scripts/build_exposicao_cbo.py

# microdados (o FTP do MTE precisa estar acessível; no GitHub Actions está)
python scripts/coletar_caged.py --inicio 2020-01 --saida dados_caged
python scripts/coletar_rais.py --ano 2023 --saida dados_rais
bash scripts/baixar_pnadc.sh 2019 data/raw/pnad
```

Para baixar dos anexos das releases em vez do FTP: `gh release download dados-caged -D dados_caged`.

## Primeira execução no GitHub

1. Em *Settings > Actions > General*, deixe *Workflow permissions* em **Read and write**.
2. Em *Actions*, rode manualmente **Coleta Novo CAGED** (início `2020-01`), **Coleta RAIS** e **Coleta PNAD Contínua**.
3. Depois disso, as agendas de cada workflow buscam sozinhas os meses e anos novos.

## Estrutura

```
data/raw/          fontes pequenas, versionadas (exposição, correspondências, dicionários)
data/processed/    tabelas derivadas, geradas pelos scripts
scripts/           coleta e preparação
.github/workflows/ coleta automática dos microdados
docs/              fontes, licenças e notas de método
```
