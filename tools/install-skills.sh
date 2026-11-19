#!/usr/bin/env bash
# Instala en ~/.claude/skills las skills externas que usa BRC (revisadas el 19-nov-2026: MIT/Apache, sin llamadas de red propias).
# Uso: bash tools/install-skills.sh   (idempotente)
set -e
SRC="$HOME/.claude/skills-src"; DST="$HOME/.claude/skills"; mkdir -p "$SRC" "$DST"
clone(){ [ -d "$SRC/$2/.git" ] || git clone -q --depth 1 "https://github.com/$1" "$SRC/$2"; }
clone elvarofficial/teardown teardown          # MIT · simulador 3D de máquinas + vídeo
clone EL4CTEO/blender-skills blender-skills    # MIT · Blender (necesita Blender o bpy)
clone earthtojake/text-to-cad text-to-cad      # MIT · CAD con build123d (uv tool install cad)
clone tt-a1i/archify archify                   # Apache-2.0 · diagramas interactivos
clone pbakaus/impeccable impeccable            # Apache-2.0 · diseño web
ln -sfn "$SRC/teardown" "$DST/teardown"
for s in "$SRC"/blender-skills/skills/*/; do ln -sfn "$s" "$DST/$(basename "$s")"; done
for s in "$SRC"/text-to-cad/skills/*/; do ln -sfn "$s" "$DST/tcad-$(basename "$s")"; done
ln -sfn "$SRC/archify/archify" "$DST/archify"
ln -sfn "$SRC/impeccable/plugin/skills/impeccable" "$DST/impeccable"
[ -d "$SRC/teardown/node_modules" ] || (cd "$SRC/teardown" && npm install --silent)
[ -d "$SRC/archify/archify/node_modules" ] || (cd "$SRC/archify/archify" && npm install --silent 2>/dev/null || true)
echo "skills instaladas en $DST"
