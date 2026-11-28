#!/usr/bin/env bash
# Render a script here (Claude's cloud workspace), without GitHub Actions, and publish it to brc-renders.
# Since 28-nov GitHub Actions does not start (billing). The ElevenLabs key is a "network secret" of the
# Claude environment: the agent proxy adds the xi-api-key header to requests for api.elevenlabs.io, so
# the code sends no key (ELEVENLABS_API_KEY=proxy) and the key never appears here.
#
# Use:  tools/render_local.sh scripts/<guion>.json [more.json ...]
# Out:  PUBLIC_MP4 / PUBLIC_JPG lines (raw URLs with the commit SHA), same as the old Actions log.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$PWD
export ELEVENLABS_API_KEY="${ELEVENLABS_API_KEY:-proxy}"
export HYPERFRAMES_BROWSER_PATH="${HYPERFRAMES_BROWSER_PATH:-$(command -v google-chrome || command -v chromium)}"
export HYPERFRAMES_TELEMETRY_DISABLED=1
python3 -c "import numpy" 2>/dev/null || pip install -q --break-system-packages numpy soundfile
command -v ffmpeg >/dev/null || { echo "Falta ffmpeg"; exit 1; }

# the voice must really come from ElevenLabs: check the proxy rule before rendering
code=$(curl -s -o /dev/null -w "%{http_code}" https://api.elevenlabs.io/v1/models || true)
if [ "$code" != "200" ]; then
  echo "ERROR: ElevenLabs no responde ($code). Revisa el secreto de red 'ElevenLabs' del entorno Default (host api.elevenlabs.io, encabezado xi-api-key)."
  echo "Si el secreto se acaba de añadir, solo vale en sesiones nuevas."
  exit 2
fi

mkdir -p renders
for f in "$@"; do
  name=$(basename "$f" .json)
  echo "== $name"
  if grep -q '"type": *"ugc"' "$f"; then python3 engine/ugc.py "$f"
  elif grep -q '"type": *"explainer"' "$f"; then python3 engine/explainer.py "$f"
  elif grep -q '"type": *"film"' "$f"; then python3 engine/film.py "$f"
  else python3 engine/build.py "$f"; fi
  python3 tools/hooklint.py "$f" engine/timing.json || true
  if grep -q '"type": *"film"' "$f"; then
    (cd engine && npx --yes hyperframes@0.9.10 render --format mov -o "../renders/$name.ov.mov")
    python3 tools/film_compose.py "renders/$name.ov.mov" "renders/$name.raw.mp4" && rm "renders/$name.ov.mov"
  else
    (cd engine && npx --yes hyperframes@0.9.10 render -o "../renders/$name.raw.mp4")
  fi
  if python3 -c "import json,sys; sys.exit(0 if json.load(open('$f')).get('loop_end', False) else 1)"; then
    tools/loop_end.sh "renders/$name.raw.mp4" "renders/$name.loop.mp4" && mv "renders/$name.loop.mp4" "renders/$name.raw.mp4"
  fi
  ffmpeg -nostdin -v error -y -i "renders/$name.raw.mp4" -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -preset slow -crf 18 -r 30 -g 60 \
    -c:a aac -b:a 192k -ar 44100 -movflags +faststart -map_metadata -1 "renders/$name.mp4" && rm "renders/$name.raw.mp4"
  python3 tools/motionlint.py "renders/$name.mp4" || true
  # leave the repo clean (generated files)
  git checkout -q -- engine/index.html engine/timing.json 2>/dev/null || true
done

# publish to the public repo brc-renders (git push works from here; the GitHub contents API does not)
PUB=/tmp/brc-renders-pub
rm -rf "$PUB"; git clone -q --depth 1 https://github.com/joseluisbarcia/brc-renders "$PUB"
mkdir -p "$PUB/v"
for f in "$@"; do
  n=$(basename "$f" .json)
  cp "renders/$n.mp4" "$PUB/v/$n.mp4"
  ffmpeg -nostdin -v error -y -ss 0.9 -i "renders/$n.mp4" -frames:v 1 -q:v 3 "$PUB/v/$n.jpg"
done
cd "$PUB"
git add v
if ! git diff --cached --quiet; then
  git -c user.name="brc-render-bot" -c user.email="noreply@anthropic.com" commit -qm "render local $(git -C "$ROOT" rev-parse --short HEAD)"
  git -c push.negotiate=true push -q origin HEAD:main
fi
sha=$(git rev-parse HEAD)
for f in "$@"; do
  n=$(basename "$f" .json)
  echo "PUBLIC_MP4 https://raw.githubusercontent.com/joseluisbarcia/brc-renders/$sha/v/$n.mp4"
  echo "PUBLIC_JPG https://raw.githubusercontent.com/joseluisbarcia/brc-renders/$sha/v/$n.jpg"
done
