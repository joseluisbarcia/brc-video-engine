"""BRC Creative 02 · base de 7 s (1080x1920, 60 fps). Denso, espacial, claroscuro en blanco y negro.

  python3 creative2/build.py
  cd creative2 && HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome npx --yes hyperframes@0.9.10 render . -f 60 -q delivery -o out.mp4

Música: music_amb.py (techno minimal ambiental, 137,14 BPM, 4 compases = 7 s).
Guion visual: SEG, un dict por compás con valores de inicio (a) y fin (b); corte seco entre compases.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {"cloud": 110000, "fibers": 36000, "shards": 70, "bokeh": 3000}
p = os.path.join(HERE, "config.json")
if os.path.exists(p): CFG.update(json.load(open(p)))
subprocess.run([sys.executable, os.path.join(HERE, "music_amb.py"), os.path.join(HERE, "assets/audio/music.wav")], check=True)
BT = json.load(open(os.path.join(HERE, "assets/audio/beats.json")))
DUR = BT["dur"]

BASE = dict(dist=6.0, yaw=0.3, pitch=0.5, roll=0, ty=0.2, fov=0.95, beam=0, fgain=.65, geo=0.8, gsize=1.55, gspin=0.12,
            shard=1, bloom=1.0, rays=0.8, expo=1.0, fade=1)
def seg(a, b=None):
    A = {**BASE, **a}; B = {**A, **(b or {})}; return {"a": A, "b": B}
SEG = [
    # 1 · cúpula vista desde arriba en diagonal: fibras que suben, merkaba debajo, esquirlas con números
    seg(dict(dist=6.6, yaw=.25, pitch=.62, ty=.6, geo=.75, rays=.7, bloom=.9),
        dict(dist=5.9, yaw=.55, pitch=.5)),
    # 2 · la cámara baja: columna de luz volumétrica que sube del núcleo
    seg(dict(dist=5.6, yaw=.7, pitch=.32, ty=1.0, beam=1, rays=.9, bloom=.9, geo=.8, fgain=.5),
        dict(dist=4.9, yaw=1.0, pitch=.12, ty=1.4)),
    # 3 · CORTE en el golpe: vista cenital, el toro es un ojo y la geometría un hexágono (cubo por su diagonal)
    seg(dict(dist=6.6, yaw=0, pitch=1.47, ty=0, geo=1.0, gspin=.18, rays=1.4, bloom=1.25, expo=1.1),
        dict(dist=5.9, yaw=.35)),
    # 4 · acercamiento lento girando, respira y se apaga en el último tiempo
    seg(dict(dist=5.8, yaw=.4, pitch=1.4, ty=0, geo=1.0, gspin=.22, rays=1.2, bloom=1.2),
        dict(dist=4.6, yaw=.85, pitch=1.25)),
]
# el último compás funde solo en su último tiempo: se aplica con una curva propia en JS a partir de 'fade'
DRAW = open(os.path.join(HERE, "space2.js")).read().replace("__CFG__", json.dumps({
    "bar": BT["bar"], "kicks": BT["kicks"], "hits": BT["hits"], "env": BT["env"], "seg": SEG, "dur": DUR, **CFG}))
html = f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/js/gsap.min.js"></script><style>
@font-face{{font-family:"JB";src:url("assets/fonts/jbmono.woff2") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"JB"}}
canvas{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#pre{{position:absolute;left:-99px;font-family:"JB"}}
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
