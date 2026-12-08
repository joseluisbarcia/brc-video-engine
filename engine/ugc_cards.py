"""Tarjetas extra del panel superior de ugc.py (8-dic, reel de autoridad "85 negocios").

Todas viven dentro del panel de 1020x860 (#top) y se animan con fromTo deterministas.
build(kind, sid, L, d, X) devuelve el HTML de la tarjeta o None si el tipo no es de este módulo.
X = {"j", "place", "pluck", "thump", "pose", "e", "ACC", "GOOD", "MAL", "INK", "i"}
"""
import numpy as np

YEL = "#FFD23F"
ORA = "#E8B23A"


def _low(L):
    return [w.strip("¿?¡!.,:;«»…").lower() for w in L.get("_tx", L["text"]).split()]


SR = 24000


def impact():  # low boom + muffled crack, nothing above ~4.5 kHz (Jose: no high-pitched sounds)
    m = int(0.9 * SR); k = np.arange(m) / SR
    boom = np.sin(2 * np.pi * (42 + 90 * np.exp(-k * 18)) * k) * np.exp(-k / 0.28)
    rng = np.random.default_rng(3); nz = rng.standard_normal(m)
    nz = np.convolve(nz, np.ones(6) / 6, "same") * np.exp(-k / 0.05) * 0.5
    return np.tanh((boom * 1.4 + nz) * np.minimum(k / 0.002, 1) * 1.3) * 0.95


def whoosh(d=0.45):  # low swept noise for the single strong transition
    m = int(d * SR); k = np.arange(m) / SR
    rng = np.random.default_rng(9); nz = rng.standard_normal(m); out = np.zeros(m)
    for a in range(0, m, 240):
        w = int(3 + 30 * (1 - a / m)); out[a:a + 240] = np.convolve(nz[a:a + 240], np.ones(w) / w, "same")
    return out * np.sin(np.pi * k / d) ** 2 * 1.6


def word_at(L, word, default):
    """Tiempo en que la voz dice `word` (primera aparición en la línea y sus 'keep')."""
    low, WT = _low(L), L.get("_wt", L["wt"])
    w = str(word).lower()
    return WT[low.index(w)] if w in low else default


def counter(j, el, a, b, t, dur=0.6, fmt="es"):
    j(f'(function(){{const o={{v:{a}}};tl.to(o,{{v:{b},duration:{dur},ease:"power2.out",immediateRender:false,'
      f'onUpdate:()=>{{document.getElementById("{el}").textContent=Math.round(o.v).toLocaleString("de-DE")}}}},{t:.3f});}})();')


def build(kind, sid, L, d, X):
    j, place, pluck, thump, pose, e = X["j"], X["place"], X["pluck"], X["thump"], X["pose"], X["e"]
    ACC, GOOD, MAL = X["ACC"], X["GOOD"], X["MAL"]
    st, en, i0 = L["start"], L["end"], X["i"] == 0

    if kind == "score":   # 85 fichas escaneadas + la nota del caso (todo legible en el frame 0)
        n, s, pick = d.get("count", 85), d.get("score", 17), d.get("pick", 43)
        dots = "".join(f'<i id="{sid}d{k}"></i>' for k in range(n))
        h = (f'<div id="{sid}" class="ts scx"><div class="sxl">{e(d.get("top", "UNO A UNO"))}</div><div class="sxd">{dots}</div>'
             f'<div class="sxn"><b style="color:{MAL}">{s}</b><span>/100</span></div>'
             f'<div class="sxr"><div class="sxt">{e(d.get("label", "NOTA DE ESTE NEGOCIO"))}</div>'
             f'<div class="sxb"><i id="{sid}bar" style="background:{MAL}"></i></div></div>'
             f'<div class="sxs" id="{sid}st">{e(d.get("stamp", "SUSPENSO"))}</div></div>')
        t0 = 0 if i0 else st
        for k in range(n):   # scan wave: every ficha lights up once, fast
            tk = t0 + 0.02 + k * 0.0075
            j(f'tl.fromTo("#{sid}d{k}",{{backgroundColor:"#2a2b31"}},{{backgroundColor:"#ffffff",duration:0.06,immediateRender:false}},{tk:.3f});')
            j(f'tl.to("#{sid}d{k}",{{backgroundColor:"#4a4b55",duration:0.2}},{tk + 0.12:.3f});')
        tp = t0 + 0.02 + n * 0.0075 + 0.15
        j(f'tl.to("#{sid}d{pick}",{{backgroundColor:"{MAL}",scale:1.9,zIndex:3,duration:0.18,ease:"back.out(3)"}},{tp:.3f});')
        j(f'tl.to("#{sid}d{pick}",{{boxShadow:"0 0 0 10px {MAL}66",duration:0.3,yoyo:true,repeat:5}},{tp + 0.2:.3f});')
        j(f'tl.fromTo("#{sid}bar",{{width:"0%"}},{{width:"{s}%",duration:0.5,ease:"power2.out",immediateRender:false}},{t0 + 0.1:.3f});')
        if i0 and d.get("slam", True):   # option A (8-dic): full-screen stamp + flash + shake + low impact, then punch-in on the red ficha
            ts = 0.3
            X["outer"].append(f'<div id="bigslam">{e(d.get("stamp", "SUSPENSO"))}</div><div id="slamfl"></div>')
            j(f'tl.fromTo("#bigslam",{{opacity:0,scale:2.6,rotation:-4}},{{opacity:1,scale:1,rotation:-12,duration:0.13,ease:"power4.in",immediateRender:false}},{ts - 0.13:.3f});')
            j(f'tl.fromTo("#slamfl",{{opacity:0}},{{opacity:0.85,duration:0.03,yoyo:true,repeat:1,immediateRender:false}},{ts:.3f});')
            j(f'tl.fromTo("#root",{{x:0,y:0}},{{x:14,y:10,duration:0.035,yoyo:true,repeat:5,ease:"none",immediateRender:false}},{ts:.3f});')
            j(f'tl.fromTo("#wG",{{rotation:0}},{{rotation:-7,duration:0.08,yoyo:true,repeat:3,ease:"power2.out",immediateRender:false}},{ts + 0.02:.3f});')
            pose("G", "sorpresa", ts + 0.01, 0.1)
            place(impact(), ts, 1.0)
            # the stamp shrinks onto the panel and the camera punches into the red ficha
            j('tl.to("#bigslam",{x:193,y:187,scale:0.45,duration:0.28,ease:"power3.in"},1.1);')
            j('tl.set("#bigslam",{opacity:0},1.38);')
            j(f'tl.fromTo("#{sid}st",{{opacity:0,scale:1.25,rotation:-12}},{{opacity:1,scale:1,rotation:-12,duration:0.2,ease:"back.out(3)",immediateRender:false}},1.38);')
            place(thump(), 1.38, 0.55)
            pose("G", "señalar", 1.45, 0.2)
            j(f'tl.fromTo("#{sid}",{{scale:1}},{{scale:1.3,transformOrigin:"557px 215px",duration:0.3,ease:"expo.out",immediateRender:false}},1.45);')
            j(f'tl.to("#{sid}",{{scale:1,duration:0.35,ease:"power3.inOut"}},2.25);')
            place(whoosh(), 1.38, 0.7)
        else:
            j(f'tl.fromTo("#{sid}st",{{opacity:0,scale:2.4,rotation:-4}},{{opacity:1,scale:1,rotation:-12,duration:0.16,ease:"power4.in",immediateRender:false}},{t0 + 0.35:.3f});')
            j(f'tl.fromTo("#top",{{x:0}},{{x:10,duration:0.04,yoyo:true,repeat:3,ease:"none"}},{t0 + 0.51:.3f});')
            place(thump(), t0 + 0.51, 0.8)
        return h

    if kind == "grid27":   # 3 búsquedas x cuadrícula 3x3 = 27 puntos; luego la vista del competidor
        ours = d.get("ours", {"4": 4})          # {"índice": puesto} donde sale el negocio (0-26)
        comp = d.get("comp", [0, 13, 22])       # índices donde el competidor sale 1º (ilustrativo)
        grids = ""
        for g in range(3):
            cells = ""
            for c in range(9):
                k = g * 9 + c; r = ours.get(str(k))
                cells += (f'<div class="g7c" id="{sid}c{k}" style="background:{ORA if r else "#3a2a2d"};color:{"#141518" if r else MAL}">'
                          f'{r if r else "✕"}</div>')
                if k in comp:
                    cells += f'<div class="g7c g7w" id="{sid}w{k}" style="left:{(c % 3) * 92}px;top:{(c // 3) * 92}px">1º</div>'
            grids += f'<div class="g7g"><div class="g7h">BÚSQUEDA {g + 1}</div><div class="g7b">{cells}</div></div>'
        h = (f'<div id="{sid}" class="ts g7"><div class="g7tabs"><span id="{sid}ta" class="on">ESTE NEGOCIO</span><span id="{sid}tb">SU COMPETIDOR</span></div>'
             f'<div class="g7row">{grids}</div>'
             f'<div class="g7n" id="{sid}na"><small>EN EL TOP 3 DE MAPS</small><b style="color:{MAL}">0 <i>de</i> 27</b><em>Sale en 1 punto, el 4º</em></div>'
             f'<div class="g7n" id="{sid}nb" style="opacity:0"><small>SU COMPETIDOR</small><b style="color:{GOOD}">1º <i>en</i> 3</b><em>puntos de 27</em></div></div>')
        for k in range(27):
            tk = st + 0.1 + k * 0.035
            j(f'tl.fromTo("#{sid}c{k}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:"back.out(2.5)",immediateRender:false}},{tk:.3f});')
            if k % 4 == 0: place(pluck((330, 392, 440)[k % 3]), tk, 0.1)
        tn = word_at(L, d.get("key_ours", "27"), st + 1.2)
        j(f'tl.fromTo("#{sid}na",{{scale:1.4,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:"back.out(2.4)",immediateRender:false}},{tn - 0.1:.3f});')
        place(thump(), tn, 0.6)
        tc = word_at(L, d.get("key_comp", "competidor"), en - 1.6)
        j(f'tl.to("#{sid}ta",{{backgroundColor:"#ffffff00",color:"#888",duration:0.15}},{tc:.3f});')
        j(f'tl.to("#{sid}tb",{{backgroundColor:"{GOOD}",color:"#fff",duration:0.15}},{tc:.3f});')
        j(f'tl.to("#{sid} .g7c:not(.g7w)",{{opacity:0.18,duration:0.2}},{tc:.3f});')
        for n_, k in enumerate(comp):
            j(f'tl.fromTo("#{sid}w{k}",{{scale:0,opacity:0,rotation:-20}},{{scale:1,opacity:1,rotation:0,duration:0.25,ease:"back.out(3)",immediateRender:false}},{tc + 0.1 + n_ * 0.12:.3f});')
            place(pluck((523, 587, 659)[n_]), tc + 0.1 + n_ * 0.12, 0.3)
        j(f'tl.to("#{sid}na",{{opacity:0,duration:0.1}},{tc:.3f});')
        j(f'tl.fromTo("#{sid}nb",{{scale:1.4,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:"back.out(2.4)",immediateRender:false}},{tc + 0.05:.3f});')
        return h

    if kind == "gbp":   # ficha de Google anonimizada
        rows = d.get("rows", [["Sitio web", "No tiene", "web"], ["Horario", "No tiene", "horario"], ["Fotos", "2", "fotos"]])
        rr = "".join(f'<div class="gbr" id="{sid}r{k}"><span>{e(r[0])}</span><b id="{sid}v{k}">{e(r[1])}</b></div>' for k, r in enumerate(rows))
        h = (f'<div id="{sid}" class="ts gbp"><div class="gbc"><div class="gbm"><i></i></div>'
             f'<div class="gbn"><span class="blur">████████ ██████</span><small>{e(d.get("cat", "Empresa de reformas · Madrid"))}</small></div>'
             f'<div class="gbs">{e(d.get("rating", "3,0"))} <em>★★★☆☆</em> <small>({e(str(d.get("reviews", 2)))})</small></div>'
             f'{rr}<div class="gbo" id="{sid}o">¿Es el propietario? <u>Reclamar este negocio</u></div></div>'
             f'<div class="gbst" id="{sid}st">SIN RECLAMAR</div>'
             f'<div class="gbch" id="{sid}ch">{e(d.get("chip", "Su competidor: 63 fotos"))}</div></div>')
        j(f'tl.fromTo("#{sid} .gbc",{{y:120,rotation:3}},{{y:0,rotation:0,duration:0.35,ease:"back.out(1.6)",immediateRender:false}},{st - 0.05:.3f});')
        tr = word_at(L, d.get("key_stamp", "reclamar"), st + 0.5)
        j(f'tl.fromTo("#{sid}o",{{backgroundColor:"#ffffff00"}},{{backgroundColor:"{MAL}33",duration:0.15,yoyo:true,repeat:3,immediateRender:false}},{tr - 0.2:.3f});')
        j(f'tl.fromTo("#{sid}st",{{opacity:0,scale:2.4,rotation:-4}},{{opacity:1,scale:1,rotation:-11,duration:0.16,ease:"power4.in",immediateRender:false}},{tr:.3f});')
        place(thump(), tr + 0.16, 0.8)
        for k, r in enumerate(rows):
            tk = word_at(L, r[2], st + 1.0 + k * 0.5) if len(r) > 2 else st + 1.0 + k * 0.5
            j(f'tl.fromTo("#{sid}r{k}",{{backgroundColor:"#ffffff00"}},{{backgroundColor:"{MAL}22",duration:0.12,immediateRender:false}},{tk - 0.05:.3f});')
            j(f'tl.fromTo("#{sid}v{k}",{{scale:1,color:"#141518"}},{{scale:1.25,color:"{MAL}",duration:0.15,ease:"back.out(3)",immediateRender:false}},{tk - 0.05:.3f});')
            place(pluck((330, 294, 262)[k % 3]), tk - 0.05, 0.25)
        tch = word_at(L, d.get("key_chip", "63"), en - 1.0)
        j(f'tl.fromTo("#{sid}ch",{{opacity:0,x:300,rotation:6}},{{opacity:1,x:0,rotation:-3,duration:0.3,ease:"back.out(2)",immediateRender:false}},{tch - 0.15:.3f});')
        place(pluck(523), tch, 0.3)
        return h

    if kind == "vsrev":   # reseñas: este negocio frente a su competidor + reseña de 1 estrella sin responder
        a, b = d.get("a", {}), d.get("b", {})
        def col(x, side, c):
            stars = "★" * round(float(str(x.get("rating", "0")).replace(",", "."))) + "☆" * (5 - round(float(str(x.get("rating", "0")).replace(",", "."))))
            return (f'<div class="vrc" id="{sid}{side}" style="border-color:{c}"><div class="vrh" style="background:{c}">{e(x.get("name", ""))}</div>'
                    f'<div class="vrn">{e(x.get("rating", ""))}</div><div class="vrs" style="color:{YEL}">{stars}</div>'
                    f'<div class="vrl"><b>{e(str(x.get("reviews", "")))}</b> reseñas</div><div class="vrx">{e(x.get("note", ""))}</div></div>')
        h = (f'<div id="{sid}" class="ts vr"><div class="vrw">{col(a, "a", MAL)}<div class="vrvs">VS</div>{col(b, "b", GOOD)}</div>'
             f'<div class="vrr" id="{sid}r"><div class="vra"></div><div class="vrt"><em>★☆☆☆☆</em><i></i><i style="width:70%"></i></div>'
             f'<div class="vrst" id="{sid}rs">SIN RESPONDER</div></div></div>')
        ta, tb = word_at(L, d.get("key_a", "3"), st + 0.3), word_at(L, d.get("key_b", "5"), st + 1.4)
        j(f'tl.fromTo("#{sid}a",{{x:-500,rotation:-8}},{{x:0,rotation:0,duration:0.3,ease:"back.out(1.6)",immediateRender:false}},{min(ta, st + 0.2) - 0.15:.3f});')
        j(f'tl.fromTo("#{sid}b",{{x:500,rotation:8}},{{x:0,rotation:0,duration:0.3,ease:"back.out(1.6)",immediateRender:false}},{tb - 0.25:.3f});')
        j(f'tl.fromTo("#{sid}a .vrn",{{scale:1}},{{scale:1.25,duration:0.12,yoyo:true,repeat:1}},{ta:.3f});')
        j(f'tl.fromTo("#{sid}b .vrn",{{scale:1}},{{scale:1.25,duration:0.12,yoyo:true,repeat:1}},{tb:.3f});')
        place(pluck(262), ta, 0.3); place(pluck(523), tb, 0.35)
        tr = word_at(L, d.get("key_rev", "estrella"), en - 1.6)
        j(f'tl.fromTo("#{sid}r",{{y:500,rotation:-6}},{{y:0,rotation:-2,duration:0.35,ease:"back.out(1.5)",immediateRender:false}},{tr - 0.25:.3f});')
        j(f'tl.to("#{sid} .vrw",{{opacity:0.25,duration:0.25}},{tr - 0.2:.3f});')
        ts_ = word_at(L, d.get("key_stamp", "responder"), tr + 0.7)
        j(f'tl.fromTo("#{sid}rs",{{opacity:0,scale:2.4,rotation:0}},{{opacity:1,scale:1,rotation:-9,duration:0.16,ease:"power4.in",immediateRender:false}},{ts_ - 0.15:.3f});')
        place(thump(), ts_, 0.7)
        return h

    if kind == "ai4":   # 4 motores x 3 preguntas = 12 respuestas
        names = d.get("names", ["ChatGPT", "Gemini", "AI Overview", "AI Mode"])
        tiles = ""
        for k, nm in enumerate(names):
            dots = "".join(f'<i id="{sid}x{k}_{q}">✕</i>' for q in range(3))
            tiles += f'<div class="a4t" id="{sid}t{k}"><div class="a4n">{e(nm)}</div><div class="a4c">0<small>/3</small></div><div class="a4d">{dots}</div></div>'
        h = (f'<div id="{sid}" class="ts a4"><div class="a4q" id="{sid}q">«{e(d.get("q", "¿Quién me recomiendas en mi zona?"))}»</div>'
             f'<div class="a4g">{tiles}</div><div class="a4tot" id="{sid}tot"><b style="color:{MAL}">0 de 12</b> respuestas le nombran</div></div>')
        j(f'tl.fromTo("#{sid}q",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.5,ease:"steps(20)",immediateRender:false}},{st:.3f});')
        for k in range(len(names)):
            tk = st + 0.25 + k * 0.16
            j(f'tl.fromTo("#{sid}t{k}",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:"back.out(2.2)",immediateRender:false}},{tk:.3f});')
        tz = word_at(L, d.get("key", "0"), en - 1.2)
        for k in range(len(names)):
            for q in range(3):
                tq = tz - 0.9 + (k * 3 + q) * 0.07
                j(f'tl.fromTo("#{sid}x{k}_{q}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.12,ease:"back.out(3)",immediateRender:false}},{tq:.3f});')
            place(pluck((294, 262, 247, 220)[k]), tz - 0.9 + k * 0.21, 0.18)
        j(f'tl.fromTo("#{sid}tot",{{scale:1.5,opacity:0}},{{scale:1,opacity:1,duration:0.2,ease:"back.out(2.4)",immediateRender:false}},{tz - 0.05:.3f});')
        j(f'tl.fromTo("#top",{{x:0}},{{x:10,duration:0.04,yoyo:true,repeat:3,ease:"none"}},{tz + 0.1:.3f});')
        place(thump(), tz + 0.1, 0.7)
        return h

    if kind == "webphone":   # web en el móvil, cargando, con los fallos que aparecen al decirlos
        chips = d.get("chips", [])
        cc = "".join(f'<div class="wpc" id="{sid}k{k}"><span>✕</span>{e(c[0])}</div>' for k, c in enumerate(chips))
        h = (f'<div id="{sid}" class="ts wp"><div class="wpp"><div class="wpu">https://████████.es</div><div class="wps" id="{sid}s">'
             f'<div class="wph"></div><div class="wpt">{e(d.get("title", "REFORMAS INTEGRALES"))}</div><i></i><i style="width:60%"></i><div class="wpb"></div>'
             f'<i></i><i style="width:75%"></i></div><div class="wpl" id="{sid}l"><div class="spin"></div><b id="{sid}lt">0,0 s</b></div></div>'
             f'<div class="wpr">{cc}</div></div>')
        j(f'tl.fromTo("#{sid}s",{{opacity:0.15}},{{opacity:1,duration:0.25,immediateRender:false}},{st + 1.3:.3f});')
        j(f'tl.fromTo("#{sid} .spin",{{rotation:0}},{{rotation:720,duration:1.3,ease:"none",immediateRender:false}},{st:.3f});')
        j(f'(function(){{const o={{v:0}};tl.to(o,{{v:3,duration:1.3,ease:"none",immediateRender:false,onUpdate:()=>{{document.getElementById("{sid}lt").textContent=o.v.toFixed(1).replace(".",",")+" s"}}}},{st:.3f});}})();')
        j(f'tl.to("#{sid}l",{{opacity:0,duration:0.15}},{st + 1.35:.3f});')
        for k, c in enumerate(chips):
            tk = word_at(L, c[1], st + 0.4 + k * 0.7) if len(c) > 1 else st + 0.4 + k * 0.7
            j(f'tl.fromTo("#{sid}k{k}",{{opacity:0,x:260,rotation:8}},{{opacity:1,x:0,rotation:0,duration:0.26,ease:"back.out(2.2)",immediateRender:false}},{tk - 0.15:.3f});')
            place(pluck((392, 330, 262)[k % 3]), tk - 0.05, 0.3)
        return h

    if kind == "bigscreen":   # pantalla de color a todo el panel con letras grandes
        bgc = {"ink": "#0b0b0d", "red": MAL, "green": GOOD, "acc": ACC}.get(d.get("bg", "ink"), d.get("bg"))
        key = d.get("key", -1)
        rows = "".join(f'<div class="bsl{" bsk" if k == key else ""}" id="{sid}l{k}">{e(t_)}</div>' for k, t_ in enumerate(d.get("lines", [])))
        h = f'<div id="{sid}" class="ts bs" style="background:{bgc}">{rows}</div>'
        for k in range(len(d.get("lines", []))):
            j(f'tl.fromTo("#{sid}l{k}",{{y:90,opacity:0,scale:1.3}},{{y:0,opacity:1,scale:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{st + k * 0.11:.3f});')
        j(f'tl.fromTo("#{sid}",{{scale:1.04}},{{scale:1,duration:0.6,ease:"power2.out",immediateRender:false}},{st:.3f});')
        place(thump(), st, 0.6)
        return h

    if kind == "obras":   # mapa con radios de 1 y 3 km, puntos de obra y contadores
        cx, cy, r1, r2 = 640, 470, 118, 354
        rng = np.random.default_rng(11); pts = []
        for k in range(d.get("dots_in", 70)):
            a_, r_ = rng.random() * 6.283, np.sqrt(rng.random()) * (r1 - 10); pts.append((cx + r_ * np.cos(a_), cy + r_ * np.sin(a_), 0))
        for k in range(d.get("dots_out", 190)):
            a_ = rng.random() * 6.283; r_ = np.sqrt(r1 ** 2 + rng.random() * (r2 ** 2 - r1 ** 2)) - 8
            x_, y_ = cx + r_ * np.cos(a_), cy + r_ * np.sin(a_)
            if 20 < x_ < 1000 and 20 < y_ < 840: pts.append((x_, y_, 1))
        dots = "".join(f'<i class="obd o{g}" style="left:{x:.0f}px;top:{y:.0f}px"></i>' for x, y, g in pts)
        cs = d.get("counters", [])
        cbox = "".join(f'<div class="obk" id="{sid}k{k}"><b id="{sid}n{k}">0</b><span>{e(c["label"])}</span></div>' for k, c in enumerate(cs))
        chips = "".join(f'<div class="obch" id="{sid}c{k}">{c[0]}</div>' for k, c in enumerate(d.get("chips", [])))
        h = (f'<div id="{sid}" class="ts ob"><div class="obmap"></div>'
             f'<div class="obr" id="{sid}r2" style="left:{cx - r2}px;top:{cy - r2}px;width:{2 * r2}px;height:{2 * r2}px"><em>3 km</em></div>'
             f'<div class="obr obr1" id="{sid}r1" style="left:{cx - r1}px;top:{cy - r1}px;width:{2 * r1}px;height:{2 * r1}px"><em>1 km</em></div>'
             f'{dots}<div class="obpin" style="left:{cx - 22}px;top:{cy - 56}px"></div>'
             f'<div class="obks">{cbox}</div><div class="obchs">{chips}</div>'
             f'<div class="obsrc">{e(d.get("src", "Datos abiertos del Ayuntamiento de Madrid · hasta oct 2026"))}</div></div>')
        j(f'tl.set("#{sid} .obd",{{scale:0}},{st:.3f});')
        j(f'tl.fromTo("#{sid}r1",{{scale:0}},{{scale:1,duration:0.35,ease:"back.out(1.8)",immediateRender:false}},{st:.3f});')
        j(f'tl.fromTo("#{sid} .o0",{{scale:0}},{{scale:1,duration:0.15,stagger:0.008,ease:"back.out(3)",immediateRender:false}},{st + 0.25:.3f});')
        for k, c in enumerate(cs):
            tk = word_at(L, c.get("key", ""), st + 0.3 + k * 1.2)
            j(f'tl.fromTo("#{sid}k{k}",{{opacity:0,x:-200}},{{opacity:1,x:0,duration:0.25,ease:"back.out(2)",immediateRender:false}},{tk - 0.2:.3f});')
            counter(j, f"{sid}n{k}", 0, c["value"], tk - 0.1, 0.7)
            place(thump(), tk - 0.1, 0.45)
            for q in range(5): place(pluck((523, 587, 659, 698, 784)[q]), tk - 0.05 + q * 0.12, 0.1)
            if c.get("ring") == 2:
                j(f'tl.fromTo("#{sid}r2",{{scale:0}},{{scale:1,duration:0.45,ease:"expo.out",immediateRender:false}},{tk - 0.2:.3f});')
                j(f'tl.fromTo("#{sid} .o1",{{scale:0}},{{scale:1,duration:0.12,stagger:0.004,ease:"back.out(3)",immediateRender:false}},{tk - 0.1:.3f});')
                j(f'tl.to("#{sid}k{k - 1}",{{opacity:0.45,scale:0.9,transformOrigin:"0% 50%",duration:0.2}},{tk - 0.2:.3f});' if k else "")
        for k, c in enumerate(d.get("chips", [])):
            tk = word_at(L, c[1], en - 1.4 + k * 0.5)
            j(f'tl.fromTo("#{sid}c{k}",{{opacity:0,y:120,scale:0.7}},{{opacity:1,y:0,scale:1,duration:0.28,ease:"back.out(2)",immediateRender:false}},{tk - 0.15:.3f});')
            place(pluck(659), tk, 0.3)
        j(f'tl.fromTo("#{sid} .obpin",{{y:-200,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"bounce.out",immediateRender:false}},{st:.3f});')
        return h

    if kind == "offer":   # todo lo que trae el informe, cada chip cuando la voz lo nombra
        items = d.get("items", [])
        cc = "".join(f'<div class="ofc" id="{sid}k{k}"><span>✓</span>{e(it[0])}</div>' for k, it in enumerate(items))
        h = (f'<div id="{sid}" class="ts of"><div class="oft">{e(d.get("title", "TU INFORME"))}</div><div class="ofg">{cc}</div></div>')
        for k, it in enumerate(items):
            tk = word_at(L, it[1], st + 0.2 + k * 0.35) if len(it) > 1 else st + 0.2 + k * 0.35
            j(f'tl.fromTo("#{sid}k{k}",{{opacity:0,scale:0.3,rotation:(k%2?6:-6)}},{{opacity:1,scale:1,rotation:0,duration:0.24,ease:"back.out(2.6)",immediateRender:false}},{tk - 0.12:.3f});'.replace("(k%2?6:-6)", str(6 if k % 2 else -6)))
            place(pluck((392, 440, 494, 523, 587, 659, 698, 784)[k % 8]), tk - 0.05, 0.26)
        return h

    return None


CSS = """
.scx{justify-content:flex-start;padding:34px 30px}
.sxl{font:700 30px "BRC Mono";color:#888;letter-spacing:.12em;align-self:flex-start;margin:0 0 18px 10px}
.sxd{display:grid;grid-template-columns:repeat(17,46px);gap:10px}
.sxd i{width:46px;height:46px;border-radius:10px;background:#2a2b31;position:relative}
.sxn{position:absolute;left:46px;bottom:40px;font:400 330px/0.8 "BRC Display"} .sxn span{font-size:120px;color:#777}
.sxr{position:absolute;left:520px;right:46px;bottom:96px} .sxt{font:700 40px/1.1 "BRC Inter";color:#fff;margin-bottom:20px}
.sxb{height:34px;border-radius:17px;background:#2a2b31;overflow:hidden} .sxb i{display:block;height:100%;width:0}
#bigslam{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:400px;z-index:64;font:400 190px/1 "BRC Display";color:#E5484D;border:22px solid #E5484D;border-radius:40px;padding:6px 44px;background:#141518;opacity:0;box-shadow:0 20px 0 #0008}
#slamfl{position:absolute;inset:0;background:#fff;opacity:0;z-index:69;pointer-events:none}
.sxs{position:absolute;right:40px;top:400px;font:400 104px/1 "BRC Display";color:#E5484D;border:10px solid #E5484D;border-radius:22px;padding:4px 26px;opacity:0;background:#141518}
.g7{justify-content:flex-start;padding-top:34px}
.g7tabs{display:flex;gap:10px;background:#22232a;border-radius:20px;padding:8px}
.g7tabs span{font:700 32px "BRC Inter";padding:12px 26px;border-radius:14px;color:#888}
.g7tabs .on{background:#fff;color:#141518}
.g7row{display:flex;gap:56px;margin-top:40px}
.g7h{font:700 26px "BRC Mono";color:#888;letter-spacing:.08em;text-align:center;margin-bottom:14px}
.g7b{position:relative;display:grid;grid-template-columns:repeat(3,80px);gap:12px}
.g7c{width:80px;height:80px;border-radius:50%;display:grid;place-items:center;font:400 46px "BRC Display"}
.g7w{position:absolute;background:#2FBF71;color:#fff;opacity:0;box-shadow:0 0 0 6px #2FBF7155}
.g7n{position:absolute;left:0;right:0;bottom:44px;text-align:center}
.g7n small{display:block;font:700 34px "BRC Mono";color:#aaa;letter-spacing:.1em}
.g7n b{display:block;font:400 170px/1 "BRC Display"} .g7n b i{font-style:normal;font-size:90px;color:#888}
.g7n em{font:700 38px "BRC Inter";color:#ccc;font-style:normal}
.gbp{padding:0}
.gbc{position:absolute;left:70px;right:70px;top:40px;background:#fff;border-radius:34px;color:#202124;overflow:hidden;box-shadow:0 18px 0 #0006}
.gbm{height:120px;background:linear-gradient(135deg,#e8eaed 25%,#dfe3e8 25%,#dfe3e8 50%,#e8eaed 50%,#e8eaed 75%,#dfe3e8 75%);background-size:60px 60px;position:relative}
.gbm i{position:absolute;left:50%;top:26px;width:46px;height:62px;margin-left:-23px;background:#EA4335;border-radius:50% 50% 50% 0;transform:rotate(-45deg)}
.gbn{padding:24px 36px 4px} .blur{font:700 50px "BRC Inter";color:#202124;filter:blur(9px)} .gbn small{display:block;font:700 30px "BRC Inter";color:#70757a;margin-top:6px}
.gbs{padding:4px 36px 18px;font:700 40px "BRC Inter"} .gbs em{font-style:normal;color:#fbbc04} .gbs small{color:#70757a;font-size:32px}
.gbr{display:flex;justify-content:space-between;padding:20px 36px;border-top:2px solid #e8eaed;font:700 38px "BRC Inter"} .gbr span{color:#5f6368} .gbr b{display:inline-block}
.gbo{padding:22px 36px;border-top:2px solid #e8eaed;font:700 34px "BRC Inter";color:#5f6368} .gbo u{color:#1a73e8;text-decoration:none}
.gbst{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:96px;font:400 120px/1 "BRC Display";color:#E5484D;border:12px solid #E5484D;border-radius:24px;padding:4px 30px;background:#fff;opacity:0;z-index:3}
.gbch{position:absolute;right:30px;bottom:26px;font:400 64px/1 "BRC Display";color:#fff;background:#2FBF71;border:6px solid #141518;border-radius:20px;padding:12px 26px;opacity:0;z-index:4}
.vr{padding:40px}
.vrw{display:flex;align-items:center;gap:30px}
.vrc{width:400px;border:8px solid;border-radius:34px;background:#1d1e24;overflow:hidden;text-align:center;padding-bottom:26px}
.vrh{font:700 32px "BRC Inter";color:#fff;padding:14px 0;letter-spacing:.04em}
.vrn{font:400 190px/1 "BRC Display";color:#fff;margin-top:18px} .vrs{font:700 56px "BRC Inter";letter-spacing:4px}
.vrl{font:700 40px "BRC Inter";color:#ddd;margin-top:10px} .vrl b{font-size:54px;color:#fff} .vrx{font:700 32px "BRC Inter";color:#999;margin-top:8px}
.vrvs{font:400 80px "BRC Display";color:#FFD23F}
.vrr{position:absolute;left:90px;right:90px;bottom:120px;background:#fff;border-radius:30px;padding:30px;display:flex;gap:24px;align-items:center;opacity:1;transform:translateY(900px)}
.vra{width:96px;height:96px;border-radius:50%;background:#bbb;flex:none}
.vrt{flex:1} .vrt em{font:700 50px "BRC Inter";color:#fbbc04;font-style:normal;letter-spacing:4px} .vrt i{display:block;height:22px;border-radius:11px;background:#ddd;margin-top:14px}
.vrst{position:absolute;right:-30px;top:-70px;font:400 84px/1 "BRC Display";color:#fff;background:#E5484D;border:8px solid #141518;border-radius:20px;padding:8px 24px;opacity:0}
.a4{justify-content:flex-start;padding-top:36px}
.a4q{font:700 38px "BRC Mono";color:#fff;background:#22232a;border-radius:20px;padding:16px 26px}
.a4g{display:grid;grid-template-columns:repeat(2,430px);gap:24px;margin-top:30px}
.a4t{background:#1d1e24;border:4px solid #33343c;border-radius:28px;padding:20px 26px;display:grid;grid-template-columns:1fr auto;align-items:center}
.a4n{font:700 40px "BRC Inter";color:#fff} .a4c{font:400 90px/1 "BRC Display";color:#E5484D} .a4c small{font-size:48px;color:#777}
.a4d{grid-column:1/3;display:flex;gap:14px;margin-top:8px} .a4d i{width:56px;height:56px;border-radius:50%;background:#E5484D;color:#fff;display:grid;place-items:center;font:700 34px "BRC Inter";font-style:normal;opacity:0}
.a4tot{position:absolute;left:0;right:0;bottom:40px;text-align:center;font:700 46px "BRC Inter";color:#ddd;opacity:0} .a4tot b{font:400 110px/1 "BRC Display";display:block}
.wp{flex-direction:row;justify-content:flex-start;padding:0 40px;gap:40px}
.wpp{position:relative;width:360px;height:720px;border-radius:52px;border:12px solid #2a2b31;background:#fff;overflow:hidden;flex:none}
.wpu{font:700 22px "BRC Mono";color:#555;background:#eee;padding:16px 18px}
.wps{padding:18px} .wph{height:60px;border-radius:10px;background:#d9dbe0;margin-bottom:22px}
.wpt{font:400 50px/1.02 "BRC Display";color:#141518;margin-bottom:18px}
.wps i{display:block;height:20px;border-radius:10px;background:#e3e5ea;margin:12px 0}
.wpb{height:70px;border-radius:18px;background:#7C5CFF55;margin:22px 0}
.wpl{position:absolute;inset:60px 0 0;background:#fffffff2;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px}
.spin{width:110px;height:110px;border-radius:50%;border:14px solid #e3e5ea;border-top-color:#E5484D}
.wpl b{font:400 90px/1 "BRC Display";color:#E5484D}
.wpr{display:flex;flex-direction:column;gap:30px;flex:1}
.wpc{display:flex;align-items:center;gap:22px;background:#fff;color:#141518;border-radius:26px;padding:24px 26px;font:400 58px/1 "BRC Display";opacity:0;border:6px solid #E5484D}
.wpc span{width:66px;height:66px;flex:none;border-radius:50%;background:#E5484D;color:#fff;display:grid;place-items:center;font:700 40px "BRC Inter"}
.bs{gap:6px}
.bsl{font:400 150px/0.98 "BRC Display";color:#fff;text-transform:uppercase;text-align:center}
.bsk{font:400 176px/0.95 "BRC Serif It";color:#FFD23F;text-transform:none}
.ob{padding:0}
.obmap{position:absolute;inset:0;background-color:#17181d;background-image:linear-gradient(28deg,transparent 47%,#2b2d35 47%,#2b2d35 53%,transparent 53%),linear-gradient(118deg,transparent 48%,#26282f 48%,#26282f 52%,transparent 52%),linear-gradient(#20222a 2px,transparent 2px),linear-gradient(90deg,#20222a 2px,transparent 2px);background-size:420px 380px,360px 300px,70px 70px,70px 70px}
.obr{position:absolute;border-radius:50%;border:6px dashed #FFD23F;background:#FFD23F10} .obr1{border-style:solid;border-color:#7C5CFF;background:#7C5CFF22}
.obr em{position:absolute;right:8%;top:6%;font:400 40px "BRC Display";color:#FFD23F;font-style:normal} .obr1 em{color:#b9a8ff;right:-10px;top:-14px}
.obd{position:absolute;width:14px;height:14px;margin:-7px;border-radius:50%;background:#FF8A3D;box-shadow:0 0 8px #FF8A3D}
.obd.o0{background:#fff;box-shadow:0 0 10px #7C5CFF}
.obpin{position:absolute;width:44px;height:58px;background:#E5484D;border:5px solid #fff;border-radius:50% 50% 50% 0;transform-origin:50% 100%;rotate:-45deg}
.obks{position:absolute;left:24px;top:24px;display:flex;flex-direction:column;gap:12px}
.obk{background:#0b0b0df0;border:4px solid #7C5CFF;border-radius:24px;padding:12px 24px;opacity:0}
.obk b{display:block;font:400 120px/1 "BRC Display";color:#fff} .obk span{display:block;font:700 30px/1.15 "BRC Inter";color:#ccc;max-width:330px}
.obchs{position:absolute;left:24px;right:24px;bottom:56px;display:flex;flex-direction:column;align-items:flex-end;gap:14px}
.obch{background:#2FBF71;color:#fff;border:6px solid #141518;border-radius:22px;padding:12px 24px;font:400 52px/1 "BRC Display";opacity:0}
.obsrc{position:absolute;left:24px;bottom:14px;font:700 22px "BRC Inter";color:#888}
.of{justify-content:flex-start;padding-top:40px}
.oft{font:400 96px/1 "BRC Display";color:#FFD23F;margin-bottom:30px}
.ofg{display:grid;grid-template-columns:repeat(2,450px);gap:20px}
.ofc{display:flex;align-items:center;gap:18px;background:#fff;color:#141518;border-radius:22px;padding:18px 20px;font:700 40px/1.05 "BRC Inter";opacity:0}
.ofc span{width:54px;height:54px;flex:none;border-radius:14px;background:#2FBF71;color:#fff;display:grid;place-items:center;font:700 36px "BRC Inter"}
"""
