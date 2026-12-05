#!/usr/bin/env python3
"""Anuncio Meta v2 · BRC Studio · "Tu negocio" vs "Tu competencia".
Uso: python3 ads/meta/ad.py scripts/<ad>.json   -> escribe engine/index.html + engine/assets/audio/{voice,fx}.wav
Voz: ElevenLabs (Salva, ajuste B) si hay ELEVENLABS_API_KEY; si no, silencio con tiempos estimados (borrador)."""
import json, sys, os, wave, hashlib, base64, math, re, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ENG = os.path.join(ROOT, "engine")
W, H = 1080, 1920
SAFE_T, SAFE_B = 269, 1248
cfg = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
conf = json.load(open(os.path.join(ROOT, "config.json")))
VOICE = cfg.get("elevenlabs_voice_id") or conf.get("elevenlabs_voice_id")
MODEL = cfg.get("elevenlabs_model") or conf.get("elevenlabs_model", "eleven_multilingual_v2")
KEY = os.environ.get("ELEVENLABS_API_KEY")
VS = {"stability": 0.30, "similarity_boost": 0.80, "style": 0.60, "use_speaker_boost": True}
VS.update(cfg.get("voice_settings", {}))
_AD = cfg.get("ad", "competencia")
if _AD != "competencia" and "AD_SCENES" not in globals():   # otros guiones reutilizan este motor
    exec(open(os.path.join(HERE, f"ad_{_AD}.py")).read()); sys.exit(0)
SECTOR = cfg.get("sector", "reformas")
Q = {"reformas": ("reformas", "reformas cerca de mí"), "urgencias": ("un fontanero", "fontanero cerca de mí")}[SECTOR]
if cfg.get("q"): Q = tuple(cfg["q"])

RED, GREEN, AMBER, INK, MUTED, BG = "#E5484D", "#18A058", "#F0A020", "#111317", "#6B7079", "#F4F3EF"

# ------------------------------------------------------------------ guion (voz). Captions/eventos por índice de palabra.
HOT = {"stability": 0.18, "style": 0.9}
SCENES = globals().get("AD_SCENES") or [
 {"id": "hook", "tts": "¡Tu competencia no es mejor que tú! ¡Sale antes!", "vs": HOT},
 {"id": "search", "tts": f"Quien busca {Q[0]} cerca llama a los tres primeros.", "vs": {"stability": 0.25, "style": 0.75}},
 {"id": "seven", "tts": "¿Y tú? ¡Séptimo!", "vs": HOT},
 {"id": "gauge", "tts": "Su visibilidad: ¡ochenta y siete! La tuya: veintitrés." if cfg.get("metric") == "visibilidad" else "Su BRC Score: ¡ochenta y siete! El tuyo: veintitrés.", "vs": {"stability": 0.22, "style": 0.8}},
 {"id": "analysis", "tts": "Te hacemos un diagnóstico gratis: dónde sales, quién te adelanta y qué mejorar.", "vs": {"stability": 0.25, "style": 0.75}},
 {"id": "cta", "tts": "¡Pídelo aquí! Lo tienes en menos de veinticuatro horas.", "vs": HOT},
]
if not globals().get("AD_SCENES"): AD_TAIL = {"analysis": 0.5, "cta": 1.05, "gauge": 0.25}

# ------------------------------------------------------------------ voz
SR = 24000
PUNCH = cfg.get("sfx") == "punch"          # 12-nov: SFX punch del motor (bong/crash/riser/pop/tick)
TIGHT = bool(cfg.get("tight_voice"))        # 12-nov: recorta las pausas internas de ElevenLabs a 0,16 s
HOOK_FULL = bool(cfg.get("hook_full"))      # 12-nov: el gancho entero se lee en el fotograma 0
def compress_pauses(x, sr, max_gap=0.16, min_gap=0.24, thr=0.012):
    win = int(0.01 * sr); n_ = len(x) // win
    if n_ < 3: return x, []
    loud = np.array([np.sqrt(np.mean(x[k * win:(k + 1) * win] ** 2)) > thr for k in range(n_)])
    out, cuts, k, last = [], [], 0, 0
    while k < n_:
        if not loud[k]:
            j = k
            while j < n_ and not loud[j]: j += 1
            if 0 < k and j < n_ and (j - k) * win / sr > min_gap:
                keep = int(max_gap * sr); a = k * win + keep // 2; b = j * win - keep // 2
                out.append(x[last:a]); cuts.append(((a + b) / 2 / sr, (b - a) / sr)); last = b
            k = j
        else: k += 1
    out.append(x[last:])
    return np.concatenate(out), cuts
def tts(i):
    s = SCENES[i]; text = s["tts"]
    prev = SCENES[i - 1]["tts"] if i else ""; nxt = SCENES[i + 1]["tts"] if i + 1 < len(SCENES) else ""
    vs = {**VS, **s.get("vs", {})}
    h = hashlib.sha1((text + VOICE + MODEL + json.dumps(vs, sort_keys=True)).encode()).hexdigest()[:12]
    cdir = os.path.join(ENG, "assets/audio/cache"); os.makedirs(cdir, exist_ok=True)
    wav, ali = os.path.join(cdir, f"ad-{h}.wav"), os.path.join(cdir, f"ad-{h}.json")
    nw = len(text.split())
    if KEY and not os.path.exists(wav):
        body = {"text": text, "model_id": MODEL, "voice_settings": vs}
        if prev: body["previous_text"] = prev
        if nxt: body["next_text"] = nxt
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=pcm_24000",
                                     data=json.dumps(body).encode(), headers={"xi-api-key": KEY, "Content-Type": "application/json"})
        res = json.loads(urllib.request.urlopen(req, timeout=120).read())
        pcm = base64.b64decode(res["audio_base64"]); json.dump(res.get("alignment") or {}, open(ali, "w"))
        with wave.open(wav, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
    if os.path.exists(wav):
        with wave.open(wav) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        idx = np.where(np.abs(x) > 0.01)[0]; a = max(0, idx[0] - 240) if len(idx) else 0; b = idx[-1] + 600 if len(idx) else len(x)
        x = x[a:b]; cut = a / SR
        al = json.load(open(ali)) if os.path.exists(ali) else {}
        ch, st = al.get("characters") or [], al.get("character_start_times_seconds") or []
        ws, pv = [], " "
        for c, t in zip(ch, st):
            if not c.isspace() and pv.isspace(): ws.append(max(0.0, t - cut))
            pv = c
        if len(ws) != nw: ws = [len(x) / SR * k / nw for k in range(nw)]
        if TIGHT:
            x, pc = compress_pauses(x, SR)
            ws = [max(0.0, w_ - sum(d for c, d in pc if c < w_)) for w_ in ws]
        return x, ws
    dur = 0.33 * nw + 0.2
    return np.zeros(int(dur * SR)), [0.05 + 0.33 * k for k in range(nw)]

LEAD = 0.10
t = 0.0; voice_parts = []
for i, s in enumerate(SCENES):
    x, ws = tts(i)
    s["start"] = round(t, 3); s["vo"] = round(t + (0 if i == 0 else LEAD), 3)
    s["w"] = [round(s["vo"] + q, 3) for q in ws]; s["vdur"] = len(x) / SR
    _tl = {"hook": 0.15, "search": 0.12, "seven": 0.3, "gauge": 0.35, "chart": 0.4, "analysis": 2.0, "cta": 1.3, "phones": 0.2, "grid": 0.3}
    _tl.update(globals().get("AD_TAIL") or {})
    _tl.update(cfg.get("tails") or {})
    tail = _tl.get(s["id"], 0.25)
    s["dur"] = round((s["vo"] - s["start"]) + s["vdur"] + tail, 3)
    s["end"] = round(s["start"] + s["dur"], 3)
    voice_parts.append((s["vo"], x)); t += s["dur"]
TOTAL = round(t, 3)
S = {s["id"]: s for s in SCENES}
def wt(sid, k): return S[sid]["w"][min(k, len(S[sid]["w"]) - 1)]
def WS(sid, a, b): return [wt(sid, k) for k in range(a, b + 1)]

# ------------------------------------------------------------------ composición
HTML, JS, ACC = [], [], []
def add(h): HTML.append(h)
def js(l): JS.append(l)
def accent(at, kind="thud"): ACC.append((at, kind))
n = [0]
def uid(p):
    n[0] += 1; return f"{p}{n[0]}"
def pop(sel, at, d=0.42, y=50, sc=0.86, ease="back.out(1.9)"):
    if PUNCH: accent(at + 0.03, "pop")
    js(f'tl.fromTo("{sel}",{{opacity:0,y:{y},scale:{sc}}},{{opacity:1,y:0,scale:1,duration:{d},ease:"{ease}"}},{at:.3f});')
def hide(sel, at, d=0.2):
    js(f'tl.to("{sel}",{{opacity:0,y:-30,scale:.96,duration:{d},ease:"power2.in"}},{at:.3f});')
def kick(at, k=1.06):
    js(f'tl.fromTo("#cam",{{scale:{k}}},{{scale:1,duration:0.45,ease:"power3.out"}},{at:.3f});')
def shake(at, a=12):
    if PUNCH: accent(at, "boom")
    js(f'tl.fromTo("#cam",{{x:{a}}},{{x:0,duration:0.42,ease:"elastic.out(1.2,0.25)"}},{at:.3f});')
def flash(at, col="#ffffff"):
    if PUNCH: accent(at, "crash")
    js(f'tl.fromTo("#flash",{{opacity:.45,backgroundColor:"{col}"}},{{opacity:0,duration:0.35,ease:"power2.out",immediateRender:false}},{at:.3f});')
def counter(sel, a, b, at, d, dec=0):
    if PUNCH:
        for q in range(max(3, int(d / 0.07))): accent(at + d * (1 - (1 - q / max(3, int(d / 0.07))) ** 2), "tick")
    js(f'(function(){{const el=document.querySelector("{sel}");const o={{v:{a}}};tl.to(o,{{v:{b},duration:{d},ease:"power2.out",onUpdate:()=>{{el.textContent=o.v.toFixed({dec}).replace(".",",")}}}},{at:.3f});}})();')
def colorize(t_):
    return (t_.replace("<r>", f'<span style="color:{RED}">').replace("</r>", "</span>")
              .replace("<g>", f'<span style="color:{GREEN}">').replace("</g>", "</span>"))

def cap(t_in, t_out, text, size=96, top=300, wts=None):
    """Subtítulo de 3–6 palabras; entrada palabra a palabra (sin escalar en el frame 0)."""
    u = uid("cap"); words = []
    for m in re.findall(r"<(r|g)>(.*?)</\1>|([^<]+)", text):
        col, seg = m[0], m[1] or m[2]
        for w in seg.split():
            words.append(f'<span style="color:{RED if col == "r" else GREEN}">{w}</span>' if col else w)
    spans = " ".join(f'<span class="w" id="{u}w{k}">{w}</span>' for k, w in enumerate(words))
    add(f'<div id="{u}" class="cap" style="top:{top}px;font-size:{size}px">{spans}</div>')
    if t_in <= 0.001:
        js(f'tl.set("#{u}",{{opacity:1}},0);')
        for k in range(len(words)):
            js(f'tl.fromTo("#{u}w{k}",{{y:0,scale:1}},{{keyframes:[{{y:-14,scale:1.06,duration:0.12}},{{y:0,scale:1,duration:0.2}}]}},{0.05 + k * 0.06:.3f});')
    else:
        js(f'tl.set("#{u}",{{opacity:1}},{t_in:.3f});')
        kick(t_in, 1.025)
        span = min(0.9, (t_out - t_in) * 0.55)
        for k in range(len(words)):
            tw = wts[k] - 0.06 if wts and k < len(wts) else t_in + span * k / max(1, len(words))
            js(f'tl.fromTo("#{u}w{k}",{{opacity:0,y:30,scale:1.7,rotation:{(-1) ** k * 6}}},{{opacity:1,y:0,scale:1,rotation:0,duration:0.26,ease:"back.out(2.6)"}},{max(t_in, tw):.3f});')
    js(f'tl.set("#{u}w0,#{u} .w",{{transformOrigin:"50% 80%"}},0);')
    if t_out < TOTAL: js(f'tl.to("#{u}",{{opacity:0,y:-26,duration:0.14,ease:"power2.in"}},{t_out - 0.15:.3f});')
    return u

EJ = '<span class="ej">Ejemplo</span>'
import random as _rnd
_R = _rnd.Random(7)
def burst(x, y, at, col=GREEN, n_=16, r=170):
    """Estallido de partículas (círculos y rombos) desde (x, y)."""
    for k in range(n_):
        u = uid("pt"); a = 2 * math.pi * k / n_ + _R.uniform(-.2, .2); d = r * _R.uniform(.6, 1.15); sz = _R.choice((12, 16, 20))
        shape = "border-radius:50%" if k % 2 else "transform:rotate(45deg)"
        c_ = col if k % 3 else AMBER
        add(f'<div id="{u}" class="pt" style="left:{x}px;top:{y}px;width:{sz}px;height:{sz}px;background:{c_};{shape}"></div>')
        js(f'tl.fromTo("#{u}",{{opacity:1,x:0,y:0,scale:1}},{{opacity:0,x:{d * math.cos(a):.0f},y:{d * math.sin(a):.0f},scale:.3,duration:0.7,ease:"power3.out",immediateRender:false}},{at:.3f});')
def scribble(x, y, w, h, at, col=RED, d=0.4):
    u = uid("scr")
    add(f'<svg id="{u}" class="abs" style="left:{x}px;top:{y}px;z-index:13;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<path d="M{w*.08} {h*.55} C {w*.05} {-h*.1}, {w*.95} {-h*.12}, {w*.97} {h*.5} S {w*.1} {h*1.12}, {w*.04} {h*.45} S {w*.5} {-h*.05}, {w*.9} {h*.12}" stroke="{col}" stroke-width="7" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
    js(f'tl.to("#{u} path",{{strokeDashoffset:0,duration:{d},ease:"power2.out"}},{at:.3f});')
    return u
def arrow(x, y, w, h, at, col=INK, flip=False, d=0.35):
    """Flecha dibujada a mano que apunta hacia abajo-izquierda (o abajo-derecha con flip)."""
    u = uid("arw")
    sx = -1 if flip else 1
    add(f'<svg id="{u}" class="abs" style="left:{x}px;top:{y}px;z-index:13;overflow:visible;transform:scaleX({sx})" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<path d="M{w*.95} {h*.05} C {w*.7} {h*.1}, {w*.35} {h*.3}, {w*.12} {h*.9}" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
        f'<path d="M{w*.02} {h*.62} L {w*.12} {h*.92} L {w*.36} {h*.78}" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
    js(f'tl.to("#{u} path:nth-child(1)",{{strokeDashoffset:0,duration:{d},ease:"power2.out"}},{at:.3f});')
    js(f'tl.to("#{u} path:nth-child(2)",{{strokeDashoffset:0,duration:0.15,ease:"power2.out"}},{at + d:.3f});')
    return u
def shine(sel, t0, t1, every=1.4):
    """Brillo que barre la tarjeta cada `every` segundos (movimiento continuo)."""
    u = uid("sh"); js(f'(function(){{const h=document.querySelector("{sel}");const d=document.createElement("div");d.className="shine";d.id="{u}";h.appendChild(d);}})();')
    t_ = t0 + 0.3
    while t_ < t1 - 0.4:
        js(f'tl.fromTo("#{u}",{{x:-700}},{{x:900,duration:0.7,ease:"power2.inOut",immediateRender:false}},{t_:.3f});'); t_ += every
def whip_in(sel, at, d=0.32, frm=1100):
    if PUNCH: accent(at - 0.04, "swish")
    js(f'tl.fromTo("{sel}",{{opacity:1,x:{frm},filter:"blur(14px)"}},{{x:0,filter:"blur(0px)",duration:{d},ease:"power3.out"}},{at:.3f});')
def whip_out(sel, at, d=0.26, to=-1100):
    js(f'tl.to("{sel}",{{x:{to},filter:"blur(14px)",duration:{d},ease:"power3.in"}},{at:.3f});')
    js(f'tl.to("{sel}",{{opacity:0,duration:0.06}},{at + d - 0.04:.3f});')

# ---------- iconos
def svg_star(sz=26, col=AMBER):
    return f'<svg width="{sz}" height="{sz}" viewBox="0 0 24 24"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.3 1.3-6.6-4.9-4.6 6.6-.8z" fill="{col}"/></svg>'
def stars(n_full=5, sz=24, col=AMBER):
    return "".join(svg_star(sz, col if k < n_full else "#D9D6CF") for k in range(5))
PHONE_I = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 3h3l2 5-2.5 1.5a11 11 0 0 0 7 7L16 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/></svg>'
SEARCH_I = f'<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="{MUTED}" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>'
PIN = lambda col, sz=58, lab="": (f'<svg width="{sz}" height="{sz}" viewBox="0 0 24 24"><path d="M12 22.5s7.5-6.6 7.5-12.5a7.5 7.5 0 0 0-15 0c0 5.9 7.5 12.5 7.5 12.5z" fill="{col}" stroke="#fff" stroke-width="1.3"/>'
                                  f'<text x="12" y="12.6" text-anchor="middle" font-family="Inter" font-weight="700" font-size="7.5" fill="#fff">{lab}</text></svg>')

# ================================================================== ESCENAS 0–2: móvil realista
ph = "phone"
rows = [("Tu competencia", "4,6", 128, "0,4 km", True, 5), ("Otro negocio", "4,4", 61, "0,8 km", False, 4), ("Otro negocio", "4,3", 47, "1,1 km", False, 4),
        ("Otro negocio", "4,1", 33, "1,5 km", False, 4), ("Otro negocio", "4,0", 20, "1,9 km", False, 4), ("Otro negocio", "3,9", 18, "2,3 km", False, 4),
        ("Tu negocio", "4,8", 12, "0,3 km", "me", 5)]
rhtml = ""
for k, (nm, r, nrev, dist, flag, ns) in enumerate(rows):
    cls = "row comp" if flag is True else ("row me" if flag == "me" else "row")
    av = {True: GREEN, "me": RED}.get(flag, "#C9CCD2")
    rhtml += (f'<div id="{ph}r{k}" class="{cls}"><div class="rk">{k + 1}</div><div class="av" style="background:{av}"></div>'
              f'<div class="rt"><b>{nm}</b><div class="rs"><span class="rn">{r}</span>{stars(ns, 22)}<span class="rc">({nrev})</span></div>'
              f'<div class="ro">Abierto ahora</div></div>'
              f'<div id="{ph}c{k}" class="call">{PHONE_I}</div></div>')
mapsvg = ''.join(f'<path d="{d}" stroke="#fff" stroke-width="{w}" fill="none" stroke-linecap="round"/>' for d, w in [
    ("M-10 70 L420 40", 18), ("M-10 210 L420 240", 22), ("M90 -10 L130 330", 16), ("M300 -10 L270 330", 20), ("M-10 300 L420 280", 12), ("M200 -10 L210 330", 9)])
mapsvg = ('<rect width="420" height="330" fill="#EAE7E0"/><rect x="140" y="80" width="110" height="120" rx="12" fill="#CFE6D2"/>'
          '<path d="M310 250 q40 -20 120 10 v80 h-130z" fill="#CFE0EF"/>' + mapsvg)
mpins = "".join(f'<div id="{ph}m{k}" class="mpin" style="left:{x}px;top:{y}px">{PIN(c, 50, l)}</div>'
                for k, (x, y, c, l) in enumerate([(200, 135, GREEN, "1"), (60, 175, "#8E939B", "2"), (310, 160, "#8E939B", "3"), (140, 222, RED, "7")]))
add(f'''<div id="{ph}" class="abs" style="left:320px;top:500px;width:440px;height:745px">
 <div class="pframe"><div class="pscreen">
  <div class="status"><b>9:41</b><span class="isl"></span><span class="sig"><i></i><i></i><i></i><i></i></span></div>
  <div class="pmap"><svg width="420" height="330" viewBox="0 0 420 330">{mapsvg}</svg>{mpins}<div id="{ph}ring" class="ring"></div></div>
  <div class="psearch">{SEARCH_I}<span id="{ph}q"></span><i id="{ph}cur" class="cur"></i></div><div class="pej">{EJ}</div>
  <div class="sheet"><div class="grab"></div><div id="{ph}list" class="list">{rhtml}</div></div>
  <div class="glare"></div></div></div>
 <div id="{ph}top3" class="top3"><span>Los 3 primeros</span></div>
</div>''')
# el móvil entra justo después del golpe "¡Sale antes!"
tP = wt("hook", 7) + 0.32
js(f'tl.set("#{ph}",{{opacity:0}},0);')
js(f'tl.fromTo("#{ph}",{{opacity:1,y:950,rotation:-12,filter:"blur(10px)"}},{{y:0,rotation:-2,filter:"blur(0px)",duration:0.5,ease:"back.out(1.3)",immediateRender:false}},{tP:.3f});')
js(f'tl.to("#{ph}",{{rotation:2,y:-10,duration:1.6,ease:"sine.inOut",yoyo:true,repeat:3}},{tP + 0.5:.3f});')
for k in range(7): js(f'tl.set("#{ph}r{k}",{{opacity:{1 if k < 3 else 0}}},0);')
js(f'tl.set("#{ph}list",{{y:0}},0);')
# hook: la competencia arriba, brillo y llamada sonando
s0 = S["hook"]; tS = wt("hook", 7)
# rayos que giran detrás del texto (movimiento desde el frame 0)
rays = "".join(f'<path d="M540 640 L{540 + 1400 * math.cos(math.radians(a - 4)):.0f} {640 + 1400 * math.sin(math.radians(a - 4)):.0f} L{540 + 1400 * math.cos(math.radians(a + 4)):.0f} {640 + 1400 * math.sin(math.radians(a + 4)):.0f}Z" fill="#111317" opacity=".035"/>' for a in range(0, 360, 20))
add(f'<svg id="rays" class="abs" style="left:0;top:0;z-index:0" width="1080" height="1300" viewBox="0 0 1080 1300">{rays}</svg>')
js('tl.fromTo("#rays",{rotation:0,transformOrigin:"540px 640px"},{rotation:40,duration:%.2f,ease:"none"},0);' % (S["search"]["end"]))
js(f'tl.to("#rays",{{opacity:0,duration:0.3}},{S["search"]["end"] - 0.3:.3f});')
hk = "hk"
add(f'''<div id="{hk}" class="abs" style="left:0;top:330px;width:1080px;z-index:20;text-align:center">
  <div id="{hk}1" class="hk1"><span id="{hk}a">Tu</span> <span id="{hk}b">competencia</span></div>
  <div id="{hk}2" class="hk2"><span id="{hk}c">no</span> <span id="{hk}d">es</span> <span id="{hk}e">mejor.</span></div>
  <svg id="{hk}u" width="420" height="40" viewBox="0 0 420 40" style="display:block;margin:-6px auto 0"><path d="M8 26 C 120 8, 300 8, 412 22" stroke="{AMBER}" stroke-width="14" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
</div>''')
js(f'tl.fromTo("#{hk}a,#{hk}b",{{y:0,scale:1}},{{keyframes:[{{y:-22,scale:1.03,duration:0.12}},{{y:0,scale:1,duration:0.22}}],stagger:0.08}},0.02);')
for k, (el, wi) in enumerate(((f"{hk}c", 2), (f"{hk}d", 3), (f"{hk}e", 4))):
    if HOOK_FULL:  # frase entera visible en el frame 0; cada palabra da un golpe cuando se dice
        js(f'tl.fromTo("#{el}",{{scale:1,y:0}},{{keyframes:[{{scale:1.22,y:-18,rotation:{(-1) ** k * 4},duration:0.1}},{{scale:1,y:0,rotation:0,duration:0.22,ease:"back.out(2.4)"}}],immediateRender:false}},{wt("hook", wi) - 0.05:.3f});')
        if PUNCH: accent(wt("hook", wi) - 0.02, "pop")
    else:
        js(f'tl.fromTo("#{el}",{{opacity:0,scale:2.4,y:-40,rotation:{(-1) ** k * 8}}},{{opacity:1,scale:1,y:0,rotation:0,duration:0.24,ease:"back.out(2.4)"}},{wt("hook", wi) - 0.07:.3f});')
    kick(wt("hook", wi), 1.03 + 0.01 * k)
js(f'tl.to("#{hk}u path",{{strokeDashoffset:0,duration:0.3,ease:"power2.out"}},{wt("hook", 4) + 0.15:.3f});')
js(f'tl.to("#{hk}",{{y:-260,opacity:0,scale:.7,duration:0.22,ease:"power3.in"}},{tS - 0.18:.3f});')
if cfg.get("hook") == "race":   # carrera: Tu competencia sale disparada, Tu negocio se queda clavado
    exec(open(os.path.join(HERE, "chars.py")).read())
    outfit = cfg.get("outfit", "cerrajero")
    add('<svg id="track" class="abs" style="left:0;top:1290px;z-index:5" width="1080" height="120" viewBox="0 0 1080 120"><rect y="30" width="1080" height="90" fill="#E3DED4"/>'
        '<path d="M0 34 H1080" stroke="#fff" stroke-width="8" stroke-dasharray="40 26"/><text x="540" y="100" text-anchor="middle" font-family="Cal Sans" font-size="54" fill="#fff" letter-spacing="8">SALIDA</text></svg>')
    add(char_svg("rcN", outfit, "angry", ("phone",), x=40, y=740, w=470, z=7))
    add(char_svg("rcC", outfit, "smug", (cfg.get("prop", "key"),), x=570, y=740, w=470, z=7))
    add(f'<div id="rlN" class="rlab" style="left:60px;top:790px;color:{RED}"><i style="background:{RED}"></i>Tu negocio</div>')
    add(f'<div id="rlC" class="rlab" style="left:600px;top:790px;color:{GREEN}"><i style="background:{GREEN}"></i>Tu competencia</div>')
    char_anims("rcN", 0, tS, tP, "angry", js); char_anims("rcC", 0, tS - 0.6, tS, "smug", js)
    # pistoletazo
    add(f'<div id="pum" class="pum" style="left:600px;top:1180px">¡PUM!</div>')
    js(f'tl.fromTo("#pum",{{opacity:0,scale:.2,rotation:-20}},{{opacity:1,scale:1,rotation:8,duration:0.16,ease:"back.out(3)"}},{tS - 0.12:.3f});')
    js(f'tl.to("#pum",{{opacity:0,scale:1.4,duration:0.25}},{tS + 0.25:.3f});')
    # la competencia sale disparada (inclinada, con líneas de velocidad y polvo)
    js(f'tl.to("#rcC",{{rotation:-12,transformOrigin:"50% 100%",duration:0.08}},{tS - 0.1:.3f});')
    js(f'tl.to("#rcCw,#rlC",{{x:1200,duration:0.38,ease:"power3.in"}},{tS - 0.05:.3f});')
    for k in range(4):
        u = uid("spd"); add(f'<div id="{u}" class="spd" style="left:{560 - k * 30}px;top:{900 + k * 90}px;width:{220 - k * 30}px"></div>')
        js(f'tl.fromTo("#{u}",{{opacity:0,scaleX:.2,x:0}},{{opacity:.85,scaleX:1,x:300,duration:0.3,ease:"power2.out",immediateRender:false}},{tS:.3f});')
        js(f'tl.to("#{u}",{{opacity:0,duration:0.2}},{tS + 0.3:.3f});')
    burst(780, 1300, tS + 0.05, "#CFC6B5", 16, 200); burst(780, 1300, tS + 0.15, "#E3DED4", 10, 140)
    js(f'tl.to("#rlN",{{scale:1.15,duration:0.15,yoyo:true,repeat:3}},{tS + 0.1:.3f});')
    js(f'tl.to("#rcNw,#rlN,#track",{{y:1000,opacity:0,duration:0.32,ease:"power3.in"}},{tP - 0.12:.3f});')
sa = "sa"
add(f'<div id="{sa}" class="abs" style="left:0;top:520px;width:1080px;z-index:21;text-align:center"><span id="{sa}b" class="sab">¡Sale antes!</span></div>')
js(f'tl.set("#{sa}",{{opacity:0}},0);tl.set("#{sa}",{{opacity:1}},{tS - 0.08:.3f});')
js(f'tl.fromTo("#{sa}b",{{scale:3.2,rotation:12,opacity:0}},{{scale:1,rotation:-5,opacity:1,duration:0.2,ease:"expo.in",immediateRender:false}},{tS - 0.08:.3f});')
shake(tS + 0.12, 22); flash(tS + 0.1, "#E5484D"); burst(540, 600, tS + 0.12, RED, 18, 260); accent(tS + 0.1)
js(f'tl.to("#{sa}",{{y:-235,scale:.62,duration:0.4,ease:"power3.inOut"}},{tP:.3f});')
js(f'tl.to("#{sa}b",{{rotation:-3,duration:0.4}},{tP:.3f});')
js(f'tl.to("#{sa}",{{opacity:0,duration:0.15}},{S["search"]["start"] - 0.12:.3f});')
js(f'tl.fromTo("#{ph}r0",{{boxShadow:"0 0 0 0 rgba(24,160,88,0)"}},{{boxShadow:"0 0 0 6px rgba(24,160,88,.55)",duration:0.25,yoyo:true,repeat:7,immediateRender:false}},{tP + 0.3:.3f});')
js(f'tl.fromTo("#{ph}c0",{{rotation:-14}},{{rotation:14,duration:0.08,yoyo:true,repeat:13,ease:"none",immediateRender:false}},{tP + 0.35:.3f});')
for j, at in enumerate((tP + 0.4, S["search"]["start"] + 0.9)):
    tu = uid("toast")
    add(f'''<div id="{tu}" class="toast" style="left:300px;top:{520 + 0 * j}px"><div class="tic">{PHONE_I}</div>
      <div><b>Llamada entrante</b><span>Cliente nuevo → <em>Tu competencia</em></span></div><i>ahora</i></div>''')
    js(f'tl.fromTo("#{tu}",{{opacity:0,y:-80,scale:.9}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(1.8)"}},{at:.3f});')
    js(f'tl.to("#{tu}",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{at + 0.95:.3f});')

# búsqueda: escribir query; top 3 resaltados, llamadas
s1 = S["search"]
c1 = cap(s1["start"], wt("search", 4 if SECTOR == "reformas" else 5), f"Quien busca {Q[0]} cerca", 82, 300, WS("search", 0, 3 if SECTOR == "reformas" else 4))
_sl = len(S["search"]["w"]) - 1
cap(wt("search", 4 if SECTOR == "reformas" else 5), s1["end"], "llama a uno de los <g>3 primeros</g>" if "uno de" in S["search"]["tts"] else "llama a los <g>3 primeros</g>", 76 if "uno de" in S["search"]["tts"] else 90, 310, WS("search", 4 if SECTOR == "reformas" else 5, _sl))
q = Q[1]; t_q = s1["start"] + 0.05; dq = min(1.1, 0.05 * len(q))
js(f'(function(){{const el=document.querySelector("#{ph}q"),s={json.dumps(q)};const o={{n:0}};tl.to(o,{{n:s.length,duration:{dq:.3f},ease:"none",onUpdate:()=>{{el.textContent=s.slice(0,Math.round(o.n))}}}},{t_q:.3f});}})();')
js(f'tl.set("#{ph}q",{{textContent:""}},0);')
js(f'tl.to("#{ph}cur",{{opacity:0,duration:0.01,yoyo:true,repeat:{int(TOTAL / 0.4)},repeatDelay:0.4}},0);')
for k in range(3):
    at = t_q + dq + 0.15 + k * 0.16
    js(f'tl.fromTo("#{ph}m{k}",{{y:-60,opacity:0,scale:.4}},{{y:0,opacity:1,scale:1,duration:0.4,ease:"bounce.out"}},{at:.3f});')
js(f'tl.set("#{ph}m3",{{opacity:0}},0);')
for k in range(3): js(f'tl.set("#{ph}m{k}",{{opacity:{1 if k == 0 else 0}}},0);')
t3 = wt("search", len(S["search"]["w"]) - 2)
js(f'tl.fromTo("#{ph}top3",{{opacity:0,scaleY:.3}},{{opacity:1,scaleY:1,duration:0.35,ease:"back.out(2)"}},{t3 - 0.25:.3f});')
for k in range(3):
    js(f'tl.fromTo("#{ph}c{k}",{{rotation:-14}},{{rotation:14,duration:0.08,yoyo:true,repeat:9,ease:"none"}},{t3 - 0.1 + k * 0.12:.3f});')
kick(t3, 1.05)
js(f'tl.fromTo("#cam",{{scale:1,transformOrigin:"540px 600px"}},{{scale:1.18,duration:0.5,ease:"power3.out",immediateRender:false}},{s1["start"] + 0.05:.3f});')
js(f'tl.to("#cam",{{scale:1,duration:0.5,ease:"power3.inOut"}},{t_q + dq + 0.2:.3f});')
js(f'tl.set("#cam",{{transformOrigin:"50% 45%"}},{t_q + dq + 0.75:.3f});')
aw = arrow(130, 690, 180, 160, t3 - 0.45, GREEN, flip=True)
hide(f"#{aw}", s1["end"] - 0.15)
for k in range(3):
    pu = uid("plus")
    add(f'<div id="{pu}" class="plus" style="left:780px;top:{860 + k * 118}px">+1 llamada</div>')
    js(f'tl.fromTo("#{pu}",{{opacity:0,y:20,scale:.5}},{{opacity:1,y:-30,scale:1,duration:0.35,ease:"back.out(2.5)"}},{t3 + 0.05 + k * 0.14:.3f});')
    js(f'tl.to("#{pu}",{{opacity:0,y:-90,duration:0.4,ease:"power1.in"}},{t3 + 0.75 + k * 0.14:.3f});')
# séptimo: la lista baja y aparece "Tu negocio" en el 7.º, en rojo y fuera de la vista
s2 = S["seven"]
_tu = S["seven"]["tts"].startswith("¿Y tú")
cap(s2["start"], wt("seven", 2 if _tu else 3) - 0.02, "¿Y <r>tú</r>?" if _tu else "¿Y <r>tu negocio</r>?", 120 if _tu else 104, 300, WS("seven", 0, 1 if _tu else 2))
js(f'tl.to("#{ph}top3",{{opacity:0,duration:0.2}},{s2["start"]:.3f});')
for k in range(3, 7): js(f'tl.set("#{ph}r{k}",{{opacity:1}},{s2["start"]:.3f});')
js(f'tl.to("#{ph}list",{{y:-420,duration:0.85,ease:"power3.inOut"}},{s2["start"] + 0.05:.3f});')
js(f'tl.fromTo("#{ph}m3",{{opacity:0,y:-40,scale:.3}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"back.out(2.5)"}},{s2["start"] + 0.6:.3f});')
js(f'tl.fromTo("#{ph}ring",{{opacity:.9,scale:.2}},{{opacity:0,scale:2.2,duration:0.9,ease:"power2.out",repeat:2}},{s2["start"] + 0.7:.3f});')
t7 = wt("seven", 2 if _tu else 3)
u7 = uid("st")
add(f'<div id="{u7}" class="stamp" style="left:620px;top:600px"><b>7.º</b><small>fuera de la vista</small></div>')
js(f'tl.fromTo("#{u7}",{{opacity:0,scale:2.8,rotation:14}},{{opacity:1,scale:1,rotation:-8,duration:0.22,ease:"expo.in"}},{t7 - 0.12:.3f});')
js(f'tl.fromTo("#{ph}r6",{{backgroundColor:"#FFFFFF"}},{{backgroundColor:"#FDECEC",duration:0.2,yoyo:true,repeat:5}},{t7:.3f});')
shake(t7 + 0.1, 16); flash(t7 + 0.08, "#E5484D"); accent(t7 + 0.08)
sc7 = scribble(318, 1100, 470, 150, t7 + 0.1)
hide(f"#{sc7}", s2["end"] - 0.25)
js(f'tl.fromTo("#cam",{{scale:1,transformOrigin:"540px 1150px"}},{{scale:1.12,duration:0.45,ease:"power3.out",immediateRender:false}},{s2["start"] + 0.9:.3f});')
js(f'tl.to("#cam",{{scale:1,duration:0.3,ease:"power3.in"}},{s2["end"] - 0.35:.3f});')
js(f'tl.set("#cam",{{transformOrigin:"50% 45%"}},{s2["end"]:.3f});')
zu = uid("zero"); add(f'<div id="{zu}" class="plus zero" style="left:770px;top:1150px">0 llamadas</div>')
js(f'tl.fromTo("#{zu}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.3,ease:"back.out(2)"}},{t7 + 0.35:.3f});'); hide(f"#{zu}", s2["end"] - 0.25)
hide(f"#{u7}", s2["end"] - 0.2); js(f'tl.to("#{ph}",{{x:-900,rotation:-14,opacity:0,duration:0.5,ease:"power3.in"}},{s2["end"] - 0.45:.3f});')

# ================================================================== ESCENA 3: velocímetros
def gauge(gid, label, col, x, y, ej=True):
    ticks = ""
    for k in range(0, 101, 5):
        a = math.radians(-210 + 240 * k / 100); r1, r2 = (150, 128) if k % 25 == 0 else (150, 138)
        ticks += f'<line x1="{200 + r1 * math.cos(a):.1f}" y1="{200 + r1 * math.sin(a):.1f}" x2="{200 + r2 * math.cos(a):.1f}" y2="{200 + r2 * math.sin(a):.1f}" stroke="{"#9AA0A8" if k % 25 == 0 else "#CBCED3"}" stroke-width="{4 if k % 25 == 0 else 2}" stroke-linecap="round"/>'
    arc = lambda r: f"M {200 + r * math.cos(math.radians(-210)):.1f} {200 + r * math.sin(math.radians(-210)):.1f} A {r} {r} 0 1 1 {200 + r * math.cos(math.radians(30)):.1f} {200 + r * math.sin(math.radians(30)):.1f}"
    add(f'''<div id="{gid}" class="abs gcard" style="left:{x}px;top:{y}px">
  <div class="glabel" style="color:{col}"><i style="background:{col}"></i>{label}</div>
  <svg width="400" height="330" viewBox="0 0 400 330">
   <defs><linearGradient id="{gid}g" x1="0" x2="1"><stop offset="0" stop-color="{RED}"/><stop offset=".5" stop-color="{AMBER}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
   <filter id="{gid}sh"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-opacity=".25"/></filter></defs>
   <path d="{arc(172)}" stroke="url(#{gid}g)" stroke-width="10" fill="none" opacity=".28" stroke-linecap="round"/>
   <path d="{arc(172)}" stroke="#ECEAE5" stroke-width="26" fill="none" stroke-linecap="round" transform="scale(1)" style="display:none"/>
   <path id="{gid}trk" d="{arc(172)}" stroke="#ECEAE5" stroke-width="24" fill="none" stroke-linecap="round"/>
   <path id="{gid}arc" d="{arc(172)}" stroke="{col}" stroke-width="24" fill="none" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>
   {ticks}
   <g id="{gid}nd" style="transform-origin:200px 200px;transform:rotate(-120deg)" filter="url(#{gid}sh)">
     <path d="M196 200 L200 62 L204 200 Z" fill="{INK}"/><circle cx="200" cy="200" r="18" fill="{INK}"/><circle cx="200" cy="200" r="7" fill="#fff"/></g>
   <text x="34" y="300" font-family="Inter" font-weight="700" font-size="24" fill="#9AA0A8">0</text><text x="345" y="300" font-family="Inter" font-weight="700" font-size="24" fill="#9AA0A8">100</text>
  </svg>
  <div class="gval"><b id="{gid}n" style="color:{col}">0</b><span>/100</span></div>
  <div class="gsub" style="font-weight:700;font-size:26px;color:#3A3F47">{"Visibilidad" if cfg.get("metric") == "visibilidad" else "BRC Score"} {EJ if ej else ""}</div>
 </div>''')
def needle(gid, a, b, at, d=1.1, col=None):
    ra, rb = -120 + 240 * a / 100, -120 + 240 * b / 100
    js(f'tl.fromTo("#{gid}nd",{{rotation:{ra}}},{{rotation:{rb},duration:{d},ease:"back.out(1.6)",transformOrigin:"200px 200px"}},{at:.3f});')
    js(f'tl.fromTo("#{gid}arc",{{strokeDashoffset:{100 - a * 0.667 / 0.667 * 1:.1f}}},{{strokeDashoffset:{100 - b},duration:{d},ease:"power2.out"}},{at:.3f});')
    counter(f"#{gid}n", a, b, at, d)
    js(f'tl.to("#{gid}nd",{{rotation:"+=2.2",duration:0.13,yoyo:true,repeat:9,ease:"sine.inOut"}},{at + d:.3f});')
s3 = S["gauge"]
GI = (2, 7) if cfg.get("metric") == "visibilidad" else (3, 8)   # palabra del 87 y del 23
ga, gb = "gC", "gN"
gauge(ga, "Tu competencia", GREEN, 70, 470)
gauge(gb, "Tu negocio", RED, 550, 470)
if cfg.get("metric") == "visibilidad":   # Su0 visibilidad:1 ¡ochenta2 y3 siete!4 La5 tuya:6 veintitrés.7
    cap(s3["start"], wt("gauge", 5) - 0.02, "Su visibilidad: <g>87</g>", 100, 300, WS("gauge", 0, 2))
    cap(wt("gauge", 5), s3["end"], "La tuya: <r>23</r>", 112, 300, WS("gauge", 5, 7))
else:
    cap(s3["start"], wt("gauge", 6) - 0.02, "Su BRC Score: <g>87</g>", 100, 300, WS("gauge", 0, 3))
    cap(wt("gauge", 6), s3["end"], "El tuyo: <r>23</r>", 112, 300, WS("gauge", 6, 8))
pop(f"#{ga}", s3["start"] + 0.02, 0.45, y=120, sc=.8); pop(f"#{gb}", s3["start"] + 0.12, 0.45, y=120, sc=.8)
js(f'tl.set("#{ga}nd,#{gb}nd",{{rotation:-120,transformOrigin:"200px 200px"}},0);')
needle(ga, 0, 87, wt("gauge", GI[0]) - 0.1, 1.2); kick(wt("gauge", GI[0]) + 0.3, 1.04)
needle(gb, 0, 23, wt("gauge", GI[1]) - 0.1, 1.0)
js(f'tl.to("#{gb}",{{x:-8,duration:0.06,yoyo:true,repeat:5}},{wt("gauge", GI[1]) + 0.5:.3f});')
js(f'tl.fromTo("#{gb}",{{boxShadow:"0 20px 60px rgba(229,72,77,0)"}},{{boxShadow:"0 20px 60px rgba(229,72,77,.45)",duration:0.3,yoyo:true,repeat:3}},{wt("gauge", GI[1]) + 0.4:.3f});')
accent(wt("gauge", GI[1]) + 0.5)
burst(270, 760, wt("gauge", GI[0]) + 0.9, GREEN, 14, 200)
t3c = uid("chip"); add(f'<div id="{t3c}" class="plus" style="left:150px;top:1095px">✓ en el top 3</div>')
pop(f"#{t3c}", wt("gauge", GI[0]) + 1.0, 0.3, y=20, sc=.5, ease="back.out(3)")
bang = uid("al"); add(f'<div id="{bang}" class="alert big" style="left:930px;top:450px">!</div>')
tb = min(wt("gauge", GI[1]) + 0.3, s3["end"] - 0.9)
js(f'tl.fromTo("#{bang}",{{opacity:0,scale:0,rotation:-30}},{{opacity:1,scale:1,rotation:0,duration:0.25,ease:"back.out(3)"}},{tb:.3f});')
js(f'tl.to("#{bang}",{{rotation:14,duration:0.08,yoyo:true,repeat:3}},{tb + 0.25:.3f});')
oc = uid("chip"); add(f'<div id="{oc}" class="plus zero" style="left:640px;top:1095px">fuera del top 3</div>')
pop(f"#{oc}", min(wt("gauge", GI[1]) + 0.35, s3["end"] - 0.6), 0.25, y=20, sc=.5, ease="back.out(3)")
for sel in (t3c, bang, oc): hide(f"#{sel}", s3["end"] - 0.2)
vs = uid("vs"); add(f'<div id="{vs}" class="vs" style="left:490px;top:660px">VS</div>')
pop(f"#{vs}", s3["start"] + 0.4, 0.35, y=0, sc=.2, ease="back.out(3)")
for sel in (ga, gb, vs): hide(f"#{sel}", s3["end"] - 0.2)

# ================================================================== ESCENA 5: análisis + remontada
s5 = S["analysis"]; an = "anl"
pills = [("Visibilidad", 6, 30, RED), ("Ficha de Google", 12, 25, AMBER), ("Reseñas", 5, 25, RED), ("Web", 8, 20, AMBER)]
prow = "".join(f'''<div class="pil"><div class="pt"><span>{nm}</span><b id="{an}p{k}">0/{mx}</b></div>
  <div class="pbar"><i id="{an}b{k}" style="background:{c};width:0%"></i></div></div>''' for k, (nm, v, mx, c) in enumerate(pills))
chips = ["Dónde sales", "Quién te adelanta", "Qué mejorar"]
chtml = "".join(f'<span id="{an}k{k}" class="chip"><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>{c}</span>' for k, c in enumerate(chips))
R0 = 2 * math.pi * 70
add(f'''<div id="{an}" class="abs card" style="left:90px;top:500px;width:900px;padding:34px 40px">
 <div class="ahead"><b>Diagnóstico gratis · Tu negocio</b>{EJ}</div>
 <div class="arow1"><svg width="190" height="190" viewBox="0 0 190 190"><circle cx="95" cy="95" r="70" stroke="#ECEAE5" stroke-width="18" fill="none"/>
   <circle id="{an}ring" cx="95" cy="95" r="70" stroke="{RED}" stroke-width="18" fill="none" stroke-linecap="round" transform="rotate(-90 95 95)" stroke-dasharray="{R0:.1f}" stroke-dashoffset="{R0:.1f}"/>
   <text id="{an}n" x="95" y="108" text-anchor="middle" font-family="Inter" font-weight="700" font-size="54" fill="{INK}">0</text></svg>
  <div class="aside"><b id="{an}lvl" style="color:{RED}">Débil</b><span>El pilar con más margen: reseñas.</span></div></div>
 <div class="pils">{prow}</div>
 <div class="chips">{chtml}</div>
</div>''')
pop(f"#{an}", s5["start"] + 0.02, 0.42, y=100, sc=.9)
counter(f"#{an}n", 0, 31, s5["start"] + 0.35, 1.2)
js(f'tl.to("#{an}ring",{{strokeDashoffset:{R0 * (1 - 0.31):.1f},duration:1.2,ease:"power2.out"}},{s5["start"] + 0.35:.3f});')
for k, (nm, v, mx, c) in enumerate(pills):
    at = s5["start"] + 0.5 + k * 0.18
    js(f'tl.to("#{an}b{k}",{{width:"{v / mx * 100:.0f}%",duration:0.8,ease:"power2.out"}},{at:.3f});')
    js(f'(function(){{const el=document.querySelector("#{an}p{k}");const o={{v:0}};tl.to(o,{{v:{v},duration:0.8,ease:"power2.out",onUpdate:()=>{{el.textContent=Math.round(o.v)+"/{mx}"}}}},{at:.3f});}})();')
al = uid("al"); add(f'<div id="{al}" class="alert" style="left:860px;top:1012px">!</div>')
js(f'tl.fromTo("#{al}",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(3)"}},{s5["start"] + 1.4:.3f});')
js(f'tl.to("#{al}",{{scale:1.25,duration:0.25,yoyo:true,repeat:5}},{s5["start"] + 1.7:.3f});'); hide(f"#{al}", s5["end"] - 0.2)
kw = [5, 7, 11]  # dónde / quién / qué
for k, wi in enumerate(kw):
    at = wt("analysis", wi) - 0.15
    js(f'tl.fromTo("#{an}k{k}",{{opacity:0,scale:.3,rotation:-10}},{{opacity:1,scale:1,rotation:0,duration:0.32,ease:"back.out(3)"}},{at:.3f});')
    kick(at + 0.1, 1.035)
cap(s5["start"], wt("analysis", 5) - 0.02, "Te hacemos un diagnóstico <g>gratis</g>", 88, 300, WS("analysis", 0, 4))
cap(wt("analysis", 5), wt("analysis", 10) - 0.02, "dónde sales, quién te adelanta", 74, 300, WS("analysis", 5, 9))
cap(wt("analysis", 10), s5["end"], "y qué <g>mejorar</g>", 104, 300, WS("analysis", 10, 12))
ob = uid("obj"); add(f'<div id="{ob}" class="objt" style="left:0;top:1170px;width:1080px">Objetivo: entrar en el top 3</div>')
pop(f"#{ob}", min(wt("analysis", 12) + 0.35, s5["end"] - 0.6), 0.3, y=20, sc=.8)
js(f'tl.to("#{an}",{{y:-8,duration:0.5,yoyo:true,repeat:{max(1, int((s5["end"] - s5["start"]) / 0.5))},ease:"sine.inOut"}},{s5["start"] + 0.5:.3f});')
for sel in (an, ob): hide(f"#{sel}", s5["end"] - 0.2)

# ================================================================== ESCENA 6: cierre
s6 = S["cta"]; e = "end"
add(f'''<div id="{e}" class="abs" style="left:0;top:{SAFE_T + 30}px;width:1080px;height:900px">
 <div id="{e}a" class="ecta">Diagnóstico <span id="{e}g" class="grc">GRATIS</span><br/>de tu negocio</div>
 <div id="{e}b" class="esub"><span class="clock"></span>en menos de 24 h laborables</div>
 <div id="{e}r" class="ego ring2"></div><div id="{e}c" class="ego">Pídelo aquí <img id="{e}h" class="hand" src="assets/img/hand.svg" alt=""/></div>
 <div id="{e}d" class="ebrand"><b>BRC Studio</b><span>brcstudio.es</span></div>
</div>''')
pop(f"#{e}a", s6["start"] + 0.02, 0.45, y=70, sc=.85); kick(s6["start"] + 0.1, 1.05)
pop(f"#{e}b", s6["start"] + 0.35, 0.35, y=30)
pop(f"#{e}c", wt("cta", 0) + 0.05, 0.4, y=40)
pop(f"#{e}d", s6["start"] + 0.9, 0.4, y=20)
js(f'tl.to("#{e}h",{{y:22,duration:0.32,yoyo:true,repeat:{int((TOTAL - s6["start"]) / 0.32)},ease:"sine.inOut"}},{s6["start"] + 0.6:.3f});')
js(f'tl.to("#{e}c",{{scale:1.06,duration:0.4,yoyo:true,repeat:{int((TOTAL - s6["start"] - 1) / 0.4)},ease:"sine.inOut"}},{s6["start"] + 1.0:.3f});')
accent(s6["start"] + 0.1, "soft")
js(f'tl.fromTo("#{e}g",{{scale:2.6,rotation:-14}},{{scale:1,rotation:-3,duration:0.3,ease:"back.out(2.4)",immediateRender:false}},{s6["start"] + 0.2:.3f});')
js(f'tl.to("#{e}g",{{scale:1.1,rotation:2,duration:0.35,yoyo:true,repeat:{int((TOTAL - s6["start"]) / 0.35)},ease:"sine.inOut"}},{s6["start"] + 0.6:.3f});')
burst(700, 400, s6["start"] + 0.35, GREEN, 18, 260)
for k in range(int((TOTAL - s6["start"]) / 0.7)):
    burst(540 + (-260 if k % 2 else 260), 840, s6["start"] + 0.5 + k * 0.7, GREEN if k % 2 else AMBER, 8, 110)
js(f'tl.set("#{e}r",{{opacity:0}},0);tl.fromTo("#{e}r",{{opacity:.7,scale:1}},{{opacity:0,scale:1.35,duration:0.9,ease:"power2.out",immediateRender:false,repeat:{int((TOTAL - s6["start"]) / 0.9)}}},{wt("cta", 0) + 0.3:.3f});')

shine(f"#{ph} .pscreen", S["hook"]["start"] + 2.0, S["seven"]["end"])
for gid_, sid_ in ((ga, "gauge"), (gb, "gauge")): shine(f"#{gid_}", S[sid_]["start"], S[sid_]["end"], 1.3)
shine(f"#{an}", s5["start"], s5["end"], 1.3)
# deriva lenta de cámara en cada escena (algo se mueve siempre)
for s_ in SCENES:
    js(f'tl.fromTo("#drift",{{scale:1}},{{scale:1.035,duration:{s_["dur"]:.3f},ease:"none",immediateRender:false}},{s_["start"]:.3f});')
# fondo vivo: puntos que derivan
js('tl.fromTo("#dots",{backgroundPosition:"0px 0px"},{backgroundPosition:"0px -240px",duration:%.2f,ease:"none"},0);' % TOTAL)

# ------------------------------------------------------------------ audio
SRA = 44100
def write(path, x, sr):
    x = np.clip(x, -1, 1)
    with wave.open(path, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes())
vo = np.zeros(int((TOTAL + 0.5) * SR))
for st, x in voice_parts:
    a = int(st * SR); vo[a:a + len(x)] += x[:max(0, len(vo) - a)]
write(os.path.join(ENG, "assets/audio/voice.wav"), vo * 0.95, SR)
nA = int((TOTAL + 0.5) * SRA); tt = np.arange(nA) / SRA; fx = np.zeros(nA)
pad = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((110, 1), (164.8, .7), (220, .5), (277.2, .3)))
pad *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 5)) * np.minimum(tt / 0.8, 1) * np.clip((TOTAL - tt) / 1.0, 0, 1)
fx += pad * 0.03
bt = 60 / 100
for k in range(int(TOTAL / bt)):  # pulso grave muy suave, sin platillos
    a = int(k * bt * SRA); m = int(0.25 * SRA); q = np.arange(m) / SRA
    fx[a:a + m] += (np.sin(2 * np.pi * (50 + 50 * np.exp(-q * 30)) * q) * np.exp(-q / 0.1) * 0.12)[:max(0, nA - a)]
if PUNCH:  # cada transición cae en un golpe: swish + bong; crash y riser en el cierre
    for s_c in SCENES[1:]:
        # Jose (5-dic): el barrido potente solo en la PRIMERA transición (gancho → escena 2); en el resto, suave.
        _first = s_c is SCENES[1]
        _wf = cfg.get("whoosh", "first")
        if cfg.get("sfx_soft", True) and (_wf == "all" or (_wf == "first" and _first)): accent(s_c["start"] - 0.22, "whoosh")
        else: accent(s_c["start"] - 0.2, "swish")
        accent(s_c["start"], "crash" if s_c["id"] == "cta" else "bong")
        if s_c["id"] == "cta": accent(s_c["start"] - 0.6, "riser")
_rg = np.random.default_rng(3)
def _sfx(kind):
    def q_(d): return np.arange(int(d * SRA)) / SRA
    if kind == "thud":
        q = q_(0.4); return np.sin(2 * np.pi * (55 + 90 * np.exp(-q * 26)) * q) * np.exp(-q / 0.11) * 0.55
    if kind == "soft":
        q = q_(0.4); return sum(np.sin(2 * np.pi * f * q) for f in (523.3, 659.3, 784.0)) / 3 * np.exp(-q / 0.3) * 0.16
    if kind == "bong":
        q = q_(0.9); parts = ((220, 1.0, 0.5), (440 * 1.19, 0.5, 0.32), (220 * 2.76, 0.35, 0.2), (220 * 5.4, 0.18, 0.09))
        return sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q / d) for f, a, d in parts) * np.minimum(q / 0.002, 1) * 0.55 * 0.32
    if kind == "crash":
        q = q_(1.1); no = _rg.standard_normal(len(q)); hi = no - np.convolve(no, np.ones(8) / 8, mode="same")
        boom = np.sin(2 * np.pi * (48 + 70 * np.exp(-q * 25)) * q) * np.exp(-q / 0.18)
        return (hi * np.exp(-q / 0.35) * (0.2 if cfg.get("sfx_soft", True) else 0.55) + boom * 0.8) * np.minimum(q / 0.001, 1) * 0.32
    if kind == "boom":
        q = q_(0.35); return np.sin(2 * np.pi * (52 + 90 * np.exp(-q * 30)) * q) * np.exp(-q / 0.12) * 0.5
    if kind == "riser":
        q = q_(0.6); k = np.linspace(0, 1, len(q)); no = _rg.standard_normal(len(q)); lp = np.convolve(no, np.ones(30) / 30, mode="same")
        return (lp * (1 - k) + (no - lp) * k) * k ** 2 * 0.8 * 0.22
    if kind == "swish":
        q = q_(0.24); k = np.linspace(0, 1, len(q)); no = _rg.standard_normal(len(q))
        bp = np.convolve(no, np.ones(4) / 4, mode="same") - np.convolve(no, np.ones(24) / 24, mode="same")
        return bp * np.sin(np.pi * k) ** 2 * 0.5 * 0.45
    if kind == "whoosh":   # barrido grave (no agudo) para las transiciones: ruido filtrado 200–2500 Hz con subida y caída
        q = q_(0.38); k = np.linspace(0, 1, len(q)); no = _rg.standard_normal(len(q))
        bp = np.convolve(no, np.ones(10) / 10, mode="same") - np.convolve(no, np.ones(120) / 120, mode="same")
        return bp * np.sin(np.pi * k ** 0.7) ** 2 * 0.9
    if kind == "pop":
        q = q_(0.12); return np.sin(2 * np.pi * (900 - 500 * q / 0.12) * q) * np.exp(-q / 0.03) * 0.22
    if kind == "tick" and cfg.get("sfx_soft", True): return np.zeros(1)   # sin clics agudos (norma 4-dic)
    if kind == "tick":
        q = q_(0.03); return np.sin(2 * np.pi * 2400 * q) * np.exp(-q / 0.006) * 0.08
    return np.zeros(1)
_rank = {"whoosh": 0, "crash": 5, "thud": 4, "boom": 4, "bong": 3, "riser": 0, "swish": 0, "soft": 2, "pop": 1, "tick": 0}
_keep = []
for at, kind in sorted(ACC):  # sin amontonar: en 0,12 s solo el golpe más fuerte (riser/swish/tick siempre)
    if _rank[kind] and any(abs(at - a2) < 0.12 and _rank[k2] for a2, k2 in _keep):
        j = next(i_ for i_, (a2, k2) in enumerate(_keep) if abs(at - a2) < 0.12 and _rank[k2])
        if _rank[kind] > _rank[_keep[j][1]]: _keep[j] = (at, kind)
        continue
    _keep.append((at, kind))
for at, kind in _keep:
    if at < 0 or at > TOTAL: continue
    s_ = _sfx(kind); a = int(at * SRA)
    fx[a:a + len(s_)] += s_[:max(0, nA - a)]
if cfg.get("sfx_soft", True):   # norma de Jose (4-dic): sin agudos que saturen → paso bajo suave a ~4,5 kHz
    _X = np.fft.rfft(fx); _f = np.fft.rfftfreq(len(fx), 1 / SRA); _X *= np.clip(1 - (_f - 4500) / 2500, 0, 1) ** 2; fx = np.fft.irfft(_X, len(fx))
write(os.path.join(ENG, "assets/audio/fx.wav"), fx, SRA)

# ------------------------------------------------------------------ HTML
os.makedirs(os.path.join(ENG, "assets/img"), exist_ok=True)
import shutil; shutil.copy(os.path.join(HERE, "base/assets/hand.svg"), os.path.join(ENG, "assets/img/hand.svg"))
CSS = f'''
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2");}}
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans-ext.woff2") format("woff2");unicode-range:U+0100-02AF,U+1E00-1EFF;}}
@font-face{{font-family:"Inter";src:url("assets/fonts/inter500.woff2") format("woff2");font-weight:500;}}
@font-face{{font-family:"Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{BG}}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:"Inter",sans-serif;color:{INK};background:radial-gradient(1200px 900px at 50% 40%,#FFFFFF 0%,{BG} 60%,#ECEAE4 100%)}}
#dots{{position:absolute;inset:0;background-image:radial-gradient(#11131714 2px,transparent 2.5px);background-size:40px 40px;opacity:.7}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%}}
#flash{{position:absolute;inset:0;opacity:0;pointer-events:none;mix-blend-mode:multiply}}
.abs{{position:absolute}}
.cap{{position:absolute;left:50px;width:980px;text-align:center;font-family:"Cal Sans","Inter",sans-serif;line-height:1.04;letter-spacing:-.015em;opacity:0;z-index:20;text-shadow:0 2px 0 #fff}}
.cap .w{{display:inline-block}}
.ej{{display:inline-block;font:700 20px "Inter";color:#5E636B;background:#F1EFEA;border:1.5px solid #DEDBD4;border-radius:999px;padding:2px 10px;margin-left:10px;vertical-align:middle;letter-spacing:.02em}}
.card{{background:#fff;border-radius:40px;box-shadow:0 30px 80px rgba(17,19,23,.14),0 4px 0 #E6E3DD}}
/* ---- móvil */
.pframe{{position:absolute;inset:0;border-radius:72px;padding:14px;background:linear-gradient(145deg,#3A3D44,#16181C 40%,#2C2F35 70%,#0D0E10);box-shadow:0 50px 90px rgba(0,0,0,.32),inset 0 0 0 2px #50545C}}
.pscreen{{position:relative;width:100%;height:100%;border-radius:60px;overflow:hidden;background:#fff}}
.status{{position:absolute;left:0;top:0;width:100%;height:58px;z-index:5;display:flex;align-items:center;justify-content:space-between;padding:0 38px;font:700 22px "Inter"}}
.isl{{position:absolute;left:50%;top:12px;width:120px;height:34px;margin-left:-60px;border-radius:20px;background:#000}}
.sig{{display:flex;gap:3px;align-items:flex-end}}.sig i{{width:5px;background:#111;border-radius:2px}}.sig i:nth-child(1){{height:7px}}.sig i:nth-child(2){{height:10px}}.sig i:nth-child(3){{height:13px}}.sig i:nth-child(4){{height:16px}}
.pmap{{position:absolute;left:0;top:0;width:100%;height:330px}}
.mpin{{position:absolute;filter:drop-shadow(0 6px 6px rgba(0,0,0,.25))}}
.ring{{position:absolute;left:140px;top:247px;width:50px;height:50px;margin:-25px 0 0 0;border-radius:50%;border:4px solid {RED};opacity:0}}
.psearch{{position:absolute;left:22px;top:66px;width:348px;height:62px;border-radius:31px;background:#fff;box-shadow:0 6px 18px rgba(0,0,0,.16);display:flex;align-items:center;gap:10px;padding:0 18px;font:500 22px "Inter";white-space:nowrap;overflow:hidden;z-index:4}}
.pej{{position:absolute;right:18px;top:138px;z-index:4}}.cur{{display:inline-block;width:2px;height:28px;background:#1A73E8;margin-left:-8px}}
.sheet{{position:absolute;left:0;top:300px;width:100%;height:420px;background:#fff;border-radius:34px 34px 0 0;box-shadow:0 -8px 24px rgba(0,0,0,.08);overflow:hidden}}
.grab{{width:60px;height:6px;border-radius:3px;background:#D5D7DB;margin:12px auto 6px}}
.list{{position:relative;padding:0 14px}}
.row{{position:relative;display:flex;align-items:center;gap:12px;padding:12px 12px;border-radius:20px;margin-bottom:6px;background:#fff;height:112px}}
.row.comp{{background:#EAF7EF}}.row.me{{background:#fff;outline:3px solid {RED}}}
.rk{{font:700 26px "Cal Sans";width:24px;color:#9AA0A8}}.row.comp .rk{{color:{GREEN}}}.row.me .rk{{color:{RED}}}
.av{{width:58px;height:58px;border-radius:16px;flex:none}}
.rt{{flex:1;min-width:0}}.rt b{{font:700 24px "Inter";white-space:nowrap}}.rt .ej{{font-size:15px;padding:1px 7px;margin-left:6px}}
.rs svg{{flex:none}}.rs{{display:flex;align-items:center;gap:2px;font:500 18px "Inter";color:#5E636B;margin-top:4px;white-space:nowrap}}.rn{{font-weight:700;color:{INK};margin-right:4px}}.rc{{margin-left:4px}}
.ro{{font:500 16px "Inter";color:{GREEN};margin-top:2px}}
.call{{width:56px;height:56px;border-radius:50%;background:#1A73E8;display:flex;align-items:center;justify-content:center;flex:none}}
.row.me .call{{background:#B9BDC4}}
.glare{{position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.0) 40%,rgba(255,255,255,.35) 48%,rgba(255,255,255,0) 56%);pointer-events:none}}
.top3{{position:absolute;left:-34px;top:338px;width:12px;height:356px;border-radius:6px;background:{GREEN};opacity:0;transform-origin:50% 0}}
.top3 span{{position:absolute;right:26px;top:150px;white-space:nowrap;font:700 30px "Inter";color:{GREEN};transform:rotate(-90deg);transform-origin:right center}}
.stamp{{position:absolute;z-index:15;opacity:0;padding:14px 30px 10px;border:8px solid {RED};border-radius:22px;color:{RED};background:rgba(255,255,255,.92);text-align:center;box-shadow:0 14px 40px rgba(229,72,77,.3)}}
.stamp b{{display:block;font:400 150px/0.9 "Cal Sans"}}.stamp small{{display:block;font:700 26px "Inter";letter-spacing:.06em;text-transform:uppercase}}
/* ---- velocímetro */
.gcard{{width:460px;height:610px;background:#fff;border-radius:44px;box-shadow:0 30px 80px rgba(17,19,23,.14),0 4px 0 #E6E3DD;padding:28px 30px;opacity:0}}
.glabel{{display:flex;align-items:center;gap:12px;font:700 34px "Inter";margin-bottom:6px}}.glabel i{{width:18px;height:18px;border-radius:50%}}
.gval{{text-align:center;margin-top:-70px}}.gval b{{font:400 120px/1 "Cal Sans"}}.gval span{{font:700 34px "Inter";color:#9AA0A8;margin-left:6px}}
.gsub{{text-align:center;font:500 22px "Inter";color:{MUTED};margin-top:14px}}.gsub .ej{{font-size:16px}}
.vs{{position:absolute;width:100px;height:100px;margin-left:-50px;border-radius:50%;background:{INK};color:#fff;font:400 44px/100px "Cal Sans";text-align:center;z-index:12;opacity:0;box-shadow:0 12px 30px rgba(0,0,0,.25)}}
.upb{{position:absolute;opacity:0;font:400 72px "Cal Sans";color:#fff;background:{GREEN};padding:8px 26px;border-radius:24px;box-shadow:0 14px 34px rgba(24,160,88,.4);z-index:12}}
/* ---- gráfica */
.chead{{display:flex;align-items:center;font:700 34px "Inter"}}
.legend{{display:flex;gap:28px;margin:12px 0 4px;font:700 26px "Inter"}}.legend i{{display:inline-block;width:22px;height:22px;border-radius:6px;margin-right:10px;vertical-align:-3px}}
.cval{{position:absolute;font:400 64px "Cal Sans";opacity:0}}
.gaplab{{position:absolute;left:360px;top:270px;opacity:0;background:{RED};color:#fff;font:700 30px "Inter";padding:10px 20px;border-radius:16px;box-shadow:0 12px 30px rgba(229,72,77,.35)}}.gaplab b{{font-family:"Cal Sans";font-weight:400;font-size:38px}}
/* ---- análisis */
.ahead{{display:flex;align-items:center;font:700 34px "Inter";margin-bottom:16px}}
.arow1{{display:flex;align-items:center;gap:30px}}
.aside b{{display:block;font:400 56px "Cal Sans"}}.aside span{{font:500 28px "Inter";color:{MUTED}}}
.pils{{margin-top:14px}}.pil{{margin:16px 0}}.pt{{display:flex;justify-content:space-between;font:700 28px "Inter"}}.pt b{{font-family:"Cal Sans";font-weight:400;font-size:32px}}
.pbar{{height:20px;border-radius:10px;background:#ECEAE5;margin-top:8px;overflow:hidden}}.pbar i{{display:block;height:100%;border-radius:10px}}
.chips{{display:flex;gap:12px;flex-wrap:wrap;margin-top:20px}}
.chip{{display:inline-flex;align-items:center;gap:8px;background:{INK};color:#fff;font:700 26px "Inter";padding:12px 20px 12px 14px;border-radius:999px;opacity:0}}
/* ---- cierre */
.objt{{position:absolute;text-align:center;font:700 30px "Inter";color:{MUTED};opacity:0}}
.rlab{{position:absolute;z-index:9;display:flex;align-items:center;gap:10px;font:700 32px "Inter";background:#fff;padding:8px 18px;border-radius:999px;box-shadow:0 8px 20px rgba(0,0,0,.1)}}.rlab i{{width:16px;height:16px;border-radius:50%}}
.pum{{position:absolute;z-index:22;opacity:0;font:400 96px/1 "Cal Sans";color:#fff;background:{AMBER};padding:18px 30px 10px;border-radius:30px;box-shadow:0 16px 40px rgba(240,160,32,.45)}}
.spd{{position:absolute;z-index:8;height:12px;border-radius:6px;background:#CFC6B5;opacity:0;transform-origin:0 50%}}
.grc{{display:inline-block;color:#fff;background:{GREEN};padding:10px 28px 0;border-radius:26px;box-shadow:0 18px 40px rgba(24,160,88,.45),0 7px 0 #0F7A40}}
.ecta{{position:absolute;left:0;top:40px;width:1080px;text-align:center;font:400 92px/1.05 "Cal Sans";opacity:0}}
.esub{{position:absolute;left:0;top:320px;width:1080px;text-align:center;font:700 52px "Inter";color:{MUTED};opacity:0}}
.ego{{position:absolute;left:290px;top:470px;width:500px;text-align:center;font:700 70px "Inter";color:#fff;background:{GREEN};border-radius:999px;padding:24px 0;box-shadow:0 22px 50px rgba(24,160,88,.4);opacity:0}}
.ring2{{background:transparent;border:6px solid {GREEN};box-shadow:none;height:136px}}
.toast{{position:absolute;z-index:14;opacity:0;width:480px;display:flex;align-items:center;gap:14px;padding:16px 18px;border-radius:28px;background:rgba(250,250,250,.94);box-shadow:0 18px 40px rgba(0,0,0,.18);backdrop-filter:blur(8px)}}
.toast .tic{{width:54px;height:54px;border-radius:14px;background:{GREEN};display:flex;align-items:center;justify-content:center;flex:none}}
.toast b{{display:block;font:700 24px "Inter"}}.toast span{{font:500 21px "Inter";color:#4A4F57}}.toast em{{font-style:normal;font-weight:700;color:{GREEN}}}.toast i{{margin-left:auto;align-self:flex-start;font:500 18px "Inter";color:#8A8F98;font-style:normal}}
.plus{{position:absolute;z-index:14;opacity:0;font:700 28px "Inter";color:#fff;background:{GREEN};padding:8px 16px;border-radius:999px;box-shadow:0 10px 24px rgba(24,160,88,.35);white-space:nowrap}}
.plus.zero{{background:#8E939B;box-shadow:0 10px 24px rgba(0,0,0,.15)}}
.alert{{position:absolute;z-index:14;opacity:0;width:52px;height:52px;border-radius:50%;background:{RED};color:#fff;font:400 38px/52px "Cal Sans";text-align:center;box-shadow:0 8px 20px rgba(229,72,77,.4)}}
#drift{{position:absolute;inset:0;transform-origin:50% 50%}}
.hk1{{font:400 128px/1 "Cal Sans";letter-spacing:-.02em}}.hk1 span,.hk2 span{{display:inline-block}}
.hk2{{font:400 168px/1.02 "Cal Sans";letter-spacing:-.02em;margin-top:14px}}
.sab{{display:inline-block;font:400 150px/1 "Cal Sans";color:#fff;background:{RED};padding:26px 46px 18px;border-radius:34px;box-shadow:0 26px 60px rgba(229,72,77,.45),0 8px 0 #B8323A}}
.pt{{position:absolute;z-index:16;opacity:0;pointer-events:none}}
.shine{{position:absolute;left:0;top:-20%;width:160px;height:140%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0));transform:skewX(-18deg);pointer-events:none;z-index:30}}
.gcard,.card,.pscreen{{overflow:hidden}}
.alert.big{{width:84px;height:84px;font-size:60px;line-height:84px}}
.stamp.green{{border-color:{GREEN};color:{GREEN}}}
.rkp{{position:absolute;left:0;width:700px;height:58px;border-radius:18px;background:#fff;box-shadow:0 8px 20px rgba(0,0,0,.08);font:700 30px/58px "Inter";padding:0 22px}}.rkp b{{font-family:"Cal Sans";font-weight:400;margin-right:12px}}
.rkp.me{{color:{RED}}}
.hand{{width:80px;height:80px;vertical-align:-16px;margin-left:6px;display:inline-block}}
.ebrand{{position:absolute;left:0;top:720px;width:1080px;display:flex;flex-direction:column;align-items:center;gap:4px;opacity:0}}
.ebrand b{{font:400 64px "Cal Sans"}}.ebrand span{{font:500 34px "Inter";color:{MUTED}}}
'''
js_all = "\n".join(JS)
page = f'''<!doctype html>
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width={W}, height={H}"/>
<script src="assets/js/gsap.min.js"></script><style>{CSS}{globals().get("EXTRA_CSS", "")}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="{W}" data-height="{H}">
<div id="dots"></div><div id="cam"><div id="drift">{"".join(HTML)}</div></div><div id="flash"></div>
<audio id="vo" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="0.8"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.set("#flash",{{opacity:0}},0);
{js_all}
tl.set({{}},{{}},{TOTAL:.3f});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''
open(os.path.join(ENG, "index.html"), "w").write(page)
json.dump({"total": TOTAL, "scenes": [{k: s[k] for k in ("id", "start", "end", "tts")} for s in SCENES]}, open(os.path.join(ENG, "timing.json"), "w"), ensure_ascii=False, indent=1)
print(f"built (ad) {TOTAL} s, {'ElevenLabs' if KEY else 'borrador sin voz'}")
