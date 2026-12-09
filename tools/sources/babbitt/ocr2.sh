#!/bin/bash
# Tesseract hOCR with character boxes (to find raised note markers), per page image made by ocr.sh.
name=$1
mkdir -p $name/hocrc
ls $name/png/*.png | xargs -P 2 -I{} sh -c 'b=$(basename {} .png); [ -f '$name'/hocrc/$b.hocr ] || OMP_THREAD_LIMIT=1 tesseract {} '$name'/hocrc/$b -l eng --psm 3 -c hocr_char_boxes=1 hocr >/dev/null 2>&1'
echo done $name
