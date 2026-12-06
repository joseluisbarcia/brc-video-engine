#!/usr/bin/env python3
"""Reconstruye los ficheros del radar desde el log de Actions.

Uso: gh run view <id> -R joseluisbarcia/brc-video-engine --log > log.txt
     python3 tools/radar_unpack.py log.txt <carpeta>
"""
import base64, os, re, sys

log, out = sys.argv[1], sys.argv[2]
pre = re.compile(r"^.*?\t.*?\t\S+Z ")  # job \t step \t timestamp
cur, buf, n = None, [], 0
for line in open(log, encoding="utf-8", errors="replace"):
    line = pre.sub("", line.rstrip("\n"))
    if line.startswith("BEGIN_FILE "):
        cur, buf = line[11:].strip(), []
    elif line.startswith("END_FILE ") and cur:
        path = os.path.join(out, cur)
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        open(path, "wb").write(base64.b64decode("".join(buf)))
        cur, n = None, n + 1
    elif cur:
        buf.append(line.strip())
print(f"{n} ficheros en {out}")
