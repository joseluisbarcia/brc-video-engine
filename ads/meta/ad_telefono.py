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
 {"id": "phones", "tts": "Mientras, el de tu competencia no para.", "vs": HOT},
 {"id": "search", "tts": f"Quien busca {Q[0]} cerca… llama a uno de los tres primeros.", "vs": WARM},
 {"id": "seven", "tts": "¿Y tu negocio? ¡Séptimo!", "vs": HOT},
 {"id": "grid", "tts": "Zona a zona: tu competencia, arriba… tú, abajo.", "vs": {"stability": 0.22, "style": 0.8}},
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
SK, SKD, SH, VE = "#E9B48E", "#C98A63", "#2E3542", "#FF7A1A"
worker = f'''<div id="wkw" class="abs" style="left:0;top:0;width:1080px;height:1920px;z-index:6;pointer-events:none"><svg id="wk" class="abs" style="left:190px;top:760px;overflow:visible" width="700" height="960" viewBox="0 0 600 820">
 <defs><linearGradient id="hel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD84A"/><stop offset="1" stop-color="#F5B400"/></linearGradient>
 <linearGradient id="ves" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF8A2A"/><stop offset="1" stop-color="#F05F0A"/></linearGradient>
 <radialGradient id="scrg"><stop offset="0" stop-color="#FF6B6B" stop-opacity=".9"/><stop offset="1" stop-color="#FF6B6B" stop-opacity="0"/></radialGradient></defs>
 <ellipse cx="300" cy="815" rx="260" ry="26" fill="#000" opacity=".08"/>
 <path d="M70 820 L95 575 Q115 472 215 450 L385 450 Q485 472 505 575 L530 820 Z" fill="{SH}"/>
 <path d="M130 820 L142 575 Q160 492 228 463 L266 463 L266 820 Z" fill="url(#ves)"/>
 <path d="M470 820 L458 575 Q440 492 372 463 L334 463 L334 820 Z" fill="url(#ves)"/>
 <rect x="134" y="650" width="132" height="30" fill="#E4E7EB"/><rect x="334" y="650" width="132" height="30" fill="#E4E7EB"/>
 <rect x="131" y="735" width="135" height="30" fill="#E4E7EB"/><rect x="334" y="735" width="137" height="30" fill="#E4E7EB"/>
 <rect x="134" y="650" width="132" height="8" fill="#fff" opacity=".7"/><rect x="334" y="650" width="132" height="8" fill="#fff" opacity=".7"/>
 <path d="M262 463 L300 540 L338 463" fill="none" stroke="#1F2530" stroke-width="10"/>
 <rect x="255" y="395" width="90" height="72" rx="10" fill="{SKD}"/>
 <g id="wkhead">
  <ellipse cx="193" cy="345" rx="19" ry="30" fill="{SKD}"/><ellipse cx="407" cy="345" rx="19" ry="30" fill="{SKD}"/>
  <ellipse cx="300" cy="335" rx="108" ry="122" fill="{SK}"/>
  <path d="M196 352 Q200 452 300 458 Q400 452 404 352 Q386 418 300 422 Q214 418 196 352Z" fill="#B47752" opacity=".55"/>
  <path d="M300 362 Q286 398 304 408" fill="none" stroke="#B47752" stroke-width="6" stroke-linecap="round"/>
  <ellipse cx="252" cy="366" rx="21" ry="13" fill="#fff"/><ellipse cx="348" cy="366" rx="21" ry="13" fill="#fff"/>
  <circle cx="258" cy="372" r="9" fill="#1B1B1B"/><circle cx="352" cy="372" r="9" fill="#1B1B1B"/>
  <path d="M228 354 L276 364 L276 352 L228 340Z" fill="{SK}"/><path d="M372 354 L324 364 L324 352 L372 340Z" fill="{SK}"/>
  <path id="wkbl" d="M214 322 L284 350" stroke="#2A221E" stroke-width="18" stroke-linecap="round"/>
  <path id="wkbr" d="M386 322 L316 350" stroke="#2A221E" stroke-width="18" stroke-linecap="round"/>
  <path d="M286 338 L292 352 M314 338 L308 352" stroke="#B47752" stroke-width="4" stroke-linecap="round"/>
  <rect x="258" y="420" width="84" height="30" rx="9" fill="#fff" stroke="#6B3B2A" stroke-width="5"/>
  <path d="M279 421 V449 M300 421 V449 M321 421 V449 M259 435 H341" stroke="#C9C2BC" stroke-width="3"/>
  <path d="M246 452 L258 440 M354 452 L342 440" stroke="#6B3B2A" stroke-width="5" stroke-linecap="round"/>
  <path d="M182 300 Q186 168 300 162 Q414 168 418 300 Z" fill="url(#hel)"/>
  <rect x="289" y="164" width="22" height="134" rx="8" fill="#F2B000"/>
  <path d="M160 300 Q300 268 440 300 L446 322 Q300 290 154 322 Z" fill="#E9A400"/>
  <path d="M218 262 Q228 205 272 188" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".45"/>
 </g>
 <g id="wkang" transform="translate(468 168)"><g id="wkang2">
  <path d="M-34 -10 Q-12 -12 -10 -34 M10 -34 Q12 -12 34 -10 M34 10 Q12 12 10 34 M-10 34 Q-12 12 -34 10" stroke="#E5484D" stroke-width="10" fill="none" stroke-linecap="round"/></g></g>
 <g id="wkst1"><circle cx="150" cy="300" r="20" fill="#fff" stroke="#D7D9DD" stroke-width="3"/><circle cx="128" cy="270" r="15" fill="#fff" stroke="#D7D9DD" stroke-width="3"/></g>
 <g id="wkst2"><circle cx="452" cy="300" r="20" fill="#fff" stroke="#D7D9DD" stroke-width="3"/><circle cx="474" cy="270" r="15" fill="#fff" stroke="#D7D9DD" stroke-width="3"/></g>
 <path d="M460 500 Q520 610 430 640" stroke="{SH}" stroke-width="86" fill="none" stroke-linecap="round"/>
 <g id="wkph" transform="rotate(-14 395 560)">
  <rect x="352" y="470" width="96" height="176" rx="16" fill="#15171C"/>
  <rect x="359" y="478" width="82" height="160" rx="11" fill="#262B34"/>
  <circle id="wkglow" cx="400" cy="548" r="60" fill="url(#scrg)" opacity=".6"/>
  <text x="400" y="555" text-anchor="middle" font-family="Cal Sans" font-size="46" fill="#FF6B6B">0</text>
  <text x="400" y="585" text-anchor="middle" font-family="Inter" font-weight="700" font-size="13" fill="#C9CDD3">llamadas</text>
 </g>
 <path d="M372 600 Q350 640 392 662 L448 650 Q470 620 452 592 Z" fill="{SK}"/>
 <path d="M372 604 Q356 586 368 570" stroke="{SK}" stroke-width="22" stroke-linecap="round" fill="none"/>
</svg></div>'''
add(worker)
add(f'''<div id="{hk}" class="abs" style="left:0;top:300px;width:1080px;z-index:20;text-align:center">
  <div class="hk1" style="font-size:132px"><span id="{hk}a">¿Tu</span> <span id="{hk}b">teléfono</span></div>
  <div class="hk2" style="font-size:132px;margin-top:10px"><span id="{hk}c">suena</span> <span id="{hk}d" class="sab" style="font-size:120px;padding:12px 30px 6px">menos</span></div>
  <div class="hk2" style="font-size:132px;margin-top:6px"><span id="{hk}e">que</span> <span id="{hk}f">antes?</span></div>
</div>''')
js(f'tl.fromTo("#{hk}a,#{hk}b",{{y:0,scale:1}},{{keyframes:[{{y:-22,scale:1.03,duration:0.12}},{{y:0,scale:1,duration:0.22}}],stagger:0.08}},0.02);')
for k, (el, wi) in enumerate(((f"{hk}c", 2), (f"{hk}e", 4), (f"{hk}f", 5))):
    js(f'tl.fromTo("#{el}",{{opacity:0,scale:2.4,y:-40,rotation:{(-1) ** k * 8}}},{{opacity:1,scale:1,y:0,rotation:0,duration:0.24,ease:"back.out(2.4)"}},{wt("hook", wi) - 0.07:.3f});')
    kick(wt("hook", wi), 1.03)
tM = wt("hook", 3)
js(f'tl.fromTo("#{hk}d",{{opacity:0,scale:3.2,rotation:14}},{{opacity:1,scale:1,rotation:-5,duration:0.2,ease:"expo.in"}},{tM - 0.1:.3f});')
shake(tM + 0.1, 20); flash(tM + 0.08, "#E5484D"); burst(700, 620, tM + 0.1, RED, 16, 240); accent(tM + 0.08)
js(f'tl.to("#{hk}",{{y:-300,opacity:0,scale:.7,duration:0.24,ease:"power3.in"}},{s0["end"] - 0.24:.3f});')
# obrero: respira, humo por las orejas, símbolo de enfado que late, cejas que bajan, se sacude con "menos"
js(f'tl.fromTo("#wk",{{y:0}},{{y:-10,duration:0.5,yoyo:true,repeat:{max(1, int(s0["end"] / 0.5) - 1)},ease:"sine.inOut"}},0);')
js('tl.fromTo("#wkang2",{scale:.7},{scale:1.25,duration:0.22,yoyo:true,repeat:11,ease:"sine.inOut",transformOrigin:"0px 0px"},0);')
for k, g in enumerate(("#wkst1", "#wkst2")):
    js(f'tl.fromTo("{g}",{{opacity:0,y:20,scale:.6}},{{opacity:1,y:-50,scale:1.3,duration:0.55,repeat:4,ease:"power1.out",transformOrigin:"50% 50%"}},{0.05 + k * 0.25:.3f});')
js('tl.fromTo("#wkbl,#wkbr",{y:-6},{y:4,duration:0.16,yoyo:true,repeat:9,ease:"sine.inOut"},0.1);')
js('tl.fromTo("#wkglow",{opacity:.25},{opacity:.85,duration:0.18,yoyo:true,repeat:13},0);')
js(f'tl.to("#wk",{{rotation:2.5,x:8,duration:0.05,yoyo:true,repeat:9,transformOrigin:"50% 100%",ease:"none"}},{tM + 0.05:.3f});')
js(f'tl.to("#wkph",{{rotation:-22,duration:0.12,yoyo:true,repeat:3,transformOrigin:"400px 600px"}},{tM + 0.1:.3f});')
js(f'tl.to("#wkw",{{y:1000,opacity:0,duration:0.35,ease:"power3.in"}},{s0["end"] - 0.3:.3f});')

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
cap(s1p["start"], wt("phones", 1) - 0.02, "Mientras,", 104, 300, WS("phones", 0, 0))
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
t_a, t_b = wt("grid", 3), wt("grid", 6)
js(f'tl.to("#{gC} .gc",{{scale:1.14,duration:0.16,yoyo:true,repeat:1,stagger:0.03}},{t_a:.3f});')
pop(f"#{gC}t", t_a + 0.1, 0.3, y=20, sc=.6, ease="back.out(3)"); burst(300, 800, t_a + 0.2, GREEN, 12, 200)
js(f'tl.to("#{gM}",{{x:-10,duration:0.05,yoyo:true,repeat:7}},{t_b:.3f});')
pop(f"#{gM}t", t_b + 0.05, 0.3, y=20, sc=.6, ease="back.out(3)"); flash(t_b + 0.05, "#E5484D"); accent(t_b + 0.05)
js(f'tl.fromTo("#{gM}",{{boxShadow:"0 20px 60px rgba(229,72,77,0)"}},{{boxShadow:"0 20px 60px rgba(229,72,77,.45)",duration:0.3,yoyo:true,repeat:3}},{t_b:.3f});')
for g in (gC, gM): js(f'tl.set("#{g}t",{{opacity:0}},0);')
vsg = uid("vs"); add(f'<div id="{vsg}" class="vs" style="left:540px;top:740px">VS</div>')
pop(f"#{vsg}", s4g["start"] + 0.4, 0.3, y=0, sc=.2, ease="back.out(3)")
cap(s4g["start"], t_a - 0.02, "Zona a zona:", 110, 300, WS("grid", 0, 2))
cap(t_a, t_b - 0.02, "tu competencia, <g>arriba</g>…", 92, 300, WS("grid", 3, 5))
cap(t_b, s4g["end"], "tú, <r>abajo</r>.", 124, 295, WS("grid", 6, 7))
whip_out(f"#{gC}", s4g["end"] - 0.26); whip_out(f"#{gM}", s4g["end"] - 0.22, to=1100); hide(f"#{vsg}", s4g["end"] - 0.2)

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
# fotograma aprobado: cuadrícula verde 9 de 9 + 1.º + llamada entrante → Tu negocio
gF = "ggF"
geogrid(gF, "Tu negocio", GREEN, [1, 2, 1, 1, 1, 2, 3, 1, 2], 300, 470)
js(f'tl.set("#{gF}",{{opacity:0}},0);'); whip_in(f"#{gF}", tPa - 0.05, 0.34)
for k in range(9):
    js(f'tl.fromTo("#{gF}c{k}",{{opacity:0,scale:0.2}},{{opacity:1,scale:1,duration:0.26,ease:"back.out(2.8)"}},{tPa + 0.2 + (k % 3 + k // 3) * 0.07:.3f});')
js(f'tl.set("#{gF}tn",{{textContent:"0"}},0);')
counter(f"#{gF}tn", 0, 9, tPa + 0.25, 0.6)
pop(f"#{gF}t", tPa + 0.25, 0.3, y=20, sc=.6, ease="back.out(3)")
burst(530, 780, tPa + 0.6, GREEN, 18, 280)
one = uid("st"); add(f'<div id="{one}" class="stamp green" style="left:700px;top:440px"><b>1.º</b></div>')
js(f'tl.fromTo("#{one}",{{opacity:0,scale:2.8,rotation:16}},{{opacity:1,scale:.7,rotation:8,duration:0.22,ease:"expo.in"}},{tPa + 0.75:.3f});'); accent(tPa + 0.8)
js(f'tl.to("#{gF} .gc",{{scale:1.12,duration:0.18,yoyo:true,repeat:1,stagger:0.04}},{tPa + 1.0:.3f});')
rg = uid("ring"); add(f'<div id="{rg}" class="toast" style="left:300px;top:1100px;z-index:22"><div class="tic">{PHONE_I}</div><div><b>Llamada entrante</b><span>Cliente nuevo → <em>Tu negocio</em></span></div><i>ahora</i></div>')
js(f'tl.set("#{rg}",{{opacity:0}},0);')
js(f'tl.fromTo("#{rg}",{{opacity:0,y:60,scale:.8}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(2)",immediateRender:false}},{tSu:.3f});')
js(f'tl.to("#{rg} .tic",{{rotation:14,duration:0.07,yoyo:true,repeat:15,ease:"none"}},{tSu + 0.3:.3f});')
cap(s5["start"], tDo - 0.02, "Te lo decimos <g>gratis</g>", 92, 300, WS("analysis", 0, 3))
cap(tDo, tY - 0.02, "dónde sales, quién te adelanta", 74, 300, WS("analysis", 4, 8))
cap(tY, tPa - 0.02, "y qué hacer…", 104, 300, WS("analysis", 9, 11))
cap(tPa, s5["end"], "para que <g>suene el tuyo</g>", 88, 300, WS("analysis", 12, 16))
for sel in (gF, one, rg): hide(f"#{sel}", s5["end"] - 0.2)

# ================================================================== CIERRE (igual que el anuncio aprobado)
exec(_src[_i("# ================================================================== ESCENA 6: cierre"):_i('shine(f"#{ph} .pscreen"')])
shine(f"#{Rp} .pscreen", s1p["start"], s1p["end"], 1.0)
shine(f"#{ph} .pscreen", S["search"]["start"], S["seven"]["end"])
for g in (gC, gM): shine(f"#{g}", s4g["start"], s4g["end"], 1.2)
shine(f"#{pl}", tDo, tPa, 1.1); shine(f"#{gF}", tPa, s5["end"], 1.2)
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
.grb{{display:inline-block;font:400 210px/1 "Cal Sans";color:#fff;background:{GREEN};padding:24px 56px 12px;border-radius:40px;box-shadow:0 30px 70px rgba(24,160,88,.5),0 10px 0 #0F7A40;letter-spacing:.02em}}
.pgrid{{display:grid;grid-template-columns:1fr 1fr;gap:6px 34px}}.pc{{margin:8px 0}}
.lvl{{margin-left:auto;font:400 40px "Cal Sans";color:{RED}}}
.lupa{{position:absolute;z-index:14;filter:drop-shadow(0 10px 16px rgba(0,0,0,.25))}}
'''
exec(_src[_i("# fondo vivo: puntos que derivan"):])
