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
    import os
    j, place, e = ctx["j"], ctx["place"], ctx["e"]
    N = cfg["hook"].get("fuel_steps", 4)
    MJ = json.load(open(os.path.join(os.path.dirname(__file__), "assets", "motor.json")))
    SC = cfg["hook"].get("motor_scale", 1.25)
    EXX, EXY = cfg["hook"].get("motor_exit", (540, 1000))          # where the nozzle exit lands on screen
    OX = EXX - MJ["exit"][0] * SC; OY = EXY - MJ["exit"][1] * SC
    PW = MJ["exitW"] * SC                                         # plume width at the exit
    FXc, FYc = EXX, EXY + 150
    rng = np.random.default_rng(3)
    NE = 22
    embers = "".join(f'<div class="emb" id="em{k}"></div>' for k in range(NE))
    plume = (f'<div id="plume"><div class="pl-o"></div><div class="pl-m"></div><div class="pl-c"></div>'
             + "".join(f'<div class="pl-d" style="top:{40 + i * 62}px;width:{70 - i * 10}px;margin-left:{-(70 - i * 10) / 2:.0f}px"></div>' for i in range(4))
             + '</div>')
    html = (f'<div id="mlight"></div><div id="mwrap" class="iso" style="left:{OX:.0f}px;top:{OY:.0f}px;width:{MJ["W"]}px;transform:scale({SC});transform-origin:0 0">{MJ["svg"]}</div>'
            f'{plume}<div id="fflash"></div>{embers}'
            f'<div id="tank"><div id="tfill"></div><span id="tlab">DEPÓSITO</span><b id="tnum">0/{N}</b></div>')
    css = f'''
html,body,#root{{background:#0d0d0f !important}}
#bg{{background:radial-gradient(ellipse 70% 50% at 50% 50%,#1a1410 0,#0d0d0f 70%) !important}}
#mwrap{{position:absolute;z-index:3;--anatomy-mid:#c4c4c4;--anatomy-lo:#8e8e8e;--anatomy-faint:#5e5e5e;--anatomy-hi:#ffffff;--anatomy-dot:#ffd27a;
  --anatomy-shade-0:#2a2a2c;--anatomy-shade-1:#333336;--anatomy-shade-2:#3c3c40;--anatomy-shade-3:#46464a;--anatomy-top:#55555a;--anatomy-face:#3a3a3e;--anatomy-paper:#36363a;--anatomy-halo:#000}}
#mwrap svg path{{stroke-width:1.4px}}
#mlight{{position:absolute;left:{EXX - 450}px;top:{EXY - 520}px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle,#ff8a2a55 0,#ff6a1a22 35%,transparent 65%);z-index:2}}
#plume{{position:absolute;left:{EXX}px;top:{EXY - 6}px;width:0;height:0;z-index:4;transform-origin:0 0}}
#plume>div{{position:absolute;left:0;top:0}}
.pl-o{{width:{PW * 1.5:.0f}px;margin-left:{-PW * 0.75:.0f}px;height:430px;background:linear-gradient(#ffb86b,#ff6a1acc 40%,#ff3d0044 80%,transparent);
  clip-path:polygon(22% 0,78% 0,100% 100%,0 100%);filter:blur(18px);mix-blend-mode:screen}}
.pl-m{{width:{PW * 1.0:.0f}px;margin-left:{-PW * 0.5:.0f}px;height:360px;background:linear-gradient(#fff3d6,#ffc27a 45%,#ff7a2a66 85%,transparent);
  clip-path:polygon(8% 0,92% 0,74% 100%,26% 100%);filter:blur(8px);mix-blend-mode:screen}}
.pl-c{{width:{PW * 0.55:.0f}px;margin-left:{-PW * 0.275:.0f}px;height:250px;background:linear-gradient(#ffffff,#ffd9f2 50%,transparent);
  clip-path:polygon(0 0,100% 0,62% 100%,38% 100%);filter:blur(2px);mix-blend-mode:screen}}
.pl-d{{height:30px;border-radius:50%;background:radial-gradient(#fff,#ffd2e8 50%,transparent 72%);mix-blend-mode:screen}}
#fflash{{position:absolute;inset:0;background:radial-gradient(circle at 50% {EXY / 19.2:.0f}%,#fff 0,#ffd9a0 22%,transparent 55%);opacity:0;z-index:5;mix-blend-mode:screen}}
.emb{{position:absolute;left:{FXc}px;top:{FYc}px;width:10px;height:10px;border-radius:50%;background:#ffc46b;box-shadow:0 0 12px 4px #ff8a2a;opacity:0;z-index:5}}
#tank{{position:absolute;left:960px;top:700px;width:76px;height:520px;border:6px solid #fff;border-radius:22px;z-index:6;background:#ffffff14}}
#tfill{{position:absolute;left:0;right:0;bottom:0;height:0;border-radius:14px;background:linear-gradient(#ffd27a,#ff7a1f)}}
#tlab{{position:absolute;left:-30px;top:-52px;width:150px;text-align:center;font:400 30px/1 "BRC Display";color:#fff;letter-spacing:1px}}
#tnum{{position:absolute;left:0;right:0;bottom:12px;text-align:center;font:400 34px/1 "BRC Display";color:#141518;z-index:2}}
.cap{{color:#fff !important;-webkit-text-stroke:8px #141518 !important;paint-order:stroke fill}}
'''
    # ---- flame alive: flicker + embers + light (frame 0 visible)
    def flame_on(t0, t1, power=1.0):
        n = max(1, int((t1 - t0) / 0.09))
        j(f'tl.fromTo("#plume",{{scaleX:{0.92 * power:.2f},scaleY:{0.9 * power:.2f},opacity:1}},{{scaleX:{1.06 * power:.2f},scaleY:{1.08 * power:.2f},duration:0.09,yoyo:true,repeat:{n},ease:"none",immediateRender:false}},{t0:.3f});')
        j(f'tl.fromTo(".pl-d",{{opacity:1}},{{opacity:0.4,duration:0.06,yoyo:true,repeat:{int((t1 - t0) / 0.06)},stagger:0.02,ease:"none",immediateRender:false}},{t0:.3f});')
        j(f'tl.to("#mlight",{{opacity:{power:.2f},duration:0.15}},{t0:.3f});')
    def flame_off(t, d=0.25):
        j(f'tl.to("#plume",{{scaleY:0.05,scaleX:0.4,opacity:0,duration:{d},ease:"power2.in",overwrite:"auto"}},{t:.3f});')
        j(f'tl.to("#mlight",{{opacity:0.4,duration:{d}}},{t:.3f});')
    def burst(t, power):   # ignition attempt: short puff
        j(f'tl.fromTo("#plume",{{scaleY:0.1,scaleX:0.5,opacity:0}},{{scaleY:{power:.2f},scaleX:{0.7 + 0.3 * power:.2f},opacity:1,duration:0.12,ease:"power3.out",immediateRender:false}},{t:.3f});')
        flame_off(t + 0.5, 0.35)
        j(f'tl.fromTo("#fflash",{{opacity:{0.25 + 0.35 * power:.2f}}},{{opacity:0,duration:0.35,immediateRender:false}},{t:.3f});')
    for k in range(NE):
        t0 = (k * 0.37) % 1.6; dur = 1.1 + rng.random() * 0.9
        reps = int((total - t0) / dur)
        dx = (rng.random() - 0.5) * 420; dy = -(380 + rng.random() * 420)
        j(f'tl.fromTo("#em{k}",{{x:{(rng.random() - 0.5) * 80:.0f},y:0,opacity:1,scale:{0.6 + rng.random():.2f}}},'
          f'{{x:{dx:.0f},y:{dy:.0f},opacity:0,duration:{dur:.2f},repeat:{reps},ease:"power1.out"}},{t0:.2f});')
    j('tl.fromTo("#fflash",{opacity:0.75},{opacity:0,duration:0.45,ease:"power2.out"},0);')
    j('tl.set("#tank",{opacity:0},0);')
    place(_rumble(0.9), 0.0, 0.8)
    P = {p["id"]: p for p in MJ["parts"]}
    ORDER = cfg["hook"].get("motor_order", ["tobera", "camara", "inyector", "bomba"])
    sp = next((L["start"] + (L.get("mach") or {}).get("at", 0.4) for L in lines if (L.get("mach") or {}).get("sputter")), None)
    fin = next((L["start"] + (L.get("mach") or {}).get("at", 0.1) for L in lines if (L.get("mach") or {}).get("full")), None)
    flame_on(0, sp if sp else total)
    if sp:
        # the flame chokes, then the engine comes apart: every piece flies to its exploded spot
        j(f'tl.to("#plume",{{scaleY:0.35,duration:0.07,yoyo:true,repeat:5,ease:"steps(1)"}},{sp:.3f});')
        flame_off(sp + 0.45)
        place(_cough(), sp, 0.85)
        te = sp + 0.6
        for i, pid in enumerate(ORDER[::-1]):
            p = P[pid]
            j(f'tl.to(\'[data-part="{pid}"]\',{{x:{p["dx"]:.0f},y:{p["dy"]:.0f},rotation:{(i - 1.5) * 4:.0f},svgOrigin:"450 600",duration:0.6,ease:"back.out(1.6)"}},{te + 0.05 * i:.3f});')
        j(f'tl.fromTo("#mwrap",{{y:0}},{{y:10,duration:0.04,yoyo:true,repeat:5,ease:"none"}},{te:.3f});')
        place(_rumble(0.5, 60), te, 0.6)
        j(f'tl.fromTo("#tank",{{opacity:0,x:120}},{{opacity:1,x:0,duration:0.35,ease:"back.out(2)"}},{te + 0.3:.3f});')
        # loose pieces keep floating while apart
        tend = (fin or total) - 0.2
        for i, pid in enumerate(ORDER):
            j(f'tl.to(\'[data-part="{pid}"]\',{{y:"-=10",duration:{0.8 + 0.15 * i:.2f},yoyo:true,repeat:{max(1, int((tend - te - 1) / (0.8 + 0.15 * i)) // 2 * 2 - 1)},ease:"sine.inOut"}},{te + 0.7:.3f});')

    def boost(t, n):
        pid = ORDER[n - 1]; lvl = n / N
        j(f'tl.to(\'[data-part="{pid}"]\',{{x:0,y:0,rotation:0,svgOrigin:"450 600",duration:0.45,ease:"back.in(1.2)",overwrite:"auto"}},{t:.3f});')
        j(f'tl.fromTo("#mwrap",{{y:0}},{{y:8,duration:0.04,yoyo:true,repeat:3,ease:"none"}},{t + 0.45:.3f});')
        place(_cough()[: int(0.25 * SR)], t + 0.42, 0.7)
        if n < N:
            burst(t + 0.55, 0.3 + 0.5 * lvl)
        j(f'tl.to("#tfill",{{height:"{lvl * 100:.0f}%",duration:0.45,ease:"back.out(1.6)"}},{t + 0.45:.3f});')
        j(f'tl.set("#tnum",{{textContent:"{n}/{N}"}},{t + 0.45:.3f});tl.fromTo("#tnum",{{scale:1.8}},{{scale:1,duration:0.3,ease:"back.out(3)"}},{t + 0.45:.3f});')

    for L in lines:
        mc = L.get("mach") or {}
        if "boost" in mc: boost(L["start"] + mc.get("at", 0.1), mc["boost"])
    if fin:
        t = fin + 0.6
        j(f'tl.fromTo("#fflash",{{opacity:0.95}},{{opacity:0,duration:0.6,immediateRender:false}},{t:.3f});')
        j(f'tl.fromTo("#plume",{{scaleY:0.1,opacity:0}},{{scaleY:1.15,opacity:1,duration:0.18,ease:"power3.out",immediateRender:false}},{t:.3f});')
        flame_on(t + 0.18, total, 1.12)
        j(f'tl.fromTo("#layer",{{y:0}},{{y:10,duration:0.035,yoyo:true,repeat:11,ease:"none"}},{t:.3f});')
        place(_rumble(1.6, 40), t, 1.0)
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
    return html, css, ""
