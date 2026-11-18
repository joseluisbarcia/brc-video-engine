"""Motor encendido (hook "trick": "machine", "model": "fuel") para el formato ugc.

Llama de tobera (clip Anatomy raptor-fire, en bucle) CENTRADA sobre fondo oscuro desde el fotograma 0,
con halo que respira, chispas que suben y un depósito que se llena.
Acciones por línea (L["mach"]): {"sputter": true} (la llama se ahoga), {"boost": n} (pieza n de N: la llama vuelve
más fuerte, depósito n/N), {"full": true} (empuje máximo: temblor y destello).
El <video> va fuera de #layer (HyperFrames no admite vídeo dentro de un elemento temporizado): build devuelve outer.
"""
import json
import numpy as np

SR = 24000
VX, VY, VW, VH = 110, 260, 860, 1221         # clip 620x880 escalado (860 x 1221), centrado en x=540
FX, FY = 540, 960                          # centro de la llama en pantalla


def _rumble(n=1.0, f=46):
    m = int(n * SR); k = np.arange(m) / SR
    nz = np.convolve(np.random.default_rng(7).standard_normal(m), np.ones(80) / 80, "same") * 7
    return np.tanh((np.sin(2 * np.pi * f * k) * 0.7 + nz) * np.exp(-k / (n * 0.45))) * 0.85


def _cough():  # motor que se ahoga: tres petardeos graves
    out = np.zeros(int(0.9 * SR))
    for i, t in enumerate((0.0, 0.22, 0.5)):
        s = _rumble(0.22, 38 + i * 6) * (1 - i * 0.25)
        a = int(t * SR); out[a:a + len(s)] += s[: len(out) - a]
    return out


def build(cfg, lines, ctx, total):
    j, place, e = ctx["j"], ctx["place"], ctx["e"]
    ACC, GOOD, MAL, INK = ctx["ACC"], ctx["GOOD"], ctx["MAL"], ctx["INK"]
    N = cfg["hook"].get("fuel_steps", 3)
    rng = np.random.default_rng(3)
    NE = 22
    embers = "".join(f'<div class="emb" id="em{k}"></div>' for k in range(NE))
    html = (f'<div id="fdim"></div><div id="fglow"></div><div id="fflash"></div>{embers}'
            f'<div id="tank"><div id="tfill"></div><span id="tlab">DEPÓSITO</span><b id="tnum">0/{N}</b></div>')
    outer = (f'<video id="firev" src="assets/clips/{e(cfg["hook"].get("fuel_clip", "fire-loop.mp4"))}" muted playsinline '
             f'data-start="0" data-duration="{total:.3f}" data-track-index="2" data-layout-allow-overlap '
             f'style="position:absolute;left:{VX}px;top:{VY}px;width:{VW}px;height:{VH}px;object-fit:cover;z-index:0"></video>')
    css = f'''
html,body,#root{{background:#0d0d0f !important}}
#layer{{z-index:1}}
#bg{{background:radial-gradient(ellipse 60% 45% at 50% 52%,transparent 0,transparent 55%,#0d0d0f 78%) !important}}
#fdim{{position:absolute;left:{VX}px;top:{VY}px;width:{VW}px;height:{VH}px;background:#000;opacity:0;z-index:2}}
#fglow{{position:absolute;left:{FX - 420}px;top:{FY - 420}px;width:840px;height:840px;border-radius:50%;
  background:radial-gradient(circle,#ffb35c88 0,#ff7a1f44 30%,transparent 65%);mix-blend-mode:screen;z-index:3}}
#fflash{{position:absolute;inset:0;background:radial-gradient(circle at 50% 52%,#fff 0,#ffd9a0 25%,transparent 60%);opacity:0;z-index:4;mix-blend-mode:screen}}
.emb{{position:absolute;left:{FX}px;top:{FY + 120}px;width:10px;height:10px;border-radius:50%;background:#ffc46b;box-shadow:0 0 12px 4px #ff8a2a;opacity:0;z-index:4}}
#tank{{position:absolute;left:950px;top:700px;width:84px;height:560px;border:6px solid #fff;border-radius:22px;z-index:6;overflow:hidden;background:#ffffff14}}
#tfill{{position:absolute;left:0;right:0;bottom:0;height:0;background:linear-gradient(#ffd27a,#ff7a1f)}}
#tlab{{position:absolute;left:-30px;top:-52px;width:150px;text-align:center;font:400 30px/1 "BRC Display";color:#fff;letter-spacing:1px;transform:translateY(-6px)}}
#tnum{{position:absolute;left:0;right:0;bottom:12px;text-align:center;font:400 34px/1 "BRC Display";color:#141518;z-index:2}}
#tank{{overflow:visible}}
.cap{{color:#fff !important;-webkit-text-stroke:8px #141518 !important;paint-order:stroke fill}}
'''
    # ---- continuous life: glow breathes, embers rise (all frame-0 visible)
    j(f'tl.fromTo("#fglow",{{scale:0.7,opacity:0.6}},{{scale:1.08,opacity:1,duration:0.42,yoyo:true,repeat:{int(total / 0.42)},ease:"sine.inOut"}},0);')
    for k in range(NE):
        t0 = (k * 0.37) % 1.6; dur = 1.1 + rng.random() * 0.9
        reps = int((total - t0) / dur)
        dx = (rng.random() - 0.5) * 360; dy = -(420 + rng.random() * 380)
        j(f'tl.fromTo("#em{k}",{{x:{(rng.random() - 0.5) * 60:.0f},y:0,opacity:1,scale:{0.6 + rng.random():.2f}}},'
          f'{{x:{dx:.0f},y:{dy:.0f},opacity:0,duration:{dur:.2f},repeat:{reps},ease:"power1.out"}},{t0:.2f});')
    # ignition flash at frame 0
    j('tl.fromTo("#fflash",{opacity:0.7},{opacity:0,duration:0.45,ease:"power2.out"},0);')
    place(_rumble(0.9), 0.0, 0.8)
    j('tl.set("#tank",{opacity:0},0);')

    def sputter(t):
        j(f'tl.to("#fdim",{{opacity:0.55,duration:0.08,yoyo:true,repeat:5,ease:"steps(1)"}},{t:.3f});')
        j(f'tl.to("#fdim",{{opacity:0.62,duration:0.2}},{t + 0.5:.3f});')
        j(f'tl.to("#fglow",{{opacity:0.25,duration:0.3,overwrite:"auto"}},{t + 0.5:.3f});')
        j(f'tl.fromTo("#tank",{{opacity:0,x:120}},{{opacity:1,x:0,duration:0.35,ease:"back.out(2)"}},{t + 0.3:.3f});')
        j(f'tl.fromTo("#tank",{{x:0}},{{x:8,duration:0.05,yoyo:true,repeat:5}},{t + 0.7:.3f});')
        place(_cough(), t, 0.85)

    def boost(t, n):
        lvl = n / N
        j(f'tl.to("#fdim",{{opacity:{max(0.0, 0.62 - 0.62 * lvl):.2f},duration:0.25,overwrite:"auto"}},{t:.3f});')
        j(f'tl.to("#fglow",{{opacity:1,duration:0.2,overwrite:"auto"}},{t:.3f});')
        j(f'tl.fromTo("#fglow",{{scale:1.0}},{{scale:{1.0 + 0.25 * lvl:.2f},duration:0.42,yoyo:true,repeat:{max(1, int(4 / 0.42))},ease:"sine.inOut"}},{t + 0.2:.3f});')
        j(f'tl.fromTo("#fflash",{{opacity:{0.35 + 0.4 * lvl:.2f}}},{{opacity:0,duration:0.35}},{t:.3f});')
        j(f'tl.to("#tfill",{{height:"{lvl * 100:.0f}%",duration:0.45,ease:"back.out(1.6)"}},{t:.3f});')
        j(f'tl.set("#tnum",{{textContent:"{n}/{N}"}},{t:.3f});tl.fromTo("#tnum",{{scale:1.8}},{{scale:1,duration:0.3,ease:"back.out(3)"}},{t:.3f});')
        j(f'tl.fromTo("#layer",{{x:0}},{{x:{4 + 4 * n},duration:0.04,yoyo:true,repeat:5,ease:"none"}},{t:.3f});')
        place(_rumble(0.7 + 0.2 * n, 44 + 4 * n), t, 0.55 + 0.1 * n)

    def full(t):
        j(f'tl.fromTo("#fflash",{{opacity:0.9}},{{opacity:0,duration:0.6}},{t:.3f});')
        j(f'tl.fromTo("#layer",{{y:0}},{{y:10,duration:0.035,yoyo:true,repeat:11,ease:"none"}},{t:.3f});')
        place(_rumble(1.4, 40), t, 1.0)

    for L in lines:
        mc = L.get("mach") or {}
        if mc.get("sputter"): sputter(L["start"] + mc.get("at", 0.4))
        if "boost" in mc: boost(L["start"] + mc.get("at", 0.1), mc["boost"])
        if mc.get("full"): full(L["start"] + mc.get("at", 0.1))
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
    return html, css, outer
