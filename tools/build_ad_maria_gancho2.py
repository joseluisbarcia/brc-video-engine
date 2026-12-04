"""Variante del anuncio de María con el gancho 2 («¿Te has buscado alguna vez en Google Maps? Tus clientes sí.»).
Igual que build_ad_presentadora.py (v3) pero cambia el clip P1. Carpeta de trabajo w2/."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_ad_presentadora.py"), encoding="utf-8").read()
head, tail = src.split('\nos.makedirs("w"')
exec(head)
SRC["p1"] = f"{R}/69841c3e891d4b831c5aa2948e45849f6e018fc0/v/mix/maria-gancho2-v1.mp4"
VOZ["p1"] = ("assets/maria/audio/maria-gancho2-1-4s.mp3", 0.0)
CHUNKS["p1"] = ["¿Te has buscado alguna vez", "en *Google* *Maps*?", "Tus clientes *sí*."]
exec(('\nos.makedirs("w"' + tail).replace('"w/', '"w2/').replace("f\"w/", "f\"w2/").replace('makedirs("w"', 'makedirs("w2"').replace('subtitles=w/', 'subtitles=w2/')
     .replace("anuncio-meta-maria-v3.mp4", "anuncio-meta-maria-gancho2-v1.mp4"))
