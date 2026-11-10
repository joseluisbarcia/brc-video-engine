# Guion 1 · «El teléfono no suena» — se ejecuta desde ad.py (exec) y reutiliza su motor.
# Tu negocio (móvil en silencio) vs Tu competencia (móvil que no para) → búsqueda → 7.º → geocuadrícula → remontada.
AD_SCENES = None   # marca para que ad.py no vuelva a enrutar
_src = open(os.path.join(HERE, "ad.py")).read()
_i = lambda m: _src.index(m)
exec(_src[:_i("# ------------------------------------------------------------------ guion")])
HOT = {"stability": 0.18, "style": 0.9}
WARM = {"stability": 0.25, "style": 0.75}
AD_SCENES = [
 {"id": "hook", "tts": "¿Tu teléfono suena menos que antes?", "vs": HOT},
 {"id": "phones", "tts": "Mientras… el de tu competencia no para.", "vs": HOT},
 {"id": "search", "tts": f"Quien busca {Q[0]} cerca… llama a uno de los tres primeros.", "vs": WARM},
 {"id": "seven", "tts": "¿Y tu negocio? ¡Séptimo!", "vs": HOT},
 {"id": "grid", "tts": "Zona a zona: ella, arriba… tú, abajo.", "vs": {"stability": 0.22, "style": 0.8}},
 {"id": "analysis", "tts": "Te lo decimos gratis: dónde sales, quién te adelanta, y qué hacer para que suene el tuyo.", "vs": WARM},
 {"id": "cta", "tts": "¡Pídelo aquí! Son dos minutos.", "vs": HOT},
]
exec(_src[_i("# ------------------------------------------------------------------ guion"):_i("# ================================================================== ESCENAS 0–2")])

# ================================================================== GANCHO: tipografía enorme
s0 = S["hook"]
rays = "".join(f'<path d="M540 640 L{540 + 1400 * math.cos(math.radians(a - 4)):.0f} {640 + 1400 * math.sin(math.radians(a - 4)):.0f} L{540 + 1400 * math.cos(math.radians(a + 4)):.0f} {640 + 1400 * math.sin(math.radians(a + 4)):.0f}Z" fill="#111317" opacity=".035"/>' for a in range(0, 360, 20))
add(f'<svg id="rays" class="abs" style="left:0;top:0;z-index:0" width="1080" height="1300" viewBox="0 0 1080 1300">{rays}</svg>')
js('tl.fromTo("#rays",{rotation:0,transformOrigin:"540px 640px"},{rotation:40,duration:%.2f,ease:"none"},0);' % S["phones"]["end"])
js(f'tl.to("#rays",{{opacity:0,duration:0.3}},{S["phones"]["end"] - 0.3:.3f});')
hk = "hk"
add(f'''<div id="{hk}" class="abs" style="left:0;top:320px;width:1080px;z-index:20;text-align:center">
  <div class="hk1" style="font-size:150px"><span id="{hk}a">¿Tu</span> <span id="{hk}b">teléfono</span></div>
  <div class="hk2" style="font-size:150px;margin-top:22px"><span id="{hk}c">suena</span> <span id="{hk}d" class="sab" style="font-size:136px;padding:14px 34px 8px">menos</span></div>
  <div class="hk2" style="font-size:150px;margin-top:18px"><span id="{hk}e">que</span> <span id="{hk}f">antes?</span></div>
</div>''')
js(f'tl.fromTo("#{hk}a,#{hk}b",{{y:0,scale:1}},{{keyframes:[{{y:-22,scale:1.03,duration:0.12}},{{y:0,scale:1,duration:0.22}}],stagger:0.08}},0.02);')
for k, (el, wi) in enumerate(((f"{hk}c", 2), (f"{hk}e", 4), (f"{hk}f", 5))):
    js(f'tl.fromTo("#{el}",{{opacity:0,scale:2.4,y:-40,rotation:{(-1) ** k * 8}}},{{opacity:1,scale:1,y:0,rotation:0,duration:0.24,ease:"back.out(2.4)"}},{wt("hook", wi) - 0.07:.3f});')
    kick(wt("hook", wi), 1.03)
tM = wt("hook", 3)
js(f'tl.fromTo("#{hk}d",{{opacity:0,scale:3.2,rotation:14}},{{opacity:1,scale:1,rotation:-5,duration:0.2,ease:"expo.in"}},{tM - 0.1:.3f});')
shake(tM + 0.1, 20); flash(tM + 0.08, "#E5484D"); burst(700, 620, tM + 0.1, RED, 16, 240); accent(tM + 0.08)
js(f'tl.to("#{hk}",{{y:-300,opacity:0,scale:.7,duration:0.24,ease:"power3.in"}},{s0["end"] - 0.24:.3f});')

# ================================================================== DOS MÓVILES: silencio vs no para
s1p = S["phones"]
L, Rp = "pmL", "pmR"
add(f'''<div id="{L}" class="abs" style="left:80px;top:540px;width:380px;height:690px">
 <div class="plab" style="color:{RED}"><i style="background:{RED}"></i>Tu negocio</div>
 <div class="pframe"><div class="pscreen lock">
  <div class="status w"><b>10:24</b><span class="isl"></span><span class="sig w"><i></i><i></i><i></i><i></i></span></div>
  <div class="lt">10:24</div><div class="ld">martes, 10 de noviembre</div>
  <div class="bell"><svg width="110" height="110" viewBox="0 0 24 24" fill="none" stroke="#9AA0A8" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 9.5-4.9M18 8.5V13l2 3H8"/><path d="M4 16h2l1-2V9"/><path d="M10 20a2 2 0 0 0 4 0"/><path d="M3 3l18 18"/></svg></div>
  <div class="lmsg">Sin llamadas hoy</div>
  <div class="lcnt"><b id="{L}n">0</b> llamadas</div>
  <div id="{L}z1" class="zz" style="left:230px;top:300px">Z</div><div id="{L}z2" class="zz" style="left:262px;top:262px;font-size:30px">z</div><div id="{L}z3" class="zz" style="left:288px;top:232px;font-size:22px">z</div>
 </div></div></div>''')
add(f'''<div id="{Rp}" class="abs" style="left:620px;top:540px;width:380px;height:690px">
 <div class="plab" style="color:{GREEN}"><i style="background:{GREEN}"></i>Tu competencia</div>
 <div class="pframe"><div class="pscreen incall">
  <div class="status w"><b>10:24</b><span class="isl"></span><span class="sig w"><i></i><i></i><i></i><i></i></span></div>
  <div class="cav"><div id="{Rp}rg1" class="rip"></div><div id="{Rp}rg2" class="rip"></div><span>C</span></div>
  <div class="cnm">Cliente nuevo</div><div class="cst">llamada entrante…</div>
  <div class="cbtn"><span class="no"></span><span id="{Rp}yes" class="yes">{PHONE_I}</span></div>
  <div class="ccnt">Llamadas hoy: <b id="{Rp}n">0</b></div>
 </div></div></div>''')
for el in (L, Rp): js(f'tl.set("#{el}",{{opacity:0}},0);')
whip_in(f"#{L}", s1p["start"] - 0.05, 0.34, -1100); whip_in(f"#{Rp}", s1p["start"] + 0.05, 0.34, 1100)
# silencio: zzz y respiración lenta
for k in range(3):
    js(f'tl.fromTo("#{L}z{k + 1}",{{opacity:0,y:20}},{{opacity:.8,y:-30,duration:0.7,repeat:3,ease:"sine.out"}},{s1p["start"] + 0.4 + k * 0.2:.3f});')
js(f'tl.to("#{L}",{{opacity:.75,duration:0.6,yoyo:true,repeat:3}},{s1p["start"] + 0.5:.3f});')
# no para: vibración, ondas, contador de llamadas y +1
tC = wt("phones", 4)
js(f'tl.to("#{Rp}",{{x:9,duration:0.045,yoyo:true,repeat:{int((s1p["end"] - tC) / 0.045)},ease:"none"}},{tC - 0.3:.3f});')
for k in (1, 2):
    js(f'tl.fromTo("#{Rp}rg{k}",{{opacity:.8,scale:1}},{{opacity:0,scale:2.1,duration:0.8,repeat:3,ease:"power2.out",immediateRender:false}},{s1p["start"] + 0.3 + (k - 1) * 0.4:.3f});')
js(f'tl.to("#{Rp}yes",{{scale:1.18,duration:0.22,yoyo:true,repeat:{int(s1p["dur"] / 0.22)}}},{s1p["start"] + 0.3:.3f});')
counter(f"#{Rp}n", 0, 12, tC - 0.2, max(0.8, s1p["end"] - tC), 0)
for k in range(5):
    pu = uid("plus"); at = tC - 0.2 + k * 0.32
    add(f'<div id="{pu}" class="plus" style="left:{720 + (k % 2) * 110}px;top:560px">+1 llamada</div>')
    js(f'tl.fromTo("#{pu}",{{opacity:0,y:30,scale:.5}},{{opacity:1,y:-20,scale:1,duration:0.3,ease:"back.out(2.5)"}},{at:.3f});')
    js(f'tl.to("#{pu}",{{opacity:0,y:-80,duration:0.35}},{at + 0.45:.3f});')
burst(810, 760, tC + 0.1, GREEN, 14, 220); accent(tC)
cap(s1p["start"], wt("phones", 1) - 0.02, "Mientras…", 104, 300, WS("phones", 0, 0))
cap(wt("phones", 1), wt("phones", 5) - 0.02, "el de <g>tu competencia</g>", 96, 300, WS("phones", 1, 4))
cap(wt("phones", 5), s1p["end"], "<g>no para.</g>", 132, 290, WS("phones", 5, 6))
whip_out(f"#{L}", s1p["end"] - 0.28); whip_out(f"#{Rp}", s1p["end"] - 0.24)

# ================================================================== BÚSQUEDA + 7.º (móvil de Maps del motor)
exec(_src[_i("# ================================================================== ESCENAS 0–2"):_i("# el móvil entra justo después")])
js(f'tl.set("#{ph}",{{opacity:0}},0);')
whip_in(f"#{ph}", S["search"]["start"] - 0.05, 0.36)
js(f'tl.to("#{ph}",{{rotation:2,y:-10,duration:1.4,ease:"sine.inOut",yoyo:true,repeat:3}},{S["search"]["start"] + 0.4:.3f});')
for k in range(7): js(f'tl.set("#{ph}r{k}",{{opacity:{1 if k < 3 else 0}}},0);')
js(f'tl.set("#{ph}list",{{y:0}},0);')
for at in (S["search"]["start"] + 0.7,):
    tu = uid("toast")
    add(f'''<div id="{tu}" class="toast" style="left:300px;top:520px"><div class="tic">{PHONE_I}</div>
      <div><b>Llamada entrante</b><span>Cliente nuevo → <em>Tu competencia</em></span></div><i>ahora</i></div>''')
    js(f'tl.fromTo("#{tu}",{{opacity:0,y:-80,scale:.9}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(1.8)"}},{at:.3f});')
    js(f'tl.to("#{tu}",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{at + 0.95:.3f});')
js(f'tl.fromTo("#{ph}c0",{{rotation:-14}},{{rotation:14,duration:0.08,yoyo:true,repeat:11,ease:"none",immediateRender:false}},{S["search"]["start"] + 0.6:.3f});')
exec(_src[_i("# búsqueda: escribir query"):_i("# ================================================================== ESCENA 3")])

# ================================================================== GEOCUADRÍCULA: ella arriba, tú abajo
s4g = S["grid"]
COMP = [1, 1, 2, 1, 1, 3, 2, 1, 1]; MINE = [8, 11, 7, 14, 9, 12, 18, 10, 15]
def geogrid(gid, label, col, vals, x, y, w=460):
    roads = '<path d="M0 60 L460 40 M0 250 L460 270 M140 0 L120 400 M320 0 L350 400" stroke="#fff" stroke-width="18" fill="none"/>'
    cells = "".join(f'<div id="{gid}c{k}" class="gc" style="left:{70 + (k % 3) * 120}px;top:{36 + (k // 3) * 118}px;background:{GREEN if v <= 3 else RED}"><b id="{gid}v{k}">{v}</b></div>' for k, v in enumerate(vals))
    add(f'''<div id="{gid}" class="abs gcard" style="left:{x}px;top:{y}px;width:{w}px;height:620px;padding:0">
  <div class="glabel" style="color:{col};padding:26px 28px 0"><i style="background:{col}"></i>{label}</div>
  <div class="gmap"><svg width="460" height="400" viewBox="0 0 460 400"><rect width="460" height="400" fill="#EEEBE4"/><rect x="170" y="90" width="120" height="110" rx="14" fill="#D3E9D6"/>{roads}</svg>{cells}
   <div class="gpin">{PIN(col, 54)}</div></div>
  <div id="{gid}t" class="gtop" style="color:{col}">Top 3: <b id="{gid}tn">{sum(1 for v in vals if v <= 3)}</b> de 9</div>
 </div>''')
gC, gM = "ggC", "ggM"
geogrid(gC, "Tu competencia", GREEN, COMP, 70, 470)
geogrid(gM, "Tu negocio", RED, MINE, 550, 470)
whip_in(f"#{gC}", s4g["start"] - 0.05, 0.34, -1100); whip_in(f"#{gM}", s4g["start"] + 0.03, 0.34, 1100)
for g in (gC, gM):
    for k in range(9):
        js(f'tl.fromTo("#{g}c{k}",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.28,ease:"back.out(2.6)"}},{s4g["start"] + 0.35 + (k % 3 + k // 3) * 0.08 + (0.1 if g == gM else 0):.3f});')
t_a, t_b = wt("grid", 3), wt("grid", 5)
js(f'tl.to("#{gC} .gc",{{scale:1.14,duration:0.16,yoyo:true,repeat:1,stagger:0.03}},{t_a:.3f});')
pop(f"#{gC}t", t_a + 0.1, 0.3, y=20, sc=.6, ease="back.out(3)"); burst(300, 800, t_a + 0.2, GREEN, 12, 200)
js(f'tl.to("#{gM}",{{x:-10,duration:0.05,yoyo:true,repeat:7}},{t_b:.3f});')
pop(f"#{gM}t", t_b + 0.05, 0.3, y=20, sc=.6, ease="back.out(3)"); flash(t_b + 0.05, "#E5484D"); accent(t_b + 0.05)
js(f'tl.fromTo("#{gM}",{{boxShadow:"0 20px 60px rgba(229,72,77,0)"}},{{boxShadow:"0 20px 60px rgba(229,72,77,.45)",duration:0.3,yoyo:true,repeat:3}},{t_b:.3f});')
for g in (gC, gM): js(f'tl.set("#{g}t",{{opacity:0}},0);')
vsg = uid("vs"); add(f'<div id="{vsg}" class="vs" style="left:540px;top:740px">VS</div>')
pop(f"#{vsg}", s4g["start"] + 0.4, 0.3, y=0, sc=.2, ease="back.out(3)")
cap(s4g["start"], t_a - 0.02, "Zona a zona:", 110, 300, WS("grid", 0, 2))
cap(t_a, t_b - 0.02, "ella, <g>arriba</g>…", 116, 300, WS("grid", 3, 4))
cap(t_b, s4g["end"], "tú, <r>abajo</r>.", 124, 295, WS("grid", 5, 6))
whip_out(f"#{gC}", s4g["end"] - 0.26); hide(f"#{vsg}", s4g["end"] - 0.2)

# ================================================================== ANÁLISIS + REMONTADA (tu cuadrícula se pone verde y suena)
s5 = S["analysis"]
js(f'tl.to("#{gM}",{{left:300,duration:0.45,ease:"power3.inOut"}},{s5["start"]:.3f});')
chips = ["Dónde sales", "Quién te adelanta", "Qué hacer"]
an = "anl2"
add(f'<div id="{an}" class="abs" style="left:90px;top:1110px;width:900px;text-align:center;z-index:12">' + "".join(
    f'<span id="{an}k{k}" class="chip" style="margin:0 6px"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>{c}</span>' for k, c in enumerate(chips)) + '</div>')
for k, wi in enumerate((4, 6, 10)):
    at = wt("analysis", wi) - 0.15
    js(f'tl.fromTo("#{an}k{k}",{{opacity:0,scale:.3,rotation:-10}},{{opacity:1,scale:1,rotation:0,duration:0.3,ease:"back.out(3)"}},{at:.3f});'); kick(at + 0.1, 1.03)
# lupa que recorre la cuadrícula mientras "analizamos"
lp = uid("lupa")
add(f'<div id="{lp}" class="lupa" style="left:380px;top:600px"><svg width="150" height="150" viewBox="0 0 24 24" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"><circle cx="10" cy="10" r="6.5" fill="rgba(255,255,255,.35)"/><path d="M15 15l6 6" stroke-width="3"/></svg></div>')
js(f'tl.set("#{lp}",{{opacity:0}},0);tl.to("#{lp}",{{opacity:1,duration:0.2}},{s5["start"] + 0.5:.3f});')
js(f'tl.to("#{lp}",{{keyframes:[{{x:220,y:40,duration:0.6}},{{x:60,y:240,duration:0.6}},{{x:240,y:250,duration:0.6}},{{x:120,y:110,duration:0.5}}],ease:"sine.inOut"}},{s5["start"] + 0.6:.3f});')
t_up = wt("analysis", 13)
js(f'tl.to("#{lp}",{{opacity:0,scale:.5,duration:0.2}},{t_up - 0.2:.3f});')
# remontada: las 9 zonas pasan a verde, top 3: 0 → 9
NEW = [1, 2, 1, 1, 1, 2, 3, 1, 2]
order = [4, 1, 3, 5, 7, 0, 2, 6, 8]
for j, k in enumerate(order):
    at = t_up + 0.1 + j * 0.13
    js(f'tl.to("#{gM}c{k}",{{backgroundColor:"{GREEN}",scale:1.18,duration:0.14,ease:"power2.out"}},{at:.3f});')
    js(f'tl.to("#{gM}c{k}",{{scale:1,duration:0.2,ease:"back.out(3)"}},{at + 0.14:.3f});')
    js(f'tl.set("#{gM}v{k}",{{textContent:"{NEW[k]}"}},{at + 0.07:.3f});')
    js(f'tl.set("#{gM}tn",{{textContent:"{j + 1}"}},{at + 0.07:.3f});')
t_full = t_up + 0.1 + 8 * 0.13 + 0.2
js(f'tl.to("#{gM} .glabel,#{gM} .gtop",{{color:"{GREEN}",duration:0.3}},{t_full:.3f});tl.to("#{gM} .glabel i",{{background:"{GREEN}",duration:0.3}},{t_full:.3f});')
flash(t_full, "#18A058"); burst(530, 800, t_full, GREEN, 22, 300); kick(t_full, 1.07); accent(t_full)
one = uid("st"); add(f'<div id="{one}" class="stamp green" style="left:700px;top:440px"><b>1.º</b></div>')
js(f'tl.fromTo("#{one}",{{opacity:0,scale:2.8,rotation:16}},{{opacity:1,scale:.7,rotation:8,duration:0.22,ease:"expo.in"}},{t_full + 0.1:.3f});')
# y tu teléfono por fin suena
rg = uid("ring"); add(f'<div id="{rg}" class="toast" style="left:300px;top:1100px;z-index:22"><div class="tic">{PHONE_I}</div><div><b>Llamada entrante</b><span>Cliente nuevo → <em>Tu negocio</em></span></div><i>ahora</i></div>')
js(f'tl.set("#{rg}",{{opacity:0}},0);')
js(f'tl.to("#{an}",{{opacity:0,duration:0.2}},{wt("analysis", 14) - 0.1:.3f});')
js(f'tl.fromTo("#{rg}",{{opacity:0,y:60,scale:.8}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(2)",immediateRender:false}},{wt("analysis", 14):.3f});')
js(f'tl.to("#{rg} .tic",{{rotation:14,duration:0.07,yoyo:true,repeat:15,ease:"none"}},{wt("analysis", 14) + 0.3:.3f});')
cap(s5["start"], wt("analysis", 4) - 0.02, "Te lo decimos <g>gratis</g>", 92, 300, WS("analysis", 0, 3))
cap(wt("analysis", 4), wt("analysis", 9) - 0.02, "dónde sales, quién te adelanta", 74, 300, WS("analysis", 4, 8))
cap(wt("analysis", 9), wt("analysis", 12) - 0.02, "y qué hacer…", 104, 300, WS("analysis", 9, 11))
cap(wt("analysis", 12), s5["end"], "para que <g>suene el tuyo</g>", 88, 300, WS("analysis", 12, 16))
for sel in (gM, one, rg): hide(f"#{sel}", s5["end"] - 0.2)

# ================================================================== CIERRE (igual que el anuncio aprobado)
exec(_src[_i("# ================================================================== ESCENA 6: cierre"):_i('shine(f"#{ph} .pscreen"')])
shine(f"#{Rp} .pscreen", s1p["start"], s1p["end"], 1.0)
shine(f"#{ph} .pscreen", S["search"]["start"], S["seven"]["end"])
for g in (gC, gM): shine(f"#{g}", s4g["start"], s4g["end"], 1.2)
shine(f"#{gM}", s5["start"], s5["end"], 1.3)
for s_ in SCENES:
    js(f'tl.fromTo("#drift",{{scale:1}},{{scale:1.035,duration:{s_["dur"]:.3f},ease:"none",immediateRender:false}},{s_["start"]:.3f});')
EXTRA_CSS = f'''
.plab{{position:absolute;left:0;top:-70px;width:100%;display:flex;align-items:center;justify-content:center;gap:12px;font:700 34px "Inter"}}.plab i{{width:18px;height:18px;border-radius:50%}}
.pscreen.lock{{background:linear-gradient(170deg,#3B4250,#1E222B 60%,#14171D)}}
.pscreen.incall{{background:linear-gradient(170deg,#1C6B45,#0F3D28 70%,#0B2C1D)}}
.status.w,.status.w b{{color:#fff}}.sig.w i{{background:#fff}}
.lt{{position:absolute;left:0;top:90px;width:100%;text-align:center;font:500 96px/1 "Inter";color:#E8EAED;letter-spacing:-.02em}}
.ld{{position:absolute;left:0;top:196px;width:100%;text-align:center;font:500 22px "Inter";color:#AEB3BB}}
.bell{{position:absolute;left:0;top:270px;width:100%;display:flex;justify-content:center}}
.lmsg{{position:absolute;left:0;top:400px;width:100%;text-align:center;font:700 28px "Inter";color:#C9CDD3}}
.lcnt{{position:absolute;left:40px;right:40px;top:470px;padding:16px;border-radius:22px;background:rgba(255,255,255,.08);text-align:center;font:500 26px "Inter";color:#AEB3BB}}.lcnt b{{font:400 44px "Cal Sans";color:#fff;margin-right:6px}}
.zz{{position:absolute;font:700 40px "Inter";color:#AEB3BB;opacity:0}}
.cav{{position:absolute;left:50%;top:120px;width:150px;height:150px;margin-left:-75px;border-radius:50%;background:#E8F5EE;display:flex;align-items:center;justify-content:center;font:400 72px "Cal Sans";color:{GREEN}}}
.rip{{position:absolute;inset:0;border-radius:50%;border:4px solid #7FE0AE;opacity:0}}
.cnm{{position:absolute;left:0;top:300px;width:100%;text-align:center;font:700 38px "Inter";color:#fff}}
.cst{{position:absolute;left:0;top:350px;width:100%;text-align:center;font:500 24px "Inter";color:#BFE8D2}}
.cbtn{{position:absolute;left:0;top:450px;width:100%;display:flex;justify-content:space-around}}
.cbtn span{{width:96px;height:96px;border-radius:50%;display:flex;align-items:center;justify-content:center}}.cbtn .no{{background:{RED}}}.cbtn .yes{{background:#34C759;box-shadow:0 0 0 10px rgba(52,199,89,.25)}}
.cbtn .yes svg{{width:46px;height:46px}}
.ccnt{{position:absolute;left:40px;right:40px;top:580px;padding:12px;border-radius:20px;background:rgba(255,255,255,.12);text-align:center;font:500 24px "Inter";color:#DFF5E8}}.ccnt b{{font:400 40px "Cal Sans";color:#fff}}
.gmap{{position:relative;margin:16px 0 0;height:400px;overflow:hidden}}
.gc{{position:absolute;width:96px;height:96px;border-radius:50%;display:flex;align-items:center;justify-content:center;opacity:0;box-shadow:0 8px 20px rgba(0,0,0,.18),inset 0 0 0 5px rgba(255,255,255,.55)}}
.gc b{{font:400 44px "Cal Sans";color:#fff}}
.gpin{{position:absolute;left:203px;top:232px;opacity:.0}}
.gtop{{text-align:center;font:700 32px "Inter";margin-top:16px;opacity:0}}.gtop b{{font-family:"Cal Sans";font-weight:400;font-size:44px}}
.lupa{{position:absolute;z-index:14;filter:drop-shadow(0 10px 16px rgba(0,0,0,.25))}}
'''
exec(_src[_i("# fondo vivo: puntos que derivan"):])
