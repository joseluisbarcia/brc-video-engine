"""Anuncio 2 de María (4-dic, Jose): gancho «¿Te has buscado alguna vez en Google Maps? Tus clientes sí.»,
tarjetas C/D con el tema neón (lienzo y animaciones distintas del anuncio 1) y P2/P3 del anuncio 1 (v2).
Carpeta de trabajo w3/. Fuentes: SRC abajo (cambiar los SHA si se vuelven a renderizar)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_ad_presentadora.py"), encoding="utf-8").read()
head, tail = src.split('\nos.makedirs("w"')
exec(head)
SRC["p1"] = os.environ.get("P1", f"{R}/f336cfa57241131246eeab96c30064f3487bcdb6/v/mix/maria-gancho2-v2.mp4")
SRC["a"] = os.environ.get("C", f"{R}/a03e92c1587c88d63f40459778332eba363c8cf3/v/2026-12-04-meta-maria2-tarjetas-c.mp4")
SRC["b"] = os.environ.get("D", f"{R}/a03e92c1587c88d63f40459778332eba363c8cf3/v/2026-12-04-meta-maria2-tarjetas-d.mp4")
VOZ["p1"] = ("assets/maria/audio/maria-gancho2-1-4s.mp3", 0.0)
CHUNKS["p1"] = ["¿Te has buscado alguna vez", "en *Google* *Maps*?", "Tus clientes *sí*."]
exec(('\nos.makedirs("w"' + tail).replace('"w/', '"w3/').replace("f\"w/", "f\"w3/").replace('makedirs("w"', 'makedirs("w3"')
     .replace('subtitles=w/', 'subtitles=w3/').replace("anuncio-meta-maria-v2.mp4", "anuncio-meta-maria2-v1.mp4"))
