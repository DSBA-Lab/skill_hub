#!/bin/sh
# Render a deck to PDF + page PNGs with LibreOffice (Nanum fonts) in Docker.
# usage: render.sh <deck.pptx> <out_dir> [dpi] [first_page] [last_page]
# Builds the image once (pptx-render:local, ~660MB). LibreOffice ignores some PowerPoint-only
# details (table colId/rowId) — run check_deck.py as well; a clean render is not proof.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
DECK=$(realpath "$1"); OUT=$(mkdir -p "$2" && realpath "$2"); DPI=${3:-60}
docker image inspect pptx-render:local >/dev/null 2>&1 || docker build -t pptx-render:local "$HERE"
cp "$DECK" "$OUT/deck.pptx"
RANGE=""; [ -n "$4" ] && RANGE="-f $4 -l ${5:-$4}"
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$OUT":/work \
  -v "$HERE/99-nanum-alias.conf":/etc/fonts/conf.d/99-nanum-alias.conf:ro pptx-render:local sh -c \
  "fc-cache -f >/dev/null 2>&1; soffice --headless --norestore '-env:UserInstallation=file:///tmp/lo' \
   --convert-to pdf --outdir /work /work/deck.pptx >/dev/null 2>&1; pdftoppm -r $DPI -png $RANGE /work/deck.pdf /work/pg"
rm -f "$OUT/deck.pptx"
ls "$OUT"/pg-*.png | wc -l
