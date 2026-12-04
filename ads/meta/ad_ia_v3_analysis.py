# Análisis + remontada de la versión aprobada de reformas (v3). Se ejecuta desde ad_ia.py si no es v4.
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
 <div class="ahead" style="margin-bottom:6px"><b>Diagnóstico · Tu negocio</b>{EJ}<span id="{pl}lv" class="lvl">Débil</span></div>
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

