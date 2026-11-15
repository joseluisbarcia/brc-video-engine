"""BRC mascot: a geometric robot drawn in SVG, rigged with a handful of joints.

The rig is a plain JS object (R) tweened by the GSAP timeline; one render() call per frame writes
the SVG attributes, so every frame is a pure function of time (deterministic, seek-safe).
"""

INK = "#141518"

# A = arm on the viewer's left (towards the stage), B = arm on the viewer's right.
# aU/bU rotate the upper arm at the shoulder, aF/bF the forearm at the elbow (degrees, SVG clockwise).
# Positive aU swings arm A outwards/up to the left; negative bU swings arm B outwards/up to the right.
POSES = {
    "idle":     dict(aU=14,  aF=-8,   bU=-14,  bF=8,    head=0,  ex=0,  ey=0,   es=1.0,  smile=0.6, finA=0, finB=0, thB=0),
    "señalar":  dict(aU=14,  aF=-8,   bU=-128, bF=-12,  head=4,  ex=14, ey=-10, es=1.0,  smile=0.7, finA=0, finB=1, thB=0),
    "arriba":   dict(aU=14,  aF=-8,   bU=-168, bF=8,    head=4,  ex=8,  ey=-12, es=1.05, smile=0.8, finA=0, finB=1, thB=0),
    "pensar":   dict(aU=14,  aF=-8,   bU=18,   bF=150,  head=7,  ex=10, ey=-14, es=0.9,  smile=0.1, finA=0, finB=0, thB=0),
    "encoger":  dict(aU=62,  aF=-104, bU=-62,  bF=104,  head=-7, ex=0,  ey=0,   es=1.0,  smile=0.0, finA=0, finB=0, thB=0),
    "pulgar":   dict(aU=14,  aF=-8,   bU=-72,  bF=-100, head=5,  ex=6,  ey=0,   es=0.45, smile=1.0, finA=0, finB=0, thB=1),
    "sorpresa": dict(aU=150, aF=24,   bU=-150, bF=-24,  head=0,  ex=0,  ey=-6,  es=1.3,  smile=-1,  finA=0, finB=0, thB=0),
    "saludo":   dict(aU=14,  aF=-8,   bU=-128, bF=-36,    head=-4, ex=-6, ey=0,   es=0.9,  smile=1.0, finA=0, finB=0, thB=0),
    # richer acting (Nov 2026): presenting palm, both hands, celebrate, shock, wink, look at the card
    "explica":  dict(aU=14,  aF=-8,   bU=-58,  bF=-74,  head=-5, ex=10, ey=-4,  es=1.0,  smile=0.8, finA=0, finB=0, thB=0, lean=-3),
    "dos_manos":dict(aU=58,  aF=-66,  bU=-58,  bF=66,   head=3,  ex=0,  ey=-2,  es=1.05, smile=0.9, finA=0, finB=0, thB=0),
    "celebra":  dict(aU=164, aF=-14,  bU=-164, bF=14,   head=-6, ex=0,  ey=-10, es=1.15, smile=1.0, finA=0, finB=0, thB=0, sq=1.04),
    "tapa_boca":dict(aU=34,  aF=-148, bU=-34,  bF=148,  head=0,  ex=0,  ey=-4,  es=1.35, smile=-1,  finA=0, finB=0, thB=0, sq=0.96),
    "guiño":    dict(aU=14,  aF=-8,   bU=-72,  bF=-100, head=-8, ex=8,  ey=-2,  es=1.0,  smile=1.0, finA=0, finB=0, thB=1, wink=1),
    "mira":     dict(aU=14,  aF=-8,   bU=-20,  bF=40,   head=8,  ex=22, ey=-18, es=1.1,  smile=0.5, finA=0, finB=0, thB=0, lean=4),
    "inclina":  dict(aU=40,  aF=-40,  bU=-90,  bF=-30,  head=-10,ex=-8, ey=4,   es=0.95, smile=0.7, finA=0, finB=1, thB=0, lean=-7),
}
for _p in POSES.values():   # extra joints default to neutral
    _p.setdefault("wink", 0); _p.setdefault("lean", 0); _p.setdefault("sq", 1.0); _p.setdefault("ant", 0)
KEYS = list(POSES["idle"].keys()) + ["mouth", "blink", "bob"]


def svg(accent, mid="m"):
    """The robot. Everything that moves has an id; render() in JS sets its attributes."""
    def arm(n, sx, sy, layer):
        """Two copies of each arm: the ink layer (outline) under the white layer (fill), so the
        elbow has no seam. render() moves both copies with the same angles."""
        k = "" if layer == "w" else "k"
        if layer == "k":
            seg = lambda L: f'<line x1="0" y1="0" x2="0" y2="{L}" stroke="{INK}" stroke-width="58" stroke-linecap="round"/>'
            hand = f'<g transform="translate(0 104)"><circle r="36.5" fill="{INK}"/></g>'
        else:
            seg = lambda L: f'<line x1="0" y1="0" x2="0" y2="{L}" stroke="#fff" stroke-width="44" stroke-linecap="round"/>'
            hand = f'''<g transform="translate(0 104)">
            <g id="{mid}-{n}fin" opacity="0"><line x1="0" y1="10" x2="0" y2="62" stroke="{INK}" stroke-width="28" stroke-linecap="round"/><line x1="0" y1="10" x2="0" y2="62" stroke="#fff" stroke-width="14" stroke-linecap="round"/></g>
            <g id="{mid}-{n}th" opacity="0"><line x1="14" y1="4" x2="14" y2="56" stroke="{INK}" stroke-width="36" stroke-linecap="round"/><line x1="14" y1="4" x2="14" y2="56" stroke="#fff" stroke-width="22" stroke-linecap="round"/></g>
            <circle r="33" fill="#fff"/></g>'''
        return f'''<g id="{mid}-{n}U{k}" transform="translate({sx} {sy}) rotate(0)">{seg(112)}
        <g id="{mid}-{n}F{k}" transform="translate(0 112) rotate(0)">{seg(96)}{hand}</g></g>'''
    legs = "".join(f'''<g id="{mid}-leg{n}"><rect x="{x - 26}" y="770" width="52" height="118" rx="24" fill="#fff" stroke="{INK}" stroke-width="7"/>
      <rect x="{x - 26 + dx}" y="868" width="92" height="50" rx="24" fill="{accent}" stroke="{INK}" stroke-width="7"/></g>''' for n, (x, dx) in enumerate(((178, -36), (282, -30))))
    return f'''<svg viewBox="0 0 460 930" width="460" height="930" overflow="visible">
  <defs><pattern id="{mid}-dots" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="2.2" fill="{INK}"/></pattern></defs>
  <ellipse cx="230" cy="920" rx="170" ry="18" fill="{INK}" opacity=".09"/>
  {legs}
  <g id="{mid}-all" transform="translate(0 0)">
    <rect x="96" y="430" width="268" height="380" rx="74" fill="url(#{mid}-dots)" opacity=".45" transform="translate(16 16)"/>
    <rect x="96" y="430" width="268" height="380" rx="74" fill="#fff" stroke="{INK}" stroke-width="7"/>
    <rect x="158" y="492" width="144" height="86" rx="24" fill="{accent}" stroke="{INK}" stroke-width="6"/>
    <text x="230" y="551" text-anchor="middle" font-family="Cal Sans" font-size="46" fill="#fff" letter-spacing="-2">brc</text>
    <circle cx="186" cy="636" r="11" fill="{INK}" opacity=".18"/><circle cx="230" cy="636" r="11" fill="{INK}" opacity=".18"/><circle cx="274" cy="636" r="11" fill="{INK}" opacity=".18"/>
    <rect x="200" y="390" width="60" height="52" rx="10" fill="#ECE7DD" stroke="{INK}" stroke-width="7"/>
    <g id="{mid}-head" transform="rotate(0 230 420)">
      <g id="{mid}-ant" transform="rotate(0 230 146)"><line x1="230" y1="146" x2="230" y2="84" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>
      <circle cx="230" cy="70" r="21" fill="{accent}" stroke="{INK}" stroke-width="7"/></g>
      <rect x="66" y="142" width="328" height="268" rx="84" fill="url(#{mid}-dots)" opacity=".45" transform="translate(16 14)"/>
      <rect x="44" y="226" width="40" height="96" rx="16" fill="{accent}" stroke="{INK}" stroke-width="7"/>
      <rect x="376" y="226" width="40" height="96" rx="16" fill="{accent}" stroke="{INK}" stroke-width="7"/>
      <rect x="66" y="142" width="328" height="268" rx="84" fill="#fff" stroke="{INK}" stroke-width="7"/>
      <rect x="102" y="180" width="256" height="192" rx="56" fill="#1C1D21" stroke="{INK}" stroke-width="6"/>
      <circle cx="130" cy="330" r="13" fill="{accent}" opacity=".55"/><circle cx="330" cy="330" r="13" fill="{accent}" opacity=".55"/>
      <g id="{mid}-eyes" transform="translate(0 0)">
        <rect id="{mid}-eL" x="158" y="222" width="42" height="62" rx="21" fill="#fff"/>
        <rect id="{mid}-eR" x="260" y="222" width="42" height="62" rx="21" fill="#fff"/>
      </g>
      <path id="{mid}-mo" d="" fill="#fff"/>
      <path d="M128 200 q20 -14 46 -10" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round" opacity=".18"/>
    </g>
    {arm("a", 104, 488, "k")}{arm("b", 356, 488, "k")}
    {arm("a", 104, 488, "w")}{arm("b", 356, 488, "w")}
  </g></svg>'''


def render_js(mid="m"):
    """JS render() for the rig: reads R, writes the SVG. Called from the timeline's onUpdate."""
    return f'''
const R = {{{",".join(f"{k}:{v}" for k, v in {**POSES["idle"], "mouth": 0, "blink": 0, "bob": 0}.items())}}};
R.look_x = 0; R.look_y = 0;
const $m = id => document.getElementById("{mid}-" + id);
function rig() {{
  $m("all").setAttribute("transform", `translate(0 ${{R.bob.toFixed(2)}}) rotate(${{R.lean.toFixed(2)}} 230 900) translate(230 900) scale(${{(2 - R.sq).toFixed(3)}} ${{R.sq.toFixed(3)}}) translate(-230 -900)`);
  $m("ant").setAttribute("transform", `rotate(${{R.ant.toFixed(2)}} 230 146)`);
  $m("aU").setAttribute("transform", `translate(104 488) rotate(${{R.aU.toFixed(2)}})`);
  $m("aF").setAttribute("transform", `translate(0 112) rotate(${{R.aF.toFixed(2)}})`);
  $m("bU").setAttribute("transform", `translate(356 488) rotate(${{R.bU.toFixed(2)}})`);
  $m("bF").setAttribute("transform", `translate(0 112) rotate(${{R.bF.toFixed(2)}})`);
  $m("afin").setAttribute("opacity", R.finA.toFixed(2)); $m("bfin").setAttribute("opacity", R.finB.toFixed(2));
  $m("bth").setAttribute("opacity", R.thB.toFixed(2)); $m("ath").setAttribute("opacity", 0);
  $m("head").setAttribute("transform", `rotate(${{R.head.toFixed(2)}} 230 420)`);
  $m("eyes").setAttribute("transform", `translate(${{(R.ex + R.look_x).toFixed(2)}} ${{(R.ey + R.look_y).toFixed(2)}})`);
  const ew = 42 * Math.min(1.15, Math.max(0.9, R.es));
  for (const [id, cx] of [["eL", 179], ["eR", 281]]) {{
    const cl = Math.min(1, R.blink + (id === "eL" ? R.wink : 0)), eh = Math.max(5, 62 * R.es * (1 - 0.92 * cl));
    const e = $m(id); e.setAttribute("height", eh); e.setAttribute("y", 253 - eh / 2);
    e.setAttribute("width", ew); e.setAttribute("x", cx - ew / 2); e.setAttribute("rx", Math.min(ew, eh) / 2);
  }}
  // mouth: smile curve (smile -1 = round "O") plus talking (mouth 0..1)
  const o = R.mouth, s = R.smile, cx = 230, y = 330;
  let d;
  if (s < 0) {{ const r = 15 + 10 * o; d = `M${{cx - r}} ${{y}} a${{r}} ${{r * 1.15}} 0 1 0 ${{2 * r}} 0 a${{r}} ${{r * 1.15}} 0 1 0 ${{-2 * r}} 0z`; }}
  else {{
    const w = 34 + 8 * o, dip = 4 + 16 * s, h = 4 + 24 * o;
    d = `M${{cx - w}} ${{y - 4}} Q${{cx}} ${{y + dip}} ${{cx + w}} ${{y - 4}} Q${{cx}} ${{y + dip + h + 6}} ${{cx - w}} ${{y - 4}}z`;
  }}
  $m("mo").setAttribute("d", d);
}}
'''


def static_svg(pose, accent):
    """Python mirror of render() for quick pose previews (no JS)."""
    import re
    p = {**POSES["idle"], **POSES[pose], "mouth": 0, "blink": 0, "bob": 0}
    s = svg(accent)
    rep = {
        'id="m-head" transform="rotate(0 230 420)"': f'id="m-head" transform="rotate({p["head"]} 230 420)"',
        'id="m-eyes" transform="translate(0 0)"': f'id="m-eyes" transform="translate({p["ex"]} {p["ey"]})"',
    }
    for a, b in rep.items(): s = s.replace(a, b)
    for k in ("", "k"):
        s = s.replace(f'id="m-aU{k}" transform="translate(104 488) rotate(0)"', f'id="m-aU{k}" transform="translate(104 488) rotate({p["aU"]})"')
        s = s.replace(f'id="m-bU{k}" transform="translate(356 488) rotate(0)"', f'id="m-bU{k}" transform="translate(356 488) rotate({p["bU"]})"')
        s = s.replace(f'id="m-aF{k}" transform="translate(0 112) rotate(0)"', f'id="m-aF{k}" transform="translate(0 112) rotate({p["aF"]})"')
        s = s.replace(f'id="m-bF{k}" transform="translate(0 112) rotate(0)"', f'id="m-bF{k}" transform="translate(0 112) rotate({p["bF"]})"')
    s = s.replace('id="m-afin" opacity="0"', f'id="m-afin" opacity="{p["finA"]}"').replace('id="m-bfin" opacity="0"', f'id="m-bfin" opacity="{p["finB"]}"')
    s = s.replace('id="m-bth" opacity="0"', f'id="m-bth" opacity="{p["thB"]}"')
    eh = max(5, 62 * p["es"]); ew = 42 * min(1.15, max(0.9, p["es"]))
    for idn, cx in (("eL", 179), ("eR", 281)):
        s = re.sub(rf'id="m-{idn}" x="\d+" y="\d+" width="42" height="62" rx="21"',
                   f'id="m-{idn}" x="{cx - ew / 2}" y="{253 - eh / 2}" width="{ew}" height="{eh}" rx="{min(ew, eh) / 2}"', s)
    cx, y = 230, 330
    if p["smile"] < 0:
        r = 15; d = f"M{cx - r} {y} a{r} {r * 1.15} 0 1 0 {2 * r} 0 a{r} {r * 1.15} 0 1 0 {-2 * r} 0z"
    else:
        w, dip, h = 34, 4 + 16 * p["smile"], 4
        d = f"M{cx - w} {y - 4} Q{cx} {y + dip} {cx + w} {y - 4} Q{cx} {y + dip + h + 6} {cx - w} {y - 4}z"
    return s.replace('id="m-mo" d=""', f'id="m-mo" d="{d}"')
