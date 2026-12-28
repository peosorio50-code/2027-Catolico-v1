#!/usr/bin/env bash
# Monta o meu-santo-do-ano.zip que vai para o Carlos. Uso: bash ferramentas/montar_zip.sh
set -euo pipefail
RAIZ=$(cd "$(dirname "$0")/.." && pwd); TMP=$(mktemp -d); P="$TMP/meu-santo-do-ano"
node "$RAIZ/ferramentas/exportar_santos.js" --confere || { echo "Os santos do site e do servidor estão diferentes. Rode: node ferramentas/exportar_santos.js"; exit 1; }
mkdir -p "$P/servidor" "$P/docs"
cp "$RAIZ"/servidor/{santo_ano.py,santo_ano_conteudo.py,santo_ano_santos.json,santo_ano_convite.py,instalar_santo_ano.py} "$P/servidor/"
cp -r "$RAIZ/site" "$P/site"; cp "$RAIZ"/docs/*.md "$P/docs/"; cp -r "$RAIZ/kit" "$P/kit"
find "$P" \( -name '.env*' -o -name '.DS_Store' -o -name '*.pyc' \) -delete
rm -f "$RAIZ/meu-santo-do-ano.zip"; (cd "$TMP" && zip -qr "$RAIZ/meu-santo-do-ano.zip" meu-santo-do-ano); rm -rf "$TMP"
echo "ok: meu-santo-do-ano.zip"
