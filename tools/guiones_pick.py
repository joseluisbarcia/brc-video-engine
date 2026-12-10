#!/usr/bin/env python3
"""Biblioteca de guiones de la competencia (Jose, 10-dic-2026): elige TODOS los reels nuevos.

Uso: python3 tools/guiones_pick.py filas.json radar/queue/guiones-<fecha>.json [hoy AAAA-MM-DD]

filas.json = filas de Metricool (getAnalyticsDataByMetrics) con IGCR01 (cuenta), IGCR04 (url),
IGCR05 (fecha AAAAMMDD), IGCR07 (likes), IGCR08 (comentarios).

Regla: reels publicados hace 1-4 días que no estén ya en la biblioteca (radar/guiones_vistos.txt).
Como mucho MAX_N al día (para no cargar a Instagram con descargas): primero las cuentas foco
(radar/foco.txt), después por «me gusta». Los que no caben quedan para el día siguiente
(siguen dentro de la ventana) y, si caducan, se pierden: es una biblioteca, no un censo.
"""
import datetime as dt, json, os, re, statistics as st, sys

MIN_AGE, MAX_AGE, MAX_N = 1, 4, 30
rows = json.load(open(sys.argv[1]))
rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
out = sys.argv[2]
today = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date.today()
seen_p = "radar/guiones_vistos.txt"
seen = set(open(seen_p).read().split()) if os.path.exists(seen_p) else set()
foco = {l.strip().lstrip("@").lower() for l in open("radar/foco.txt") if l.strip() and not l.startswith("#")} \
    if os.path.exists("radar/foco.txt") else set()

by = {}
for acc, url, day, likes, com in rows:
    by.setdefault(acc, []).append((url, str(day), int(likes or 0), int(com or 0)))
cands = []
for acc, items in by.items():
    med = st.median(i[2] for i in items) or 1
    for url, day, likes, com in items:
        m = re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", url)
        if not m or m.group(1) in seen:
            continue
        age = (today - dt.datetime.strptime(day, "%Y%m%d").date()).days
        if MIN_AGE <= age <= MAX_AGE:
            cands.append({"url": url, "account": acc, "likes": likes, "comments": com, "median_likes": round(med),
                          "ratio": round(likes / med, 1), "published": f"{day[:4]}-{day[4:6]}-{day[6:]}",
                          "foco": acc.lower() in foco})
cands.sort(key=lambda p: (not p["foco"], -p["likes"]))
pick = cands[:MAX_N]
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(pick, open(out, "w"), ensure_ascii=False, indent=1)
with open(seen_p, "a") as f:
    for p in pick:
        f.write(re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", p["url"]).group(1) + "\n")
print(f"{len(pick)} reels en {out} ({sum(p['foco'] for p in pick)} de cuentas foco; {len(cands) - len(pick)} se quedan para mañana)")
