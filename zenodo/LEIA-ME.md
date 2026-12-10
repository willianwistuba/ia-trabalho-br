# Envio ao Zenodo

Dois arquivos, independentes do Física Revisitada:

- `iatb-zenodo.user.js`: userscript do Tampermonkey. No zenodo.org, abre um painel no canto inferior direito que cria o rascunho completo (título, resumo e palavras-chave nos 5 idiomas, autor com ORCID, sem afiliação, CC BY 4.0, tipo *preprint*, data de publicação fixada no índice, referências, vínculo com o repositório, os 5 PDFs do artigo, o protocolo 3.11 e o material suplementar) e publica com um segundo toque. Usa a sessão logada; não precisa de token.
- `iatb.json`: índice lido pelo script, gerado por `gerar_indice.py` a partir dos `.tex` e `.pdf` de `artigo/`. As URLs dos arquivos ficam fixadas no commit, e o script confere o SHA-256 de cada um antes de criar o rascunho.

Fluxo para cada artigo ou versão nova:

1. Commitar os PDFs e os `.tex` finais em `artigo/`, o protocolo e o material suplementar.
2. `python zenodo/gerar_indice.py`, depois commit e push de `zenodo/iatb.json`.
3. No zenodo.org, com o script ativo: "Criar rascunho", conferir a pré-visualização, "Publicar rascunho".

O botão "Criar rascunho" só é liberado quando os 5 idiomas estão no índice.

Instalação e atualização: abrir no navegador o endereço bruto do script (https://raw.githubusercontent.com/willianwistuba/ia-trabalho-br/main/zenodo/iatb-zenodo.user.js); o Tampermonkey oferece instalar ou atualizar. A versão 1.1.0 usa uma chave nova de ajustes, então começa com o tipo *Preprint*; confira em "Ajustes" antes do primeiro toque.

## ORCID

`ferramentas/orcid-adicionar-doi.user.js`: userscript para https://orcid.org/my-orcid. Abre um painel no canto inferior esquerdo; cole um ou mais DOIs e clique em "Adicionar". O script busca os metadados no DataCite (ou no Crossref), abre "Add work with a DOI", escolhe o tipo de obra (ex.: Preprint), completa periódico, data e título traduzido no idioma escolhido, e para para você conferir e clicar em "Add this work to your ORCID record". Com "salvar direto" marcado, salva sozinho (obrigatório para vários DOIs de uma vez). Pula obras cujo título já está no seu ORCID. Todos os campos são localizados pelos ids dos elementos (`cy-menu-add-works`, `cy-add-work-doi`, `external-id-input`, `save-work-button` etc.).
