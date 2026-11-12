"""BRC Creative 04 · tormenta solar a cámara lenta (16 s, 1080x1920, 60 fps). Blanco y negro, todo por código.

  python3 creative4/build.py
  cd creative4 && HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome npx --yes hyperframes@0.9.10 render . -f 60 -q delivery -o out.mp4

Música: music_dark.py (ambient oscuro y denso; golpes amortiguados cada 2 s = pulsos de luz y proyecciones).
Cámara: SHOTS, planos de ~4 s con corte; dentro de cada plano, movimiento lento con easing.
Luz y capas: LOOK (valores base) y LOOK_KEYS (cambios a partir de un segundo).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {"cloud": 200000, "fibers": 52000, "vortex": 12000, "sparks": 60000, "burst": 9000, "shards": 220, "bokeh": 3500, "erupt": 22000, "stars": 40000}
p = os.path.join(HERE, "config.json")
if os.path.exists(p): CFG.update(json.load(open(p)))
subprocess.run([sys.executable, os.path.join(HERE, "music_dark.py"), os.path.join(HERE, "assets/audio/music.wav")], check=True)
BT = json.load(open(os.path.join(HERE, "assets/audio/beats.json")))
DUR = BT["dur"]

# Planos de ~4 s con corte entre ellos; dentro de cada plano la cámara se mueve muy despacio.
#        t0    t1    [yaw, pitch, dist, ty, roll, fov] inicio  ->  fin
SHOTS = [[0.0,  4.0,  [0.10, 0.42, 7.6, 1.0, 0.00, 0.95], [0.32, 0.36, 6.9, 1.0, 0.02, 0.95]],   # picado frontal: pirámide, fibras, esquirlas
         [4.0,  8.0,  [1.30, 0.06, 7.4, 0.5, 0.00, 1.00], [1.75, 0.10, 7.0, 0.7, -0.02, 1.00]],  # lateral raso: el plano geométrico y la columna
         [8.0,  12.0, [2.40, 1.42, 7.0, 0.0, 0.00, 0.92], [2.85, 1.40, 6.2, 0.0, 0.00, 0.92]],   # cenital: el ojo y el hexágono
         [12.0, 16.0, [3.90, 0.62, 5.8, 0.3, 0.42, 1.00], [4.20, 0.55, 5.0, 0.3, 0.48, 1.00]]]   # oblicuo inclinado sobre el remolino
LOOK = dict(beam=0, fib=.55, vort=.6, cloud=.6, spark=.35, burst=.5, erupt=.15, stars=.07, geo=1.45, gsize=1.6, gspin=0.10, shard=1.0,
            bloom=0.9, rays=0.7, expo=1.0)
LOOK_KEYS = [[4.0, dict(beam=1)], [8.0, dict(beam=0)]]

DRAW = open(os.path.join(HERE, "space4.js")).read().replace("__CFG__", json.dumps({
    "dur": DUR, "hits": BT["hits"], "env": BT["env"], "shots": SHOTS, "look": LOOK, "lookKeys": LOOK_KEYS, **CFG}))
html = f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/js/gsap.min.js"></script><style>
@font-face{{font-family:"JB";src:url("assets/fonts/jbmono.woff2") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"JB"}}
canvas{{position:absolute;left:0;top:0;width:1080px;height:1920px}}#pre{{position:absolute;left:-99px;font-family:"JB"}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="1080" data-height="1920" data-fps="60">
<canvas id="cv" width="1080" height="1920"></canvas><canvas id="lab" width="1080" height="1920"></canvas><span id="pre">0</span>
<audio id="mus" src="assets/audio/music.wav" data-start="0" data-volume="1"></audio>
</div>
<script>
var tl = gsap.timeline({{paused:true}}); tl.to({{}},{{duration:.01}},{DUR - 0.01});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script>
<script>{DRAW}</script>
</body></html>'''
open(os.path.join(HERE, "index.html"), "w").write(html)
print("index.html", len(html), f"{DUR}s")
