#!/bin/bash
# Re-OCR a scanned PDF: pages to 300 dpi grey PNGs, then tesseract hOCR (word boxes with sizes) per page.
set -e
name=$1; pdf=$2
mkdir -p $name/png $name/hocr
pdftoppm -r 300 -gray -png "$pdf" $name/png/p
ls $name/png/*.png | xargs -P 8 -I{} sh -c 'b=$(basename {} .png); [ -f '$name'/hocr/$b.hocr ] || OMP_THREAD_LIMIT=1 tesseract {} '$name'/hocr/$b -l eng --psm 3 hocr >/dev/null 2>&1'
echo done $name
