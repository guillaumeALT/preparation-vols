#!/bin/bash
# Exploration : OCR du bas des cartes IAC (zone des minimas)
R="https://www.sia.aviation-civile.gouv.fr/media/dvd/eAIP_26_NOV_2026/FRANCE/AIRAC-2026-11-26/html/eAIP/Cartes/"
mkdir -p ocr
for n in "$@"; do
  b=$(basename "$n" .pdf)
  curl -s -A "Mozilla/5.0" -o "ocr/$b.pdf" "$R$n"
  pdftoppm -r 400 -png -singlefile "ocr/$b.pdf" "ocr/$b"
  echo "==================== $b"
  tesseract "ocr/$b.png" - --psm 4 2>/dev/null | grep -v '^\s*$' | tail -45
done
