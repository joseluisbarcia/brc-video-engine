#!/usr/bin/env python3
"""Anuncios Meta BRC Studio: 3 guiones x 2 sectores -> proyectos HyperFrames (index.html + audio).
Uso: python3 gen.py <salida_dir>   (crea <salida>/<id>/ con index.html listo para `hyperframes render`)"""
import os, sys, json, shutil, wave, math
import numpy as np

W, H = 1080, 1920
SAFE_T, SAFE_B = 269, 1248          # 14 % arriba, 35 % abajo
RED, GREEN, INK, MUTED, BG, CARD, LINE = "#E5484D", "#1F9D55", "#15171A", "#6B7079", "#F6F5F2", "#FFFFFF", "#E4E2DC"
AMBER = "#E8A317"

# ------------------------------------------------------------------ iconos (trazo, viewBox 24)
ICONS = {
 "casco":  '<path d="M3 17h18M5 17v-2a7 7 0 0 1 14 0v2M10 8V5h4v3"/><path d="M2.5 17.5h19v2h-19z"/>',
 "rodillo":'<rect x="3" y="3" width="15" height="6" rx="1.5"/><path d="M18 6h2.5v5.5H11V15"/><rect x="9.5" y="15" width="3" height="6" rx="1"/>',
 "plano":  '<path d="M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2z"/><path d="M9 3v16M15 5v16"/>',
 "llave":  '<path d="M14.5 6.5a4 4 0 0 1 5-3.8l-2.6 2.6.4 2.4 2.4.4 2.6-2.6a4 4 0 0 1-5.3 4.8L8 20.3a1.9 1.9 0 0 1-2.7-2.7l9-9z"/>',
 "grifo":  '<path d="M4 9h9a4 4 0 0 1 4 4v1h3v3h-3"/><path d="M8 9V6M5 6h6"/><path d="M17 20.5c0-.8.7-1.5 1.5-2.5.8 1 1.5 1.7 1.5 2.5a1.5 1.5 0 0 1-3 0z"/><path d="M4 9v4h6"/>',
 "cerradura":'<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15" r="1.6"/><path d="M12 16.6V18.5"/>',
 "bell_off":'<path d="M6 8a6 6 0 0 1 9.5-4.9M18 8.5V13l2 3H8"/><path d="M4 16h2l1-2V9"/><path d="M10 20a2 2 0 0 0 4 0"/><path d="M3 3l18 18"/>',
 "pin":    '<path d="M12 22s7-6.4 7-12a7 7 0 0 0-14 0c0 5.6 7 12 7 12z"/>',
 "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
}
def icon(name, size=48, color=INK, sw=1.8, fill="none"):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')
def star(size=34, color=AMBER):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z" fill="{color}"/></svg>'
def check(size=56, color=GREEN):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 12.5l5 5 10-11"/></svg>'
def cross(size=56, color=RED):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="3.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>'

SECTORS = {
 "reformas": {"g1": "empresa de reformas", "g3": "una empresa de reformas", "biz": "Reformas Ejemplo", "biz2": "Reformas Ejemplo",
              "icons": ["casco", "rodillo", "plano"]},
 "urgencias": {"g1": "fontanero", "g3": "un fontanero", "biz": "Fontanería Ejemplo", "biz2": "Cerrajería Ejemplo",
               "icons": ["llave", "grifo", "cerradura"]},
}

class Comp:
    def __init__(s, dur):
        s.dur = dur; s.html = []; s.js = []; s.accents = []; s.n = 0
    def uid(s, p="e"):
        s.n += 1; return f"{p}{s.n}"
    def add(s, h): s.html.append(h)
    def t(s, line): s.js.append(line)
    def pop_in(s, sel, at, dur=0.4, y=40, sc=0.9, ease="back.out(1.8)"):
        s.t(f'tl.fromTo("{sel}",{{opacity:0,y:{y},scale:{sc}}},{{opacity:1,y:0,scale:1,duration:{dur},ease:"{ease}"}},{at:.3f});')
    def out(s, sel, at, dur=0.22):
        s.t(f'tl.to("{sel}",{{opacity:0,y:-24,duration:{dur},ease:"power2.in"}},{at:.3f});')
    def cap(s, t_in, t_out, text, size=92, top=None, hook=False):
        """Subtítulo grande en la franja central. text admite <r>..</r> (rojo) y <g>..</g> (verde)."""
        u = s.uid("cap")
        txt = text.replace("<r>", f'<span style="color:{RED}">').replace("</r>", "</span>") \
                  .replace("<g>", f'<span style="color:{GREEN}">').replace("</g>", "</span>")
        top = top if top is not None else 300
        import re as _re
        words = []
        for col, seg in _re.findall(r"<(r|g)>(.*?)</\1>|([^<]+)", text) and [(m[0], m[1] or m[2]) for m in _re.findall(r"<(r|g)>(.*?)</\1>|([^<]+)", text)]:
            for w in seg.split():
                words.append(f'<span style="color:{RED if col == "r" else GREEN}">{w}</span>' if col else w)
        if hook:  # palabra a palabra, muy rápido, con rebote
            spans = " ".join(f'<span class="w" id="{u}w{k}">{w}</span>' for k, w in enumerate(words))
            s.add(f'<div id="{u}" class="cap" style="top:{top}px;font-size:{size}px">{spans}</div>')
            for k in range(len(words)):
                o0 = 1 if t_in == 0 else 0
                s.t(f'tl.fromTo("#{u}w{k}",{{opacity:{o0},y:60,scale:1.4}},{{opacity:1,y:0,scale:1,duration:0.32,ease:"back.out(2.2)"}},{t_in + k * 0.07:.3f});')
            s.t(f'tl.set("#{u}",{{opacity:1}},{t_in:.3f});')
            s.t(f'tl.to("#{u}",{{rotation:-1.2,duration:0.5,yoyo:true,repeat:{max(1, int((t_out - t_in) / 0.5) - 1)},ease:"sine.inOut"}},{t_in + 0.6:.3f});')
        else:
            s.add(f'<div id="{u}" class="cap" style="top:{top}px;font-size:{size}px">{txt}</div>')
            s.pop_in(f"#{u}", t_in + 0.01, 0.34)
        if t_out < s.dur: s.out(f"#{u}", t_out - 0.14, 0.13)
        return u
    def accent(s, at, kind="thud"): s.accents.append((at, kind))

# ------------------------------------------------------------------ piezas visuales
def tag_ejemplo():
    return '<span class="tag">Ejemplo</span>'

def phone(c, t0, t1, top=640):
    u = c.uid("ph")
    c.add(f'''<div id="{u}" class="abs" style="left:0;top:{top}px;width:1080px;height:600px">
      <div class="table" style="top:430px"></div>
      <div id="{u}p" class="phone" style="left:390px;top:20px">
        <div class="scr"><div id="{u}b" style="opacity:.9">{icon("bell_off", 92, "#9AA0A8", 1.6)}</div>
        <div class="scrt">0 llamadas</div><div class="scrs">hoy</div></div></div></div>''')
    c.t(f'tl.fromTo("#{u}p",{{opacity:1,y:160,rotation:-8}},{{opacity:1,y:0,rotation:-3,duration:0.55,ease:"power3.out"}},{t0 + 0.05:.3f});')
    c.t(f'tl.fromTo("#{u}b",{{scale:0.7}},{{scale:1,duration:0.4,ease:"back.out(3)"}},{t0 + 0.5:.3f});')
    c.t(f'tl.to("#{u}p",{{y:-8,duration:0.7,yoyo:true,repeat:1,ease:"sine.inOut"}},{t0 + 0.6:.3f});')
    c.out(f"#{u}", t1 - 0.2)

def mapcard(c, t0, t_seven, t1, query, biz, icons, top=600):
    u = c.uid("mp")
    streets = ''.join(f'<path d="{d}" stroke="#FFFFFF" stroke-width="{w}" fill="none"/>' for d, w in [
        ("M0 120 L900 80", 26), ("M0 330 L900 360", 30), ("M180 0 L240 580", 24), ("M600 0 L560 580", 28),
        ("M0 480 L900 450", 16), ("M380 0 L400 580", 14), ("M760 0 L800 580", 14)])
    blocks = '<rect x="250" y="140" width="130" height="170" rx="14" fill="#CFE8D3"/><rect x="620" y="380" width="160" height="60" rx="12" fill="#CFE3F3"/>'
    # pins: (x, y, label, color, phase)
    pins = [(130, 210, "1", GREEN, 0), (470, 250, "2", GREEN, 0), (700, 170, "3", GREEN, 0),
            (330, 420, "4", "#B9BDC4", 1), (520, 520, "5", "#B9BDC4", 1), (820, 300, "6", "#B9BDC4", 1), (90, 520, "7", "#9AA0A8", 2)]
    ph = ""
    for k, (x, y, lab, col, phase) in enumerate(pins):
        sz = 92 if phase == 0 else (64 if phase == 1 else 80)
        ph += (f'<div id="{u}p{k}" class="pin" style="left:{x - sz / 2}px;top:{y - sz}px;width:{sz}px;height:{sz}px">'
               f'<svg width="{sz}" height="{sz}" viewBox="0 0 24 24"><path d="M12 22s7-6.4 7-12a7 7 0 0 0-14 0c0 5.6 7 12 7 12z" fill="{col}" stroke="#fff" stroke-width="1.2"/></svg>'
               f'<b data-layout-ignore style="font-size:{max(28, int(sz * 0.34))}px;top:{int(sz * 0.12)}px">{lab}</b></div>')
    ic = "".join(f'<span class="mic">{icon(n, 40, MUTED, 1.7)}</span>' for n in icons)
    c.add(f'''<div id="{u}" class="abs card" style="left:90px;top:{top}px;width:900px;height:640px;padding:0;overflow:hidden">
      <div class="sbar">{icon("search", 40, MUTED, 2)}<span id="{u}q"></span><span id="{u}cur" class="cur"></span></div>
      <div class="map"><svg width="900" height="580" style="position:absolute;left:0;top:0">{blocks}{streets}</svg>{ph}
        <div id="{u}lab" class="biz7" style="left:130px;top:430px">{icon(icons[0], 34, INK, 1.8)}<span>{biz}</span>{tag_ejemplo()}<em>7.º</em></div>
        <div class="micons">{ic}</div></div></div>''')
    c.pop_in(f"#{u}", t0, 0.45, y=60, sc=0.94)
    # escribir la búsqueda
    q = f"{query} cerca de mí"
    step = min(0.045, 1.3 / max(1, len(q)))
    c.t(f'(function(){{const el=document.querySelector("#{u}q"),s={json.dumps(q)};const o={{n:0}};'
        f'tl.to(o,{{n:s.length,duration:{len(q) * step:.3f},ease:"none",onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n))}}}},{t0 + 0.4:.3f});}})();')
    c.t(f'tl.set("#{u}q",{{textContent:""}},0);')
    tp = t0 + 0.4 + len(q) * step + 0.25
    for k, p in enumerate(pins):
        if p[4] == 0:
            at = tp + k * 0.35
            c.t(f'tl.fromTo("#{u}p{k}",{{opacity:0,y:-60,scale:0.4}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(2.4)"}},{at:.3f});')
            c.t(f'tl.to("#{u}p{k} svg",{{filter:"drop-shadow(0 0 18px {GREEN})",duration:0.3,yoyo:true,repeat:1}},{at + 0.35:.3f});')
        elif p[4] == 1:
            c.t(f'tl.fromTo("#{u}p{k}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{t_seven + 0.3 + (k - 3) * 0.18:.3f});')
        else:
            at = t_seven + 1.0
            c.t(f'tl.fromTo("#{u}p{k}",{{opacity:0,y:-40,scale:0.4}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(2)"}},{at:.3f});')
            c.pop_in(f"#{u}lab", at + 0.25, 0.4, y=20)
            c.accent(at + 0.1)
    c.out(f"#{u}", t1 - 0.2)

def grid9(c, t0, t1, biz, icons, top=640):
    u = c.uid("gr")
    vals = [1, 4, 8, 3, 7, 12, 2, 9, 15]
    cells = ""
    for k, v in enumerate(vals):
        col = GREEN if v <= 3 else RED
        cells += f'<div id="{u}c{k}" class="gcell" style="background:{col}">{v}</div>'
    c.add(f'''<div id="{u}" class="abs card" style="left:150px;top:{top}px;width:780px;height:600px">
      <div class="ghead">{icon(icons[1], 36, INK, 1.8)}<span>{biz}</span>{tag_ejemplo()}</div>
      <div class="grid">{cells}</div>
      <div class="glab"><i style="background:{GREEN}"></i>top 3 <i style="background:{RED}"></i>fuera del top 3</div></div>''')
    c.pop_in(f"#{u}", t0, 0.4, y=60, sc=0.94)
    order = [4, 0, 8, 2, 6, 1, 5, 3, 7]
    for j, k in enumerate(order):
        c.t(f'tl.fromTo("#{u}c{k}",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.4)"}},{t0 + 0.45 + j * 0.13:.3f});')
    c.accent(t0 + 0.45)
    c.out(f"#{u}", t1 - 0.2)

def review_cards(c, t0, t_up, biz, icons, top=640):
    """Dos fichas lado a lado; la del otro sube arriba. Devuelve uid de la ficha 'Tú'."""
    u = c.uid("rc")
    def card(idn, who, name, rating, n, ex):
        return (f'<div id="{idn}" class="abs card rcard">'
                f'<div class="rwho">{who}</div><div class="rname">{icon(icons[2], 34, INK, 1.8) if ex else ""}<span>{name}</span>{tag_ejemplo() if ex else ""}</div>'
                f'<div class="rrate"><b>{rating}</b>{star(40)}<span>· {n} reseñas</span></div>'
                f'<div id="{idn}rk" class="rank"></div></div>')
    c.add(card(f"{u}a", "Tú", biz, "4,8", 12, True))
    c.add(card(f"{u}b", "Otro", "Otro negocio", "4,5", 85, False))
    c.t(f'tl.set("#{u}a",{{left:60,top:{top + 60},width:465}},0);tl.set("#{u}b",{{left:555,top:{top + 60},width:465}},0);')
    c.pop_in(f"#{u}a", t0, 0.4); c.pop_in(f"#{u}b", t0 + 0.2, 0.4)
    # reordenar: el otro arriba (1.º), tú debajo (2.º)
    c.t(f'tl.to("#{u}b",{{left:110,top:{top - 10},width:860,duration:0.6,ease:"power3.inOut"}},{t_up:.3f});')
    c.t(f'tl.to("#{u}a",{{left:110,top:{top + 260},width:860,duration:0.6,ease:"power3.inOut"}},{t_up:.3f});')
    c.t(f'tl.set("#{u}brk",{{textContent:"1.º"}},{t_up + 0.5:.3f});tl.set("#{u}ark",{{textContent:"2.º"}},{t_up + 0.5:.3f});')
    c.t(f'tl.fromTo("#{u}brk,#{u}ark",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2.4)"}},{t_up + 0.55:.3f});')
    c.t(f'tl.set("#{u}brk",{{opacity:0}},0);tl.set("#{u}ark",{{opacity:0}},0);')
    c.accent(t_up + 0.55)
    return u

def unanswered(c, u, t0, t1, top):
    v = c.uid("un")
    rows = "".join(f'<div class="urow">{"".join(star(26) for _ in range(5))}<i></i><i style="width:{w}px"></i><span>sin respuesta</span></div>'
                   for w in (220, 160, 260))
    c.add(f'''<div id="{v}" class="abs" style="left:110px;top:{top}px;width:860px">
      <div class="upill"><b id="{v}n">0</b> sin responder</div><div id="{v}rows" class="card" style="margin-top:22px;padding:20px 28px">{rows}</div></div>''')
    c.t(f'tl.to("#{u}b",{{opacity:0,y:-30,duration:0.3}},{t0:.3f});')
    c.t(f'tl.to("#{u}a",{{top:{top - 300},duration:0.5,ease:"power3.inOut"}},{t0:.3f});')
    c.pop_in(f"#{v}", t0 + 0.35, 0.4)
    c.t(f'(function(){{const el=document.querySelector("#{v}n");const o={{n:0}};tl.to(o,{{n:9,duration:1.1,ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.n)}}}},{t0 + 0.6:.3f});}})();')
    c.t(f'tl.fromTo("#{v} .upill",{{scale:1}},{{scale:1.08,duration:0.12,yoyo:true,repeat:1}},{t0 + 1.7:.3f});')
    c.accent(t0 + 1.7)
    c.out(f"#{v}", t1 - 0.2); c.out(f"#{u}a", t1 - 0.2)

def scorebar(c, t0, t1, biz, icons, top=700):
    u = c.uid("sb")
    c.add(f'''<div id="{u}" class="abs card" style="left:110px;top:{top}px;width:860px;padding:36px 40px">
      <div class="ghead" style="margin:0 0 26px">{icon(icons[0], 36, INK, 1.8)}<span>Tu ficha · {biz}</span>{tag_ejemplo()}</div>
      <div class="sbig"><b id="{u}n">0</b><span>/100</span></div>
      <div class="strack"><div id="{u}f" class="sfill"></div><div class="smark" style="left:85%"><span>los primeros</span></div></div>
      <div class="sscale"><span>0</span><span>100</span></div></div>''')
    c.pop_in(f"#{u}", t0, 0.4, y=60, sc=0.94)
    c.t(f'tl.fromTo("#{u}f",{{width:"0%"}},{{width:"62%",duration:1.6,ease:"power2.out"}},{t0 + 0.5:.3f});')
    c.t(f'(function(){{const el=document.querySelector("#{u}n");const o={{n:0}};tl.to(o,{{n:62,duration:1.6,ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.n)}}}},{t0 + 0.5:.3f});}})();')
    c.accent(t0 + 2.1)
    c.out(f"#{u}", t1 - 0.2)

def chat(c, t0, t_list, t_strike, t1, question, biz, icons, top=620):
    u = c.uid("ch")
    items = "".join(f'<div id="{u}i{k}" class="litem"><b>{k + 1}.</b> Otro negocio</div>' for k in range(3))
    c.add(f'''<div id="{u}" class="abs card" style="left:90px;top:{top}px;width:900px;height:620px;padding:30px">
      <div class="chead"><span class="dot"></span><span class="dot"></span><span class="dot"></span><span style="margin-left:12px">Asistente de IA</span></div>
      <div id="{u}q" class="bub me">{question}</div>
      <div id="{u}a" class="bub ai"><div id="{u}ty" class="typing"><i></i><i></i><i></i></div>{items}</div>
      <div id="{u}x" class="missing">{icon(icons[1], 34, RED, 1.8)}<s id="{u}s">{biz}</s>{tag_ejemplo()}<em>no aparece</em></div></div>''')
    c.pop_in(f"#{u}", t0, 0.4, y=60, sc=0.94)
    c.pop_in(f"#{u}q", t0 + 0.3, 0.35, y=20)
    c.pop_in(f"#{u}a", t_list - 0.3, 0.3, y=20)
    c.t(f'tl.fromTo("#{u}ty i",{{opacity:.25}},{{opacity:1,duration:0.25,stagger:0.12,yoyo:true,repeat:3}},{t_list - 0.2:.3f});')
    c.t(f'tl.to("#{u}ty",{{opacity:0,height:0,margin:0,duration:0.15}},{t_list + 0.75:.3f});')
    for k in range(3):
        c.pop_in(f"#{u}i{k}", t_list + 0.9 + k * 0.55, 0.3, y=16, sc=1)
    c.pop_in(f"#{u}x", t_strike + 0.05, 0.35, y=20)
    c.t(f'tl.fromTo("#{u}s",{{"--st":"0%"}},{{"--st":"100%",duration:0.35,ease:"power2.out"}},{t_strike + 0.45:.3f});')
    c.accent(t_strike + 0.5)
    c.out(f"#{u}", t1 - 0.2)

def assistants(c, t0, t1, top=700):
    u = c.uid("as")
    marks = [False, False, False, True, False]
    boxes = "".join(f'<div id="{u}b{k}" class="abox"><span>Asistente {k + 1}</span><div id="{u}m{k}" class="amark">{check(70) if ok else cross(70)}</div></div>'
                    for k, ok in enumerate(marks))
    c.add(f'<div id="{u}" class="abs" style="left:70px;top:{top}px;width:940px"><div class="arow">{boxes}</div>'
          f'<div class="alab">¿Te nombran cuando preguntan por tu sector?</div></div>')
    for k in range(5):
        c.pop_in(f"#{u}b{k}", t0 + 0.1 + k * 0.12, 0.35, y=30)
        c.t(f'tl.fromTo("#{u}m{k}",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:0.28,ease:"back.out(2)"}},{t0 + 1.0 + k * 0.28:.3f});')
    c.pop_in(f"#{u} .alab", t0 + 2.6, 0.35, y=16)
    c.accent(t0 + 1.0 + 3 * 0.28)
    c.out(f"#{u}", t1 - 0.2)

def ending(c, t0):
    u = c.uid("end")
    c.add(f'''<div id="{u}" class="abs" style="left:0;top:{SAFE_T + 20}px;width:1080px;height:{SAFE_B - SAFE_T - 40}px">
      <div id="{u}cta" class="ecta"><div>Análisis <span style="color:{GREEN}">gratis</span></div><div>de tu negocio</div>
        <div class="esub">en 2 minutos</div></div>
      <div id="{u}go" class="ego">Pídelo aquí <img class="emo" id="{u}e" src="assets/hand.svg" alt="👇"/></div>
      <div id="{u}br" class="ebrand"><b>BRC Studio</b><span>brcstudio.es</span></div></div>''')
    c.pop_in(f"#{u}cta", t0 + 0.05, 0.45)
    c.pop_in(f"#{u}go", t0 + 0.6, 0.4)
    c.pop_in(f"#{u}br", t0 + 0.9, 0.4, y=20)
    c.t(f'tl.to("#{u}e",{{y:18,duration:0.35,yoyo:true,repeat:{int((c.dur - t0 - 1.1) / 0.35)},ease:"sine.inOut"}},{t0 + 1.1:.3f});')
    c.accent(t0 + 0.1, "soft")

# ------------------------------------------------------------------ guiones
def g1(sec):
    S = SECTORS[sec]; c = Comp(18.0)
    c.cap(0.0, 2.0, "¿Tu teléfono suena <r>menos</r> que antes?", 104, 300, hook=True)
    phone(c, 0.15, 2.0)
    c.cap(2.0, 3.5, "Cuando alguien busca", 88, 330)
    c.cap(3.5, 6.0, f"“{S['g1']} cerca de mí”…", 80 if sec == "reformas" else 88, 330)
    mapcard(c, 2.05, 6.0, 10.0, S["g1"], S["biz"], S["icons"])
    c.cap(6.0, 7.2, "…llama a uno", 92, 330)
    c.cap(7.2, 8.6, "de los <g>3 primeros</g>.", 92, 330)
    c.cap(8.6, 10.0, "¿Sales <r>tú</r>?", 110, 320)
    c.cap(10.0, 11.2, "Te lo decimos <g>gratis</g>:", 88, 330)
    c.cap(11.2, 12.0, "dónde sales,", 92, 330)
    c.cap(12.0, 12.9, "quién te adelanta", 92, 330)
    c.cap(12.9, 14.0, "y por qué", 92, 330)
    grid9(c, 10.05, 14.0, S["biz"], S["icons"])
    ending(c, 14.0)
    return c

def g2(sec):
    S = SECTORS[sec]; c = Comp(19.0)
    c.cap(0.0, 7.0, "Tu competencia no es mejor.", 96, 300, hook=True)
    c.cap(0.9, 7.0, "<r>Sale antes.</r>", 120, 520)
    u = review_cards(c, 2.0, 4.6, S["biz2"], S["icons"], top=700)
    c.cap(7.0, 8.0, "Más reseñas recientes", 88, 330)
    c.cap(8.0, 9.0, "y respondidas", 92, 330)
    c.cap(9.0, 11.0, "= <g>más llamadas</g>", 96, 330)
    unanswered(c, u, 7.05, 11.0, top=860)
    c.cap(11.0, 12.4, "Mira cómo está tu ficha", 88, 330)
    c.cap(12.4, 15.0, "frente a la suya", 92, 330)
    scorebar(c, 11.05, 15.0, S["biz2"], S["icons"])
    ending(c, 15.0)
    return c

def g3(sec):
    S = SECTORS[sec]; c = Comp(19.0)
    c.cap(0.0, 1.0, "Le preguntamos a la IA", 86, 320, hook=True)
    c.cap(1.0, 2.0, f"por {S['g3']}", 96, 300, hook=True)
    c.cap(2.0, 7.0, "en tu zona…", 96, 300)
    chat(c, 0.25, 2.6, 7.0, 11.0, f"¿Me recomiendas {S['g3']} en mi zona?", S["biz"], S["icons"], top=520)
    c.cap(7.0, 11.0, "…y <r>no te nombró</r>.", 100, 300)
    c.cap(11.0, 12.2, "Cada vez más clientes", 88, 330)
    c.cap(12.2, 13.3, "preguntan a la IA", 92, 330)
    c.cap(13.3, 15.0, "antes que a Google", 92, 330)
    assistants(c, 11.05, 15.0)
    ending(c, 15.0)
    return c

# ------------------------------------------------------------------ audio (cama suave + acentos aislados, sin whoosh ni pitidos)
SR = 44100
def audio(c, path):
    n = int((c.dur + 0.5) * SR); t = np.arange(n) / SR; x = np.zeros(n)
    pad = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((130.8, 1), (196.0, .7), (261.6, .5), (329.6, .35)))
    pad *= (0.6 + 0.4 * np.sin(2 * np.pi * t / 6)) * np.minimum(t / 1.0, 1) * np.clip((c.dur - t) / 1.2, 0, 1)
    x += pad * 0.025
    for at, kind in c.accents:
        a = int(at * SR); m = int(0.35 * SR); tt = np.arange(m) / SR
        if kind == "thud":
            s = np.sin(2 * np.pi * (60 + 80 * np.exp(-tt * 28)) * tt) * np.exp(-tt / 0.09) * 0.5
        else:
            s = sum(np.sin(2 * np.pi * f * tt) for f in (523.3, 659.3, 784.0)) / 3 * np.exp(-tt / 0.25) * 0.18
        x[a:a + m] += s[:max(0, min(m, n - a))]
    x = np.clip(x, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())

CSS = f'''
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2");}}
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans-ext.woff2") format("woff2");unicode-range:U+0100-02AF,U+1E00-1EFF;}}
@font-face{{font-family:"Inter";src:url("assets/fonts/inter500.woff2") format("woff2");font-weight:500;}}
@font-face{{font-family:"Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
@font-face{{font-family:"Emo";src:url("assets/fonts/emoji.woff2") format("woff2");}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{BG}}}
#root{{position:relative;width:{W}px;height:{H}px;background:{BG};font-family:"Inter",sans-serif;color:{INK};overflow:hidden}}
.abs{{position:absolute}}
.cap{{position:absolute;left:70px;width:940px;text-align:center;font-family:"Cal Sans","Inter",sans-serif;line-height:1.08;letter-spacing:-.01em;color:{INK};opacity:0}}
.cap .w{{display:inline-block}}
.card{{background:{CARD};border-radius:36px;box-shadow:0 18px 50px rgba(20,22,26,.09),0 2px 0 {LINE};padding:28px}}
.tag{{font:500 24px "Inter";color:{MUTED};border:2px solid {LINE};border-radius:999px;padding:3px 12px;margin-left:12px;white-space:nowrap}}
.table{{position:absolute;left:80px;width:920px;height:26px;border-radius:13px;background:#E2DED5}}
.phone{{position:absolute;width:300px;height:430px;border-radius:46px;background:#1D2025;padding:16px;box-shadow:0 30px 60px rgba(0,0,0,.18)}}
.scr{{width:100%;height:100%;border-radius:32px;background:#2A2E35;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px}}
.scrt{{font:700 40px "Inter";color:#C9CDD3}}.scrs{{font:500 26px "Inter";color:#8A8F98}}
.sbar{{display:flex;align-items:center;gap:16px;height:60px;margin:0;padding:0 26px;font:500 32px "Inter";color:{INK};background:#fff;border-bottom:2px solid {LINE}}}
.cur{{display:inline-block;width:3px;height:36px;background:{INK};margin-left:-10px}}
.map{{position:absolute;left:0;top:60px;width:900px;height:580px;background:#ECEAE4}}
.pin{{position:absolute;opacity:0}}.pin b{{position:absolute;left:0;width:100%;text-align:center;font:700 24px "Inter";color:#fff}}
.biz7{{position:absolute;display:flex;align-items:center;gap:10px;background:#fff;border-radius:18px;padding:10px 16px;font:700 28px "Inter";color:#6E737B;box-shadow:0 8px 24px rgba(0,0,0,.1);opacity:0;white-space:nowrap}}
.biz7 em{{font-style:normal;color:#fff;background:#6B7079;border-radius:10px;padding:2px 10px;margin-left:6px}}
.micons{{position:absolute;right:20px;bottom:18px;display:flex;gap:10px}}.mic{{background:#fff;border-radius:14px;padding:8px;display:flex}}
.ghead{{display:flex;align-items:center;gap:12px;font:700 32px "Inter";margin:0 0 22px 6px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;width:420px;margin:0 auto}}
.gcell{{height:120px;border-radius:26px;display:flex;align-items:center;justify-content:center;font:700 56px "Inter";color:#fff;opacity:0}}
.glab{{display:flex;align-items:center;justify-content:center;gap:12px;margin-top:22px;font:500 26px "Inter";color:{MUTED}}}
.glab i{{display:inline-block;width:20px;height:20px;border-radius:6px;margin-left:14px}}
.rcard{{opacity:0;height:250px;padding:28px 30px;overflow:hidden}}
.rwho{{font:700 26px "Inter";color:{MUTED};text-transform:uppercase;letter-spacing:.08em}}
.rname{{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;font:700 32px "Inter";margin:10px 0 14px;white-space:nowrap}}.rname .tag{{margin-left:0}}
.rrate{{display:flex;align-items:center;gap:8px;font:500 30px "Inter";white-space:nowrap}}.rrate b{{font:700 44px "Inter"}}
.rank{{position:absolute;right:26px;top:22px;font:700 44px "Cal Sans";color:{INK}}}
.upill{{display:inline-flex;align-items:baseline;gap:14px;background:{RED};color:#fff;font:700 46px "Inter";border-radius:999px;padding:14px 36px}}
.upill b{{font-size:64px}}
.urow{{display:flex;align-items:center;gap:6px;padding:14px 0;border-bottom:2px solid {LINE}}}.urow:last-child{{border:0}}
.urow i{{display:inline-block;width:120px;height:16px;border-radius:8px;background:#E7E5E0;margin-left:14px}}
.urow span{{margin-left:auto;font:700 24px "Inter";color:{RED}}}
.sbig{{font:700 110px "Cal Sans";line-height:1}}.sbig span{{font-size:48px;color:{MUTED};margin-left:8px}}
.strack{{position:relative;height:40px;border-radius:20px;background:#ECEAE4;margin-top:24px}}
.sfill{{height:100%;border-radius:20px;background:linear-gradient(90deg,{RED},{AMBER})}}
.smark{{position:absolute;top:-14px;width:4px;height:68px;background:{GREEN};border-radius:2px}}
.smark span{{position:absolute;top:74px;left:-80px;width:160px;text-align:center;font:700 22px "Inter";color:{GREEN}}}
.sscale{{display:flex;justify-content:space-between;margin-top:44px;font:500 24px "Inter";color:{MUTED}}}
.chead{{display:flex;align-items:center;gap:8px;font:700 26px "Inter";color:{MUTED};margin-bottom:24px}}
.dot{{width:14px;height:14px;border-radius:50%;background:#DAD7D0}}
.bub{{border-radius:28px;padding:20px 26px;font:500 32px "Inter";max-width:720px;margin-bottom:18px;opacity:0}}
.bub.me{{margin-left:auto;background:{INK};color:#fff;border-bottom-right-radius:8px;width:fit-content}}
.bub.ai{{background:#F0EEE9;border-bottom-left-radius:8px;width:520px}}
.litem{{padding:6px 0;opacity:0}}.litem b{{font-weight:700}}
.typing{{display:flex;gap:10px;height:30px;margin:4px 0}}.typing i{{width:16px;height:16px;border-radius:50%;background:{MUTED}}}
.missing{{display:flex;align-items:center;gap:12px;font:700 34px "Inter";color:{RED};opacity:0;margin-top:10px;padding:16px 22px;border:3px dashed {RED};border-radius:24px;width:fit-content}}
.missing s{{text-decoration:none;position:relative;--st:0%}}
.missing s::after{{content:"";position:absolute;left:0;top:52%;height:5px;width:var(--st);background:{RED};border-radius:3px}}
.missing em{{font-style:normal;margin-left:6px}}
.arow{{display:flex;justify-content:space-between}}
.abox{{width:170px;height:230px;background:#fff;border-radius:30px;box-shadow:0 14px 40px rgba(20,22,26,.08);display:flex;flex-direction:column;align-items:center;justify-content:space-between;padding:26px 0 34px;opacity:0}}
.abox span{{font:700 22px "Inter";color:{MUTED}}}
.amark{{opacity:0}}
.alab{{text-align:center;margin-top:36px;font:500 32px "Inter";color:{MUTED};opacity:0}}
.ecta{{position:absolute;left:0;top:40px;width:1080px;text-align:center;font-family:"Cal Sans";font-size:112px;line-height:1.02;opacity:0}}
.esub{{font-size:72px;color:{MUTED};margin-top:14px}}
.ego{{position:absolute;left:0;top:520px;width:1080px;text-align:center;font:700 76px "Inter";opacity:0}}
.emo{{display:inline-block;width:86px;height:86px;vertical-align:-14px;margin-left:8px}}
.ebrand{{position:absolute;left:0;top:780px;width:1080px;display:flex;flex-direction:column;align-items:center;gap:6px;opacity:0}}
.ebrand b{{font:400 64px "Cal Sans";letter-spacing:-.01em}}.ebrand span{{font:500 34px "Inter";color:{MUTED}}}
'''

def page(c):
    js = "\n".join(c.js)
    return f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="assets/js/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{c.dur:.3f}" data-width="{W}" data-height="{H}">
{"".join(c.html)}
<audio id="bed" src="assets/audio/bed.wav" data-start="0" data-volume="0.9"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
tl.set({{}},{{}},{c.dur:.3f});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "build"
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "base")
    only = sys.argv[2:] or None
    for gname, fn in (("g1", g1), ("g2", g2), ("g3", g3)):
        for sec in ("reformas", "urgencias"):
            vid = f"brc-meta-{gname}-{sec}"
            if only and vid not in only: continue
            d = os.path.join(out, vid)
            if os.path.exists(d): shutil.rmtree(d)
            shutil.copytree(base, d)
            c = fn(sec)
            audio(c, os.path.join(d, "assets/audio/bed.wav"))
            open(os.path.join(d, "index.html"), "w").write(page(c))
            print("ok", vid, c.dur)
