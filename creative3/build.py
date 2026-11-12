"""BRC Creative 03 · tormenta solar a cámara lenta (10 s, 1080x1920, 60 fps). Blanco y negro, todo por código.

  python3 creative3/build.py
  cd creative3 && HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome npx --yes hyperframes@0.9.10 render . -f 60 -q delivery -o out.mp4

Música: music_boc.py (ambient tipo Boards of Canada con golpes espaciados en 2,6 / 5,0 / 7,4 s = explosiones).
Cámara: CAM, claves [t, yaw, pitch, dist, ty, roll, fov] unidas con Catmull-Rom (movimiento continuo, planos suaves).
Luz y capas: LOOK (valores base) y LOOK_KEYS (cambios a partir de un segundo).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {"cloud": 130000, "fibers": 30000, "vortex": 7000, "sparks": 26000, "burst": 7000, "shards": 140, "bokeh": 3200}
p = os.path.join(HERE, "config.json")
if os.path.exists(p): CFG.update(json.load(open(p)))
subprocess.run([sys.executable, os.path.join(HERE, "music_boc.py"), os.path.join(HERE, "assets/audio/music.wav")], check=True)
BT = json.load(open(os.path.join(HERE, "assets/audio/beats.json")))
DUR = BT["dur"]

#        t     yaw   pitch  dist  ty    roll  fov
CAM = [[0.0,  0.15,  0.42, 8.2,  0.8,  0.00, 0.95],   # lateral alto: cúpula, fibras que suben, esquirlas
       [2.6,  0.75,  0.18, 6.6,  0.9,  0.04, 0.98],   # travelling lateral hacia la explosión 1
       [4.2,  1.45,  0.95, 7.0,  0.3, -0.05, 0.95],   # sube...
       [5.6,  2.10,  1.38, 6.6,  0.0,  0.00, 0.92],   # cenital: el ojo y la geometría
       [6.9,  2.75,  0.10, 6.9,  0.3,  0.10, 0.98],   # baja por el lateral...
       [8.4,  3.30, -1.10, 6.2,  0.4,  0.00, 1.00],   # nadir: desde abajo, la tormenta encima
       [10.0, 3.80, -0.55, 7.4,  0.6, -0.06, 0.98]]   # sale en diagonal y se funde
LOOK = dict(beam=0, fib=1.0, vort=1.0, cloud=1.0, spark=1.0, burst=1.0, geo=1.0, gsize=1.6, gspin=0.10, shard=1.0,
            bloom=0.9, rays=0.7, expo=1.0)
LOOK_KEYS = [[2.6, dict(beam=1)], [4.6, dict(beam=0)]]

DRAW = open(os.path.join(HERE, "space3.js")).read().replace("__CFG__", json.dumps({
    "dur": DUR, "hits": BT["hits"], "env": BT["env"], "cam": CAM, "look": LOOK, "lookKeys": LOOK_KEYS, **CFG}))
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
