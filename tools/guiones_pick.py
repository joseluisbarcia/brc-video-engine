#!/usr/bin/env python3
"""Biblioteca de guiones de la competencia (método aprobado por Jose, 10-dic-2026).

Solo se guarda el guion de lo que ha funcionado, por interacciones (me gusta + comentarios):

  hist   — base histórica: los 40 reels con más interacciones de todo el histórico de Metricool,
           como mucho 8 por cuenta. Se descargan en tandas de 20 al día.
  semana — altas: reels de hace 3-10 días que están en el 20 % mejor de su cuenta (percentil 80
           de las interacciones de la cuenta en las filas recibidas) y en el top 10 de la semana,
           más los 2 mejores de cada cuenta foco (radar/foco.txt).

Uso: python3 tools/guiones_pick.py hist|semana salida.json filas1.json [filas2.json ...] [--hoy AAAA-MM-DD]
Filas de Metricool getAnalyticsDataByMetrics: [IGCR01 cuenta, IGCR04 url, (IGCR05 fecha AAAAMMDD), IGCR07 likes, IGCR08 comentarios].
Marca «cebo» (🎣) los reels con más comentarios que me gusta (suelen pedir «comenta PALABRA»).
No repite reels ya guardados (radar/guiones_vistos.txt).
"""
import datetime as dt, json, os, re, sys

HIST_TOP, HIST_PER_ACC, HIST_BATCH = 40, 8, 20
WEEK_TOP, WEEK_FOCO, MIN_AGE, MAX_AGE, PCT = 10, 2, 3, 10, 0.80

args = [a for a in sys.argv[1:]]
hoy = dt.date.today()
if "--hoy" in args:
    i = args.index("--hoy"); hoy = dt.date.fromisoformat(args[i + 1]); del args[i:i + 2]
mode, out, files = args[0], args[1], args[2:]
seen_p = "radar/guiones_vistos.txt"
seen = set(open(seen_p).read().split()) if os.path.exists(seen_p) else set()
foco = {l.strip().lstrip("@").lower() for l in open("radar/foco.txt") if l.strip() and not l.startswith("#")} \
    if os.path.exists("radar/foco.txt") else set()

reels = {}
for f in files:
    rows = json.load(open(f)); rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
    for r in rows:
        acc, url = r[0], r[1]
        day, likes, com = (str(r[2]), r[3], r[4]) if len(r) >= 5 else (None, r[2], r[3])
        m = re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", url)
        if not m:
            continue
        likes, com = int(likes or 0), int(com or 0)
        reels[m.group(1)] = {"id": m.group(1), "url": url, "account": acc, "likes": likes, "comments": com,
                             "interactions": likes + com, "cebo": com > likes,
                             "published": f"{day[:4]}-{day[4:6]}-{day[6:]}" if day else None,
                             "foco": acc.lower() in foco}
allr = list(reels.values())
byacc = {}
for r in allr:
    byacc.setdefault(r["account"], []).append(r["interactions"])

def pctl(vals, p):
    v = sorted(vals); return v[min(len(v) - 1, int(p * len(v)))] if v else 0

if mode == "hist":
    ranked, count = [], {}
    for r in sorted(allr, key=lambda r: -r["interactions"]):
        if count.get(r["account"], 0) < HIST_PER_ACC:
            ranked.append(r); count[r["account"]] = count.get(r["account"], 0) + 1
        if len(ranked) == HIST_TOP:
            break
    for k, r in enumerate(ranked):
        r["rank_hist"] = k + 1
    todo = [r for r in ranked if r["id"] not in seen]
    pick = todo[:HIST_BATCH]
    print(f"Base histórica: {len(ranked)} elegidos de {len(allr)} reels; ya guardados {len(ranked) - len(todo)}; "
          f"esta tanda {len(pick)}; quedan {len(todo) - len(pick)}")
elif mode == "semana":
    win = [r for r in allr if r["published"] and MIN_AGE <= (hoy - dt.date.fromisoformat(r["published"])).days <= MAX_AGE
           and r["id"] not in seen]
    good = [r for r in win if len(byacc[r["account"]]) >= 5 and r["interactions"] >= pctl(byacc[r["account"]], PCT)]
    pick = sorted(good, key=lambda r: -r["interactions"])[:WEEK_TOP]
    ids = {r["id"] for r in pick}
    for acc in {r["account"] for r in win if r["foco"]}:
        pick += [r for r in sorted((r for r in win if r["account"] == acc and r["id"] not in ids), key=lambda r: -r["interactions"])[:WEEK_FOCO]]
    print(f"Semana: {len(win)} reels en la ventana, {len(good)} en el 20 % mejor de su cuenta, tanda {len(pick)}")
else:
    sys.exit("modo: hist o semana")
for r in pick:
    r["median_likes"] = None; r["ratio"] = None
    r["mode"] = mode
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
json.dump(pick, open(out, "w"), ensure_ascii=False, indent=1)
with open(seen_p, "a") as f:
    for r in pick:
        f.write(r["id"] + "\n")
for r in pick:
    print(f'{"*" if r["foco"] else " "}{"🎣" if r["cebo"] else "  "} {r["account"]:18} {r["interactions"]:>7} ({r["likes"]}+{r["comments"]})  {r["url"]}')
