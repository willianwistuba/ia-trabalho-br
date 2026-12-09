#!/usr/bin/env bash
# Baixa anexos de uma release do repositório pela API REST (sem GraphQL).
# Uso: bash scripts/baixar_release.sh TAG DESTINO [PADRAO_REGEX]
# Ex.: bash scripts/baixar_release.sh dados-caged dados_caged '^caged_mov_'
set -euo pipefail
TAG="$1"; DEST="$2"; PAD="${3:-.}"
REPO="${REPO:-willianwistuba/ia-trabalho-br}"
mkdir -p "$DEST"
gh api "repos/$REPO/releases/tags/$TAG" --paginate -q '.assets[] | "\(.id) \(.size) \(.name)"' | \
while read -r id size nome; do
  [[ "$nome" =~ $PAD ]] || continue
  alvo="$DEST/$nome"
  if [ -f "$alvo" ] && [ "$(stat -c %s "$alvo")" = "$size" ]; then continue; fi
  gh api -H "Accept: application/octet-stream" "repos/$REPO/releases/assets/$id" > "$alvo.part" && mv "$alvo.part" "$alvo"
  echo "baixado $nome ($size bytes)"
done
