#!/usr/bin/env python3
"""Guarda el desmontaje de cada reel en la biblioteca privada de guiones (Jose, 10-dic-2026).

Uso: python3 tools/guiones_store.py radar/out <repo_privado>

Por reel: <repo>/guiones/<cuenta>/<publicado>-<id>/ con ficha.md (datos medidos + transcripción
completa con tiempos), transcript.json y frame0.jpg (270 px). Añade una fila a <repo>/guiones/INDICE.md.
La sección «## Análisis» de ficha.md la escribe después la tarea programada de Claude.
El vídeo del tercero nunca se guarda. La biblioteca va en un repo PRIVADO: son textos de terceros,
para analizar, nunca para copiar ni publicar.
"""
import json, os, shutil, subprocess, sys

src, repo = sys.argv[1], sys.argv[2]
base = os.path.join(repo, "guiones")
os.makedirs(base, exist_ok=True)
idx = os.path.join(base, "INDICE.md")
if not os.path.exists(idx):
    open(idx, "w").write("# Biblioteca de guiones de la competencia\n\n"
                         "| publicado | cuenta | interacciones | me gusta | coment. | 🎣 | origen | dur. | s/corte | primeras palabras | texto en pantalla (frame 0) | ficha | análisis |\n"
                         "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
summ = json.load(open(os.path.join(src, "summary.json")))
n = 0
for r in summ:
    acc = r.get("account", "x").replace("/", "_")
    ud = (r.get("meta") or {}).get("upload_date")
    if not r.get("published") and ud:
        r["published"] = f"{ud[:4]}-{ud[4:6]}-{ud[6:]}"
    d = os.path.join(base, acc, f"{r.get('published') or 'sin-fecha'}-{r['id']}")
    os.makedirs(d, exist_ok=True)
    sd = os.path.join(src, r["id"])
    tr = {"lines": [], "words": []}
    if os.path.exists(os.path.join(sd, "transcript.json")):
        shutil.copy(os.path.join(sd, "transcript.json"), d)
        tr = json.load(open(os.path.join(sd, "transcript.json")))
    if os.path.exists(os.path.join(sd, "frame0.jpg")):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(sd, "frame0.jpg"), "-vf", "scale=270:-2",
                        "-q:v", "6", os.path.join(d, "frame0.jpg")])
    t = r.get("transcript", {})
    first = " ".join(w["w"] for w in tr.get("words", [])[:14])
    ocr = " ".join((r.get("ocr_frame0") or "").split())[:120]
    meta = r.get("meta", {})
    lines = "\n".join(f"- [{l['start']:5.1f}–{l['end']:5.1f}] {l['text']}" for l in tr.get("lines", []))
    open(os.path.join(d, "ficha.md"), "w").write(f"""# @{acc} · {r.get('published')} · {r['id']}

- URL: {r.get('url')}
- Estado de la descarga: {r.get('status')}{' · ' + r.get('error', '') if r.get('error') else ''}
- Interacciones (Metricool, al elegirlo): {r.get('interactions')} = {r.get('likes')} me gusta + {r.get('comments')} comentarios{' · 🎣 más comentarios que me gusta (probable «comenta PALABRA»)' if r.get('cebo') else ''}
- Origen: {'base histórica' + (', puesto ' + str(r['rank_hist']) if r.get('rank_hist') else '') if r.get('mode') == 'hist' else 'altas de la semana'}{' · cuenta foco' if r.get('foco') else ''}
- Duración: {r.get('duration_s')} s · cortes: {r.get('cuts')} (cada {r.get('s_per_cut')} s) · tramos quietos: {r.get('still_count')} ({r.get('still_total_s')} s)
- Voz: idioma {t.get('language')} · 1.ª palabra en {t.get('first_word_s')} s · {t.get('words_per_s_0_3')} palabras/s en 0–3 s · {t.get('words')} palabras
- Texto en pantalla del frame 0 (OCR, puede tener errores): {ocr or '—'}
- Descripción del post: {(meta.get('description') or '—')[:600]}

## Transcripción (automática, Whisper; puede tener errores)
{lines or '— (sin voz o sin descargar)'}

## Análisis
_(pendiente: lo escribe la tarea «Biblioteca de guiones»)_
""")
    rel = os.path.relpath(os.path.join(d, "ficha.md"), base)
    with open(idx, "a") as f:
        f.write(f"| {r.get('published') or '—'} | @{acc} | {r.get('interactions')} | {r.get('likes')} | {r.get('comments')} | "
                f"{'🎣' if r.get('cebo') else ''} | {'hist #' + str(r.get('rank_hist')) if r.get('mode') == 'hist' else 'semana'} | "
                f"{r.get('duration_s') or '—'} | {r.get('s_per_cut') or '—'} | "
                f"{first.replace('|', '/') or '—'} | {ocr.replace('|', '/') or '—'} | [ficha]({rel}) | pendiente |\n")
    json.dump({k: r.get(k) for k in ("id", "url", "account", "published", "likes", "comments", "interactions", "cebo",
                                       "mode", "rank_hist", "foco", "status", "duration_s", "cuts", "s_per_cut")},
              open(os.path.join(d, "meta.json"), "w"), ensure_ascii=False, indent=1)
    n += 1
# RANKING.md: todos los reels guardados, ordenados por interacciones
allm = []
for root, _, fs in os.walk(base):
    if "meta.json" in fs:
        m = json.load(open(os.path.join(root, "meta.json"))); m["_rel"] = os.path.relpath(os.path.join(root, "ficha.md"), base); allm.append(m)
allm.sort(key=lambda m: -(m.get("interactions") or 0))
with open(os.path.join(base, "RANKING.md"), "w") as f:
    f.write("# Ranking de la biblioteca (interacciones = me gusta + comentarios al guardarlo)\n\n| # | cuenta | interacciones | 🎣 | publicado | estado | ficha |\n|---|---|---|---|---|---|---|\n")
    for k, m in enumerate(allm):
        f.write(f"| {k + 1} | @{m['account']} | {m.get('interactions')} | {'🎣' if m.get('cebo') else ''} | {m.get('published') or '—'} | {m.get('status')} | [ficha]({m['_rel']}) |\n")
print(f"{n} fichas guardadas en {base}")
