#!/usr/bin/env python3
"""Elige los reels que destacan entre los competidores de Metricool.

Uso: python3 tools/radar_pick.py filas.json radar/queue/<fecha>.json [hoy AAAA-MM-DD]

filas.json = las filas que devuelve Metricool (getAnalyticsDataByMetrics) con
IGCR01 (cuenta), IGCR04 (url), IGCR05 (fecha AAAAMMDD), IGCR07 (likes), IGCR08 (comentarios),
de los últimos ~35 días.

Regla: reel publicado hace 3-10 días (le ha dado tiempo a crecer) con likes >= 3 veces
la mediana de su cuenta y >= 300 likes. Como mucho 8 por semana (2 por cuenta), los de mayor ratio.
No repite reels ya vistos (radar/vistos.txt).

Cuentas foco (radar/foco.txt, una por línea; Jose, 7-dic-2026): se cogen siempre sus 2 reels
con más likes de la ventana de 3-10 días, sin mínimo de likes ni de ratio, fuera del tope de 8.
"""
import datetime as dt, json, os, re, statistics as st, sys

RATIO, MIN_LIKES, MIN_AGE, MAX_AGE, MAX_N, MAX_PER_ACC, MAX_FOCO = 3.0, 300, 3, 10, 8, 2, 2

rows = json.load(open(sys.argv[1]))
rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
out = sys.argv[2]
today = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date.today()
seen_p = "radar/vistos.txt"
seen = set(open(seen_p).read().split()) if os.path.exists(seen_p) else set()
foco_p = "radar/foco.txt"
foco = {l.strip().lstrip("@").lower() for l in open(foco_p) if l.strip() and not l.startswith("#")} if os.path.exists(foco_p) else set()

by = {}
for acc, url, day, likes, com in rows:
    by.setdefault(acc, []).append((url, day, int(likes or 0), int(com or 0)))

pick, foco_pick = [], []
for acc, items in by.items():
    is_foco = acc.lower() in foco
    if len(items) < 4 and not is_foco:
        continue
    med = st.median(i[2] for i in items) or 1
    cands = []
    for url, day, likes, com in items:
        rid = (re.search(r"/reel/([^/]+)", url) or [None, url])[1]
        age = (today - dt.datetime.strptime(str(day), "%Y%m%d").date()).days
        if rid in seen or not (MIN_AGE <= age <= MAX_AGE):
            continue
        p = {"url": url, "account": acc, "likes": likes, "comments": com,
             "median_likes": round(med), "ratio": round(likes / med, 1),
             "published": f"{str(day)[:4]}-{str(day)[4:6]}-{str(day)[6:]}"}
        if is_foco:
            cands.append(dict(p, foco=True))
        elif likes >= MIN_LIKES and likes >= RATIO * med:
            pick.append(p)
    foco_pick += sorted(cands, key=lambda p: -p["likes"])[:MAX_FOCO]

pick.sort(key=lambda p: -p["ratio"])
count, kept = {}, []
for p in pick:
    if count.get(p["account"], 0) < MAX_PER_ACC:
        kept.append(p)
        count[p["account"]] = count.get(p["account"], 0) + 1
pick = kept[:MAX_N] + foco_pick
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump(pick, open(out, "w"), ensure_ascii=False, indent=1)
with open(seen_p, "a") as f:
    for p in pick:
        f.write(re.search(r"/reel/([^/]+)", p["url"]).group(1) + "\n")
for p in pick:
    print(f'{"*" if p.get("foco") else " "}{p["account"]:21} x{p["ratio"]:<5} {p["likes"]:>6} likes  {p["published"]}  {p["url"]}')
print(f"{len(pick)} reels en {out} ({len(foco_pick)} de cuentas foco)")
missing = foco - {a.lower() for a in by}
if missing:
    print("AVISO: cuentas foco sin datos en Metricool (¿añadidas como competidor?): " + ", ".join(sorted(missing)))
