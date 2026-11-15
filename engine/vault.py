"""Cámara acorazada de banco, vista de frente, para el formato ugc (hook "trick": "machine", "model": "vault").

Puerta redonda de acero con volante, dial, 6 luces de combinación (las 6 piezas), 6 pernos en el borde,
bisagras gordas y billetes asomando por la rendija como en los dibujos animados.
Acciones por línea (L["mach"]): {"slam": true} (cae y golpea), {"pin": n} (pieza n: luz verde + clic + billete),
{"fail": true} (alarma + NO ABRE), {"open": true} (pernos fuera, puerta gira, lluvia de billetes), {"card": [filas]}.
"""
import json
import math
import numpy as np

SR = 24000
VW = 1000  # vault svg size (square)


def _metal_clank(n=0.5):
    m = int(n * SR); k = np.arange(m) / SR
    out = np.zeros(m)
    for f, d, a in ((180, 0.25, 1.0), (523, 0.35, 0.35), (1210, 0.2, 0.25), (2780, 0.08, 0.2), (3990, 0.05, 0.15)):
        out += np.sin(2 * np.pi * f * k) * np.exp(-k / d) * a
    out += np.random.default_rng(3).standard_normal(m) * np.exp(-k / 0.01) * 0.6
    return np.tanh(out * 1.2) * 0.8


def _click():
    m = int(0.05 * SR); k = np.arange(m) / SR
    return (np.sin(2 * np.pi * 3200 * k) * np.exp(-k / 0.004) + np.sin(2 * np.pi * 900 * k) * np.exp(-k / 0.01) * 0.5) * 0.9


def _bell():  # cash-register style bell: two bright partials, long ring
    m = int(1.1 * SR); k = np.arange(m) / SR
    s = sum(np.sin(2 * np.pi * f * k) * np.exp(-k / d) * a for f, d, a in ((1318, 0.5, 1), (1975, 0.35, 0.6), (2637, 0.25, 0.4)))
    s2 = np.zeros(m); off = int(0.11 * SR); s2[off:] = s[: m - off]
    return (s + s2 * 0.8) * 0.35


def _rumble(n=0.9):
    m = int(n * SR); k = np.arange(m) / SR
    nz = np.convolve(np.random.default_rng(9).standard_normal(m), np.ones(60) / 60, "same") * 6
    return np.tanh((np.sin(2 * np.pi * 48 * k) * 0.8 + nz) * np.exp(-k / 0.35)) * 0.9


def build(cfg, lines, ctx):
    j, place, e = ctx["j"], ctx["place"], ctx["e"]
    ACC, GOOD, MAL, INK = ctx["ACC"], ctx["GOOD"], ctx["MAL"], ctx["INK"]
    C = VW / 2
    names = ["ROL", "CONTEXTO", "TAREA", "EJEMPLO", "FORMATO", "LÍMITES"]
    rng = np.random.default_rng(42)

    # ---------------------------------------------------------------- svg
    rivets = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="url(#rv)" stroke="#2b3036" stroke-width="3"/>'
                     for x in range(40, 1000, 92) for y in (34, 966)) + \
             "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="url(#rv)" stroke="#2b3036" stroke-width="3"/>'
                     for y in range(126, 900, 92) for x in (34, 966))
    bolts = ""
    for i in range(6):
        a = math.radians(-90 + 60 * i + 30)
        x, y = C + math.cos(a) * 386, C + math.sin(a) * 386
        bolts += (f'<g transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(a):.1f})"><g class="vbolt" id="vb{i}">'
                  f'<rect x="-6" y="-26" width="74" height="52" rx="14" fill="url(#steel2)" stroke="{INK}" stroke-width="7"/>'
                  f'<line x1="14" y1="-26" x2="14" y2="26" stroke="#2b3036" stroke-width="4"/></g></g>')
    lamps = ""
    for i in range(6):
        a = math.radians(-90 + 60 * i)
        x, y = C + math.cos(a) * 250, C + math.sin(a) * 250
        lx, ly = C + math.cos(a) * 312, C + math.sin(a) * 312
        lamps += (f'<g class="vlamp" id="vl{i}"><circle cx="{x:.1f}" cy="{y:.1f}" r="34" fill="#2b3036" stroke="{INK}" stroke-width="7"/>'
                  f'<circle class="bulb" cx="{x:.1f}" cy="{y:.1f}" r="22" fill="{MAL}"/>'
                  f'<circle cx="{x - 7:.1f}" cy="{y - 8:.1f}" r="6" fill="#fff" opacity=".7"/>'
                  f'<text x="{lx:.1f}" y="{ly + 9:.1f}" text-anchor="middle" font-family="BRC Display" font-size="30" fill="#1b1f24">{i + 1}</text></g>')
    spokes = ""
    for i in range(3):
        a = 60 * i
        spokes += (f'<g transform="rotate({a} {C} {C})"><rect x="{C - 165}" y="{C - 13}" width="330" height="26" rx="13" fill="url(#steel2)" stroke="{INK}" stroke-width="7"/>'
                   f'<circle cx="{C - 172}" cy="{C}" r="26" fill="url(#knob)" stroke="{INK}" stroke-width="7"/>'
                   f'<circle cx="{C + 172}" cy="{C}" r="26" fill="url(#knob)" stroke="{INK}" stroke-width="7"/></g>')
    ticks = "".join(f'<line x1="{C}" y1="{C - 100}" x2="{C}" y2="{C - (86 if k % 5 else 78)}" stroke="#1b1f24" stroke-width="{3 if k % 5 else 5}" transform="rotate({k * 9} {C} {C})"/>' for k in range(40))
    bills_peek = ""
    peek = [(-62, 404, 18), (-115, 380, -12), (205, 392, 8), (150, 405, -20), (112, 396, 14)]
    for k, (ang, r, rot) in enumerate(peek):
        a = math.radians(ang)
        x, y = C + math.cos(a) * r, C + math.sin(a) * r
        bills_peek += (f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang + 90 + rot:.1f})"><g class="peek" id="pk{k}">'
                       f'<rect x="-46" y="-90" width="92" height="120" rx="6" fill="#5FBF6A" stroke="{INK}" stroke-width="6"/>'
                       f'<circle cx="0" cy="-45" r="22" fill="none" stroke="#2E7D3A" stroke-width="5"/>'
                       f'<text x="0" y="-33" text-anchor="middle" font-family="BRC Display" font-size="34" fill="#2E7D3A">€</text></g></g>')
    door = f'''<svg viewBox="0 0 {VW} {VW}" width="{VW}" height="{VW}" style="overflow:visible">
  <defs>
    <radialGradient id="dsteel" cx="40%" cy="35%" r="75%"><stop offset="0" stop-color="#eef1f4"/><stop offset=".55" stop-color="#b9c0c8"/><stop offset="1" stop-color="#7d868f"/></radialGradient>
    <linearGradient id="steel2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2f4f6"/><stop offset=".5" stop-color="#b8bfc6"/><stop offset="1" stop-color="#868f98"/></linearGradient>
    <radialGradient id="knob" cx="35%" cy="30%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#8d959e"/></radialGradient>
    <radialGradient id="rv" cx="35%" cy="30%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#7a828b"/></radialGradient>
  </defs>
  {bills_peek}
  {bolts}
  <circle cx="{C}" cy="{C}" r="392" fill="url(#dsteel)" stroke="{INK}" stroke-width="12"/>
  <circle cx="{C}" cy="{C}" r="352" fill="none" stroke="#7d868f" stroke-width="6"/>
  <circle cx="{C}" cy="{C}" r="300" fill="none" stroke="#9aa2ab" stroke-width="3" stroke-dasharray="6 10"/>
  <rect x="{C - 120}" y="{C - 372}" width="240" height="54" rx="10" fill="#1b1f24"/>
  <text x="{C}" y="{C - 333}" text-anchor="middle" font-family="BRC Display" font-size="36" fill="#E8B23A" letter-spacing="3">BANCO BRC</text>
  {lamps}
  <g id="vwheel">{spokes}<circle cx="{C}" cy="{C}" r="58" fill="url(#knob)" stroke="{INK}" stroke-width="8"/></g>
</svg>'''
    frame = f'''<svg viewBox="0 0 {VW} {VW}" width="{VW}" height="{VW}">
  <defs><linearGradient id="wall" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a7afb8"/><stop offset="1" stop-color="#6c747d"/></linearGradient>
  <radialGradient id="rv2" cx="35%" cy="30%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#7a828b"/></radialGradient></defs>
  <rect x="4" y="4" width="992" height="992" rx="60" fill="url(#wall)" stroke="{INK}" stroke-width="12"/>
  {rivets.replace('url(#rv)', 'url(#rv2)')}
  <circle cx="{C}" cy="{C}" r="410" fill="#1a1d21" stroke="{INK}" stroke-width="10"/>
  <rect x="902" y="250" width="70" height="120" rx="14" fill="#5b636c" stroke="{INK}" stroke-width="8"/>
  <rect x="902" y="630" width="70" height="120" rx="14" fill="#5b636c" stroke="{INK}" stroke-width="8"/>
</svg>'''
    inside = f'''<div id="vinside"><div class="vglow"></div>{"".join(f'<div class="gbar" style="left:{300 + (k % 3) * 140}px;top:{560 - (k // 3) * 60}px"></div>' for k in range(6))}</div>'''
    nb = 26
    flying = "".join(f'<div class="fbill" id="fb{k}">€</div>' for k in range(nb))
    beacon = '<div id="beacon"><div class="bcone"></div><div class="bbulb"></div></div>'
    strip = '<div id="vstrip"><b id="vsk"></b><span id="vsv"></span></div>'
    card = '''<div id="pcard" class="pc"><div class="pch"><span class="dot"></span>PLANTILLA · 6 PIEZAS</div><div class="pcb" id="pcb"></div>
      <div class="shot" id="pshot"><span>HAZ CAPTURA</span></div><div class="flash" id="pfl"></div></div>'''
    html = (f'<div id="vwrap"><div id="vault"><div id="vframe">{frame}</div>{inside}<div id="vdoor">{door}</div></div>'
            f'{beacon}<div id="nope">NO ABRE</div><div id="bills">{flying}</div></div><div id="mcount"></div>{strip}{card}')
    css = f'''
#bg{{background:radial-gradient(circle at 50% 56%,#4a525b 0,#2a2f35 45%,#121417 100%) !important}}
#bg::after{{content:"";position:absolute;inset:0;background-image:repeating-linear-gradient(90deg,#ffffff08 0 4px,transparent 4px 180px),repeating-linear-gradient(0deg,#ffffff06 0 4px,transparent 4px 120px)}}
.bigw{{color:#fff !important;-webkit-text-stroke:12px {INK} !important;text-shadow:0 10px 0 {INK}}}
.cap{{color:#fff !important;-webkit-text-stroke:8px {INK} !important;paint-order:stroke fill}}
#mcount{{color:#fff !important;-webkit-text-stroke:6px {INK};paint-order:stroke fill}}
#vwrap{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:540px 1170px;transform:translateY(-185px) scale(0.74);z-index:8}}
#vault{{position:absolute;left:{540 - VW / 2}px;top:{1170 - VW / 2}px;width:{VW}px;height:{VW}px;z-index:8;perspective:1600px;transform-origin:50% 50%}}
#vframe,#vdoor,#vinside{{position:absolute;inset:0}}
#vdoor{{transform-origin:{C + 400}px {C}px;z-index:3}}
#vinside{{z-index:1;clip-path:circle(410px at {C}px {C}px)}}
#vinside .vglow{{position:absolute;inset:0;background:radial-gradient(circle at 50% 55%,#FFE27A 0,#F5B841 30%,#3a2a05 70%);opacity:0}}
.gbar{{position:absolute;width:120px;height:52px;background:linear-gradient(#ffe9a3,#e0a82e);border:5px solid {INK};border-radius:8px;transform:skewX(-12deg);opacity:0}}
#beacon{{position:absolute;left:470px;top:560px;width:140px;height:90px;z-index:9}}
#beacon .bbulb{{position:absolute;left:30px;top:10px;width:80px;height:70px;border-radius:40px 40px 10px 10px;background:{MAL};border:7px solid {INK};opacity:.35}}
#beacon .bcone{{position:absolute;left:-330px;top:-240px;width:800px;height:560px;background:conic-gradient(from 0deg at 50% 50%,#ff3b3b55 0deg,transparent 40deg,transparent 180deg,#ff3b3b55 220deg,transparent 260deg);opacity:0;border-radius:50%}}
#vstrip{{position:absolute;left:40px;right:40px;top:470px;background:{INK};color:#fff;border-radius:26px;padding:16px 28px;font:700 44px/1.2 "BRC Mono";opacity:0;z-index:45;border:5px solid {GOOD}}}
#vstrip b{{color:{GOOD};margin-right:16px}}
.fbill{{position:absolute;left:460px;top:1130px;width:160px;height:90px;background:#5FBF6A;border:5px solid {INK};border-radius:6px;font:400 64px/80px "BRC Display";color:#2E7D3A;text-align:center;opacity:0;z-index:50}}
#nope{{top:1070px;font-size:190px}}
#pcard{{z-index:55}}
'''
    # ---------------------------------------------------------------- choreography
    examples = cfg.get("examples", [])
    count = [0]

    def shake(t, amp=14, n=6):
        j(f'tl.fromTo("#vault",{{x:0,y:0}},{{x:{amp},y:{-amp * 0.6:.0f},duration:0.035,yoyo:true,repeat:{n},ease:"none"}},{t:.3f});')

    def flutter(t0, t1):
        for k in range(5):
            j(f'tl.fromTo("#pk{k}",{{rotation:0}},{{rotation:{9 if k % 2 else -9},transformOrigin:"50% 100%",duration:0.18,yoyo:true,repeat:{int((t1 - t0) / 0.18)},ease:"sine.inOut"}},{t0 + 0.05 * k:.3f});')

    def slam(t):
        j(f'tl.fromTo("#vault",{{y:-620,scale:1.3,rotation:-5}},{{y:0,rotation:0,duration:0.2,ease:"power3.in"}},{t:.3f});')
        j(f'tl.fromTo("#vault",{{scale:1.3}},{{scale:1.0,duration:0.55,ease:"elastic.out(1,0.35)",immediateRender:false}},{t + 0.2:.3f});')
        shake(t + 0.2, 22, 8)
        place(_metal_clank(0.8), t + 0.2, 1.0); place(_rumble(), t + 0.2, 0.9)
        j(f'tl.fromTo("#hookt",{{scale:1}},{{scale:1.12,duration:0.08,yoyo:true,repeat:1}},{t + 0.2:.3f});')
        j(f'tl.fromTo("#beacon .bcone",{{opacity:0,rotation:0}},{{opacity:1,rotation:720,duration:2.6,ease:"none"}},{t + 0.2:.3f});')
        j(f'tl.to("#beacon .bcone",{{opacity:0,duration:0.3}},{t + 2.9:.3f});')
        j(f'tl.fromTo("#beacon .bbulb",{{opacity:0.35}},{{opacity:1,duration:0.15,yoyo:true,repeat:15}},{t + 0.2:.3f});')
        for k in range(8):  # bills burst out of the seam on impact
            fly(t + 0.22, k, small=True)

    def fly(t, k, small=False):
        rr = rng.random(4)
        ang = -math.pi / 2 + (rr[0] - 0.5) * (2.6 if small else 3.4)
        dist = (380 if small else 900) + rr[1] * (250 if small else 600)
        dx, dy = math.cos(ang) * dist, math.sin(ang) * dist
        sx, sy = (rr[2] - 0.5) * 500, (rr[3] - 0.5) * 300
        j(f'tl.fromTo("#fb{k % nb}",{{x:{sx:.0f},y:{sy:.0f},opacity:1,rotation:0,scale:0.6}},{{x:{sx + dx:.0f},y:{sy + dy + 700:.0f},rotation:{(rr[0] - 0.5) * 900:.0f},scale:1.2,duration:1.4,ease:"power1.in",immediateRender:false}},{t:.3f});')
        j(f'tl.to("#fb{k % nb}",{{opacity:0,duration:0.2}},{t + 1.25:.3f});')

    def wheel_try(t, deg=22):
        j(f'tl.fromTo("#vwheel",{{rotation:0}},{{rotation:{deg},svgOrigin:"500 500",duration:0.09,yoyo:true,repeat:3,ease:"power2.inOut"}},{t:.3f});')
        place(_metal_clank(0.4), t, 0.6); place(_metal_clank(0.4), t + 0.18, 0.5)

    def fail(t):
        wheel_try(t)
        j(f'tl.fromTo("#nope",{{opacity:0,scale:2.2,rotation:-16}},{{opacity:1,scale:1,rotation:-8,duration:0.2,ease:"back.out(2)"}},{t + 0.12:.3f});')
        j(f'tl.to("#nope",{{opacity:0,duration:0.15}},{t + 1.2:.3f});')
        j(f'tl.fromTo("#beacon .bcone",{{opacity:0,rotation:0}},{{opacity:1,rotation:540,duration:1.2,ease:"none"}},{t:.3f});')
        j(f'tl.to("#beacon .bcone",{{opacity:0,duration:0.2}},{t + 1.2:.3f});')
        j(f'tl.fromTo("#root",{{filter:"saturate(1)"}},{{filter:"saturate(1.6) hue-rotate(-12deg)",duration:0.1,yoyo:true,repeat:5}},{t:.3f});')
        shake(t, 12, 6)

    def pin(t, n):
        count[0] += 1
        j(f'tl.to("#vl{n} .bulb",{{fill:"{GOOD}",duration:0.08}},{t:.3f});')
        j(f'tl.fromTo("#vl{n}",{{scale:1}},{{scale:1.35,transformOrigin:"center",duration:0.12,yoyo:true,repeat:1,ease:"power2.out"}},{t:.3f});')
        j(f'tl.to("#vwheel",{{rotation:"+=60",svgOrigin:"500 500",duration:0.35,ease:"back.out(2)"}},{t:.3f});')
        j(f'tl.fromTo("#vault",{{scale:1}},{{scale:1.05,duration:0.08,yoyo:true,repeat:1}},{t:.3f});')
        j(f'tl.set("#mcount",{{textContent:"{count[0]}/6",opacity:1}},{t:.3f});tl.fromTo("#mcount",{{scale:1.6}},{{scale:1,duration:0.25,ease:"back.out(3)"}},{t:.3f});')
        if n < len(examples):
            j(f'tl.set("#vsk",{{textContent:{json.dumps(names[n] + " →")}}},{t:.3f});tl.set("#vsv",{{textContent:{json.dumps(examples[n])}}},{t:.3f});')
            j(f'tl.fromTo("#vstrip",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.2,ease:"back.out(2)"}},{t:.3f});')
        fly(t + 0.05, 8 + n, small=True)
        place(_click(), t, 0.9); place(_click(), t + 0.07, 0.7); place(_metal_clank(0.3), t + 0.1, 0.45)

    def open_(t):
        j(f'tl.to("#vstrip",{{opacity:0,duration:0.15}},{t:.3f});')
        j(f'tl.to("#vwheel",{{rotation:"+=540",svgOrigin:"500 500",duration:0.8,ease:"power2.inOut"}},{t:.3f});')
        for i in range(6):
            j(f'tl.to("#vb{i}",{{x:-60,duration:0.12,ease:"power3.in"}},{t + 0.5 + i * 0.07:.3f});')
            place(_metal_clank(0.25), t + 0.62 + i * 0.07, 0.5)
        j(f'tl.set("#vinside .vglow,#vinside .gbar",{{opacity:1}},{t + 1.0:.3f});')
        j(f'tl.to("#vdoor",{{rotationY:-118,duration:0.75,ease:"back.out(1.2)"}},{t + 1.0:.3f});')
        j(f'tl.to(".peek",{{opacity:0,duration:0.1}},{t + 1.0:.3f});')
        for k in range(nb):
            fly(t + 1.1 + 0.03 * k, k)
        shake(t + 1.0, 16, 6)
        place(_rumble(), t + 1.0, 0.8); place(_bell(), t + 1.2, 0.9)

    def card_(t, rows):
        j(f'document.getElementById("pcb").innerHTML={json.dumps("".join(f"<div class=pl id=pr{k}>{r}</div>" for k, r in enumerate(rows)))};')
        j(f'tl.fromTo("#pcard",{{opacity:0,y:300,scale:0.6}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"back.out(1.6)"}},{t:.3f});')
        j(f'tl.to("#vault",{{opacity:0.2,duration:0.3}},{t:.3f});')
        for k in range(len(rows)):
            j(f'tl.fromTo("#pr{k}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.15}},{t + 0.3 + k * 0.12:.3f});')
        j(f'tl.fromTo("#pshot",{{scale:0,rotation:-12}},{{scale:1,rotation:-4,duration:0.35,ease:"back.out(3)"}},{t + 1.2:.3f});')
        j(f'tl.fromTo("#pfl",{{opacity:0}},{{opacity:0.9,duration:0.05,yoyo:true,repeat:1}},{t + 1.6:.3f});')
        place(_click(), t + 1.6, 0.8)

    total = lines[-1]["end"]
    flutter(0, total)
    j(f'tl.fromTo("#vframe,#vdoor",{{scale:1}},{{scale:1.05,duration:{max(total - 1, 1):.2f},ease:"sine.inOut"}},0.8);')
    for L in lines:
        mc = L.get("mach") or {}
        if mc.get("slam"): slam(mc.get("slam_at", 0.0))  # absolute: the slam is the frame-0 hook
        if "pin" in mc: pin(L["start"] + mc.get("at", 0.1), mc["pin"])
        if mc.get("fail"): fail(L["start"] + mc.get("fail_at", mc.get("at", 0.5)))
        if mc.get("open"): open_(L["start"] + mc.get("at", 0.1))
        if mc.get("card"):
            card_(L["start"] + mc.get("at", 0.0), mc["card"])
            if L is not lines[-1]:
                j(f'tl.to("#pcard",{{opacity:0,y:200,scale:0.8,duration:0.3,ease:"power2.in"}},{L["end"]:.3f});')
                j(f'tl.to("#vault",{{opacity:1,duration:0.3}},{L["end"]:.3f});')
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
    return html, css
