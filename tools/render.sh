#!/bin/bash
# Renderiza y entrega capítulos del curso.
#   tools/render.sh            todos (1–8), los dos formatos
#   tools/render.sh 3 5        solo esos capítulos
#   FORMATOS=v tools/render.sh solo vertical (WhatsApp);  FORMATOS=h solo escritorio
# Salida: renders/escritorio/NN-titulo.mp4 (1920×1080) y renders/whatsapp/NN-titulo.mp4 (1080×1920, liviano).
set -e
BASE="$(cd "$(dirname "$0")/.." && pwd)"; cd "$BASE"
export PATH=/opt/homebrew/bin:$PATH
# HyperFrames no pudo bajar su Chrome (descarga colgada): se usa el headless-shell que ya instaló Playwright.
export HYPERFRAMES_BROWSER_PATH="${HYPERFRAMES_BROWSER_PATH:-$(ls -d ~/Library/Caches/ms-playwright/chromium_headless_shell-*/chrome-*/ | tail -1)chrome-headless-shell}"
# En Mac se usa el codificador AAC del sistema: el nativo de ffmpeg dejó un pico suelto de +5 dB en el capítulo 7.
AAC=aac; ffmpeg -hide_banner -encoders 2>/dev/null | grep -q " aac_at " && AAC=aac_at
CAPS="${*:-1 2 3 4 5 6 7 8}"
mkdir -p renders/crudo renders/escritorio renders/whatsapp
for n in $CAPS; do
  slug=$(python3 - "$n" <<'PY'
import re, sys, unicodedata
sys.path.insert(0, "tools"); import guion
c = guion.CAPS[int(sys.argv[1]) - 1]
s = unicodedata.normalize("NFD", c["titulo"].lower()); s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
print(f"{c['n']:02d}-" + re.sub(r"[^a-z0-9]+", "-", s).strip("-"))
PY
)
  for f in ${FORMATOS:-h v}; do
    [ -f "video/cap$n-$f/assets/audio/mezcla.wav" ] || { echo "cap $n $f: falta el audio (corre tools/voz.py y tools/armar.py)"; exit 1; }
    crudo="renders/crudo/cap$n-$f.mp4"
    echo "== render cap $n ($f)"
    (cd "video/cap$n-$f" && npx -y hyperframes@0.10.35 render -q looks -w 6 -o "../../$crudo" 2>&1 | grep -E "rendered in|✗|failed|blocked|Lint:" || true)
    [ -s "$crudo" ] || { echo "cap $n $f: el render no dejó archivo"; exit 1; }
    # El audio NO se toma del render: HyperFrames le sube la ganancia y recorta (medido: pico 0,0 dB).
    # Se pega la mezcla original, ya nivelada a -16 LUFS por tools/armar.py.
    mezcla="video/cap$n-$f/assets/audio/mezcla.wav"
    if [ "$f" = h ]; then
      ffmpeg -hide_banner -loglevel error -y -i "$crudo" -i "$mezcla" -map 0:v -map 1:a \
        -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -profile:v high \
        -c:a $AAC -b:a 128k -ar 44100 -ac 2 -movflags +faststart "renders/escritorio/$slug.mp4"
    else
      ffmpeg -hide_banner -loglevel error -y -i "$crudo" -i "$mezcla" -map 0:v -map 1:a \
        -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -profile:v high -level 4.1 \
        -af volume=-1dB -c:a $AAC -b:a 96k -ar 44100 -ac 1 -movflags +faststart "renders/whatsapp/$slug.mp4"
    fi
    rm -f "$crudo"
  done
done
ls -lh renders/escritorio renders/whatsapp | grep mp4 || true
