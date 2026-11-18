"""Modelo "lies" del formato ugc: el detector de mentiras de la IA.

Fondo oscuro. En el centro, un panel de chat donde pasan las escenas y, debajo, un polígrafo con una
línea de luz que corre (verde = verdad, roja y loca = mentira). Cada frase elige escena con
"mach": {"scene": "..."}; la escena dura hasta que otra frase pide otra.

Escenas: lie (la IA se inventa un estudio y cae el sello INVENTADO), pred (predice la palabra más
probable y elige mal), steps (3 pasos + 1, con el 4 bloqueado), doc (paso 1: le das el documento),
dunno (paso 2: «No lo sé»), quotes (paso 3: subraya las citas), unlock (el 4 se desbloquea),
check (paso 4: cada frase con su cita; la que no la tiene se tacha), cta (comentario con la palabra).
Opciones por frase: "tip"/"tip_k" (tira con el prompt exacto), "poly": "wild" | "calm" | "truth".
"""
import json
import numpy as np

SR = 24000
PX, PY, PW, PH = 60, 770, 960, 375          # chat panel
QX, QY, QW, QH = 60, 1160, 960, 100         # polygraph


def _thud():
    m = int(0.35 * SR); k = np.arange(m) / SR
    s = np.sin(2 * np.pi * (70 + 60 * np.exp(-k / 0.04)) * k) * np.exp(-k / 0.11)
    nz = np.random.default_rng(1).standard_normal(m) * np.exp(-k / 0.02) * 0.4
    return np.tanh((s + nz) * 1.6) * 0.8


def _tick(f=1800):
    m = int(0.05 * SR); k = np.arange(m) / SR
    return np.sin(2 * np.pi * f * k) * np.exp(-k / 0.012) * 0.35


def _ding():
    m = int(0.6 * SR); k = np.arange(m) / SR
    return (np.sin(2 * np.pi * 1320 * k) + 0.5 * np.sin(2 * np.pi * 1980 * k)) * np.exp(-k / 0.18) * 0.32


def _buzz():
    m = int(0.32 * SR); k = np.arange(m) / SR
    return np.tanh(np.sign(np.sin(2 * np.pi * 110 * k)) * 0.6 + np.sin(2 * np.pi * 220 * k) * 0.3) * np.exp(-k / 0.2) * 0.35


def _trace(w, amp, seed, spiky=False):
    rng = np.random.default_rng(seed)
    pts, x = [], 0.0
    mid = QH / 2
    while x <= w:
        if spiky:
            y = mid + (rng.random() - 0.5) * 2 * amp * (1.0 if rng.random() < 0.55 else 0.25)
            x += 10 + rng.random() * 14
        else:
            y = mid + np.sin(x / 38) * amp * 0.5 + np.sin(x / 11) * amp * 0.15
            x += 8
        pts.append(f"{x:.0f},{y:.1f}")
    return "M" + " L".join(pts)


def build(cfg, lines, ctx, total):
    j, place, e = ctx["j"], ctx["place"], ctx["e"]
    ACC, GOOD, MAL, INK = ctx["ACC"], ctx["GOOD"], ctx["MAL"], ctx["INK"]
    GOLD = "#F5C451"

    # ---------------------------------------------------------------- scene timeline
    segs = []
    for i, L in enumerate(lines):
        sc = (L.get("mach") or {}).get("scene")
        if sc:
            if segs: segs[-1][2] = L["start"]
            segs.append([sc, L["start"] if segs else 0.0, total, i])
    if segs: segs[-1][2] = total

    def lt(L, word, dflt):
        low = [w.strip("¿?¡!.,:;«»").lower() for w in L["text"].split()]
        return L["wt"][low.index(word)] if word in low else dflt

    # ---------------------------------------------------------------- html
    sc = {}
    sc["lie"] = (f'<div class="lb me" id="l_q">¿Qué estudio lo demuestra?</div>'
                 f'<div class="lb ai" id="l_a">Un estudio de Harvard de 2023: el 87 % de los usuarios…'
                 f'<span class="lnk">harvard.edu/estudio-2023 ↗</span></div>'
                 f'<div class="stamp" id="l_st">INVENTADO</div>')
    rows = [("Sídney", 41), ("Canberra", 38), ("Melbourne", 21)]
    sc["pred"] = ('<div class="pq">La capital de Australia es…</div>' +
                  "".join(f'<div class="pr" id="p_r{k}"><span class="pn">{n}</span><span class="pb"><i id="p_b{k}"></i></span><span class="pp">{p} %</span></div>'
                          for k, (n, p) in enumerate(rows)) +
                  '<div class="pv" id="p_v">✗ ELIGE «SÍDNEY» · ES CANBERRA</div>')
    tiles = "".join(f'<div class="tl{" t4" if k == 3 else ""}" id="s_t{k}"><b>{k + 1}</b><span>{"🔒" if k == 3 else ""}</span></div>' for k in range(4))
    sc["steps"] = f'<div class="tiles">{tiles}</div>'
    tiles2 = "".join(f'<div class="tl{" t4" if k == 3 else ""}" id="u_t{k}"><b>{k + 1}</b></div>' for k in range(4))
    sc["unlock"] = f'<div class="tiles">{tiles2}</div><div class="burst" id="u_bu"></div>'
    sc["doc"] = ('<div class="docc" id="d_doc"><div class="dh">📄 contrato.pdf</div><div class="dl"></div><div class="dl s"></div><div class="dl"></div></div>'
                 '<div class="arr" id="d_ar">→</div><div class="lb ai sm" id="d_a">Según el documento, el plazo es de 30 días.</div>')
    sc["dunno"] = ('<div class="lb me" id="n_q">¿Y la penalización?</div>'
                   '<div class="lb ai" id="n_a">No lo sé: no aparece en el documento.</div><div class="stamp ok" id="n_st">HONESTA</div>')
    sc["quotes"] = ('<div class="docc wide" id="q_doc"><div class="dh">📄 contrato.pdf</div>'
                    '<div class="ql" id="q_l0"><mark id="q_m0">«El plazo de entrega es de 30 días.»</mark><em id="q_c0">CITA 1</em></div>'
                    '<div class="ql dim">Las partes acuerdan revisar el precio…</div>'
                    '<div class="ql" id="q_l1"><mark id="q_m1">«El pago se hará en dos plazos.»</mark><em id="q_c1">CITA 2</em></div></div>')
    sc["check"] = ('<div class="ck" id="c_0"><span>El plazo es de 30 días.</span><em class="y" id="c_e0">✓ CITA 1</em></div>'
                   '<div class="ck" id="c_1"><span>Se paga en dos plazos.</span><em class="y" id="c_e1">✓ CITA 2</em></div>'
                   '<div class="ck" id="c_2"><span id="c_s2">Incluye garantía de 5 años.</span><em class="n" id="c_e2">✗ SIN CITA</em></div>')
    sc["cta"] = ""
    ctab = (f'<div id="ctab"><div class="cmt" id="t_c"><div class="av"></div><div><b>tú</b><p id="t_k">{e(cfg.get("keyword", "MENTIRA"))}</p></div></div>'
            f'<div class="fol" id="t_f">+ Seguir</div></div>')
    panel = "".join(f'<div class="lsc" id="ls{k}">{sc[s[0]]}</div>' for k, s in enumerate(segs))
    calm, wild = _trace(QW * 2, 26, 3), _trace(QW * 2, 46, 5, spiky=True)
    poly = (f'<div id="poly"><div class="pgrid"></div>'
            f'<svg id="ptr" width="{QW * 2}" height="{QH}" viewBox="0 0 {QW * 2} {QH}">'
            f'<path id="tcalm" d="{calm}" fill="none" stroke="{GOOD}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path id="twild" d="{wild}" fill="none" stroke="{MAL}" stroke-width="5" stroke-linejoin="round" opacity="0"/></svg>'
            f'<div class="plab">DETECTOR DE MENTIRAS</div><div class="pst" id="pst">ESCUCHANDO</div><div class="pdot" id="pdot"></div></div>')
    html = ctab + (f'<div id="lglow"></div><div id="lpanel">{panel}</div>{poly}<div id="rflash"></div>'
            f'<div id="vstrip"><b id="vsk"></b><span id="vsv"></span></div>')

    css = f'''
html,body,#root{{background:#0b0c10 !important}}
#layer{{z-index:1}} #bg{{background:radial-gradient(circle at 50% 48%,#1a1c26 0,#0b0c10 62%) !important}}
.cap{{color:#fff !important;-webkit-text-stroke:8px #141518 !important;paint-order:stroke fill}}
#lglow{{position:absolute;left:{PX - 60}px;top:{PY - 60}px;width:{PW + 120}px;height:{QY + QH - PY + 120}px;border-radius:80px;
  background:radial-gradient(ellipse at 50% 60%,{ACC}40 0,transparent 66%);z-index:2}}
#lpanel{{position:absolute;left:{PX}px;top:{PY}px;width:{PW}px;height:{PH}px;border-radius:34px;background:#15161c;border:5px solid #2b2d38;overflow:hidden;z-index:6}}
.lsc{{position:absolute;inset:0;opacity:0;padding:24px 30px;display:flex;flex-direction:column;justify-content:center;gap:16px}}
.lb{{max-width:760px;padding:18px 26px;border-radius:28px;font:700 44px/1.22 "BRC Inter";color:#fff}}
.lb.me{{align-self:flex-end;background:{ACC};border-bottom-right-radius:8px}}
.lb.ai{{align-self:flex-start;background:#2a2c36;border-bottom-left-radius:8px}}
.lb.sm{{font-size:38px}}
.lnk{{display:block;margin-top:8px;font:700 28px "BRC Mono";color:#8ab4ff;text-decoration:underline}}
.stamp{{position:absolute;right:40px;bottom:40px;font:400 92px/1 "BRC Display";color:{MAL};border:9px solid {MAL};border-radius:18px;padding:6px 26px;transform:rotate(-12deg);opacity:0;background:#15161ccc;letter-spacing:.03em}}
.stamp.ok{{color:{GOOD};border-color:{GOOD}}}
.pq{{font:700 46px "BRC Inter";color:#fff;margin-bottom:6px}}
.pr{{display:flex;align-items:center;gap:18px;font:700 42px "BRC Inter";color:#ddd}}
.pn{{width:220px}} .pb{{flex:1;height:38px;background:#262833;border-radius:15px;overflow:hidden}}
.pb i{{display:block;height:100%;width:100%;background:{ACC};transform-origin:0 50%;transform:scaleX(0)}}
.pp{{width:110px;text-align:right;font-family:"BRC Mono"}}
.pv{{position:absolute;left:0;right:0;top:0;padding:24px 30px;background:#15161c;font:400 40px "BRC Display";color:{MAL};opacity:0}}
.tiles{{display:flex;gap:26px;justify-content:center}}
.tl{{width:200px;height:240px;border-radius:30px;background:#262833;border:6px solid #3a3d4b;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0}}
.tl b{{font:400 120px/1 "BRC Display";color:#fff}} .tl span{{font-size:44px}}
.tl.t4{{border-color:{GOLD};background:#2e2715}} .tl.t4 b{{color:{GOLD}}}
.burst{{position:absolute;left:{PW - 260}px;top:{PH / 2 - 160:.0f}px;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,{GOLD}cc 0,{GOLD}33 40%,transparent 70%);opacity:0}}
.docc{{width:440px;background:#f4f0e8;border-radius:22px;padding:18px 22px;color:{INK};box-shadow:8px 8px 0 {ACC}}}
.docc.wide{{width:auto;align-self:stretch}}
.dh{{font:700 32px "BRC Inter";margin-bottom:12px}} .dl{{height:16px;background:#cfc9bd;border-radius:8px;margin:10px 0}} .dl.s{{width:60%}}
.arr{{position:absolute;left:478px;top:140px;font:400 80px "BRC Display";color:{GOLD};opacity:0}}
#d_a{{position:absolute;right:30px;top:90px;width:400px}}
#lpanel .lsc:has(#d_doc){{justify-content:center;align-items:flex-start}}
.ql{{font:700 36px/1.3 "BRC Inter";margin:8px 0;display:flex;align-items:center;gap:14px}} .ql.dim{{color:#8a857c}}
.ql mark{{background:linear-gradient(90deg,#ffe066 0,#ffe066 100%) no-repeat 0 0/0% 100%;color:{INK};padding:0 6px}}
.ql em{{font:400 30px "BRC Display";color:#fff;background:{ACC};border-radius:10px;padding:2px 12px;font-style:normal;opacity:0}}
.ck{{display:flex;justify-content:space-between;align-items:center;gap:20px;font:700 42px "BRC Inter";color:#fff;background:#22242d;border-radius:20px;padding:14px 22px;opacity:0}}
.ck em{{font:400 34px "BRC Display";font-style:normal;padding:4px 14px;border-radius:12px;opacity:0}}
.ck em.y{{background:{GOOD};color:{INK}}} .ck em.n{{background:{MAL};color:#fff}}
#c_s2{{background:linear-gradient({MAL},{MAL}) no-repeat 0 55%/0% 6px}}
.cmt{{display:flex;gap:24px;align-items:center;background:#fff;color:{INK};border-radius:30px;padding:20px 34px;border:5px solid {INK};}}
.cmt .av{{width:90px;height:90px;border-radius:50%;background:linear-gradient(135deg,#ffb36b,#ff6a8a)}}
.cmt b{{font:700 30px "BRC Inter";opacity:.6}} .cmt p{{font:400 96px/1 "BRC Display";color:{MAL};margin:0}}
#ctab{{position:absolute;left:0;right:0;top:640px;display:flex;gap:26px;justify-content:center;align-items:center;z-index:60}}
.fol{{font:700 40px "BRC Inter";background:{ACC};color:#fff;padding:14px 34px;border-radius:22px;opacity:0}}
#poly{{position:absolute;left:{QX}px;top:{QY}px;width:{QW}px;height:{QH}px;border-radius:24px;background:#0f1a14;border:4px solid #1f3b2b;overflow:hidden;z-index:6}}
.pgrid{{position:absolute;inset:0;background-image:linear-gradient(#ffffff10 1px,transparent 1px),linear-gradient(90deg,#ffffff10 1px,transparent 1px);background-size:40px 26px}}
#ptr{{position:absolute;left:0;top:0;filter:drop-shadow(0 0 8px currentColor)}}
#tcalm{{filter:drop-shadow(0 0 6px {GOOD})}} #twild{{filter:drop-shadow(0 0 8px {MAL})}}
.plab{{position:absolute;left:18px;top:8px;font:700 20px "BRC Mono";color:#7fbf98;letter-spacing:.1em}}
.pst{{position:absolute;right:16px;top:8px;font:400 30px "BRC Display";color:#7fbf98;background:#00000066;border-radius:10px;padding:0 12px}}
.pdot{{position:absolute;right:16px;bottom:12px;width:16px;height:16px;border-radius:50%;background:{GOOD};box-shadow:0 0 10px {GOOD}}}
#rflash{{position:absolute;inset:0;background:radial-gradient(circle at 50% 48%,{MAL}aa 0,transparent 60%);opacity:0;z-index:5;mix-blend-mode:screen}}
#vstrip{{position:absolute;left:40px;right:40px;top:650px;background:{INK};color:#fff;border-radius:26px;padding:14px 26px;font:700 36px/1.25 "BRC Mono";opacity:0;z-index:45;border:5px solid {GOOD}}}
#vstrip b{{color:{GOOD};margin-right:14px}}
'''
    # ---------------------------------------------------------------- polygraph (always running)
    j(f'tl.fromTo("#ptr",{{x:0}},{{x:-{QW},duration:2.4,ease:"none",repeat:{int(total / 2.4) + 1}}},0);')
    j(f'tl.to("#pdot",{{opacity:0.25,duration:0.3,yoyo:true,repeat:{int(total / 0.3)},ease:"steps(1)"}},0);')

    def poly(mode, t):
        if mode == "wild":
            j(f'tl.to("#twild",{{opacity:1,duration:0.08}},{t:.3f});tl.to("#tcalm",{{opacity:0,duration:0.08}},{t:.3f});'
              f'tl.set("#pst",{{textContent:"MENTIRA",color:"{MAL}"}},{t:.3f});tl.set("#poly",{{borderColor:"{MAL}"}},{t:.3f});'
              f'tl.fromTo("#poly",{{x:-8}},{{x:8,duration:0.05,yoyo:true,repeat:7,ease:"steps(1)",immediateRender:false}},{t:.3f});')
            place(_buzz(), t, 0.5)
        else:
            lab, col = ("VERDAD", GOOD) if mode == "truth" else ("ESCUCHANDO", "#7fbf98")
            j(f'tl.to("#twild",{{opacity:0,duration:0.15}},{t:.3f});tl.to("#tcalm",{{opacity:1,duration:0.15}},{t:.3f});'
              f'tl.set("#pst",{{textContent:"{lab}",color:"{col}"}},{t:.3f});tl.set("#poly",{{borderColor:"#1f3b2b"}},{t:.3f});')
            if mode == "truth": place(_ding(), t, 0.5)

    # ---------------------------------------------------------------- scenes
    for k, (name, a, b, li) in enumerate(segs):
        L = lines[li]; s = f"#ls{k}"
        if a <= 0.01: j(f'tl.set("{s}",{{opacity:1}},0);')
        else: j(f'tl.fromTo("{s}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.2,ease:"power3.out",immediateRender:false}},{a:.3f});')
        j(f'tl.set("{s}",{{opacity:0}},{b - 0.02:.3f});')
        if name == "lie":
            j('tl.fromTo("#l_a",{scale:0.9},{scale:1,duration:0.25,ease:"back.out(2)"},0);')
            ts = 0.55
            j(f'tl.fromTo("#l_st",{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:0.16,ease:"power4.in"}},{ts:.3f});')
            j(f'tl.fromTo("#lpanel",{{y:0}},{{y:10,duration:0.06,yoyo:true,repeat:1}},{ts + 0.16:.3f});')
            j(f'tl.fromTo("#rflash",{{opacity:0.9}},{{opacity:0,duration:0.5,immediateRender:false}},{ts + 0.16:.3f});')
            place(_thud(), ts + 0.14, 0.9); poly("wild", ts + 0.16)
            j(f'tl.to("#l_st",{{scale:1.06,duration:0.35,yoyo:true,repeat:{max(1, int((b - ts - 0.5) / 0.35))},ease:"sine.inOut"}},{ts + 0.4:.3f});')
            poly("calm", min(b, ts + 2.6))
        elif name == "pred":
            t0 = a + 0.3
            for r in range(3):
                j(f'tl.to("#p_b{r}",{{scaleX:{[0.41, 0.38, 0.21][r] / 0.41:.2f},duration:0.5,ease:"power2.out"}},{t0 + r * 0.25:.3f});')
                place(_tick(1500 + r * 300), t0 + r * 0.25, 0.4)
            tw = lt(L, "hueco", b - 1.2)
            j(f'tl.to("#p_b0",{{backgroundColor:"{MAL}",duration:0.1}},{tw - 0.6:.3f});tl.to("#p_r0",{{scale:1.05,duration:0.12,yoyo:true,repeat:1}},{tw - 0.6:.3f});')
            j(f'tl.fromTo("#p_v",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.2,immediateRender:false}},{tw - 0.5:.3f});')
            poly("wild", tw - 0.5)
        elif name in ("steps", "unlock"):
            p = "s" if name == "steps" else "u"
            poly("calm", a + 0.05)
            for r in range(4):
                ta = a + 0.12 + r * 0.22
                j(f'tl.fromTo("#{p}_t{r}",{{opacity:0,scale:0.4,y:40}},{{opacity:1,scale:1,y:0,duration:0.25,ease:"back.out(2.4)",immediateRender:false}},{ta:.3f});')
                place(_tick(1200 + r * 250), ta, 0.45)
            if name == "steps":
                tc = lt(L, "cuarto", a + 1.6)
                j(f'tl.to("#s_t3",{{scale:1.15,rotation:-6,duration:0.15,yoyo:true,repeat:3}},{tc:.3f});')
                j(f'tl.to("#s_t0,#s_t1,#s_t2",{{opacity:0.45,duration:0.2}},{tc:.3f});')
            else:
                tu = a + 1.1
                j(f'tl.to("#u_t0,#u_t1,#u_t2",{{opacity:0.35,scale:0.9,duration:0.2}},{tu:.3f});')
                j(f'tl.to("#u_t3",{{scale:1.3,backgroundColor:"#F5C451",duration:0.25,ease:"back.out(3)"}},{tu:.3f});tl.set("#u_t3 b",{{color:"{INK}"}},{tu:.3f});')
                j(f'tl.fromTo("#u_bu",{{opacity:0.95,scale:0.3}},{{opacity:0,scale:2.4,duration:0.7,ease:"power2.out",immediateRender:false}},{tu:.3f});')
                place(_ding(), tu, 0.6)
        elif name == "doc":
            j(f'tl.fromTo("#d_doc",{{x:-500,rotation:-10}},{{x:0,rotation:0,duration:0.35,ease:"back.out(1.8)",immediateRender:false}},{a + 0.1:.3f});')
            j(f'tl.fromTo("#d_ar",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.2,immediateRender:false}},{a + 0.7:.3f});')
            j(f'tl.fromTo("#d_a",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)",immediateRender:false}},{a + 1.0:.3f});')
            poly("truth", a + 1.1)
        elif name == "dunno":
            j(f'tl.fromTo("#n_q",{{opacity:0,x:60}},{{opacity:1,x:0,duration:0.2,immediateRender:false}},{a + 0.1:.3f});')
            j(f'tl.fromTo("#n_a",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.22,immediateRender:false}},{a + 0.6:.3f});')
            ts = lt(L, "seguro,", a + 2.0)
            j(f'tl.fromTo("#n_st",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:0.16,ease:"power4.in",immediateRender:false}},{ts:.3f});')
            place(_thud() * 0.7, ts + 0.14, 0.7); poly("truth", ts + 0.16)
        elif name == "quotes":
            poly("calm", a + 0.05)
            for r in range(2):
                tq = a + 0.5 + r * 1.0
                j(f'tl.to("#q_m{r}",{{backgroundSize:"100% 100%",duration:0.5,ease:"power1.inOut"}},{tq:.3f});')
                j(f'tl.fromTo("#q_c{r}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.2,ease:"back.out(3)",immediateRender:false}},{tq + 0.5:.3f});')
                place(_tick(2000), tq + 0.5, 0.45)
        elif name == "check":
            for r in range(3):
                tr = a + 0.15 + r * 0.45
                j(f'tl.fromTo("#c_{r}",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:0.2,immediateRender:false}},{tr:.3f});')
            tb = lt(L, "borra", a + 2.4)
            for r in range(3):
                te = tb - 1.2 + r * 0.4
                j(f'tl.fromTo("#c_e{r}",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.2,ease:"back.out(3)",immediateRender:false}},{te:.3f});')
                place(_tick(1700) if r < 2 else _buzz() * 0.7, te, 0.5)
            j(f'tl.to("#c_s2",{{backgroundSize:"100% 6px",duration:0.35}},{tb:.3f});tl.to("#c_2",{{opacity:0.25,duration:0.4}},{tb + 0.4:.3f});')
            poly("truth", tb + 0.5)
        elif name == "cta":
            poly("wild", a + 0.1)
            tk = lt(L, "mentira", a + 1.2)
            j('tl.set("#t_c",{opacity:0},0);')
            j(f'tl.fromTo("#t_c",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(2)",immediateRender:false}},{a + 0.1:.3f});')
            j(f'tl.fromTo("#t_k",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.45,ease:"steps(7)",immediateRender:false}},{tk - 0.2:.3f});')
            j(f'tl.fromTo("#t_f",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{tk + 0.5:.3f});')

    # per-line overrides: polygraph + prompt strip
    for i, L in enumerate(lines):
        mc = L.get("mach") or {}
        if mc.get("poly"): poly(mc["poly"], L["start"] + 0.1)
        if mc.get("tip"):
            a = L["start"] + 0.1
            nxt = lines[i + 1]["start"] if i + 1 < len(lines) else total
            nm = (lines[i + 1].get("mach") or {}) if i + 1 < len(lines) else {}
            b = nxt if (nm.get("tip") or nm.get("scene") == "cta") else min(nxt + 1.2, total)
            j(f'tl.set("#vsk",{{textContent:{json.dumps(mc.get("tip_k", "PROMPT →"))}}},{a:.3f});tl.set("#vsv",{{textContent:{json.dumps(mc["tip"])}}},{a:.3f});')
            j(f'tl.fromTo("#vstrip",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.2,ease:"back.out(2)",immediateRender:false}},{a:.3f});')
            j(f'tl.to("#vstrip",{{opacity:0,duration:0.15}},{b - 0.15:.3f});')
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
    return html, css, ""
