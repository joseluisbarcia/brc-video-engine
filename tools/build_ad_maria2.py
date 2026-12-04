"""Anuncio 2 de María (4-dic, Jose). v3: María solo en el gancho (lipsync bueno); la oferta y el CTA van en voz en off sobre el tramo D2,
porque el lipsync de P2 y P3 «pierde toda la credibilidad». Antes: gancho «¿Te has buscado alguna vez en Google Maps? Tus clientes sí.»,
tarjetas C/D con el tema neón (lienzo y animaciones distintas del anuncio 1) y P2/P3 del anuncio 1 (v2).
Carpeta de trabajo w3/. Fuentes: SRC abajo (cambiar los SHA si se vuelven a renderizar)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "build_ad_presentadora.py"), encoding="utf-8").read()
head, tail = src.split('\nos.makedirs("w"')
exec(head)
SRC["p1"] = os.environ.get("P1", f"{R}/f336cfa57241131246eeab96c30064f3487bcdb6/v/mix/maria-gancho2-v2.mp4")
SRC["a"] = os.environ.get("C", f"{R}/ed70f3f54fc04f4877e67283b80b41fdefb0cbe3/v/2026-12-04-meta-maria2-tarjetas-c.mp4")
for k_ in ("p2", "p3"): SRC.pop(k_, None)
SRC["b"] = os.environ.get("D", f"{R}/ed70f3f54fc04f4877e67283b80b41fdefb0cbe3/v/2026-12-04-meta-maria2-tarjetas-d2.mp4")
VOZ["p1"] = ("assets/maria/audio/maria-gancho2-1-4s.mp3", 0.0)
CHUNKS["p1"] = ["¿Te has buscado alguna vez", "en *Google* *Maps*?", "Tus clientes *sí*."]
exec(('\nos.makedirs("w"' + tail).replace('"w/', '"w3/').replace("f\"w/", "f\"w3/").replace('makedirs("w"', 'makedirs("w3"')
     .replace('subtitles=w/', 'subtitles=w3/').replace("anuncio-meta-maria-v2.mp4", "anuncio-meta-maria2-v3.mp4").replace('["p1", "a", "p2", "b", "p3"]', '["p1", "a", "b"]'))
