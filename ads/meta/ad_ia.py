# Guion 3 · «La IA recomienda a otro» — se ejecuta desde ad.py (exec) y reutiliza el motor y las piezas aprobadas
# (obrero enfadado, GRATIS, velocímetros + pilares + remontada, cierre).
AD_SCENES = None
_src = open(os.path.join(HERE, "ad.py")).read()
_i = lambda m: _src.index(m)
_tsrc = open(os.path.join(HERE, "ad_telefono.py")).read()
_t = lambda m: _tsrc.index(m)
exec(_src[:_i("# ------------------------------------------------------------------ guion")])
HOT = {"stability": 0.18, "style": 0.9}
WARM = {"stability": 0.25, "style": 0.75}
SECT = {"reformas": ("reformas", "una empresa de reformas"), "urgencias": ("un fontanero", "un fontanero")}[SECTOR]
AD_SCENES = [
 {"id": "hook", "tts": f"¡Le preguntamos a la IA por {SECT[0]} en tu zona!", "vs": HOT},
 {"id": "chat", "tts": "Y nos recomendó a tu competencia y a dos más.", "vs": HOT},
 {"id": "miss", "tts": "¿Y tu negocio? ¡Ni aparece!", "vs": HOT},
 {"id": "ai", "tts": "Y cada vez más gente pregunta así.", "vs": WARM},
 {"id": "analysis", "tts": "Te lo decimos gratis: dónde sales, quién te adelanta, y qué hacer para que la IA te recomiende.", "vs": WARM},
 {"id": "cta", "tts": "¡Pídelo aquí! Son dos minutos.", "vs": HOT},
]
exec(_src[_i("# ------------------------------------------------------------------ guion"):_i("# ================================================================== ESCENAS 0–2")])
SPARK = lambda sz=34, col=GREEN: f'<svg width="{sz}" height="{sz}" viewBox="0 0 24 24"><path d="M12 2l2.2 6.3L20.5 10l-6.3 2.2L12 18.5l-2.2-6.3L3.5 10l6.3-1.7z" fill="{col}"/><path d="M19 15l.9 2.4 2.4.9-2.4.9L19 21.6l-.9-2.4-2.4-.9 2.4-.9z" fill="{col}"/></svg>'

# ================================================================== GANCHO: obrero enfadado + tipografía enorme
s0 = S["hook"]
rays = "".join(f'<path d="M540 640 L{540 + 1400 * math.cos(math.radians(a - 4)):.0f} {640 + 1400 * math.sin(math.radians(a - 4)):.0f} L{540 + 1400 * math.cos(math.radians(a + 4)):.0f} {640 + 1400 * math.sin(math.radians(a + 4)):.0f}Z" fill="#111317" opacity=".035"/>' for a in range(0, 360, 20))
add(f'<svg id="rays" class="abs" style="left:0;top:0;z-index:0" width="1080" height="1300" viewBox="0 0 1080 1300">{rays}</svg>')
js('tl.fromTo("#rays",{rotation:0,transformOrigin:"540px 640px"},{rotation:40,duration:%.2f,ease:"none"},0);' % S["chat"]["end"])
js(f'tl.to("#rays",{{opacity:0,duration:0.3}},{S["chat"]["end"] - 0.3:.3f});')
exec(_tsrc[_t("SK, SKD, SH, VE"):_t("add(worker)")])
worker = worker.replace('font-size="46" fill="#FF6B6B">0</text>', 'font-size="46" fill="#FF6B6B">?</text>').replace('>llamadas</text>', '>no sales</text>')
add(worker)
hk = "hk"
add(f'''<div id="{hk}" class="abs" style="left:0;top:300px;width:1080px;z-index:20;text-align:center">
  <div class="hk1" style="font-size:128px"><span id="{hk}a">Le</span> <span id="{hk}b">preguntamos</span></div>
  <div class="hk2" style="font-size:140px;margin-top:8px"><span id="{hk}c">a</span> <span id="{hk}d">la</span> <span id="{hk}e" class="sab" style="font-size:128px;padding:12px 34px 6px">IA</span></div>
  <div class="hk2" style="font-size:92px;margin-top:10px"><span id="{hk}f">por {SECT[0]}</span> <span id="{hk}g">en tu zona</span></div>
</div>''')
js(f'tl.fromTo("#{hk}a,#{hk}b",{{y:0,scale:1}},{{keyframes:[{{y:-22,scale:1.03,duration:0.12}},{{y:0,scale:1,duration:0.22}}],stagger:0.08}},0.02);')
for k, (el, wi) in enumerate(((f"{hk}c", 2), (f"{hk}d", 3), (f"{hk}f", 5), (f"{hk}g", 7 if SECTOR == "reformas" else 8))):
    js(f'tl.fromTo("#{el}",{{opacity:0,scale:2.2,y:-40,rotation:{(-1) ** k * 8}}},{{opacity:1,scale:1,y:0,rotation:0,duration:0.24,ease:"back.out(2.4)"}},{wt("hook", wi) - 0.07:.3f});')
    kick(wt("hook", wi), 1.03)
tM = wt("hook", 4)
js(f'tl.fromTo("#{hk}e",{{opacity:0,scale:3.2,rotation:14}},{{opacity:1,scale:1,rotation:-5,duration:0.2,ease:"expo.in"}},{tM - 0.1:.3f});')
shake(tM + 0.1, 20); flash(tM + 0.08, "#E5484D"); burst(700, 560, tM + 0.1, RED, 16, 240); accent(tM + 0.08)
js(f'tl.to("#{hk}",{{y:-300,opacity:0,scale:.7,duration:0.24,ease:"power3.in"}},{s0["end"] - 0.24:.3f});')
exec(_tsrc[_t("# obrero: respira"):_t("# ================================================================== DOS MÓVILES")])

# ================================================================== CHAT DE IA (genérico, sin marca)
def chatphone(pid, x, y, items):
    rows = "".join(f'''<div id="{pid}i{k}" class="ci {cls}"><b>{k + 1}.</b><div class="cav2" style="background:{col}"></div><div class="ctx"><b>{nm}</b>{ej}<span>{stars(5, 18)} {sub}</span></div>{tick}</div>'''
                   for k, (nm, sub, cls, col, ej, tick) in enumerate(items))
    add(f'''<div id="{pid}" class="abs" style="left:{x}px;top:{y}px;width:440px;height:745px">
 <div class="pframe"><div class="pscreen">
  <div class="status"><b>9:41</b><span class="isl"></span><span class="sig"><i></i><i></i><i></i><i></i></span></div>
  <div class="chd">{SPARK(30, "#7C5CFF")}<b>Asistente de IA</b><span class="pej">{EJ}</span></div>
  <div id="{pid}q" class="cq"><span id="{pid}qt"></span></div>
  <div id="{pid}a" class="ca"><div id="{pid}ty" class="typing2"><i></i><i></i><i></i></div>
   <div id="{pid}h" class="cah">{SPARK(22, "#7C5CFF")} Te recomiendo:</div>{rows}</div>
  <div class="cin"><span>Pregunta lo que quieras…</span><i></i></div>
  <div class="glare"></div></div></div></div>''')
QTXT = f"¿Me recomiendas {SECT[1]} en mi zona?"
s1 = S["chat"]; cp = "cp"
chatphone(cp, 320, 500, [("Tu competencia", "4,6 · a 0,4 km", "win", GREEN, EJ, ""), ("Otro negocio", "4,4 · a 0,8 km", "", "#C9CCD2", "", ""), ("Otro negocio", "4,3 · a 1,1 km", "", "#C9CCD2", "", "")])
js(f'tl.set("#{cp}",{{opacity:0}},0);'); whip_in(f"#{cp}", s1["start"] - 0.05, 0.36)
js(f'tl.to("#{cp}",{{rotation:2,y:-10,duration:1.3,ease:"sine.inOut",yoyo:true,repeat:5}},{s1["start"] + 0.4:.3f});')
for el in ("q", "a", "h", "i0", "i1", "i2"): js(f'tl.set("#{cp}{el}",{{opacity:0}},0);')
pop(f"#{cp}q", s1["start"] + 0.2, 0.3, y=20, sc=.9)
js(f'(function(){{const el=document.querySelector("#{cp}qt"),s={json.dumps(QTXT)};const o={{n:0}};tl.to(o,{{n:s.length,duration:0.7,ease:"none",onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n))}}}},{s1["start"] + 0.25:.3f});}})();')
pop(f"#{cp}a", s1["start"] + 0.95, 0.3, y=20, sc=.9)
js(f'tl.fromTo("#{cp}ty i",{{opacity:.2,y:0}},{{opacity:1,y:-6,duration:0.18,stagger:0.08,yoyo:true,repeat:3}},{s1["start"] + 1.0:.3f});')
t1 = wt("chat", 4); t2 = wt("chat", 8)
js(f'tl.to("#{cp}ty",{{opacity:0,height:0,margin:0,duration:0.12}},{t1 - 0.25:.3f});')
pop(f"#{cp}h", t1 - 0.2, 0.25, y=10, sc=1)
pop(f"#{cp}i0", t1 - 0.08, 0.32, y=30, sc=.7, ease="back.out(2.6)"); burst(560, 900, t1 + 0.1, GREEN, 12, 160); kick(t1, 1.05); accent(t1)
js(f'tl.fromTo("#{cp}i0",{{boxShadow:"0 0 0 0 rgba(24,160,88,0)"}},{{boxShadow:"0 0 0 6px rgba(24,160,88,.5)",duration:0.25,yoyo:true,repeat:5,immediateRender:false}},{t1 + 0.3:.3f});')
pop(f"#{cp}i1", t2 - 0.1, 0.28, y=30, sc=.7); pop(f"#{cp}i2", t2 + 0.08, 0.28, y=30, sc=.7)
for k in range(3):
    sp = uid("spk"); add(f'<div id="{sp}" class="abs spk" style="left:{790 - k * 40}px;top:{770 + k * 70}px">{SPARK(44 - k * 8, AMBER)}</div>')
    js(f'tl.fromTo("#{sp}",{{opacity:0,scale:0,rotation:-40}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(3)"}},{t1 + 0.1 + k * 0.12:.3f});')
    js(f'tl.to("#{sp}",{{rotation:30,scale:.8,duration:0.4,yoyo:true,repeat:3}},{t1 + 0.4 + k * 0.12:.3f});'); hide(f"#{sp}", S["miss"]["end"] - 0.3)
cap(s1["start"], wt("chat", 3) - 0.02, "Y nos recomendó", 100, 300, WS("chat", 0, 2))
cap(wt("chat", 3), wt("chat", 6) - 0.02, "a <g>tu competencia</g>", 100, 300, WS("chat", 3, 5))
cap(wt("chat", 6), s1["end"], "y a dos más", 104, 300, WS("chat", 6, 9))

# ================================================================== ¿Y TU NEGOCIO? ¡NI APARECE!
s2 = S["miss"]
gh = uid("ghost")
add(f'<div id="{gh}" class="ci ghost abs" style="left:356px;top:1110px;width:368px"><b>?</b><div class="cav2" style="background:{RED}"></div><div class="ctx"><b>Tu negocio</b>{EJ}<span>no aparece en la respuesta</span></div></div>')
js(f'tl.set("#{gh}",{{opacity:0}},0);')
pop(f"#{gh}", s2["start"] + 0.05, 0.3, y=40, sc=.8)
js(f'tl.to("#{gh}",{{opacity:.45,duration:0.2,yoyo:true,repeat:3}},{s2["start"] + 0.4:.3f});')
tN = wt("miss", 3)
na = uid("st"); add(f'<div id="{na}" class="stamp" style="left:150px;top:760px;z-index:24"><b style="font-size:96px">NO</b><small style="font-size:34px">aparece</small></div>')
js(f'tl.fromTo("#{na}",{{opacity:0,scale:2.8,rotation:-16}},{{opacity:1,scale:1,rotation:-9,duration:0.22,ease:"expo.in"}},{tN - 0.12:.3f});')
sc_ = scribble(330, 1080, 420, 150, tN + 0.05)
shake(tN + 0.1, 18); flash(tN + 0.08, "#E5484D"); burst(540, 1150, tN + 0.1, RED, 14, 200); accent(tN + 0.08)
cap(s2["start"], tN - 0.02, "¿Y <r>tu negocio</r>?", 104, 300, WS("miss", 0, 2))
cap(tN, s2["end"], "<r>¡Ni aparece!</r>", 128, 290, WS("miss", 3, 4))
for sel in (gh, na, sc_): hide(f"#{sel}", s2["end"] - 0.2)
whip_out(f"#{cp}", s2["end"] - 0.28)

# ================================================================== CADA VEZ MÁS GENTE PREGUNTA ASÍ: 5 asistentes, tú 0 de 5
s3 = S["ai"]; ab = "abx"
def arow(rid, label, col, marks, y):
    boxes = "".join(f'<div id="{rid}b{k}" class="abox2"><span class="aic">{SPARK(40, "#7C5CFF")}</span><small>IA {k + 1}</small><div id="{rid}m{k}" class="amk" style="background:{GREEN if m else RED}">{"✓" if m else "✕"}</div></div>' for k, m in enumerate(marks))
    add(f'''<div id="{rid}" class="abs card" style="left:80px;top:{y}px;width:920px;padding:22px 26px">
  <div class="arh"><span style="color:{col}"><i style="background:{col}"></i>{label}</span><b id="{rid}n" style="color:{col}">0 de 5</b></div>
  <div class="arow2">{boxes}</div></div>''')
arow(f"{ab}C", "Tu competencia", GREEN, [1, 1, 1, 1, 0], 480)
arow(f"{ab}N", "Tu negocio", RED, [0, 0, 0, 0, 0], 840)
whip_in(f"#{ab}C", s3["start"] - 0.05, 0.34, -1100); whip_in(f"#{ab}N", s3["start"] + 0.05, 0.34, 1100)
for r, ms in ((f"{ab}C", [1, 1, 1, 1, 0]), (f"{ab}N", [0, 0, 0, 0, 0])):
    js(f'tl.set("#{r}",{{opacity:0}},0);')
    base = s3["start"] + (0.35 if r.endswith("C") else 0.75)
    cnt = 0
    for k, m in enumerate(ms):
        at = base + k * 0.16
        js(f'tl.fromTo("#{r}m{k}",{{opacity:0,scale:2.4,rotation:-20}},{{opacity:1,scale:1,rotation:0,duration:0.24,ease:"back.out(2.6)"}},{at:.3f});')
        cnt += m; js(f'tl.set("#{r}n",{{textContent:"{cnt} de 5"}},{at:.3f});')
js(f'tl.to("#{ab}N",{{x:-10,duration:0.05,yoyo:true,repeat:7}},{s3["start"] + 1.6:.3f});')
js(f'tl.fromTo("#{ab}N",{{boxShadow:"0 20px 60px rgba(229,72,77,0)"}},{{boxShadow:"0 20px 60px rgba(229,72,77,.45)",duration:0.3,yoyo:true,repeat:3}},{s3["start"] + 1.6:.3f});')
accent(s3["start"] + 1.6); burst(800, 560, s3["start"] + 1.0, GREEN, 10, 140)
for k in range(4):
    pu = uid("plus"); at = s3["start"] + 0.5 + k * 0.32
    add(f'<div id="{pu}" class="plus" style="left:{200 + k * 190}px;top:740px;background:#7C5CFF;box-shadow:0 10px 24px rgba(124,92,255,.35)">+1 pregunta</div>')
    js(f'tl.fromTo("#{pu}",{{opacity:0,y:20,scale:.5}},{{opacity:1,y:-10,scale:1,duration:0.28,ease:"back.out(2.5)"}},{at:.3f});')
    js(f'tl.to("#{pu}",{{opacity:0,y:-60,duration:0.3}},{at + 0.45:.3f});')
cap(s3["start"], wt("ai", 5) - 0.02, "Y cada vez más gente", 96, 300, WS("ai", 0, 4))
cap(wt("ai", 5), s3["end"], "pregunta <g>así</g>", 116, 295, WS("ai", 5, 6))
whip_out(f"#{ab}C", s3["end"] - 0.28); whip_out(f"#{ab}N", s3["end"] - 0.24, to=1100)

# ================================================================== ANÁLISIS: GRATIS + velocímetros + pilares + remontada (aprobado)
# ================================================================== ANÁLISIS: GRATIS + velocímetros + pilares → remontada → cuadrícula verde
exec(_src[_i("def gauge("):_i('s3 = S["gauge"]')])   # velocímetro y aguja del anuncio aprobado
s5 = S["analysis"]
tG, tDo, tQu, tY, tPa, tSu = wt("analysis", 3), wt("analysis", 4), wt("analysis", 6), wt("analysis", 9), wt("analysis", 12), wt("analysis", 14)
# GRATIS gigante
gr = "grat"
add(f'<div id="{gr}" class="abs" style="left:0;top:560px;width:1080px;text-align:center;z-index:22"><span id="{gr}b" class="grb">GRATIS</span></div>')
js(f'tl.set("#{gr}",{{opacity:0}},0);tl.set("#{gr}",{{opacity:1}},{s5["start"] + 0.05:.3f});')
js(f'tl.fromTo("#{gr}b",{{scale:0,rotation:20,opacity:0}},{{scale:.55,rotation:6,opacity:1,duration:0.3,ease:"back.out(2.5)",immediateRender:false}},{s5["start"] + 0.05:.3f});')
js(f'tl.to("#{gr}b",{{rotation:-6,duration:0.12,yoyo:true,repeat:{max(1, int((tG - s5["start"] - 0.4) / 0.12))}}},{s5["start"] + 0.35:.3f});')
js(f'tl.to("#{gr}b",{{keyframes:[{{scale:1.6,rotation:-12,duration:0.1}},{{scale:1,rotation:-4,duration:0.18,ease:"back.out(3)"}}]}},{tG - 0.1:.3f});')
shake(tG + 0.1, 16); flash(tG + 0.1, "#18A058"); burst(540, 660, tG + 0.1, GREEN, 22, 330); burst(540, 660, tG + 0.2, AMBER, 12, 220); accent(tG + 0.1)
js(f'tl.to("#{gr}b",{{rotation:4,duration:0.12,yoyo:true,repeat:3}},{tG + 0.15:.3f});')
# se encoge a pegatina y se queda en la esquina, latiendo
js(f'tl.to("#{gr}",{{x:0,y:-200,scale:.24,duration:0.4,ease:"power3.inOut"}},{tDo - 0.05:.3f});')
js(f'tl.to("#{gr}b",{{rotation:8,duration:0.4}},{tDo - 0.05:.3f});')
js(f'tl.to("#{gr}b",{{scale:1.12,duration:0.3,yoyo:true,repeat:{int((tPa - tDo) / 0.3)},ease:"sine.inOut"}},{tDo + 0.4:.3f});')
js(f'tl.to("#{gr}",{{opacity:0,duration:0.2}},{tPa - 0.1:.3f});')
# velocímetros compactos
gaC, gaN = "vC", "vN"
add('<div class="abs" style="left:110px;top:450px;width:460px;height:610px;transform:scale(.72);transform-origin:0 0">'); gauge(gaC, "Tu competencia", GREEN, 0, 0); add('</div>')
add('<div class="abs" style="left:640px;top:450px;width:460px;height:610px;transform:scale(.72);transform-origin:0 0">'); gauge(gaN, "Tu negocio", RED, 0, 0); add('</div>')
js(f'tl.set("#{gaC}nd,#{gaN}nd",{{rotation:-120,transformOrigin:"200px 200px"}},0);')
pop(f"#{gaC}", tDo - 0.2, 0.4, y=100, sc=.6); pop(f"#{gaN}", tDo - 0.1, 0.4, y=100, sc=.6)
vs5 = uid("vs"); add(f'<div id="{vs5}" class="vs" style="left:540px;top:660px">VS</div>'); pop(f"#{vs5}", tDo + 0.1, 0.3, y=0, sc=.2, ease="back.out(3)")
needle(gaC, 0, 87, tDo + 0.05, 1.0); burst(275, 640, tDo + 0.9, GREEN, 10, 140)
needle(gaN, 0, 23, tQu - 0.05, 0.9)
js(f'tl.to("#{gaN}",{{x:-8,duration:0.05,yoyo:true,repeat:5}},{tQu + 0.6:.3f});')
# pilares del análisis
pl = "pil"
PIL = [("Visibilidad", 6, 27, 30), ("Ficha de Google", 12, 23, 25), ("Reseñas", 5, 22, 25), ("Web", 8, 18, 20)]
cells_ = "".join(f'''<div class="pc"><div class="pt"><span>{nm}</span><b id="{pl}n{k}">0/{mx}</b></div><div class="pbar"><i id="{pl}b{k}" style="width:0%;background:{RED if a / mx < .3 else AMBER}"></i></div></div>''' for k, (nm, a, b, mx) in enumerate(PIL))
add(f'''<div id="{pl}" class="abs card" style="left:90px;top:910px;width:900px;padding:22px 30px 18px">
 <div class="ahead" style="margin-bottom:6px"><b>Análisis · Tu negocio</b>{EJ}<span id="{pl}lv" class="lvl">Débil</span></div>
 <div class="pgrid">{cells_}</div></div>''')
pop(f"#{pl}", tDo + 0.15, 0.4, y=80, sc=.9)
for k, (nm, a, b, mx) in enumerate(PIL):
    at = tDo + 0.45 + k * 0.15
    js(f'tl.to("#{pl}b{k}",{{width:"{a / mx * 100:.0f}%",duration:0.6,ease:"power2.out"}},{at:.3f});')
    js(f'(function(){{const el=document.querySelector("#{pl}n{k}");const o={{v:0}};tl.to(o,{{v:{a},duration:0.6,ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.v)+"/{mx}"}}}},{at:.3f});}})();')
al5 = uid("al"); add(f'<div id="{al5}" class="alert" style="left:920px;top:1150px">!</div>')
js(f'tl.fromTo("#{al5}",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(3)"}},{tQu + 0.2:.3f});')
js(f'tl.to("#{al5}",{{scale:1.3,duration:0.2,yoyo:true,repeat:3}},{tQu + 0.45:.3f});')
chips = [("Dónde sales", 640, 880, tDo), ("Quién te adelanta", 110, 880, tQu), ("Qué hacer", 400, 880, tY + 0.05)]
for k, (c, x, y, at) in enumerate(chips):
    cu = uid("chip")
    add(f'<span id="{cu}" class="chip abs" style="left:{x}px;top:{y}px;z-index:15"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>{c}</span>')
    js(f'tl.fromTo("#{cu}",{{opacity:0,scale:.3,rotation:-12}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(3)"}},{at - 0.1:.3f});')
    js(f'tl.to("#{cu}",{{opacity:0,y:-30,duration:0.2}},{at + 0.9:.3f});'); kick(at, 1.03)
# remontada: pilares a verde y la aguja de Tu negocio pasa a la competencia
t_cl = tY + 0.15
needle(gaN, 23, 94, t_cl, 1.3)
t_pass = t_cl + 0.75
for k, (nm, a, b, mx) in enumerate(PIL):
    at = t_cl + 0.1 + k * 0.12
    js(f'tl.to("#{pl}b{k}",{{width:"{b / mx * 100:.0f}%",background:"{GREEN}",duration:0.55,ease:"power2.out"}},{at:.3f});')
    js(f'(function(){{const el=document.querySelector("#{pl}n{k}");const o={{v:{a}}};tl.to(o,{{v:{b},duration:0.55,ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.v)+"/{mx}"}}}},{at:.3f});}})();')
js(f'tl.to("#{al5}",{{opacity:0,scale:0,duration:0.2}},{t_cl:.3f});')
js(f'tl.set("#{pl}lv",{{textContent:"Sólido"}},{t_pass:.3f});tl.to("#{pl}lv",{{color:"{GREEN}",scale:1.2,duration:0.2,yoyo:true,repeat:1}},{t_pass:.3f});')
js(f'tl.to("#{gaN}arc",{{stroke:"{GREEN}",duration:0.4}},{t_pass - 0.2:.3f});tl.to("#{gaN}n",{{color:"{GREEN}",duration:0.4}},{t_pass - 0.2:.3f});')
js(f'tl.to("#{gaN} .glabel",{{color:"{GREEN}",duration:0.4}},{t_pass - 0.2:.3f});tl.to("#{gaN} .glabel i",{{background:"{GREEN}",duration:0.4}},{t_pass - 0.2:.3f});')
js(f'tl.to("#{gaC}",{{opacity:.5,duration:0.35}},{t_pass:.3f});')
flash(t_pass, "#18A058"); burst(800, 640, t_pass, GREEN, 20, 260); kick(t_pass, 1.07); accent(t_pass)
upc = uid("up"); add(f'<div id="{upc}" class="upb" style="left:700px;top:815px;font-size:54px">▲ +71</div>')
pop(f"#{upc}", t_pass + 0.15, 0.3, y=30, sc=.4, ease="back.out(3)")
for sel in (gaC, gaN): whip_out(f"#{sel}", tPa - 0.28, to=-1700)
for sel in (vs5, upc): whip_out(f"#{sel}", tPa - 0.28)
whip_out(f"#{pl}", tPa - 0.22, to=1100)
# final: la IA ya recomienda a Tu negocio (1.º) + llamada entrante
tTe = wt("analysis", 16)
cf = "cf"
chatphone(cf, 320, 500, [("Tu negocio", "4,8 · a 0,3 km", "win", GREEN, EJ, '<span class="ok">✓</span>'), ("Tu competencia", "4,6 · a 0,4 km", "", "#C9CCD2", "", ""), ("Otro negocio", "4,4 · a 0,8 km", "", "#C9CCD2", "", "")])
js(f'tl.set("#{cf}",{{opacity:0}},0);tl.set("#{cf}ty",{{display:"none"}},0);'); whip_in(f"#{cf}", tPa - 0.05, 0.34)
js(f'tl.set("#{cf}qt",{{textContent:{json.dumps(QTXT)}}},0);')
for k, el in enumerate(("i0", "i1", "i2")):
    js(f'tl.set("#{cf}{el}",{{opacity:0}},0);')
    pop(f"#{cf}{el}", tPa + 0.35 + k * 0.18, 0.3, y=30, sc=.7, ease="back.out(2.6)")
js(f'tl.fromTo("#{cf}i0",{{boxShadow:"0 0 0 0 rgba(24,160,88,0)"}},{{boxShadow:"0 0 0 7px rgba(24,160,88,.55)",duration:0.25,yoyo:true,repeat:7,immediateRender:false}},{tPa + 0.7:.3f});')
burst(560, 900, tPa + 0.5, GREEN, 18, 260); kick(tPa + 0.5, 1.06)
one = uid("st"); add(f'<div id="{one}" class="stamp green" style="left:720px;top:450px;z-index:24"><b>1.º</b></div>')
js(f'tl.fromTo("#{one}",{{opacity:0,scale:2.8,rotation:16}},{{opacity:1,scale:.7,rotation:8,duration:0.22,ease:"expo.in"}},{tPa + 0.75:.3f});'); accent(tPa + 0.8)
rg = uid("ring"); add(f'<div id="{rg}" class="toast" style="left:300px;top:1100px;z-index:22"><div class="tic">{PHONE_I}</div><div><b>Llamada entrante</b><span>Cliente nuevo → <em>Tu negocio</em></span></div><i>ahora</i></div>')
js(f'tl.set("#{rg}",{{opacity:0}},0);')
js(f'tl.fromTo("#{rg}",{{opacity:0,y:60,scale:.8}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(2)",immediateRender:false}},{tTe:.3f});')
js(f'tl.to("#{rg} .tic",{{rotation:14,duration:0.07,yoyo:true,repeat:15,ease:"none"}},{tTe + 0.3:.3f});')
cap(s5["start"], tDo - 0.02, "Te lo decimos <g>gratis</g>", 92, 300, WS("analysis", 0, 3))
cap(tDo, tY - 0.02, "dónde sales, quién te adelanta", 74, 300, WS("analysis", 4, 8))
cap(tY, tPa - 0.02, "y qué hacer…", 104, 300, WS("analysis", 9, 11))
cap(tPa, s5["end"], "para que la IA <g>te recomiende</g>", 80, 300, WS("analysis", 12, 17))
for sel in (cf, one, rg): hide(f"#{sel}", s5["end"] - 0.2)

# ================================================================== CIERRE
exec(_src[_i("# ================================================================== ESCENA 6: cierre"):_i('shine(f"#{ph} .pscreen"')])
shine(f"#{cp} .pscreen", s1["start"], s2["end"], 1.1)
shine(f"#{ab}C", s3["start"], s3["end"], 1.0); shine(f"#{ab}N", s3["start"], s3["end"], 1.0)
shine(f"#{pl}", tDo, tPa, 1.1); shine(f"#{cf} .pscreen", tPa, s5["end"], 1.1)
for s_ in SCENES:
    js(f'tl.fromTo("#drift",{{scale:1}},{{scale:1.035,duration:{s_["dur"]:.3f},ease:"none",immediateRender:false}},{s_["start"]:.3f});')
exec(_tsrc[_t("EXTRA_CSS = f'''"):_t('exec(_src[_i("# fondo vivo')])
EXTRA_CSS += f'''
.chd{{position:absolute;left:0;top:62px;width:100%;display:flex;align-items:center;gap:10px;padding:0 26px;font:700 24px "Inter"}}.chd .pej{{position:static;margin-left:auto}}
.cq{{position:absolute;right:20px;top:120px;max-width:330px;background:{INK};color:#fff;font:500 21px/1.3 "Inter";padding:14px 18px;border-radius:22px 22px 6px 22px;min-height:52px}}
.ca{{position:absolute;left:18px;top:228px;width:384px;background:#F2F0EC;border-radius:22px 22px 22px 6px;padding:14px}}
.cah{{display:flex;align-items:center;gap:6px;font:700 20px "Inter";color:#5A4BC4;margin-bottom:8px}}
.typing2{{display:flex;gap:8px;height:24px;margin:2px 0 6px}}.typing2 i{{width:13px;height:13px;border-radius:50%;background:#8A8F98}}
.ci{{display:flex;align-items:center;gap:10px;background:#fff;border-radius:16px;padding:10px 12px;margin:8px 0;font:700 20px "Inter";color:#9AA0A8}}
.ci.win{{background:#EAF7EF;outline:3px solid {GREEN};color:{GREEN}}}
.cav2{{width:44px;height:44px;border-radius:12px;flex:none}}
.ctx{{flex:1;min-width:0;color:{INK}}}.ctx b{{font:700 22px "Inter"}}.ctx .ej{{font-size:14px;padding:1px 6px;margin-left:6px}}.ctx span{{display:flex;align-items:center;gap:2px;font:500 16px "Inter";color:#5E636B;margin-top:3px;white-space:nowrap}}.ctx svg{{flex:none}}
.ok{{width:40px;height:40px;border-radius:50%;background:{GREEN};color:#fff;font:700 26px/40px "Inter";text-align:center;flex:none}}
.ci.ghost{{position:absolute;background:#FDECEC;outline:3px dashed {RED};z-index:12;box-shadow:0 14px 30px rgba(229,72,77,.25)}}.ci.ghost .ctx span{{color:{RED}}}
.cin{{position:absolute;left:18px;right:18px;bottom:18px;height:56px;border-radius:28px;background:#F2F0EC;display:flex;align-items:center;padding:0 20px;font:500 19px "Inter";color:#9AA0A8}}.cin i{{margin-left:auto;width:34px;height:34px;border-radius:50%;background:#7C5CFF}}
.spk{{z-index:16;opacity:0}}
.arh{{display:flex;align-items:center;justify-content:space-between;font:700 32px "Inter";margin-bottom:14px}}.arh span{{display:flex;align-items:center;gap:12px}}.arh i{{width:18px;height:18px;border-radius:50%}}.arh b{{font:400 46px "Cal Sans"}}
.arow2{{display:flex;justify-content:space-between}}
.abox2{{position:relative;width:158px;height:170px;border-radius:26px;background:#F6F4FF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px}}
.abox2 small{{font:700 20px "Inter";color:#6B5FC7}}
.amk{{position:absolute;right:-8px;top:-10px;width:54px;height:54px;border-radius:50%;color:#fff;font:700 32px/54px "Inter";text-align:center;opacity:0;box-shadow:0 8px 18px rgba(0,0,0,.18)}}
'''
exec(_src[_i("# fondo vivo: puntos que derivan"):])
