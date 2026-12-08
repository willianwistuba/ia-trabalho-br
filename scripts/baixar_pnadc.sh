#!/usr/bin/env bash
# Baixa os microdados trimestrais da PNAD Contínua (IBGE) de ANO_INI até o último trimestre publicado,
# mais a documentação (dicionário, estrutura COD, deflatores). Idempotente: pula arquivos já baixados.
# Uso: bash scripts/baixar_pnadc.sh [ANO_INI] [DESTINO]
set -euo pipefail
ANO_INI="${1:-2019}"
DEST="${2:-data/raw/pnad}"
B="https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados"
mkdir -p "$DEST/microdados" "$DEST/documentacao"

for f in Dicionario_e_input_20221031.zip Estrutura_Ocupacao_COD.xls Deflatores.zip Variaveis_PNADC_Trimestral.xls Chaves_PNADC.pdf; do
  [ -s "$DEST/documentacao/$f" ] || curl -sfL --retry 3 -o "$DEST/documentacao/$f" "$B/Documentacao/$f"
done

ANO_FIM=$(date +%Y)
for ano in $(seq "$ANO_INI" "$ANO_FIM"); do
  for f in $(curl -sf --retry 3 "$B/$ano/" | grep -oE 'PNADC_0[1-4][0-9]{4}(_[0-9]{8})?\.zip' | sort -u); do
    tri="${f:6:6}"  # TTAAAA
    ja=$(ls "$DEST/microdados/PNADC_${tri}"*.zip 2>/dev/null | head -1 || true)
    if [ -n "$ja" ] && [ "$(basename "$ja")" = "$f" ]; then echo "ok    $f"; continue; fi
    [ -n "$ja" ] && rm -f "$ja"   # versão revisada pelo IBGE substitui a anterior
    echo "baixa $f"; curl -sfL --retry 5 -o "$DEST/microdados/$f.part" "$B/$ano/$f" && mv "$DEST/microdados/$f.part" "$DEST/microdados/$f"
  done
done
( cd "$DEST" && sha256sum microdados/*.zip documentacao/* > SHA256SUMS )
echo "PNAD Contínua concluída em $DEST"
