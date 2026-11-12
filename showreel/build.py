"""Showreel BRC Studio × Claude: 15 s, 1080x1920, 60 fps, todo por código.

  python3 showreel/build.py            -> genera música + showreel/index.html
  npx hyperframes@0.9.10 render showreel -f 60 -o renders/showreel.mp4

Configuración en showreel/config.json (textos, paleta, palabra del CTA). Cada escena es una función
que añade HTML + JS al timeline y, si dibuja en canvas, una función draw(t) que se llama en hf-seek.
El reloj es SOLO el tiempo del timeline (determinista: cada render sale idéntico).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import mascot  # noqa: E402

CFG = {
    "brand": "BRC Studio", "partner": "Claude", "cta_word": "CÓDIGO",
    "black": "#0B0A12", "purple": "#765DF6", "lilac": "#F4F2FF", "light": "#B8A9FF", "deep": "#2E2370",
    "fluid_word": "FLUIDO", "pixel_line": ["CADA PÍXEL", "ES CÓDIGO."], "sub": "hecho con Claude · 100 % código",
}
p = os.path.join(HERE, "config.json")
if os.path.exists(p): CFG.update(json.load(open(p)))
BK, PU, LI, LT, DP = CFG["black"], CFG["purple"], CFG["lilac"], CFG["light"], CFG["deep"]

subprocess.run([sys.executable, os.path.join(HERE, "music.py"), os.path.join(HERE, "assets/audio/music.wav")], check=True)
BEATS = json.load(open(os.path.join(HERE, "assets/audio/beats.json")))
B, BAR, DUR = BEATS["beat"], BEATS["bar"], BEATS["dur"]
def bt(bar, beat=0.0): return round(bar * BAR + beat * B, 4)

H, J = [], []           # html y js del timeline
add, js = H.append, J.append

# Escenas (inicio, fin) en compases
SC = {"hook": (0, 1), "slam": (1, 2), "glyph": (2, 3), "fluid": (3, 5), "iso": (5, 6), "pixel": (6, 7), "end": (7, 8)}
def show(sel, a, b):
    js(f'tl.set("{sel}",{{autoAlpha:1}},{a});tl.set("{sel}",{{autoAlpha:0}},{b});')

# ------------------------------------------------------------------ fondo global
add(f'''<div id="bg" class="full"></div><div id="grid" class="full"></div>''')

# ------------------------------------------------------------------ 1. GANCHO: el código de este vídeo
# Frase entera en el frame 0 sobre una pared con el código REAL de este showreel (build.py + draw.js) que sube a
# toda velocidad. Cada tiempo una línea se ilumina en morado; el cursor de la última línea se hincha y abre la escena 2.
a0, a1 = bt(0), bt(1)
import html as _h
_src = [l.rstrip() for l in (open(__file__).read() + "\n" + open(os.path.join(HERE, "draw.js")).read()).splitlines() if l.strip()]
_src = [l[:58] for l in _src[40:40 + 140]]
def _hl(l):
    e = _h.escape(l)
    for kw in ("def ", "var ", "function", "return", "for ", "if ", "tl.", "gsap", "import "):
        e = e.replace(kw, f'<b>{kw}</b>')
    return e
code = "".join(f'<div class="cl" id="cl{k}"><span class="ln">{k + 1:03d}</span>{_hl(l)}</div>' for k, l in enumerate(_src))
add(f'''<div id="s-hook" class="full scene">
 <div id="hk-code" class="code mono">{code}</div>
 <div id="hk-fade" class="full"></div>
 <div class="ui-top mono"><span>brc_showreel.py</span><span><i class="rec"></i> render 60 fps</span></div>
 <div id="hk-t" class="title" style="top:560px"><div id="hk-1">{CFG["brand"]}</div><div id="hk-2"><span class="pu">×</span> {CFG["partner"]}</div></div>
 <div id="hk-tag" class="mono" style="position:absolute;left:0;width:1080px;top:990px;text-align:center;font-size:34px;color:{LT}">// este vídeo es este código</div>
 <div id="hk-cur" class="cur"></div>
 <div id="hk-wipe" class="wipe"></div>
</div>''')
show("#s-hook", 0, a1)
js(f'tl.fromTo("#hk-code",{{y:0}},{{y:-2600,duration:{BAR},ease:"power1.in"}},0);')
for k in range(4):
    js(f'tl.fromTo("#cl{14 + k * 6}",{{backgroundColor:"{PU}00",color:"{LT}"}},{{backgroundColor:"{PU}",color:"{LI}",duration:.05,immediateRender:false}},{bt(0, k)});')
    js(f'tl.to("#cl{14 + k * 6}",{{backgroundColor:"{PU}00",color:"{LT}",duration:.3}},{bt(0, k) + 0.12});')
js(f'tl.fromTo("#hk-t",{{scale:1.06}},{{scale:1,duration:.5,ease:"expo.out"}},0);')
js(f'tl.fromTo("#hk-2",{{x:0}},{{keyframes:[{{x:-14,duration:.05}},{{x:0,duration:.25,ease:"elastic.out(1,.4)"}}],immediateRender:false}},{B});')
js(f'tl.fromTo("#hk-tag",{{opacity:0,y:20}},{{opacity:1,y:0,duration:.25}},{B * 1.5});')
js(f'tl.fromTo("#hk-cur",{{opacity:1}},{{opacity:0,duration:.01,repeat:5,yoyo:true,repeatDelay:{B / 2 - 0.01}}},0);')
js(f'tl.to("#hk-cur",{{scale:9,borderRadius:"50%",duration:{B * 0.9},ease:"expo.in"}},{a1 - B * 1.25});')
js(f'tl.fromTo("#hk-wipe",{{scale:0}},{{scale:1,duration:{B * 0.6},ease:"expo.in"}},{a1 - B * 0.6});')

# ------------------------------------------------------------------ 2. GOLPES de texto en cada tiempo
s0 = bt(1)
SL = [("BRC", PU, BK, "solid"), ("× " + CFG["partner"].upper(), BK, LI, "outline"), (CFG["cta_word"], LI, PU, "solid"), ("{ }", BK, PU, "x")]
for k, (txt, bg, fg, kind) in enumerate(SL):
    a, b = bt(1, k), bt(1, k + 1)
    size = 420 if len(txt) <= 3 else 330 if len(txt) <= 6 else 230
    if kind == "x": size = 640
    style = f"color:{fg}" if kind != "outline" else f"color:transparent;-webkit-text-stroke:5px {fg}"
    add(f'''<div id="sl{k}" class="full scene" style="background:{bg}">
  <div class="slam" id="sl{k}t" style="font-size:{size}px;{style}">{txt}</div>
  {f'<div class="slam" id="sl{k}f" style="font-size:{size}px;color:{fg};clip-path:inset(0 100% 0 0)">{txt}</div>' if kind == "outline" else ""}
  <div class="mono corner" style="color:{fg}">0{k + 1} / 04</div>
 </div>''')
    show(f"#sl{k}", a, b)
    js(f'tl.fromTo("#sl{k}t",{{scale:{1.5 if kind != "x" else 0.3},rotation:{0 if kind != "x" else -90}}},{{scale:1,rotation:0,duration:{B * 0.8},ease:"expo.out"}},{a});')
    if kind == "outline":
        js(f'tl.fromTo("#sl{k}f",{{clipPath:"inset(0 100% 0 0)",scale:1.5}},{{clipPath:"inset(0 0% 0 0)",scale:1,duration:{B * 0.85},ease:"expo.out"}},{a});')
    js(f'tl.fromTo("#sl{k}t",{{skewX:0}},{{keyframes:[{{skewX:-12,duration:.04}},{{skewX:0,duration:.18}}],immediateRender:false}},{a + B / 2});')

# ------------------------------------------------------------------ 3. CAMPO DE GLIFOS que forma BRC
g0, g1 = bt(2), bt(3)
add('''<div id="s-glyph" class="full scene"><canvas id="cv-glyph" width="1080" height="1920" class="full"></canvas>
 <div class="mono corner2">glyph.morph({ } → &lt;/&gt; → ; → BRC)</div></div>''')
show("#s-glyph", g0, g1)

# ------------------------------------------------------------------ 4. FLUIDO (WebGL)
f0, f1 = bt(3), bt(5)
add(f'''<div id="s-fluid" class="full scene">
 <canvas id="cv-fluid" width="1080" height="1920" class="full"></canvas>
 <canvas id="cv-flab" width="1080" height="1920" class="full"></canvas>
 <div class="mono corner2">metaballs · Σ r²/d² ≥ 1</div>
 <div id="fl-cnt" class="mono corner">gotas: <b id="fl-n">1</b></div>
</div>''')
show("#s-fluid", f0, f1)

# ------------------------------------------------------------------ 5. LA MÚSICA HECHA VISIBLE
# Anillo-osciloscopio que lee el music.wav real: forma de onda por fotograma + espectro en 64 bandas.
i0, i1 = bt(5), bt(6)
import numpy as _np, wave as _wave
_w = _wave.open(os.path.join(HERE, "assets/audio/music.wav")); _sr = _w.getframerate()
_x = _np.frombuffer(_w.readframes(_w.getnframes()), _np.int16).reshape(-1, 2).mean(1) / 32768
AUD = {"wave": [], "spec": [], "env": [], "fps": 60}
_bins = _np.geomspace(30, 4000, 65)
for _f in range(int((i1 - i0) * 60) + 2):
    c = int((i0 + _f / 60) * _sr); seg = _x[max(0, c - 1024):c + 1024]
    if len(seg) < 2048: seg = _np.pad(seg, (0, 2048 - len(seg)))
    wv = seg[512:1536:4][:240]; AUD["wave"].append([round(float(v), 3) for v in wv])
    X = _np.abs(_np.fft.rfft(seg * _np.hanning(2048))); fr = _np.fft.rfftfreq(2048, 1 / _sr)
    sp = [float(_np.log10(1e-6 + X[(fr >= _bins[k]) & (fr < _bins[k + 1])].mean() if ((fr >= _bins[k]) & (fr < _bins[k + 1])).any() else 1e-6)) for k in range(64)]
    AUD["spec"].append([round(max(0.0, min(1.0, (v + 1.0) / 3.2)), 3) for v in sp])
    AUD["env"].append(round(float(_np.sqrt(_np.mean(seg[768:1280] ** 2))), 4))
add(f'''<div id="s-aud" class="full scene"><canvas id="cv-aud" width="1080" height="1920" class="full"></canvas>
 <div class="mono corner2">music.py → numpy · 128 BPM</div>
 <div id="au-c" class="mono" style="position:absolute;left:0;width:1080px;top:925px;text-align:center;font-size:34px;color:{LI}">kick(<span class="pu">140 → 42 Hz</span>)</div>
 <div id="au-c2" class="mono" style="position:absolute;left:0;width:1080px;top:975px;text-align:center;font-size:26px;color:{LT}">sub · 41 Hz · sin muestras</div>
 <div id="au-tag" class="pxl" style="top:1420px;font-size:120px">HASTA EL <span class="pu">SONIDO</span></div>
</div>''')
show("#s-aud", i0, i1)
js(f'tl.fromTo("#au-tag",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.25,ease:"expo.out"}},{bt(5, 1)});')
js(f'tl.fromTo("#au-c,#au-c2",{{opacity:0}},{{opacity:1,duration:.2}},{i0 + 0.05});')

# ------------------------------------------------------------------ 6. CADA PÍXEL ES CÓDIGO + TIMING
p0, p1 = bt(6), bt(7)
add(f'''<div id="s-pixel" class="full scene">
 <div id="px-a" class="pxl">{CFG["pixel_line"][0]}</div><div id="px-b" class="pxl pu">{CFG["pixel_line"][1]}</div>
 <div id="px-fps" class="bignum"><span id="px-n">00</span><small>fps</small></div>
 <div id="px-sp" class="sp"><div>SIN</div><div class="pu">PLANTILLAS<i id="px-st"></i></div></div>
 <div id="px-scan" class="full">{''.join(f'<i class="sc" style="top:{i * 160}px"></i>' for i in range(12))}</div>
</div>''')
show("#s-pixel", p0, p1)
js(f'tl.fromTo("#px-a",{{filter:"blur(40px)",opacity:0,scale:1.3}},{{filter:"blur(0px)",opacity:1,scale:1,duration:{B * 0.9},ease:"expo.out"}},{p0});')
js(f'tl.fromTo("#px-b",{{filter:"blur(40px)",opacity:0,scale:1.3}},{{filter:"blur(0px)",opacity:1,scale:1,duration:{B * 0.9},ease:"expo.out"}},{p0 + B});')
js(f'tl.to("#px-a,#px-b",{{opacity:0,y:-80,filter:"blur(20px)",duration:.15}},{bt(6, 2) - 0.08});')
js(f'tl.fromTo("#px-fps",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{bt(6, 2)});')
js(f'(function(){{var o={{n:0}};tl.fromTo(o,{{n:0}},{{n:60,duration:{B * 0.8},ease:"power2.out",onUpdate:function(){{document.getElementById("px-n").textContent=String(Math.round(o.n)).padStart(2,"0")}}}},{bt(6, 2)});}})();')
js(f'tl.to("#px-fps",{{opacity:0,scale:1.4,duration:.1}},{bt(6, 3) - 0.05});')
js(f'tl.fromTo("#px-sp",{{opacity:0,scale:1.5}},{{opacity:1,scale:1,duration:.18,ease:"expo.out"}},{bt(6, 3)});')
js(f'tl.fromTo("#px-st",{{scaleX:0}},{{scaleX:1,duration:.22,ease:"expo.out"}},{bt(6, 3) + 0.18});')
js(f'tl.fromTo("#px-scan .sc",{{scaleX:0}},{{scaleX:1,duration:{B * 0.7},stagger:.025,ease:"expo.out",transformOrigin:"0% 50%"}},{bt(6, 2.5)});')
js(f'tl.to("#px-scan .sc",{{scaleX:0,transformOrigin:"100% 50%",duration:.2,stagger:.01}},{p1 - 0.22});')

# ------------------------------------------------------------------ 7. CIERRE con la mascota
e0 = bt(7)
robot = mascot.static_svg("pulgar", PU)
add(f'''<div id="s-end" class="full scene">
 <div id="en-glow"></div>
 <div id="en-bot">{robot}</div>
 <div id="en-t" class="title" style="top:300px"><div id="en-1">{CFG["brand"]}<span class="pu">.</span></div></div>
 <div id="en-sub" class="mono">{CFG["sub"]}</div>
 <div id="en-cta" class="cta">Sígueme y comenta <b>{CFG["cta_word"]}</b></div>
</div>''')
show("#s-end", e0, DUR + 1)
js(f'tl.fromTo("#en-1",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:.45,ease:"expo.out"}},{e0});')
js(f'tl.fromTo("#en-bot",{{y:600,rotation:-12}},{{y:0,rotation:0,duration:.6,ease:"back.out(1.6)"}},{e0 + 0.08});')
js(f'tl.fromTo("#en-sub",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.3}},{e0 + B});')
js(f'tl.fromTo("#en-cta",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2.2)"}},{e0 + 2 * B});')
js(f'tl.to("#en-cta",{{scale:1.06,duration:.12,yoyo:true,repeat:1}},{e0 + 3 * B});')
js(f'tl.fromTo("#m-eR",{{scaleY:1,transformOrigin:"50% 50%"}},{{keyframes:[{{scaleY:.1,duration:.08}},{{scaleY:1,duration:.12}}],immediateRender:false}},{e0 + 2.5 * B});')
js(f'tl.fromTo("#en-glow",{{scale:.4,opacity:0}},{{scale:1,opacity:1,duration:.8,ease:"expo.out"}},{e0});')
js(f'tl.to("#en-bot",{{y:-14,duration:{B / 2},yoyo:true,repeat:5,ease:"sine.inOut"}},{e0 + 0.7});')

# ------------------------------------------------------------------ cámara: golpe en cada bombo
for k in BEATS["kicks"]:
    js(f'tl.fromTo("#cam",{{scale:1.018}},{{scale:1,duration:{B * 0.8},ease:"power3.out",immediateRender:false}},{k});')
for c in (bt(1), bt(3), bt(7)):
    js(f'tl.fromTo("#flash",{{opacity:.85}},{{opacity:0,duration:.25,ease:"power2.out",immediateRender:false}},{c});')

CSS = f'''
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2")}}
@font-face{{font-family:"Anton";src:url("assets/fonts/anton.woff2") format("woff2")}}
@font-face{{font-family:"Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700}}
@font-face{{font-family:"JB";src:url("assets/fonts/jbmono.woff2") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:{BK}}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;background:{BK};color:{LI};font-family:"Inter"}}
.full{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%}}
.scene{{visibility:hidden;opacity:0;overflow:hidden}}
#bg{{background:radial-gradient(900px 1200px at 50% 42%,#1A1530 0%,{BK} 70%)}}
#grid{{background-image:linear-gradient({PU}14 2px,transparent 2px),linear-gradient(90deg,{PU}14 2px,transparent 2px);background-size:90px 90px;background-position:45px 0}}
.mono{{font-family:"JB",monospace;font-size:28px;letter-spacing:.02em;color:{LT}}}
.pu{{color:{PU}}}
.ui-top{{position:absolute;left:60px;right:60px;top:230px;display:flex;justify-content:space-between;opacity:.85}}
.rec{{display:inline-block;width:16px;height:16px;border-radius:50%;background:{PU};margin-right:8px;vertical-align:1px}}
.title{{position:absolute;left:0;width:1080px;top:330px;text-align:center;font-family:"Cal Sans";line-height:.95;letter-spacing:-.02em}}
#hk-1{{font-size:190px}}#hk-2{{font-size:150px;color:{LT}}}
#en-1{{font-size:200px}}
.panel{{position:absolute;left:60px;top:780px;width:960px;height:600px;border-radius:36px;background:#14112299;border:2px solid {PU}33}}
.plab{{position:absolute;left:30px;top:-50px}}
.ball{{position:absolute;left:0;top:0;width:68px;height:68px;border-radius:50%;background:radial-gradient(circle at 35% 30%,{LI} 0%,{LT} 18%,{PU} 55%,{DP} 100%);box-shadow:0 0 60px 10px {PU}aa}}
.ruler{{position:absolute;left:60px;right:60px;top:1430px}}
.rl{{display:flex;justify-content:space-between;font-size:22px;opacity:.6;margin-bottom:14px}}
.trk{{position:relative;height:30px;margin-bottom:10px}}.trk i{{position:absolute;top:0;height:30px;border-radius:8px;background:{PU}}}
.ph{{position:absolute;top:-10px;width:4px;height:120px;background:{LI};box-shadow:0 0 12px {LI}}}
.code{{position:absolute;left:40px;top:300px;width:1000px;font-size:24px;line-height:38px;white-space:pre;color:{LT};opacity:.5}}
.cl{{padding:0 10px;border-radius:6px}}.cl b{{color:{PU};font-weight:400}}.ln{{display:inline-block;width:70px;color:{PU}88}}
#hk-fade{{background:linear-gradient({BK} 0%,{BK}00 22%,{BK}00 60%,{BK}ee 100%),radial-gradient(700px 360px at 50% 690px,{BK}f2 0%,{BK}aa 55%,{BK}00 100%)}}
.cur{{position:absolute;left:520px;top:1080px;width:40px;height:64px;background:{PU};border-radius:4px;box-shadow:0 0 40px {PU}}}
.wipe{{position:absolute;left:540px;top:960px;width:4400px;height:4400px;margin:-2200px 0 0 -2200px;border-radius:50%;background:{PU};transform:scale(0)}}
.slam{{position:absolute;left:0;top:0;width:1080px;height:1920px;display:flex;align-items:center;justify-content:center;font-family:"Anton";line-height:.9;text-align:center;letter-spacing:-.01em}}
.corner{{position:absolute;right:60px;top:230px;font-size:26px}}
.corner2{{position:absolute;left:60px;top:230px;font-size:26px;opacity:.8}}
.outline-word{{position:absolute;left:-40px;top:620px;width:1300px;font-family:"Anton";font-size:420px;line-height:1;color:transparent;-webkit-text-stroke:5px {PU}cc;white-space:nowrap}}
.pxl{{position:absolute;left:0;width:1080px;text-align:center;font-family:"Anton";font-size:200px;line-height:1}}
#px-a{{top:640px}}#px-b{{top:860px}}
.bignum{{position:absolute;left:0;width:1080px;top:560px;text-align:center;font-family:"Anton";font-size:520px;line-height:1;color:{PU};opacity:0}}
.bignum small{{font-size:120px;color:{LI};margin-left:14px}}
.sp{{position:absolute;left:0;top:700px;width:1080px;text-align:center;font-family:'Anton';font-size:210px;line-height:1;opacity:0}}.sp i{{position:absolute;left:-10px;right:-10px;top:96%;height:16px;background:{LI};transform-origin:0 50%}}.sp div{{position:relative;display:inline-block}}.sp div:first-child{{display:block;font-size:150px;color:{LT}}}
.sc{{position:absolute;left:0;width:1080px;height:6px;background:{PU}55}}
.tm{{display:none}}
.tm div{{position:absolute;left:0;width:1080px;text-align:center;font-family:"Anton";font-size:250px;line-height:1}}
.tmr,.tmb{{mix-blend-mode:screen;opacity:.9}}.tmw{{color:{LI}}}
#en-glow{{position:absolute;left:90px;top:500px;width:900px;height:900px;border-radius:50%;background:radial-gradient({PU}55 0%,transparent 65%)}}
#en-bot{{position:absolute;left:370px;top:620px;transform-origin:50% 100%}}#en-bot svg{{width:340px;height:auto}}
#en-sub{{position:absolute;left:0;width:1080px;top:530px;text-align:center;font-size:36px}}
.cta{{position:absolute;left:150px;width:780px;top:1340px;height:120px;border-radius:60px;background:{PU};color:{LI};font:700 46px "Inter";display:flex;align-items:center;justify-content:center;gap:14px;box-shadow:0 0 60px {PU}88}}
.cta b{{background:{LI};color:{PU};padding:4px 18px;border-radius:30px}}
#flash{{position:absolute;inset:0;background:{LI};opacity:0;pointer-events:none;mix-blend-mode:screen}}
#grain{{position:absolute;inset:0;pointer-events:none;opacity:.07}}
'''

# ------------------------------------------------------------------ dibujo en canvas (glifos, fluido, mapa)
DRAW = open(os.path.join(HERE, "draw.js")).read()
DRAW = DRAW.replace("__CFG__", json.dumps({"B": B, "BAR": BAR, "g0": g0, "g1": g1, "f0": f0, "f1": f1, "i0": i0, "i1": i1,
                                            "aud": AUD, "PU": PU, "LI": LI, "LT": LT, "DP": DP, "BK": BK, "kicks": BEATS["kicks"]}))

html = f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/js/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="1080" data-height="1920" data-fps="60">
<div id="cam">{"".join(H)}</div>
<div id="flash"></div>
<audio id="mus" src="assets/audio/music.wav" data-start="0" data-volume="1"></audio>
</div>
<script>
var tl = gsap.timeline({{paused:true}});
{"".join(J)}
tl.to({{}},{{duration:.01}},{DUR - 0.01});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
<script>{DRAW}</script>
</body></html>'''
open(os.path.join(HERE, "index.html"), "w").write(html)
json.dump({"scenes": {k: [bt(a), bt(b)] for k, (a, b) in SC.items()}, "dur": DUR}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
print("index.html", len(html), "bytes", f"{DUR}s")
