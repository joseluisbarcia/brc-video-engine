# Tema "neon" del explainer (4-dic-2026, Jose: anuncio 2 de María con otro lienzo y otras animaciones).
# Referencia visual: Drive → BRC Video → Referencias visuales → -6921031848306704087.mp4 (fondo negro, tarjetas
# oscuras con borde que brilla en verde o rojo, curvas que suben, notificaciones que entran).
# Se carga con exec() desde explainer.py (comparte helpers: fr, to, st_, sfx, j, ic, e, em, gkt, W, GREEN, RED…).
# Solo se usa si el guion lleva "theme": "neon"; sin eso nada cambia.

NG, NR, NY = "#3DF28B", "#FF4D5E", "#FFE27A"      # verde neón, rojo neón, amarillo de palabra clave
NCARD, NLINE = "#14161C", "#262A33"


def _glow(col, a=0.55):
    return f"0 0 0 2px {col}, 0 0 38px {col}{int(a * 255):02x}, 0 24px 60px rgba(0,0,0,.6)"


def V_rank(G):
    """lista de negocios que se reordena: tu tarjeta sube (dir "up") o baja (dir "down") al decir `at`.
    names = otros negocios (anonimizados); start/end = posición de "Tu negocio" (1 = arriba)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    names = v.get("names", ["Negocio ████", "Taller ██████", "Servicios ███", "████ Express"])
    n = len(names) + 1; s0, s1 = v.get("start", 2), v.get("end", 5)
    up = s1 < s0; col = NG if up else NR
    rowh = 150; top0 = 70
    order0 = names[:s0 - 1] + ["__me"] + names[s0 - 1:]
    order1 = [x for x in order0 if x != "__me"]; order1.insert(s1 - 1, "__me")
    out = [f'<div class="nkh"><span class="mono">{e(v.get("query", "cerca de mí · Google Maps"))}</span></div>']
    ta = gkt(G, v.get("at", 0.6))
    for k, nm in enumerate(order0):
        me = nm == "__me"; rid = f"{gid}r{k}"
        stars = "★★★★★" if not me else ("★★★★★" if up else "★★★☆☆")
        out.append(f'<div class="nkr{" me" if me else ""}" id="{rid}" style="top:{top0 + k * rowh}px">'
                   f'<em class="mono" id="{rid}n">{k + 1}</em><div><b>{e("Tu negocio" if me else nm)}</b><span>{stars}</span></div>'
                   f'<i class="nkbar"></i></div>')
        fr(f"#{rid}", B0["t0"] - 0.05 + k * 0.07, {"opacity": 0, "x": 90 if k % 2 else -90}, {"opacity": 1, "x": 0}, 0.32, "power3.out")
        sfx("tick", B0["t0"] + k * 0.07, 1.3)
        k1 = order1.index(nm)
        if k1 != k:
            to(f"#{rid}", ta - 0.05 + (0 if me else 0.05), {"top": top0 + k1 * rowh}, 0.55 if me else 0.45, "power3.inOut")
            j(f'tl.call(()=>{{document.getElementById("{rid}n").textContent="{k1 + 1}";}},null,{ta + 0.3:.3f});')
        if me:
            to(f"#{rid}", ta - 0.05, {"boxShadow": _glow(col), "scale": 1.05}, 0.3, "back.out(2)")
            to(f"#{rid}", ta + 0.6, {"scale": 1}, 0.3)
    sfx("swoosh", ta - 0.05, 0.8); sfx("ding" if up else "thud", ta + 0.5, 0.8)
    if v.get("tag"):
        out.append(f'<div class="ntag" id="{gid}tg" style="background:{col};top:{top0 + (s1 - 1) * rowh - 54}px">{e(v["tag"])}</div>')
        fr(f"#{gid}tg", ta + 0.45, {"opacity": 0, "scale": 0.4, "rotation": -14}, {"opacity": 1, "scale": 1, "rotation": -5}, 0.3, "back.out(2.6)")
    return f'<div class="stage"><div class="nk" style="height:{top0 + n * rowh}px">{"".join(out)}</div></div>'


def V_audit(G):
    """rejilla 2×3 de lo que mira el diagnóstico. mode "fail": cada casilla entra en rojo cuando se dice su palabra;
    mode "fix": entran en rojo y se encienden en verde una a una desde `at`. items = [[texto, icono, palabra?], ...]."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]; fix = v.get("mode", "fail") == "fix"
    items = v.get("items", [["Ficha", "store"], ["Fotos", "spark"], ["Reseñas", "chat"], ["Web", "globe"], ["Horario", "clock"], ["Teléfono", "phone"]])
    out = [f'<div class="nah mono">{e(v.get("title", "DIAGNÓSTICO DE TU FICHA"))}</div>']
    ta = gkt(G, v.get("at", 0.3))
    for k, it in enumerate(items):
        x = 70 + (k % 2) * 480; y = 90 + (k // 2) * 250; tid = f"{gid}t{k}"
        out.append(f'<div class="nat" id="{tid}" style="left:{x}px;top:{y}px">{ic(it[1], 64, "#fff")}<b>{e(it[0])}</b>'
                   f'<em id="{tid}x" style="background:{NR}">{ic("x", 40)}</em><em id="{tid}k" style="background:{NG};opacity:0">{ic("check", 40)}</em></div>')
        tin = gkt(G, it[2]) if (len(it) > 2 and not fix) else B0["t0"] + 0.05 + k * (0.09 if fix else 0.22)
        fr(f"#{tid}", tin - 0.05, {"opacity": 0, "scale": 0.7, "y": 40}, {"opacity": 1, "scale": 1, "y": 0}, 0.28, "back.out(2)")
        to(f"#{tid}", tin + 0.1, {"boxShadow": _glow(NR, 0.4)}, 0.25); sfx("pop", tin, 0.8)
        if fix:
            tf = ta + k * v.get("step", 0.28)
            to(f"#{tid}x", tf, {"opacity": 0, "scale": 0.3}, 0.15)
            fr(f"#{tid}k", tf, {"opacity": 0, "scale": 0.3, "rotation": -40}, {"opacity": 1, "scale": 1, "rotation": 0}, 0.3, "back.out(3)")
            to(f"#{tid}", tf, {"boxShadow": _glow(NG, 0.5)}, 0.3); sfx("ding", tf, 0.55)
    if v.get("score"):   # marcador opcional que sube / baja (sin cifras inventadas: solo barra)
        out.append(f'<div class="nas" id="{gid}s"><span class="mono">VISIBILIDAD</span><div><i id="{gid}sb" style="background:{NG if fix else NR}"></i></div></div>')
        fr(f"#{gid}s", B0["t0"] + 0.2, {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, 0.3)
        a0, a1 = (0.12, 0.92) if fix else (0.7, 0.12)
        fr(f"#{gid}sb", ta if fix else B0["t0"] + 0.4, {"scaleX": a0}, {"scaleX": a1}, (len(items) * v.get("step", 0.28) + 0.3) if fix else 1.4, "power2.inOut")
    return f'<div class="stage">{"".join(out)}</div>'


def V_growth(G):
    """gráfica oscura que sube (sin cifras): línea plana que despega en `at`, punto que brilla y etiquetas ANTES / DESPUÉS."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    ta = gkt(G, v.get("at", 0.4))
    pts = "M 40 520 C 200 515, 300 512, 380 505 S 560 470, 640 380 S 780 120, 880 60"
    out = (f'<div class="ngc" id="{gid}c"><div class="ngh"><span class="mono">{e(v.get("label", "VISIBILIDAD EN GOOGLE MAPS"))}</span>'
           f'<b>{em(v.get("title", "Tu negocio"))}</b></div>'
           f'<svg viewBox="0 0 920 560" width="920" height="560"><defs><linearGradient id="{gid}g" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{NG}" stop-opacity=".35"/><stop offset="1" stop-color="{NG}" stop-opacity="0"/></linearGradient>'
           f'<clipPath id="{gid}cp"><rect id="{gid}cr" x="0" y="0" width="0" height="560"/></clipPath></defs>'
           + "".join(f'<line x1="40" x2="900" y1="{y}" y2="{y}" stroke="{NLINE}" stroke-width="2"/>' for y in (140, 280, 420))
           + f'<g clip-path="url(#{gid}cp)"><path d="{pts} L 880 560 L 40 560 Z" fill="url(#{gid}g)"/>'
           f'<path d="{pts}" fill="none" stroke="{NG}" stroke-width="10" stroke-linecap="round" style="filter:drop-shadow(0 0 14px {NG})"/></g>'
           f'<circle id="{gid}d" cx="880" cy="60" r="18" fill="{NG}" style="filter:drop-shadow(0 0 18px {NG});opacity:0"/></svg>'
           f'<div class="ngx mono"><span>{e(v.get("from", "HOY"))}</span><span id="{gid}to">{e(v.get("to", "DESPUÉS DEL DIAGNÓSTICO"))}</span></div></div>')
    fr(f"#{gid}c", B0["t0"] - 0.05, {"y": 80, "opacity": 0}, {"y": 0, "opacity": 1}, 0.4, "back.out(1.5)")
    j(f'tl.fromTo("#{gid}cr",{{attr:{{width:0}}}},{{attr:{{width:390}},duration:{max(0.3, ta - B0["t0"] - 0.1):.2f},ease:"none",immediateRender:false}},{B0["t0"] + 0.1:.3f});')
    j(f'tl.to("#{gid}cr",{{attr:{{width:920}},duration:.8,ease:"power2.in"}},{ta:.3f});')
    fr(f"#{gid}d", ta + 0.75, {"opacity": 0, "scale": 0.2, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1}, 0.3, "back.out(3)")
    j(f'tl.fromTo("#{gid}d",{{scale:1}},{{scale:1.5,duration:.35,yoyo:true,repeat:5,ease:"sine.inOut",transformOrigin:"50% 50%",immediateRender:false}},{ta + 1.05:.3f});')
    sfx("swoosh", ta, 0.9); sfx("ding", ta + 0.8, 0.7)
    if v.get("sticker"):
        out += f'<div class="sticker big" id="{gid}st" style="background:{NG};color:#08110b;left:{v.get("sx", 120)}px;top:{v.get("sy", 70)}px;opacity:0">{e(v["sticker"])}</div>'
        slam(f"#{gid}st", gkt(G, v.get("sticker_at", 0.9)), -5)
    return f'<div class="stage">{out}</div>'


def V_notif(G):
    """notificaciones que caen una tras otra en la pantalla de bloqueo (ilustrativas, sin testimonios).
    items = [[icono, título, texto, palabra|segundos], ...]"""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    items = v.get("items", [["phone", "Llamada entrante", "Cliente nuevo · desde Google Maps", 0.1],
                            ["chat", "Mensaje nuevo", "¿Tenéis hueco esta semana?", 0.6],
                            ["pin", "Google Maps", "Alguien ha pedido cómo llegar", 1.1]])
    out = [f'<div class="nnc mono" id="{gid}clk">9:41</div>']
    for k, (icn, tit, txt, at) in enumerate(items):
        nid = f"{gid}n{k}"; tk = gkt(G, at)
        out.append(f'<div class="nn" id="{nid}" style="top:{220 + k * 175}px">{ic(icn, 58, "#08110b", f"background:{NG};border-radius:16px;padding:12px")}'
                   f'<div><b>{e(tit)}</b><span>{e(txt)}</span></div><em class="mono">ahora</em></div>')
        fr(f"#{nid}", tk - 0.05, {"opacity": 0, "y": -60, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1}, 0.35, "back.out(1.8)")
        to(f"#{nid}", tk + 0.05, {"boxShadow": _glow(NG, 0.35)}, 0.3); sfx("ring" if icn == "phone" else "ding", tk, 0.6 if icn == "phone" else 0.5)
    fr(f"#{gid}clk", B0["t0"] - 0.05, {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, 0.3)
    return f'<div class="stage">{"".join(out)}</div>'


NEON_CSS = f"""
html,body{{background:#07080B}}
#bg{{background:radial-gradient(900px 700px at 50% 38%,rgba(61,242,139,.10),transparent 70%),
  repeating-linear-gradient(0deg,rgba(255,255,255,.035) 0 2px,transparent 2px 72px),
  repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 2px,transparent 2px 72px),#07080B!important}}
#chrome{{color:#5d6170}} #foot{{color:#4a4e5a}}
.cap{{color:#5d6170}} .cw.kw{{color:{NG};text-shadow:0 0 22px rgba(61,242,139,.45)}}
.sticker{{box-shadow:0 0 30px rgba(0,0,0,.5)}}
.nk{{position:absolute;left:90px;top:40px;width:900px}}
.nkh{{position:absolute;left:0;right:0;top:0;text-align:center;font-size:24px;color:#7b8090}}
.nkr{{position:absolute;left:0;width:900px;height:128px;border-radius:30px;background:{NCARD};border:2px solid {NLINE};display:flex;align-items:center;gap:26px;padding:0 30px;color:#fff;opacity:0}}
.nkr em{{font-style:normal;width:70px;height:70px;border-radius:20px;background:#1F232C;display:flex;align-items:center;justify-content:center;font-size:34px;color:#cfd3dc;flex:none}}
.nkr div{{flex:1}} .nkr b{{display:block;font-size:40px;letter-spacing:-.01em}} .nkr span{{font-size:26px;color:#E8A33A;letter-spacing:3px}}
.nkr.me{{background:#191C24;z-index:3}} .nkr.me em{{background:#fff;color:#07080B}}
.nkbar{{width:150px;height:16px;border-radius:8px;background:#232733;display:block}}
.ntag{{position:absolute;right:-10px;z-index:5;color:#07080B;font-family:"BRC Mono";font-size:30px;letter-spacing:.08em;padding:10px 20px;border-radius:14px;opacity:0}}
.nah{{position:absolute;left:0;right:0;top:20px;text-align:center;font-size:26px;color:#7b8090}}
.nat{{position:absolute;width:460px;height:220px;border-radius:34px;background:{NCARD};border:2px solid {NLINE};display:flex;flex-direction:column;justify-content:center;gap:16px;padding:0 34px;color:#fff;opacity:0}}
.nat b{{font-size:46px;letter-spacing:-.02em}}
.nat em{{position:absolute;right:26px;top:26px;width:66px;height:66px;border-radius:50%;display:flex;align-items:center;justify-content:center;padding:13px}}
.nas{{position:absolute;left:70px;top:870px;width:940px;display:flex;align-items:center;gap:24px;opacity:0}} .nas span{{font-size:24px;color:#7b8090}}
.nas div{{flex:1;height:22px;border-radius:11px;background:#1F232C;overflow:hidden}} .nas i{{display:block;height:100%;transform-origin:0 50%;border-radius:11px}}
.ngc{{position:absolute;left:60px;top:10px;width:960px;border-radius:44px;background:{NCARD};border:2px solid {NLINE};padding:34px 20px 30px;color:#fff;opacity:0;box-shadow:0 30px 80px rgba(0,0,0,.6)}}
.ngh{{padding:0 24px 10px}} .ngh span{{font-size:24px;color:#7b8090}} .ngh b{{display:block;font-size:64px;letter-spacing:-.03em;margin-top:6px}}
.ngh b em{{font-family:"BRC Serif";font-weight:400;color:{NG}}}
.ngx{{display:flex;justify-content:space-between;padding:0 28px;font-size:24px;color:#7b8090}} .ngx span:last-child{{color:{NG}}}
.nnc{{position:absolute;left:0;right:0;top:0;text-align:center;font-family:"BRC Inter";font-weight:700;font-size:150px;color:#fff;letter-spacing:-.03em;opacity:0}}
.nn{{position:absolute;left:90px;width:900px;display:flex;align-items:center;gap:24px;padding:26px 28px;border-radius:34px;background:rgba(30,33,42,.92);border:2px solid {NLINE};color:#fff;opacity:0}}
.nn div{{flex:1}} .nn b{{display:block;font-size:36px}} .nn span{{font-size:30px;color:#b9bdc8}} .nn em{{font-style:normal;font-size:22px;color:#7b8090;align-self:flex-start}}
"""


def V_searchtype(G):
    """barra de búsqueda que escribe letra a letra y resultados que caen; "Tu negocio" no aparece (sello en `at`)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    q = v.get("query", "electricista cerca de mí"); t0 = B0["t0"] + 0.1; cps = v.get("cps", 22)
    letters = "".join(f'<i id="{gid}q{k}">{e(c)}</i>' for k, c in enumerate(q))
    for k in range(len(q)):
        st_(f"#{gid}q{k}", t0 + k / cps, {"opacity": 1})
        if k % 3 == 0: sfx("tick", t0 + k / cps, 0.9)
    tq = t0 + len(q) / cps
    rows = v.get("rows", ["████ Electricidad", "Instalaciones ███", "Electro ██████"])
    out = [f'<div class="nsb" id="{gid}b">{ic("pin", 46, NG)}<span>{letters}</span><b class="nsc" id="{gid}cur"></b></div>']
    for k, r in enumerate(rows):
        out.append(f'<div class="nsr" id="{gid}r{k}" style="top:{190 + k * 150}px"><em class="mono">{k + 1}</em><div><b>{e(r)}</b><span>★★★★★</span></div></div>')
        fr(f"#{gid}r{k}", tq + 0.1 + k * 0.12, {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, 0.3, "back.out(1.8)"); sfx("pop", tq + 0.1 + k * 0.12, 0.6)
    ta = gkt(G, v.get("at", "apareces"))
    out.append(f'<div class="nsr ghost" id="{gid}me" style="top:{190 + len(rows) * 150}px"><em class="mono">?</em><div><b>Tu negocio</b><span>no aparece</span></div></div>')
    fr(f"#{gid}me", ta - 0.25, {"opacity": 0}, {"opacity": 1}, 0.25)
    j(f'tl.fromTo("#{gid}me",{{x:-10}},{{x:10,duration:.06,yoyo:true,repeat:5,ease:"none",immediateRender:false}},{ta:.3f});')
    if v.get("stamp"):
        out.append(f'<div class="sticker big" id="{gid}st" style="background:{NR};left:{v.get("sx", 330)}px;top:{v.get("sy", 650)}px;opacity:0">{e(v["stamp"])}</div>')
        slam(f"#{gid}st", ta + 0.05, -6)
    j(f'tl.fromTo("#{gid}cur",{{opacity:1}},{{opacity:0,duration:.25,yoyo:true,repeat:{max(2, int((G["b"] - B0["t0"]) / 0.25))},ease:"steps(1)",immediateRender:false}},{B0["t0"]:.3f});')
    fr(f"#{gid}b", B0["t0"] - 0.05, {"opacity": 0, "scale": 0.9}, {"opacity": 1, "scale": 1}, 0.3, "back.out(2)")
    return f'<div class="stage">{"".join(out)}</div>'


NEON_CSS += f"""
.nsb{{position:absolute;left:90px;top:40px;width:900px;height:110px;border-radius:55px;background:{NCARD};border:2px solid {NG};box-shadow:0 0 34px rgba(61,242,139,.35);display:flex;align-items:center;gap:20px;padding:0 34px;color:#fff;font-size:44px;font-weight:700}}
.nsb span i{{font-style:normal;opacity:0}} .nsc{{display:block;width:4px;height:52px;background:{NG}}}
.nsr{{position:absolute;left:90px;width:900px;height:128px;border-radius:30px;background:{NCARD};border:2px solid {NLINE};display:flex;align-items:center;gap:26px;padding:0 30px;color:#fff;opacity:0}}
.nsr em{{font-style:normal;width:70px;height:70px;border-radius:20px;background:#1F232C;display:flex;align-items:center;justify-content:center;font-size:34px;color:#cfd3dc;flex:none}}
.nsr b{{display:block;font-size:40px}} .nsr span{{font-size:26px;color:#E8A33A;letter-spacing:3px}}
.nsr.ghost{{border:3px dashed {NR};background:rgba(255,77,94,.06)}} .nsr.ghost span{{color:{NR};letter-spacing:0}} .nsr.ghost b{{color:#9aa0ad}}
"""

NEON_CSS += f"""
.endc{{background:{NCARD};border:2px solid {NG};box-shadow:0 0 0 2px {NG},0 0 48px rgba(61,242,139,.35),0 30px 80px rgba(0,0,0,.6)}}
.endc .mono{{color:{NG}}} .endc h2 em{{color:{NG}}} .endi span{{background:#1F232C}}
.chipx{{background:{NCARD};border-color:{NLINE};color:#fff;box-shadow:0 16px 34px rgba(0,0,0,.5)}} .chipx span{{color:#9aa0ad}}
"""
