#!/usr/bin/env python3
"""Check a script (after build) for continuous hooks: a verbal re-hook (question, open loop,
countdown, 'lo mejor'...) at least every MAX_GAP seconds, a hook in scene 0 and a follow CTA.
usage: python3 tools/hooklint.py scripts/x.json engine/timing.json [--max-gap 6] [--strict]
Prints a report; with --strict exits 1 on problems.
"""
import json, re, sys, unicodedata

LOOP = ["pero", "lo mejor", "la mejor", "la ultima", "el ultimo", "espera", "ojo", "atento", "nadie",
        "truco", "secreto", "falta", "todavia", "aun", "y si", "sabes", "imagina", "mira", "fijate",
        "ahora viene", "la siguiente", "antes de", "despues", "luego", "y aqui", "cuidado", "error",
        "gratis", "numero", "uno", "cuanto", "que hace", "el bueno", "recuerda", "ya sabes", "primero", "segundo", "tercero", "cuarto", "quinto", "dos", "tres", "cuatro"]

def norm(t):
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")

def is_rehook(text):
    t = norm(text)
    return "?" in text or any(re.search(rf"\b{re.escape(w)}\b", t) for w in LOOP)

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    gap = float(sys.argv[sys.argv.index("--max-gap") + 1]) if "--max-gap" in sys.argv else 6.0
    cfg, tim = json.load(open(a[0])), json.load(open(a[1]))
    if cfg.get("type") == "dub":
        beats = [(s["at"], s["tts"]) for s in cfg["sentences"]]
    else:
        beats = [(t["start"], s.get("tts", s.get("text", ""))) for s, t in zip(cfg["scenes"], tim["scenes"])]
    total = tim["total"]
    probs, marks = [], [0.0]
    for t, text in beats[1:]:
        if is_rehook(text):
            marks.append(t)
    marks.append(beats[-1][0] if len(beats) > 1 else total)  # gap measured up to the CTA
    for x, y in zip(marks, marks[1:]):
        if y - x > gap:
            probs.append(f"{y - x:.1f} s sin re-gancho entre {x:.1f} y {y:.1f} s")
    last = norm(beats[-1][1])
    if cfg.get("loop_end", False) and not re.search(r"(:|,|\.\.\.|…)\s*$", beats[-1][1].strip()):
        probs.append("la última frase no deja el bucle abierto hacia el inicio (termina en ':' / ',' / '…')")
    if "sigueme" not in last and "comenta" not in last:
        probs.append("la última frase no pide follow + comentario")
    print(f"hooklint: {len(marks) - 2} re-ganchos en {total:.1f} s (máx. hueco {gap:.0f} s)")
    for p in probs:
        print("  ⚠", p)
    if probs and "--strict" in sys.argv:
        sys.exit(1)

if __name__ == "__main__":
    main()
