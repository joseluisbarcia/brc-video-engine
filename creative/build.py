"""BRC Creative · pieza espacial en blanco y negro (15 s, 1080x1920, 60 fps, todo por código).

  python3 creative/build.py
  cd creative && HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome npx --yes hyperframes@0.9.10 render . -f 60 -q delivery -o out.mp4

Música: dark techno de showreel/music.py (128 BPM, 8 compases = 15 s).
Guion visual: SEG, un dict por compás con valores de inicio (a) y fin (b). Entre compases, corte seco.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = {"firma": "BRC CREATIVE", "particles": 60000, "dust": 2600}
p = os.path.join(HERE, "config.json")
if os.path.exists(p): CFG.update(json.load(open(p)))

subprocess.run([sys.executable, os.path.join(HERE, "..", "showreel", "music.py"), os.path.join(HERE, "assets/audio/music.wav")], check=True)
BT = json.load(open(os.path.join(HERE, "assets/audio/beats.json")))
BAR, DUR = BT["bar"], BT["dur"]

BASE = dict(sph=1, ray=0, disc=0, tun=0, dist=4, yaw=0, pitch=0.2, roll=0, dz=0, look=0, fov=0.95, speed=1, t0=0,
            trail=0.3, react=1, scl=1, nz=0.3, gain=1, dustA=1, tess=0, tsize=1.2, tspin=0.5, rings=0.5, rsize=1.7,
            rspin=1, bloom=1.1, expo=1, inv=0)
def seg(a, b=None):
    A = {**BASE, **a}; B = {**A, **(b or {})}
    return {"a": A, "b": B}

SEG = [
    # 1 · núcleo que respira (frame 0 ya lleno)
    seg(dict(sph=1, ray=.3, dist=5.2, yaw=0, pitch=.25, trail=.25, rings=.7, rsize=1.6, bloom=1.3, react=.6),
        dict(dist=4.5, yaw=.45, pitch=.15)),
    # 2 · drop: estallido de rayos, estelas largas
    seg(dict(sph=.35, ray=1, dist=6.5, yaw=.9, pitch=-.25, roll=.15, trail=.65, gain=.5, tess=.6, tsize=1.05, rings=.35, nz=.2, bloom=1.4),
        dict(dist=9.0, yaw=1.4, roll=-.05)),
    # 3 · teseracto girando dentro del enjambre
    seg(dict(sph=.6, ray=.45, dist=7.0, yaw=2.1, pitch=.55, roll=.2, trail=.35, tess=1, tsize=1.45, tspin=.9, rings=.5, rsize=2.1, nz=.7),
        dict(dist=5.6, yaw=2.9, pitch=.35)),
    # 4 · contrapicado: el enjambre cae sobre la cámara
    seg(dict(sph=.3, ray=.85, dist=5.5, yaw=3.6, pitch=-1.05, trail=.55, gain=.55, tess=.8, tsize=1.25, tspin=1.4, rings=.6, rsize=2.4, nz=.4, speed=1.2),
        dict(dist=4.6, yaw=4.3, pitch=-.85)),
    # 5 · galaxia de canto que se abre
    seg(dict(sph=.12, ray=.05, disc=1, dist=10.5, yaw=0, pitch=.06, trail=.45, gain=1.7, tess=0, rings=.45, rsize=2.8, rspin=.4, nz=.25, bloom=1.25),
        dict(dist=8.5, yaw=.7, pitch=.55)),
    # 6 · vuelo por el túnel de anillos
    seg(dict(sph=0, tun=1, ray=.1, dist=.01, pitch=0, yaw=0, dz=1.0, look=6, fov=1.25, trail=.2, speed=1.4, gain=3.2, rings=.9, rsize=2.0, rspin=.6, nz=.15),
        dict(dz=-7.0, roll=.6)),
    # 7 · ruptura: todo colapsa a un punto
    seg(dict(sph=1, ray=.2, dist=6, yaw=1.2, pitch=.2, trail=.2, scl=1, rings=.3, rsize=1.2, react=.4, nz=.9),
        dict(scl=.04, rings=0, expo=.75, yaw=1.6, dustA=.3)),
    # 8 · estallido final y fundido a negro
    seg(dict(sph=.15, ray=1, dist=7.5, yaw=2.4, pitch=.3, trail=.9, scl=.05, tess=.5, tsize=1.6, rings=.6, rsize=3.2, bloom=1.6, expo=1.3),
        dict(scl=1.9, dist=8.5, yaw=2.8, expo=0.0, bloom=.6, tess=0, rings=0, dustA=0)),
]
flashes = [round(BAR * 1, 4), round(BAR * 4, 4), round(BAR * 7, 4)]

DRAW = open(os.path.join(HERE, "space.js")).read().replace("__CFG__", json.dumps({
    "bar": BAR, "kicks": BT["kicks"], "seg": SEG, "flashes": flashes, "particles": CFG["particles"], "dust": CFG["dust"]}))

firma = f'<div id="firma">{CFG["firma"]}</div>' if CFG.get("firma") else ""
html = f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/js/gsap.min.js"></script><style>
@font-face{{font-family:"JB";src:url("assets/fonts/jbmono.woff2") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}}
#cv{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#firma{{position:absolute;left:0;width:1080px;top:1180px;text-align:center;font:400 30px "JB",monospace;letter-spacing:.55em;color:#fff;opacity:0}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="1080" data-height="1920" data-fps="60">
<canvas id="cv" width="1080" height="1920"></canvas>{firma}
<audio id="mus" src="assets/audio/music.wav" data-start="0" data-volume="1"></audio>
</div>
<script>
var tl = gsap.timeline({{paused:true}});
{'tl.fromTo("#firma",{opacity:0,letterSpacing:".9em"},{opacity:.85,letterSpacing:".55em",duration:.9,ease:"expo.out"},' + str(round(DUR - 1.4, 3)) + ');' if firma else ''}
tl.to({{}},{{duration:.01}},{DUR - 0.01});
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl;
</script>
<script>{DRAW}</script>
</body></html>'''
open(os.path.join(HERE, "index.html"), "w").write(html)
print("index.html", len(html), f"{DUR}s")
