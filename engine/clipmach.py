"""Modelo "clips" del formato ugc: reaprovecha los clips de Anatomy (raptor).

- Fotograma 0: la tobera con la llama (fire-loop.mp4) CENTRADA sobre fondo oscuro, con halo y chispas.
- {"explode": true}: el motor se despieza (explode-cut.mp4, tarjeta clara centrada).
- {"assemble": true}: el motor se vuelve a montar (assemble-cut.mp4) y vuelve la llama.
- {"tip": "texto"}: tira con el prompt exacto que se puede copiar (debajo de los subtítulos).
Los <video> van fuera de #layer (HyperFrames no admite vídeo dentro de un elemento temporizado).
"""
import json
import numpy as np

SR = 24000
FIRE = (110, 300, 860, 1221)        # x, y, w, h  (clip 620x880)
CARD = (190, 420, 700, 1003)        # explode/assemble clip 628x900
CLIP_D = 4.6


def _rumble(n=1.0, f=46):
    m = int(n * SR); k = np.arange(m) / SR
    nz = np.convolve(np.random.default_rng(7).standard_normal(m), np.ones(80) / 80, "same") * 7
    return np.tanh((np.sin(2 * np.pi * f * k) * 0.7 + nz) * np.exp(-k / (n * 0.45))) * 0.85


def _clank():
    m = int(0.4 * SR); k = np.arange(m) / SR
    s = sum(np.sin(2 * np.pi * f * k) * np.exp(-k / d) * a for f, d, a in ((190, 0.2, 1), (560, 0.25, 0.35), (1320, 0.12, 0.25)))
    return np.tanh(s * 1.2) * 0.7


def build(cfg, lines, ctx, total):
    j, place, e = ctx["j"], ctx["place"], ctx["e"]
    ACC, GOOD, MAL, INK = ctx["ACC"], ctx["GOOD"], ctx["MAL"], ctx["INK"]
    # ---- segments
    marks = []
    for L in lines:
        mc = L.get("mach") or {}
        if mc.get("explode"): marks.append((L["start"] + mc.get("at", 0.0), "explode"))
        if mc.get("assemble"): marks.append((L["start"] + mc.get("at", 0.0), "assemble"))
    marks.sort()
    segs, t = [], 0.0
    for tm, kind in marks:
        if tm > t + 0.05: segs.append(("fire", t, tm))
        segs.append((kind, tm, min(tm + CLIP_D, total)))
        t = min(tm + CLIP_D, total)
    if t < total - 0.05: segs.append(("fire", t, total))
    outer = ""
    for i, (kind, a, b) in enumerate(segs):
        x, y, w, h = FIRE if kind == "fire" else CARD
        src = {"fire": "fire-loop.mp4", "explode": "explode-cut.mp4", "assemble": "assemble-cut.mp4"}[kind]
        style = f"position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;object-fit:cover;z-index:0"
        if kind != "fire":
            style += f";border-radius:40px;border:6px solid {INK};box-shadow:0 0 120px 20px #ffb35c55"
        outer += (f'<video id="cv{i}" src="assets/clips/{src}" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                  f'data-track-index="{2 + i}" data-layout-allow-overlap style="{style}"></video>')
    rng = np.random.default_rng(3)
    NE = 20
    embers = "".join(f'<div class="emb" id="em{k}"></div>' for k in range(NE))
    html = f'<div id="fglow"></div><div id="fflash"></div>{embers}<div id="vstrip"><b id="vsk"></b><span id="vsv"></span></div>'
    FX, FY = 540, FIRE[1] + int(FIRE[3] * 0.58)
    css = f'''
html,body,#root{{background:#0d0d0f !important}}
#layer{{z-index:1}}
#bg{{background:transparent !important}}
#fglow{{position:absolute;left:{FX - 420}px;top:{FY - 420}px;width:840px;height:840px;border-radius:50%;
  background:radial-gradient(circle,#ffb35c66 0,#ff7a1f33 30%,transparent 65%);mix-blend-mode:screen;z-index:3}}
#fflash{{position:absolute;inset:0;background:radial-gradient(circle at 50% {FY / 19.2:.0f}%,#fff 0,#ffd9a0 22%,transparent 55%);opacity:0;z-index:4;mix-blend-mode:screen}}
.emb{{position:absolute;left:{FX}px;top:{FY + 100}px;width:10px;height:10px;border-radius:50%;background:#ffc46b;box-shadow:0 0 12px 4px #ff8a2a;opacity:0;z-index:4}}
#vstrip{{position:absolute;left:40px;right:40px;top:650px;background:{INK};color:#fff;border-radius:26px;padding:16px 28px;font:700 40px/1.25 "BRC Mono";opacity:0;z-index:45;border:5px solid {GOOD}}}
#vstrip b{{color:{GOOD};margin-right:14px}}
.cap{{color:#fff !important;-webkit-text-stroke:8px #141518 !important;paint-order:stroke fill}}
'''
    # glow + embers only while the flame is on screen
    for kind, a, b in segs:
        if kind != "fire":
            j(f'tl.to("#fglow",{{opacity:0,duration:0.2}},{a:.3f});tl.to("#fglow",{{opacity:1,duration:0.3}},{b:.3f});')
            place(_clank(), a + 0.9, 0.6)
            place(_rumble(0.6, 60), a + (1.0 if kind == "explode" else 3.6), 0.5)
    j(f'tl.fromTo("#fglow",{{scale:0.75}},{{scale:1.08,duration:0.42,yoyo:true,repeat:{int(total / 0.42)},ease:"sine.inOut"}},0);')
    for k in range(NE):
        t0 = (k * 0.37) % 1.6; dur = 1.1 + rng.random() * 0.9
        reps = int((total - t0) / dur)
        dx = (rng.random() - 0.5) * 360; dy = -(380 + rng.random() * 380)
        j(f'tl.fromTo("#em{k}",{{x:{(rng.random() - 0.5) * 60:.0f},y:0,opacity:1,scale:{0.6 + rng.random():.2f}}},'
          f'{{x:{dx:.0f},y:{dy:.0f},opacity:0,duration:{dur:.2f},repeat:{reps},ease:"power1.out"}},{t0:.2f});')
    for kind, a, b in segs:
        if kind != "fire":
            j(f'tl.set(".emb",{{visibility:"hidden"}},{a:.3f});tl.set(".emb",{{visibility:"visible"}},{b:.3f});')
    j('tl.fromTo("#fflash",{opacity:0.7},{opacity:0,duration:0.45,ease:"power2.out"},0);')
    place(_rumble(0.9), 0.0, 0.8)
    for kind, a, b in segs:
        if kind == "fire" and a > 0:
            j(f'tl.fromTo("#fflash",{{opacity:0.8}},{{opacity:0,duration:0.5,immediateRender:false}},{a:.3f});')
            place(_rumble(1.2, 42), a, 0.9)
    # prompt strip per tip
    for i, L in enumerate(lines):
        mc = L.get("mach") or {}
        if mc.get("tip"):
            a = L["start"] + 0.1
            nxt = lines[i + 1]["start"] if i + 1 < len(lines) else total
            if (lines[i + 1].get("mach") or {}).get("tip") if i + 1 < len(lines) else False:
                b = nxt
            else:
                b = min(nxt + 1.2, total)
            j(f'tl.set("#vsk",{{textContent:{json.dumps(mc.get("tip_k", "PROMPT →"))}}},{a:.3f});tl.set("#vsv",{{textContent:{json.dumps(mc["tip"])}}},{a:.3f});')
            j(f'tl.fromTo("#vstrip",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.2,ease:"back.out(2)",immediateRender:false}},{a:.3f});')
            j(f'tl.to("#vstrip",{{opacity:0,duration:0.15}},{b - 0.15:.3f});')
            place(_clank()[: int(0.15 * SR)] * 0.6, a, 0.5)
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
    return html, css, outer
