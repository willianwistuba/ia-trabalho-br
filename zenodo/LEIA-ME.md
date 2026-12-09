# Envio ao Zenodo

Dois arquivos, independentes do Física Revisitada:

- `iatb-zenodo.user.js`: userscript do Tampermonkey. No zenodo.org, abre um painel no canto inferior direito que cria o rascunho completo (título, resumo e palavras-chave nos 5 idiomas, autor com ORCID, sem afiliação, CC BY 4.0, tipo *working paper*, referências, vínculo com o repositório e os 5 PDFs) e publica com um segundo toque. Usa a sessão logada; não precisa de token.
- `iatb.json`: índice lido pelo script, gerado por `gerar_indice.py` a partir dos `.tex` e `.pdf` de `artigo/`. As URLs dos PDFs ficam fixadas no commit, e o script confere o SHA-256 de cada PDF antes de criar o rascunho.

Fluxo para cada artigo ou versão nova:

1. Commitar os PDFs e os `.tex` finais em `artigo/`.
2. `python zenodo/gerar_indice.py`, depois commit e push de `zenodo/iatb.json`.
3. No zenodo.org, com o script ativo: "Criar rascunho", conferir a pré-visualização, "Publicar rascunho".

O botão "Criar rascunho" só é liberado quando os 5 idiomas estão no índice.
