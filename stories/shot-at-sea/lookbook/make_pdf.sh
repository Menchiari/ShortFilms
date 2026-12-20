#!/bin/bash
# Builds the pitch PDF: pitch.html (frames as JPEG to keep it small) + the annotated screenplay.
# Usage: ./make_pdf.sh shot-at-sea_pitch_v2.pdf   (never reuse an existing name)
set -e
OUT="$1"; [ -n "$OUT" ] && [ ! -e "$OUT" ] || { echo "give a new file name"; exit 1; }
cd "$(dirname "$0")"; python3 build_pitch.py
T=$(mktemp -d); mkdir -p "$T/refs" "$T/boat"; cp pitch.html "$T/"; cp boat/miss-alma_3d_v1_views.png "$T/boat/"
python3 -c "
from PIL import Image;import glob,os,sys
for f in glob.glob('refs/*.webp'): Image.open(f).convert('RGB').save(sys.argv[1]+'/refs/'+os.path.basename(f)[:-5]+'.jpg',quality=86)" "$T"
cp refs/*.jpg "$T/refs/"
sed -i 's/\.webp/.jpg/g' "$T/pitch.html"
node -e "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://$T/pitch.html',{waitUntil:'networkidle'});await p.emulateMedia({media:'print'});
await p.pdf({path:'$T/body.pdf',printBackground:true,preferCSSPageSize:true});await b.close();})()"
pdfunite "$T/body.pdf" ../screenplay-annotated.pdf "$OUT"; echo "$OUT"
