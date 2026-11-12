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

# ------------------------------------------------------------------ 1. GANCHO: editor + curva de easing
a0, a1 = bt(0), bt(1)
CURVE = "M120 520 C 420 520, 480 80, 840 80"
add(f'''<div id="s-hook" class="full scene">
 <div class="ui-top mono"><span>brc_showreel.html</span><span><i class="rec"></i> 60 fps · 1080×1920</span></div>
 <div id="hk-t" class="title"><div id="hk-1">{CFG["brand"]}</div><div id="hk-2"><span class="pu">×</span> {CFG["partner"]}</div></div>
 <div id="hk-panel" class="panel">
  <div class="mono plab">ease.inOut(<span class="pu">t</span>)</div>
  <svg width="960" height="600" viewBox="0 0 960 600" style="position:absolute;left:0;top:0">
   <g stroke="{LI}" stroke-opacity=".08">{''.join(f'<line x1="{120 + i * 90}" y1="60" x2="{120 + i * 90}" y2="540"/>' for i in range(9))}{''.join(f'<line x1="120" y1="{80 + i * 110}" x2="840" y2="{80 + i * 110}"/>' for i in range(5))}</g>
   <path d="M120 540 L120 60 M100 520 L860 520" stroke="{LI}" stroke-opacity=".35" stroke-width="3" fill="none"/>
   <path id="hk-cv" d="{CURVE}" stroke="{PU}" stroke-width="9" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
   <line x1="420" y1="520" x2="420" y2="520" stroke="{LT}" stroke-width="3" stroke-dasharray="6 8" opacity=".6"/>
   <circle cx="420" cy="520" r="12" fill="{BK}" stroke="{LT}" stroke-width="4"/><circle cx="480" cy="80" r="12" fill="{BK}" stroke="{LT}" stroke-width="4"/>
   <line x1="120" y1="520" x2="420" y2="520" stroke="{LT}" stroke-width="2" opacity=".5"/><line x1="840" y1="80" x2="480" y2="80" stroke="{LT}" stroke-width="2" opacity=".5"/>
  </svg>
  <div id="hk-ball" class="ball"></div>
 </div>
 <div class="ruler"><div class="mono rl">{''.join(f'<span>0{i}:00</span>' for i in range(5))}</div>
  <div class="trk"><i style="left:0;width:24%"></i><i style="left:26%;width:12%"></i><i style="left:40%;width:30%;background:{LT}"></i><i style="left:72%;width:28%"></i></div>
  <div class="trk"><i style="left:6%;width:40%;background:{DP}"></i><i style="left:50%;width:46%;background:{DP}"></i></div>
  <div id="hk-ph" class="ph"></div></div>
 <div id="hk-wipe" class="wipe"></div>
</div>''')
show("#s-hook", 0, a1)
js(f'tl.fromTo("#hk-cv",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{2 * B},ease:"power2.inOut"}},{0.15});')
js(f'tl.fromTo("#hk-ph",{{left:"0%"}},{{left:"100%",duration:{BAR},ease:"none"}},0);')
js(f'tl.fromTo("#hk-t",{{scale:1.08}},{{scale:1,duration:.5,ease:"expo.out"}},0);')
js(f'tl.fromTo("#hk-2",{{x:0}},{{keyframes:[{{x:-14,duration:.05}},{{x:0,duration:.25,ease:"elastic.out(1,.4)"}}],immediateRender:false}},{B});')
# la bola recorre la curva (posición calculada en JS con la curva bezier)
js(f'''(function(){{var P=[[120,520],[420,520],[480,80],[840,80]];
 function bz(u){{var a=1-u;return [a*a*a*P[0][0]+3*a*a*u*P[1][0]+3*a*u*u*P[2][0]+u*u*u*P[3][0],a*a*a*P[0][1]+3*a*a*u*P[1][1]+3*a*u*u*P[2][1]+u*u*u*P[3][1]]}}
 var o={{u:0}};tl.fromTo(o,{{u:0}},{{u:1,duration:{2 * B},ease:"power2.inOut",onUpdate:function(){{var q=bz(o.u);gsap.set("#hk-ball",{{x:q[0]-34,y:q[1]-34}})}}}},0.15);
 gsap.set("#hk-ball",{{x:86,y:486}});}})();''')
js(f'tl.fromTo("#hk-ball",{{scale:0}},{{scale:1,duration:.3,ease:"back.out(3)"}},0.05);')
js(f'tl.to("#hk-ball",{{scale:1.6,duration:.12,yoyo:true,repeat:1}},{0.15 + 2 * B});')
js(f'tl.fromTo("#hk-wipe",{{scale:0}},{{scale:1,duration:{B * 1.2},ease:"expo.in"}},{a1 - B * 1.2});')

# ------------------------------------------------------------------ 2. GOLPES de texto en cada tiempo
s0 = bt(1)
SL = [("CLAUDE", PU, BK, "solid"), (CFG["brand"].upper(), BK, LI, "outline"), (CFG["cta_word"], LI, PU, "solid"), ("×", BK, PU, "x")]
for k, (txt, bg, fg, kind) in enumerate(SL):
    a, b = bt(1, k), bt(1, k + 1)
    size = 330 if len(txt) <= 6 else 210
    if kind == "x": size = 900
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
 <div class="mono corner2">glyph.morph(■ → + → ▲ → BRC)</div></div>''')
show("#s-glyph", g0, g1)

# ------------------------------------------------------------------ 4. FLUIDO (WebGL)
f0, f1 = bt(3), bt(5)
add(f'''<div id="s-fluid" class="full scene">
 <div id="fl-word" class="outline-word">{CFG["fluid_word"]}</div>
 <canvas id="cv-fluid" width="1080" height="1920" class="full"></canvas>
 <div class="mono corner2">metaballs · Σ r²/d² ≥ 1</div>
 <div id="fl-cnt" class="mono corner">gotas: <b id="fl-n">1</b></div>
</div>''')
show("#s-fluid", f0, f1)
js(f'tl.fromTo("#fl-word",{{scale:1.25,opacity:0}},{{scale:1,opacity:1,duration:.6,ease:"expo.out"}},{f0});')
js(f'tl.to("#fl-word",{{x:-60,duration:{f1 - f0},ease:"none"}},{f0});')

# ------------------------------------------------------------------ 5. MAPA ISOMÉTRICO con onda
i0, i1 = bt(5), bt(6)
add('''<div id="s-iso" class="full scene"><canvas id="cv-iso" width="1080" height="1920" class="full"></canvas>
 <div class="mono corner2">z = sin(r − t) · e<sup>−r</sup></div></div>''')
show("#s-iso", i0, i1)

# ------------------------------------------------------------------ 6. CADA PÍXEL ES CÓDIGO + TIMING
p0, p1 = bt(6), bt(7)
add(f'''<div id="s-pixel" class="full scene">
 <div id="px-a" class="pxl">{CFG["pixel_line"][0]}</div><div id="px-b" class="pxl pu">{CFG["pixel_line"][1]}</div>
 <div id="px-fps" class="bignum"><span id="px-n">00</span><small>fps</small></div>
 <div id="px-tm" class="tm"><div class="tmr" style="color:{PU}">TIMING</div><div class="tmb" style="color:{LT}">TIMING</div><div class="tmw">TIMING</div></div>
 <svg id="px-rings" class="full" viewBox="0 0 1080 1920">{''.join(f'<circle class="rg" cx="540" cy="960" r="{120 + i * 120}" fill="none" stroke="{PU}" stroke-width="{10 - i}" opacity="0"/>' for i in range(7))}</svg>
</div>''')
show("#s-pixel", p0, p1)
js(f'tl.fromTo("#px-a",{{filter:"blur(40px)",opacity:0,scale:1.3}},{{filter:"blur(0px)",opacity:1,scale:1,duration:{B * 0.9},ease:"expo.out"}},{p0});')
js(f'tl.fromTo("#px-b",{{filter:"blur(40px)",opacity:0,scale:1.3}},{{filter:"blur(0px)",opacity:1,scale:1,duration:{B * 0.9},ease:"expo.out"}},{p0 + B});')
js(f'tl.to("#px-a,#px-b",{{opacity:0,y:-80,filter:"blur(20px)",duration:.15}},{bt(6, 2) - 0.08});')
js(f'tl.fromTo("#px-fps",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.2,ease:"back.out(2)"}},{bt(6, 2)});')
js(f'(function(){{var o={{n:0}};tl.fromTo(o,{{n:0}},{{n:60,duration:{B * 0.8},ease:"power2.out",onUpdate:function(){{document.getElementById("px-n").textContent=String(Math.round(o.n)).padStart(2,"0")}}}},{bt(6, 2)});}})();')
js(f'tl.to("#px-fps",{{opacity:0,scale:1.4,duration:.1}},{bt(6, 3) - 0.05});')
js(f'tl.fromTo("#px-tm",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.18,ease:"expo.out"}},{bt(6, 3)});')
js(f'tl.fromTo("#px-tm .tmr",{{x:0}},{{x:-18,duration:{B},ease:"none"}},{bt(6, 3)});tl.fromTo("#px-tm .tmb",{{x:0}},{{x:18,duration:{B},ease:"none"}},{bt(6, 3)});')
js(f'tl.fromTo("#px-rings .rg",{{opacity:0,scale:.2,transformOrigin:"540px 960px"}},{{opacity:.8,scale:1,duration:{B * 1.1},stagger:.04,ease:"expo.out"}},{bt(6, 2.5)});')
js(f'tl.to("#px-rings .rg",{{opacity:0,duration:.2}},{p1 - 0.2});')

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
.wipe{{position:absolute;left:540px;top:960px;width:4400px;height:4400px;margin:-2200px 0 0 -2200px;border-radius:50%;background:{PU};transform:scale(0)}}
.slam{{position:absolute;left:0;top:0;width:1080px;height:1920px;display:flex;align-items:center;justify-content:center;font-family:"Anton";line-height:.9;text-align:center;letter-spacing:-.01em}}
.corner{{position:absolute;right:60px;top:230px;font-size:26px}}
.corner2{{position:absolute;left:60px;top:230px;font-size:26px;opacity:.8}}
.outline-word{{position:absolute;left:-40px;top:620px;width:1300px;font-family:"Anton";font-size:420px;line-height:1;color:transparent;-webkit-text-stroke:5px {PU}cc;white-space:nowrap}}
.pxl{{position:absolute;left:0;width:1080px;text-align:center;font-family:"Anton";font-size:200px;line-height:1}}
#px-a{{top:640px}}#px-b{{top:860px}}
.bignum{{position:absolute;left:0;width:1080px;top:560px;text-align:center;font-family:"Anton";font-size:520px;line-height:1;color:{PU};opacity:0}}
.bignum small{{font-size:120px;color:{LI};margin-left:14px}}
.tm{{position:absolute;left:0;top:780px;width:1080px;height:300px;opacity:0}}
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
                                            "PU": PU, "LI": LI, "LT": LT, "DP": DP, "BK": BK, "kicks": BEATS["kicks"]}))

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
