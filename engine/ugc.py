#!/usr/bin/env python3
"""Formato "Robot UGC" (14-nov, Jose): pantalla partida, demo arriba, robots hablando a cámara abajo.

Dos personajes: el robot bueno (voz Salva) y su hermano malo (voz "BRC Robot Malo (rasposa)" con filtro
metálico). Cada línea del guion la dice uno de los dos; el que habla se pone en el centro, el otro se aparta.
Gancho en los 3 primeros segundos con un truco del robot (de momento: "toctoc", el robot pegado al cristal).

Uso: python3 engine/ugc.py scripts/<guion>.json   (luego: cd engine && npx hyperframes render)
Guion: {"type": "ugc", "hook": {"trick": "toctoc", "text": "¿ESTÁS AHÍ?"},
        "lines": [{"who": "bueno"|"malo", "text": "...", "hero": "palabra", "top": "code|prompt|secret|lint|cta",
                   "data": {...}, "zoom": true}], "keyword": "MÁQUINA"}
"""
import json, os, sys, wave, subprocess, hashlib, html, base64, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import mascot as M

W, H, SR = 1080, 1920, 24000
cfg = json.load(open(sys.argv[1]))
conf = json.load(open(os.path.join(ROOT, "..", "config.json")))
KEY = os.environ.get("ELEVENLABS_API_KEY")
USE_EL = bool(KEY) and not os.environ.get("DRAFT_VOICE")
VOICES = {"bueno": cfg.get("voice_bueno", os.environ.get("UGC_VOICE_BUENO") or "jO0J4JPBYECaqJV4pJud"),
          "malo": cfg.get("voice_malo", "K7ykBLcVGdcdqzV6ts0S")}
KOKORO = {"bueno": "em_alex", "malo": "em_santa"}
SETTINGS = {"bueno": {"stability": 0.62, "similarity_boost": 0.80, "style": 0.12, "use_speaker_boost": True, "speed": 1.0},
            "malo": {"stability": 0.40, "similarity_boost": 0.80, "style": 0.45, "use_speaker_boost": True, "speed": 1.0}}
ROBOT_FX = ("highpass=f=170,equalizer=f=1600:t=q:w=1.2:g=5,"
            "aecho=0.8:0.6:6:0.28,acompressor=threshold=-18dB:ratio=3")
ISO_CSS = open(os.path.join(ROOT, "iso/iso.css")).read()
ACC, MAL, INK, PAPER, GOOD = "#7C5CFF", "#E5484D", "#141518", "#F4F0E8", "#2FBF71"
e = html.escape
CACHE = os.path.join(ROOT, "assets/audio/cache"); os.makedirs(CACHE, exist_ok=True)


# ------------------------------------------------------------------ voice
def read_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if sr != SR:
        x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr)), np.arange(len(x)), x)
    return x


def fix_es(t):  # "video" sin tilde lo lee "vidéo": siempre "vídeo"
    import re as _re
    return _re.sub(r"\b([vV])ideo", lambda m: m.group(1) + "ídeo", t)


def tts(who, text, prev, nxt):
    text, prev, nxt = fix_es(text), fix_es(prev) if prev else prev, fix_es(nxt) if nxt else nxt
    eng = ("el" + VOICES[who] + json.dumps(SETTINGS[who], sort_keys=True)) if USE_EL else ("ko" + KOKORO[who])
    h = hashlib.sha1((text + eng + who).encode()).hexdigest()[:12]
    raw, out = f"{CACHE}/u{h}.raw.wav", f"{CACHE}/u{h}.wav"
    al = None
    if not os.path.exists(out):
        if USE_EL:
            body = {"text": text, "model_id": conf.get("elevenlabs_model", "eleven_multilingual_v2"),
                    "voice_settings": SETTINGS[who]}
            if prev: body["previous_text"] = prev
            if nxt: body["next_text"] = nxt
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}/with-timestamps?output_format=pcm_24000",
                data=json.dumps(body).encode(), headers={**({} if KEY == "proxy" else {"xi-api-key": KEY}), "Content-Type": "application/json"})
            res = json.loads(urllib.request.urlopen(req, timeout=120).read())
            json.dump(res.get("alignment") or {}, open(out[:-4] + ".json", "w"))
            with wave.open(raw, "w") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(base64.b64decode(res["audio_base64"]))
        else:
            subprocess.run(["npx", "--yes", "hyperframes@0.9.10", "tts", text, "--voice", KOKORO[who], "-o", raw],
                           cwd=ROOT, check=True, capture_output=True)
        af = ROBOT_FX if who == "malo" else "anull"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "1", out], check=True)
    if os.path.exists(out[:-4] + ".json"):
        al = json.load(open(out[:-4] + ".json"))
    x = read_wav(out)
    if al and al.get("character_end_times_seconds"):
        x = breath_gate(x, al)
    return x, al


def breath_gate(x, al):
    """Silence everything between words (breaths, gasps, mouth noise). 12 ms fades, words untouched."""
    cs, ts, te = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    keep = np.zeros(len(x)); ws = None
    for c, a, b in zip(cs + [" "], ts + [0], te + [0]):
        if not c.isspace() and ws is None: ws = a
        if c.isspace() and ws is not None:
            keep[max(0, int((ws - 0.035) * SR)): min(len(x), int((pe + 0.06) * SR))] = 1; ws = None
        if not c.isspace(): pe = b
    f = int(0.012 * SR); k = np.ones(f) / f
    keep = np.clip(np.convolve(keep, k, "same"), 0, 1)
    return x * keep


def word_times(text, x, al, cut):
    words = text.split()
    starts = []
    if al:
        prev = " "
        for c, t in zip(al.get("characters") or [], al.get("character_start_times_seconds") or []):
            if not c.isspace() and prev.isspace(): starts.append(t)
            prev = c
    if len(starts) == len(words):
        return [max(0.0, t - cut / SR) for t in starts]
    dur = len(x) / SR; wts = [len(w) + 2 for w in words]; tot = sum(wts); acc = 0; out = []
    for w_ in wts:
        out.append(dur * 0.92 * acc / tot); acc += w_
    return out


def trim(x, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x, 0
    a = max(0, idx[0] - 200)
    tail = np.where(np.abs(x) > 0.03)[0]          # cut breaths and room tone at the end: fast transitions
    return x[a: max(idx[0] + 1, tail[-1]) + int(0.06 * SR)], a


lines = cfg["lines"]
HOOK_LEAD = 0.15 if cfg.get("hook", {}).get("trick") == "split" else 0.42   # the knocks happen before the first word
t = HOOK_LEAD
vg = np.zeros(int(180 * SR)); vb = np.zeros_like(vg)
for i, L in enumerate(lines):
    x, al = tts(L["who"], L["text"], lines[i - 1]["text"] if i else "", lines[i + 1]["text"] if i + 1 < len(lines) else "")
    x, cut = trim(x)
    if i > 0:
        t += 0.04 if lines[i - 1]["who"] == L["who"] else 0.08
    L["start"] = round(t, 3); L["dur"] = round(len(x) / SR, 3)
    L["wt"] = [round(L["start"] + r, 3) for r in word_times(L["text"], x, al, cut)]
    (vg if L["who"] == "bueno" else vb)[int(t * SR): int(t * SR) + len(x)] += x
    t += len(x) / SR
TOTAL = round(t + 0.9, 3)
n = int(TOTAL * SR); vg, vb = vg[:n], vb[:n]
for i, L in enumerate(lines):
    L["end"] = lines[i + 1]["start"] if i + 1 < len(lines) else TOTAL

# ------------------------------------------------------------------ fx bed (no whooshes, no beeps)
tt = np.arange(n) / SR
fx = np.zeros(n)
def place(sig, at, g):
    a = int(at * SR); b = min(n, a + len(sig)); fx[a:b] += sig[:b - a] * g
def knock():  # knuckle on glass: short low thud + glassy click
    m = int(0.16 * SR); k = np.arange(m) / SR
    thud = np.sin(2 * np.pi * (140 + 260 * np.exp(-k * 60)) * k) * np.exp(-k / 0.035)
    click = np.sin(2 * np.pi * 2300 * k) * np.exp(-k / 0.006) * 0.35
    return thud + click
def slide(d=0.46):  # metal pole friction, getting faster until the landing
    m = int(d * SR); k = np.arange(m) / SR
    rng = np.random.default_rng(7); nz = rng.standard_normal(m)
    out = np.zeros(m)
    for f0 in (900, 1750, 2600, 3900):  # resonant metal partials sweeping up with the speed
        f = f0 * (1 + 0.6 * k / d); ph = 2 * np.pi * np.cumsum(f) / SR
        out += np.sin(ph) * (0.5 if f0 == 900 else 0.25)
    out = out * (0.55 + 0.45 * np.abs(np.convolve(nz, np.ones(40) / 40, "same")) * 4) + nz * 0.35
    env = np.minimum(k / 0.03, 1) * (0.4 + 0.6 * k / d) * np.clip((d - k) / 0.015, 0, 1)
    return np.tanh(out * env * 1.4) * 0.8
def pluck(f0):  # soft marimba-like note
    m = int(0.35 * SR); k = np.arange(m) / SR
    sig = (np.sin(2 * np.pi * f0 * k) + 0.35 * np.sin(2 * np.pi * f0 * 4 * k) * np.exp(-k / 0.02))
    return sig * np.minimum(k / 0.004, 1) * np.exp(-k / 0.11)
def thump():
    m = int(0.3 * SR); k = np.arange(m) / SR
    return np.sin(2 * np.pi * (55 + 60 * np.exp(-k * 30)) * k) * np.minimum(k / 0.002, 1) * np.exp(-k / 0.09)
KNOCKS = [0.02, 0.24] if cfg.get("hook", {}).get("trick", "toctoc") == "toctoc" else []
for k in KNOCKS: place(knock(), k, 0.9)
pad = sum(np.sin(2 * np.pi * f * tt) for f in (55, 82.4, 110, 164.8)) / 4
pad *= (0.6 + 0.4 * np.sin(2 * np.pi * tt / 6)) * np.minimum(tt / 1.0, 1) * np.clip((TOTAL - tt) / 0.8, 0, 1)
fx += pad * 0.045
for L in lines:
    if L.get("zoom"): place(thump(), L["start"] - 0.05, 0.5)
POLE = None if cfg.get("cameos") else next((L for L in lines if L["who"] == "malo"), None)
def wav(p, x):
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
os.makedirs(os.path.join(ROOT, "assets/audio"), exist_ok=True)
wav(os.path.join(ROOT, "assets/audio/voice.wav"), (vg + vb) * 0.95)

# ------------------------------------------------------------------ robots
def evil_svg():
    s = M.svg(MAL, "b")
    s = s.replace('<g id="b-ant"', '<g id="b-ant" opacity="0"', 1)
    mohawk = ('<path d="M150 150 L178 66 L204 140 L230 52 L256 140 L282 66 L310 150 Z" fill="#E5484D" stroke="#141518" stroke-width="7" stroke-linejoin="round"/>')
    brows = ('<path d="M150 206 L206 224" stroke="#E5484D" stroke-width="12" stroke-linecap="round"/>'
             '<path d="M310 206 L254 224" stroke="#E5484D" stroke-width="12" stroke-linecap="round"/>')
    cig = ('<g id="b-cig"><rect x="262" y="334" width="74" height="13" rx="5" fill="#d9d4cc" stroke="#141518" stroke-width="4" transform="rotate(14 262 340)"/>'
           '<circle cx="334" cy="358" r="8" fill="#FF8A3D" stroke="#141518" stroke-width="3"/>'
           '<path d="M268 346 q-14 10 -6 22" stroke="#141518" stroke-width="4" fill="none"/></g>')
    s = s.replace('<path id="b-mo" d="" fill="#fff"/>', '<path id="b-mo" d="" fill="#fff"/>' + brows + cig, 1)
    s = s.replace('<g id="b-head" transform="rotate(0 230 420)">', '<g id="b-head" transform="rotate(0 230 420)">' + mohawk, 1)
    jacket = ('<path d="M96 520 Q96 430 170 430 L196 430 L220 600 L200 810 L150 810 Q96 810 96 740 Z" fill="#1C1D21" stroke="#141518" stroke-width="7"/>'
              '<path d="M364 520 Q364 430 290 430 L264 430 L240 600 L260 810 L310 810 Q364 810 364 740 Z" fill="#1C1D21" stroke="#141518" stroke-width="7"/>'
              '<circle cx="128" cy="560" r="7" fill="#9aa"/><circle cx="332" cy="560" r="7" fill="#9aa"/>')
    s = s.replace('<text x="230" y="551"', jacket + '<text x="230" y="551"', 1)
    can = ('<g transform="translate(-34 -10)"><rect x="0" y="0" width="68" height="104" rx="10" fill="#E8B23A" stroke="#141518" stroke-width="5"/>'
           '<rect x="0" y="34" width="68" height="40" fill="#141518"/>'
           '<text x="34" y="62" text-anchor="middle" font-family="BRC Display" font-size="24" fill="#E8B23A">10W40</text>'
           '<rect x="40" y="-12" width="18" height="16" rx="3" fill="#bbb" stroke="#141518" stroke-width="4"/></g>')
    s = s.replace('<g id="b-afin"', can + '<g id="b-afin"', 1)
    return s


def rig_js(mid, var):
    js = M.render_js(mid)
    js = js.replace("const R =", f"const {var} =").replace("R.look_x = 0; R.look_y = 0;", f"{var}.look_x = 0; {var}.look_y = 0;")
    js = js.replace("const $m = id =>", f"const $m{var} = id =>").replace("$m(", f"$m{var}(")
    js = js.replace("function rig()", f"function rig{var}()")
    import re
    js = re.sub(r"\bR\.", f"{var}.", js)
    return js


JS = []
def j(s): JS.append(s)
P = M.POSES
state = {"G": dict(P["idle"]), "B": dict(P["idle"])}
def pose(var, name, at, dur=0.24, extra=None):
    cur = state[var]; nxt = dict(P[name]) if name in P else dict(cur)
    if extra: nxt.update(extra)
    frm = ",".join(f"{k}:{v}" for k, v in cur.items()); too = ",".join(f"{k}:{v}" for k, v in nxt.items())
    j(f'tl.fromTo({var},{{{frm}}},{{{too},duration:{dur},ease:"back.out(1.9)",onUpdate:rig{var},immediateRender:false}},{at:.3f});')
    j(f'tl.fromTo({var},{{sq:{nxt["sq"] * 0.93:.3f}}},{{sq:{nxt["sq"]},duration:0.4,ease:"elastic.out(1,0.35)",onUpdate:rig{var},immediateRender:false}},{at + 0.04:.3f});')
    state[var] = nxt

# stage positions (wrapper boxes 414 x 837, robot scale 0.9)
RW, RH = 414, 837
CENTER = (540 - RW / 2, 1075)
SIDE = {"G": (40 - 40, 1260), "B": (1080 - RW + 40, 1260)}
FACE = (RW / 2, 250)                       # face point inside the wrapper
POS = {}
def goto(var, x, y, sc, at, dur=0.35, ease="expo.out", z=None):
    """Explicit fromTo between known positions, never two moves of one robot at once (seek-safe)."""
    cur = POS.get(var)
    if cur is None:
        j(f'tl.set("#w{var}",{{left:{x:.1f},top:{y:.1f},scale:{sc}{"," + "zIndex:" + str(z) if z else ""}}},{at:.3f});')
        POS[var] = {"x": x, "y": y, "s": sc, "busy": at}; return
    if (cur["x"], cur["y"], cur["s"]) == (x, y, sc): return
    at = max(at, cur["busy"])
    zz = f",zIndex:{z}" if z else ""
    j(f'tl.fromTo("#w{var}",{{left:{cur["x"]:.1f},top:{cur["y"]:.1f},scale:{cur["s"]}}},{{left:{x:.1f},top:{y:.1f},scale:{sc},duration:{dur},ease:"{ease}"{zz},immediateRender:false}},{at:.3f});')
    POS[var] = {"x": x, "y": y, "s": sc, "busy": at + dur}
C9 = (CENTER[0], CENTER[1], 1.0)
S7 = {v: (SIDE[v][0], SIDE[v][1] + 60, 0.62) for v in ("G", "B")}

hook = cfg.get("hook", {"trick": "toctoc", "text": "¿ESTÁS AHÍ?"})
SPLIT = hook.get("trick") == "split"
MACH = hook.get("trick") == "machine"
MODEL = hook.get("model", "maquina")
MJ = json.load(open(os.path.join(ROOT, f"assets/{MODEL}.json"))) if MACH and MODEL not in ("vault", "fuel", "clips", "lies") else None
SPLIT_T = lines[1]["start"] - 0.25 if len(lines) > 1 else 3.0
j('tl.set("#pole",{scaleY:0},0);')
GB = (540 - RW / 2, 1190, 0.8)   # MACH: good robot at the bottom, centred, UGC style
if MACH:  # the machine sits in the middle; the good robot presents it from the bottom of the screen
    goto("B", SIDE["B"][0], -1100, 0.75, 0)
    j('tl.set(["#top","#fist"],{opacity:0},0);')
    if hook.get("moonwalk"):   # frame 0: he glides in backwards, heel-toe, Michael style
        MW = hook.get("moonwalk_dur", 2.2)
        goto("G", 800, GB[1], GB[2], 0)
        j(f'tl.fromTo("#wG",{{left:800,rotation:-6}},{{left:{GB[0]:.1f},rotation:-6,duration:{MW},ease:"none",immediateRender:false}},0);')
        j(f'tl.to("#wG",{{rotation:0,duration:0.25,ease:"back.out(2)"}},{MW:.3f});')
        POS["G"] = {"x": GB[0], "y": GB[1], "s": GB[2], "busy": MW}
        st_ = 0.0
        while st_ < MW - 0.1:
            for n_ in (0, 1):
                t_ = st_ + n_ * 0.2
                j(f'tl.fromTo("#g-leg{n_}",{{y:0,rotation:0}},{{y:-30,rotation:-10,svgOrigin:"{230 + (52 if n_ else -52)} 918",duration:0.1,yoyo:true,repeat:1,ease:"sine.inOut"}},{t_:.3f});')
            st_ += 0.4
        pose("G", "idle", 0.0, 0.01, {"aU": 30, "aF": -40, "bU": -30, "bF": 40, "head": 8, "smile": 1.0})
        pose("G", "arriba", MW + 0.05)
        place(thump(), MW, 0.35)
    else:
        goto("G", GB[0], 2400, GB[2], 0)
        goto("G", *GB, 0.0, 0.3, "back.out(1.6)")
        pose("G", "sorpresa", 0.05)
elif SPLIT:  # split screen from frame 0: the panel and the robot are already there
    goto("G", *C9, 0); goto("B", SIDE["B"][0], -1100, 0.75, 0)
    j('tl.set("#top",{y:0},0);tl.set(["#hookt","#fist"],{opacity:0},0);')
    j(f'tl.fromTo("#wG",{{y:260}},{{y:0,duration:0.45,ease:"back.out(1.7)"}},0);')
    pose("G", "arriba", 0.05)
else:
    # frame 0: the good robot pressed against the glass, face filling the screen
    HS = 2.6
    goto("G", 540 - FACE[0], 860 - FACE[1], HS, 0)
    goto("B", SIDE["B"][0], -1100, 0.75, 0)
    pose("G", "idle", 0.0, 0.01, {"es": 1.15, "smile": 0.5, "sq": 0.97, "ey": -6})
    j(f'tl.set("#fist",{{opacity:1,scale:1}},0);')
    for k in KNOCKS:  # knock knock: a big fist hits the glass from inside the screen, the robot jolts
        j(f'tl.fromTo("#fist",{{scale:1.18,rotation:-8}},{{scale:1,rotation:0,duration:0.07,ease:"power3.in"}},{max(0, k - 0.07):.3f});')
        j(f'tl.to("#fist",{{scale:1.12,rotation:-5,duration:0.1,ease:"power2.out"}},{k + 0.01:.3f});')
        j(f'tl.fromTo("#glass",{{opacity:0.0}},{{opacity:1,duration:0.04}},{k:.3f});')
        j(f'tl.fromTo("#ring{KNOCKS.index(k)}",{{scale:0.2,opacity:0.9}},{{scale:1.6,opacity:0,duration:0.5,ease:"power2.out"}},{k:.3f});')
        j(f'tl.fromTo("#root",{{x:0}},{{x:6,duration:0.03,yoyo:true,repeat:3,ease:"none"}},{k:.3f});')
    j(f'tl.fromTo("#crack",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.12,ease:"power3.out"}},{KNOCKS[-1] if KNOCKS else 0:.3f});')
    j(f'tl.fromTo("#fog",{{opacity:0,scale:0.7}},{{opacity:0.55,scale:1,duration:0.5,ease:"power2.out"}},{0.5:.3f});')
    j(f'tl.to("#fog",{{opacity:0,duration:0.6}},{SPLIT_T - 0.4:.3f});')
    j(f'tl.to("#hookt",{{scale:1.06,duration:0.12,yoyo:true,repeat:1}},0.24);')
    j(f'tl.to(["#glass","#crack"],{{opacity:0,duration:0.25}},{SPLIT_T:.3f});')
    FIST_OUT = max(KNOCKS[-1] + 0.35, 0.9) if KNOCKS else 0
    j(f'tl.to("#fist",{{y:700,rotation:25,opacity:0,duration:0.35,ease:"power3.in"}},{FIST_OUT:.3f});')
    j(f'tl.to("#hookt",{{opacity:0,y:-80,duration:0.3,ease:"power2.in"}},{SPLIT_T - 0.05:.3f});')
    # split: the demo panel drops in from the top, the good robot steps back to the stage
    j(f'tl.fromTo("#top",{{y:-980}},{{y:0,duration:0.5,ease:"expo.out"}},{SPLIT_T:.3f});')
    goto("G", *(C9 if lines[1]["who"] == "bueno" else S7["G"]), SPLIT_T, 0.5)
    pose("G", "idle", SPLIT_T + 0.05)

CAMEO_M = {  # MACH: the good robot owns the bottom centre, so the bad one peeks in from the sides
    "left":   ((-560, 760, 0.8, 30), (-70, 760, 0.8, 10)),
    "right":  ((1150, 760, 0.8, -30), (840 - RW / 2 + 60, 760, 0.8, -10)),
}
CAMEO = {  # (start/exit pose, on-screen pose): left, top, scale, rotation
    "bottom": ((SIDE["B"][0], 2050, 0.95, 0), (SIDE["B"][0], 1120, 0.95, 0)),
    "left":   ((-520, 1150, 0.9, 25), (-60, 1150, 0.9, 8)),
    "right":  ((1120, 1150, 0.95, -25), (SIDE["B"][0] - 20, 1120, 0.95, -8)),
    "top":    ((520, -1000, 1.3, 180), (520, 330 - FACE[1], 1.3, 180)),   # hanging upside down over the panel
    "zoom":   ((540 - FACE[0], 2300, 2.3, 0), (540 - FACE[0], 1240 - FACE[1], 2.3, 0)),
}
def cameo(L):
    a, b = (CAMEO_M if MACH and L["enter"] in CAMEO_M else CAMEO)[L["enter"]]; st, en = L["start"], L["end"]
    j(f'tl.fromTo("#wB",{{left:{a[0]},top:{a[1]},scale:{a[2]},rotation:{a[3]},zIndex:60}},{{left:{b[0]},top:{b[1]},scale:{b[2]},rotation:{b[3]},duration:0.26,ease:"back.out(1.5)",immediateRender:false}},{st - 0.2:.3f});')
    j(f'tl.to("#wB",{{left:{a[0]},top:{a[1]},rotation:{a[3]},duration:0.22,ease:"power2.in"}},{en - 0.12:.3f});')
    j(f'tl.set("#wB",{{rotation:0}},{en + 0.11:.3f});')
    POS["B"] = {"x": a[0], "y": a[1], "s": a[2], "busy": en + 0.1}
    place(thump(), st - 0.08, 0.45)
    pose("G", "mira", st, 0.2); pose("G", "encoger", st + 0.6)

for i, L in enumerate(lines):
    var = "G" if L["who"] == "bueno" else "B"
    other = "B" if var == "G" else "G"
    st = L["start"]
    if i == 0: continue
    if L.get("enter") and var == "B":
        cameo(L)
    elif L is POLE:  # the bad brother arrives sliding down a fireman's pole
        j(f'tl.fromTo("#pole",{{scaleY:0}},{{scaleY:1,duration:0.25,ease:"power3.out"}},{st - 0.6:.3f});')
        POS["B"] = {"x": SIDE["B"][0], "y": -900, "s": 0.9, "busy": 0}
        j(f'tl.set("#wB",{{left:{SIDE["B"][0]},top:-900,scale:0.9,zIndex:31}},{st - 0.55:.3f});')
        goto("B", SIDE["B"][0], CENTER[1], 0.9, st - 0.45, 0.42, "power2.in")
        pose("B", "idle", st - 0.5, 0.05, {"aU": 160, "aF": 10, "bU": -160, "bF": -10})
        j(f'tl.fromTo(B,{{sq:0.85}},{{sq:1,duration:0.5,ease:"elastic.out(1,0.3)",onUpdate:rigB,immediateRender:false}},{st - 0.03:.3f});')
        place(slide(), st - 0.45, 0.85)
        place(thump(), st - 0.03, 0.75)
        j(f'tl.to("#pole",{{scaleY:0,transformOrigin:"50% 0%",duration:0.3,ease:"power2.in"}},{st + 0.4:.3f});')
        goto("B", *C9, st + 0.15, 0.4, z=31)
        goto("G", *S7["G"], st + 0.15, 0.4, z=30)
        pose("B", "encoger", st + 0.1)
    elif MACH and var == "G":
        pass
    else:
        goto(var, *C9, st - 0.12, 0.25, z=31)
        if (other == "G" or POLE is not None) and not cfg.get("cameos"):
            goto(other, *S7[other], st - 0.12, 0.25, z=30)
    if L.get("zoom"):  # comes right up to the glass, as if leaving the screen
        goto(var, 540 - FACE[0], 1240 - FACE[1], 2.3, st - 0.05, 0.28, "back.out(1.6)", z=60)
        nxt = lines[i + 1]["who"] if i + 1 < len(lines) else L["who"]
        goto(var, *(C9 if nxt == L["who"] else S7[var]), L["end"] - 0.5, 0.4, "power3.inOut", z=30)
    # acting: a gesture every ~1.1 s while talking
    cyc = (["explica", "señalar", "dos_manos", "arriba", "mira"] if var == "G" else ["inclina", "señalar", "encoger", "dos_manos", "guiño"])
    tg = st + (0.35 if L is not POLE else 0.6); c = i
    while tg < L["end"] - 0.35:
        pose(var, L.get("pose") if (L.get("pose") and tg < st + 0.7) else cyc[c % len(cyc)], tg); c += 1; tg += 1.1
    if i > 0 and not (cfg.get("cameos") and other == "B"):
        pose(other, "mira" if other == "G" else "encoger", st + 0.2)

# ------------------------------------------------------------------ the machine
MHTML = ""; EXTRA_CSS = ""
# MACH: big text ≠ subtitles — big text is a rounded Cal Sans sticker (dark box, coloured offset shadow); subtitles stay Anton with stroke
MACH_CSS = (f'''
.bigw{{font:400 {hook.get("big_size", 112)}px/1.05 "Cal Sans" !important;-webkit-text-stroke:0 !important;text-shadow:none !important;color:#fff !important}}
.bigw .bwi{{display:inline-block;background:{INK};color:#fff;padding:10px 36px 20px;border-radius:30px;box-shadow:10px 12px 0 {ACC};transform:rotate(-2deg)}}
.bigw.bwm .bwi{{background:{MAL};box-shadow:10px 12px 0 {INK};transform:rotate(2deg)}}
#hookt{{-webkit-text-stroke:0 !important;text-shadow:none !important}}
#hookt .hkt{{display:inline-block;font-family:"Cal Sans";background:{INK};color:#fff;padding:12px 40px 24px;border-radius:34px;box-shadow:12px 14px 0 {ACC};transform:rotate(-2deg)}}
#hookt small{{margin-top:34px}}
''' if MACH else "")
MW_S, MW_Y = hook.get("mach_scale", 0.5), hook.get("mach_y", 70)
OUTER = ""
if MACH and MODEL == "lies":
    import liemach
    MHTML, EXTRA_CSS, OUTER = liemach.build(cfg, lines, {"j": j, "place": place, "e": e, "ACC": ACC, "GOOD": GOOD, "MAL": MAL, "INK": INK}, TOTAL)
elif MACH and MODEL == "clips":
    import clipmach
    MHTML, EXTRA_CSS, OUTER = clipmach.build(cfg, lines, {"j": j, "place": place, "e": e, "ACC": ACC, "GOOD": GOOD, "MAL": MAL, "INK": INK}, TOTAL)
elif MACH and MODEL == "fuel":
    import fuel
    MHTML, EXTRA_CSS, OUTER = fuel.build(cfg, lines, {"j": j, "place": place, "e": e, "ACC": ACC, "GOOD": GOOD, "MAL": MAL, "INK": INK}, TOTAL)
elif MACH and MODEL == "vault":
    import vault
    _vh, _vc = vault.build(cfg, lines, {"j": j, "place": place, "e": e, "ACC": ACC, "GOOD": GOOD, "MAL": MAL, "INK": INK})
    MHTML = _vh; EXTRA_CSS = _vc
    j('tl.fromTo("#wG",{y:0},{y:-90,duration:0.14,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false},0.2);')   # jumps at the slam
    pose("G", "sorpresa", 0.2, 0.12)
elif MACH and MODEL == "caja":
    SAFE = (500, 760)                                     # svg point of the safe body
    CX, CY = 540 - SAFE[0], 1060 - SAFE[1]
    MHTML = (f'<div id="mach" class="iso" data-theme="light" style="left:{CX:.0f}px;top:{CY:.0f}px;width:{MJ["W"]}px;height:{MJ["H"]}px;transform-origin:{SAFE[0]}px {SAFE[1]}px">{MJ["svg"]}</div>'
             f'<div id="mcount"></div><div id="nope">NO ABRE</div><div id="pcard" class="pc"><div class="pch"><span class="dot"></span>PLANTILLA · 6 PIEZAS</div><div class="pcb" id="pcb"></div>'
             f'<div class="shot" id="pshot"><span>HAZ CAPTURA</span></div><div class="flash" id="pfl"></div></div>')
    j('tl.set("#mach .pin",{y:-900,opacity:0},0);tl.set("#mach",{scale:1.45},0);')
    hub = MJ["hub"]; hx, hy = CX + hub[0], CY + hub[1]
    placed = [0]
    def pin(t, n):
        placed[0] += 1
        j(f'tl.fromTo(\'#mach [data-pin="{n}"]\',{{y:-900,opacity:1}},{{y:0,opacity:1,duration:0.38,ease:"bounce.out"}},{t:.3f});')
        j(f'tl.to(\'#mach [data-pin="{n}"] .iso-fill, #mach [data-pin="{n}"] .iso-top\',{{fill:"{ACC}",duration:0.15}},{t + 0.3:.3f});')
        j(f'tl.to(\'#mach [data-hole="{n}"] .iso-fill\',{{fill:"{GOOD}",duration:0.15}},{t + 0.3:.3f});')
        j(f'tl.fromTo("#mach",{{y:0}},{{y:10,duration:0.05,yoyo:true,repeat:1,ease:"none"}},{t + 0.3:.3f});')
        j(f'tl.set("#mcount",{{textContent:"{placed[0]}/6",opacity:1}},{t:.3f});tl.fromTo("#mcount",{{scale:1.5}},{{scale:1,duration:0.25,ease:"back.out(3)"}},{t + 0.3:.3f});')
        place(knock(), t + 0.3, 0.8); place(pluck((262, 294, 330, 349, 392, 440)[placed[0] - 1]), t + 0.32, 0.25)
    def wheel_js(t, deg, dur, ease):
        return f'tl.to("#mach .wheel",{{rotation:{deg},svgOrigin:"{hub[0]} {hub[1]}",duration:{dur},ease:"{ease}"}},{t:.3f});'
    def fail(t):
        j(f'tl.fromTo("#mach .wheel",{{rotation:0}},{{rotation:14,svgOrigin:"{hub[0]} {hub[1]}",duration:0.08,yoyo:true,repeat:3,ease:"power2.inOut"}},{t:.3f});')
        j(f'tl.fromTo("#nope",{{opacity:0,scale:2,rotation:-14}},{{opacity:1,scale:1,rotation:-8,duration:0.2,ease:"back.out(2)"}},{t + 0.1:.3f});')
        j(f'tl.to("#nope",{{opacity:0,duration:0.15}},{t + 1.3:.3f});')
        j(f'tl.fromTo("#mach",{{x:0}},{{x:12,duration:0.04,yoyo:true,repeat:5,ease:"none"}},{t:.3f});')
        place(knock(), t, 0.7); place(knock(), t + 0.16, 0.6)
    def open_(t):
        j(wheel_js(t, 360, 0.7, "power2.inOut"))
        j(f'tl.to("#mach .door",{{y:{MJ["doorLift"]:.0f},duration:0.5,ease:"back.out(1.6)"}},{t + 0.7:.3f});')
        j(f'tl.to("#mach .vault-light .iso-fill",{{fill:"#FFE27A",duration:0.3}},{t + 0.7:.3f});')
        j(f'tl.to("#mach",{{filter:"drop-shadow(0 0 40px #FFE27A)",duration:0.4}},{t + 0.8:.3f});')
        place(thump(), t + 0.7, 0.9)
    def card(t, rows, end):
        j(f'document.getElementById("pcb").innerHTML={json.dumps("".join(f"<div class=pl id=pr{k_}>{r}</div>" for k_, r in enumerate(rows)))};')
        j(f'tl.fromTo("#pcard",{{opacity:0,y:300,scale:0.6}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"back.out(1.6)"}},{t:.3f});')
        j(f'tl.to("#mach",{{opacity:0.2,duration:0.3}},{t:.3f});')
        for k_ in range(len(rows)):
            j(f'tl.fromTo("#pr{k_}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.15}},{t + 0.3 + k_ * 0.12:.3f});')
        j(f'tl.fromTo("#pshot",{{scale:0,rotation:-12}},{{scale:1,rotation:-4,duration:0.35,ease:"back.out(3)"}},{t + 1.2:.3f});')
        j(f'tl.fromTo("#pfl",{{opacity:0}},{{opacity:0.9,duration:0.05,yoyo:true,repeat:1}},{t + 1.6:.3f});')
    for i, L in enumerate(lines):
        mc = L.get("mach") or {}
        if "pin" in mc: pin(L["start"] + mc.get("at", 0.1), mc["pin"])
        if mc.get("fail"): fail(L["start"] + mc.get("at", 0.6))
        if mc.get("open"): open_(L["start"] + mc.get("at", 0.2))
        if mc.get("card"): card(L["start"] + mc.get("at", 0.0), mc["card"], L["end"])
    if lines[-1].get("mach", {}).get("card") is None:
        pass
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
elif MACH:
    OX, OY = 540 - 510, 900 - 1020          # svg (510,1020) sits at screen (540,900)
    ASM = {"scale": 1.85, "y": 40}           # assembled: the tower fills the screen
    def cam(px, py, sc, tx=540, ty=820):     # x/y that put svg point (px,py) at screen (tx,ty) at scale sc
        return tx - (OX + 510 + (px - 510) * sc), ty - (OY + 1020 + (py - 1020) * sc)
    STEP = {}
    EXP = {"scale": 1.0, "y": 165}           # exploded: all six modules in view
    mods = MJ["mods"]; order = [m_["id"] for m_ in mods]
    chips = "".join(f'<div class="mchip" id="chip{n}">{e(m_["name"])}</div>' for n, m_ in enumerate(mods))
    MHTML = (f'<div id="machwrap"><div id="mach" class="iso" data-theme="light" style="left:{OX}px;top:{OY}px">{MJ["svg"]}</div></div>'
             f'<div id="mchips">{chips}</div><div id="mcount"></div>'
             f'<div id="bigphone"><div class="bpscr" style="background-image:url(assets/img/screens/render.jpg)"></div><div class="bpui"><span>♥</span><span>💬</span><span>➦</span></div><div class="bpcap">@brcstudio.es · hecho con código</div><div class="bpbar"><i></i></div></div>')
    j(f'tl.set("#mach",{{scale:{ASM["scale"]},y:{ASM["y"]}}},0);')
    if cfg.get("hook", {}).get("pre_explode"):
        for m_ in MJ["mods"]:
            j(f'tl.set(\'#mach [data-mod="{m_["id"]}"]\',{{y:{m_["dy"] * 0.18:.1f}}},0);')
    for n_, Lx in enumerate([L_ for L_ in lines if "show" in (L_.get("mach") or {})]):
        STEP[Lx["mach"]["show"]] = n_ + 1
    BIG0 = hook.get("mach_start_scale")
    if BIG0:
        j(f'tl.set("#machwrap",{{scale:{BIG0},y:{hook.get("mach_start_y", -40)}}},0);')
        j(f'tl.fromTo("#machwrap",{{rotation:-1.2}},{{rotation:1.2,duration:0.07,yoyo:true,repeat:5,ease:"none"}},0);')
    NP = hook.get("parts", 0)
    if NP:
        shapes = [
            '<circle cx="50" cy="50" r="30" fill="#fff" stroke="{I}" stroke-width="7"/><circle cx="50" cy="50" r="11" fill="{A}" stroke="{I}" stroke-width="6"/>' + "".join(f'<rect x="44" y="6" width="12" height="16" rx="3" fill="#fff" stroke="{{I}}" stroke-width="5" transform="rotate({a} 50 50)"/>' for a in range(0, 360, 45)),
            '<rect x="20" y="20" width="60" height="60" rx="10" fill="{I}"/><rect x="34" y="34" width="32" height="32" rx="6" fill="{A}"/>' + "".join(f'<rect x="{x}" y="8" width="6" height="12" fill="{{I}}"/><rect x="{x}" y="80" width="6" height="12" fill="{{I}}"/>' for x in (30, 47, 64)),
            '<rect x="42" y="10" width="16" height="70" rx="4" fill="#fff" stroke="{I}" stroke-width="6"/><rect x="26" y="6" width="48" height="16" rx="6" fill="{A}" stroke="{I}" stroke-width="6"/>' + "".join(f'<line x1="42" y1="{y}" x2="58" y2="{y + 6}" stroke="{{I}}" stroke-width="4"/>' for y in (34, 46, 58, 70)),
            '<polyline points="20,15 80,25 20,35 80,45 20,55 80,65 20,75 80,85" fill="none" stroke="{I}" stroke-width="8" stroke-linejoin="round"/>',
            '<path d="M50 12 L84 30 L84 70 L50 88 L16 70 L16 30 Z" fill="#fff" stroke="{I}" stroke-width="7"/><path d="M16 30 L50 48 L84 30 M50 48 L50 88" fill="none" stroke="{I}" stroke-width="6"/><path d="M50 12 L84 30 L50 48 L16 30 Z" fill="{A}" opacity=".85"/>',
            '<rect x="14" y="26" width="72" height="48" rx="8" fill="{I}"/>' + "".join(f'<rect x="{x}" y="32" width="10" height="8" rx="2" fill="#fff"/><rect x="{x}" y="60" width="10" height="8" rx="2" fill="#fff"/>' for x in (20, 38, 56, 72)) + '<rect x="24" y="44" width="52" height="12" rx="3" fill="{A}"/>',
            '<rect x="34" y="14" width="32" height="50" rx="16" fill="#fff" stroke="{I}" stroke-width="7"/><path d="M24 50 Q24 78 50 78 Q76 78 76 50 M50 78 L50 92" fill="none" stroke="{I}" stroke-width="6"/>',
            '<circle cx="50" cy="50" r="34" fill="{A}" stroke="{I}" stroke-width="7"/><path d="M40 34 L66 50 L40 66 Z" fill="#fff" stroke="{I}" stroke-width="5" stroke-linejoin="round"/>',
        ]
        MHTML += '<div id="parts">' + "".join(
            f'<svg class="part" id="pt{k}" viewBox="0 0 100 100" width="{110 + (k % 3) * 20}" height="{110 + (k % 3) * 20}">'
            + shapes[k % len(shapes)].replace("{I}", INK).replace("{A}", ACC if k % 2 else "#E8B23A") + '</svg>' for k in range(NP)) + '</div>'
        rngp = np.random.default_rng(11)
        SPOTS = []
        for k in range(NP):   # a ring around the machine, clear of the centre column and of the robot
            side = -1 if k % 2 == 0 else 1
            x_ = 540 + side * (300 + rngp.random() * 170) - 65
            y_ = 600 + (k // 2) * (820 / max(1, NP // 2)) + rngp.random() * 40
            SPOTS.append((x_, y_))
    def parts_out(t):
        for k in range(NP):
            x_, y_ = SPOTS[k]
            j(f'tl.fromTo("#pt{k}",{{x:475,y:900,scale:0.2,rotation:0,opacity:1}},{{x:{x_:.0f},y:{y_:.0f},scale:1,rotation:{(k * 77) % 360 - 180},duration:0.55,ease:"back.out(1.5)",immediateRender:false}},{t + 0.02 * k:.3f});')
            j(f'tl.set("#pt{k}",{{opacity:0}},0);')
            d_ = 0.9 + 0.1 * (k % 4); t0_ = t + 0.6 + 0.02 * k
            asm_ = next((L_["start"] + (L_.get("mach") or {}).get("at", 0) for L_ in lines if (L_.get("mach") or {}).get("assemble")), lines[-1]["end"])
            j(f'tl.to("#pt{k}",{{y:"-=24",rotation:"+=25",duration:{d_:.2f},yoyo:true,repeat:{max(1, int((asm_ - 0.2 - t0_) / d_) // 2 * 2 - 1)},ease:"sine.inOut"}},{t0_:.3f});')
    def parts_in(t):
        for k in range(NP):
            j(f'tl.to("#pt{k}",{{x:475,y:900,scale:0.2,rotation:"+=180",opacity:0,duration:0.35,ease:"power3.in",overwrite:"auto"}},{t + 0.03 * k:.3f});')
    def explode(t):
        if BIG0:
            j(f'tl.to("#machwrap",{{scale:{MW_S},y:{MW_Y},rotation:0,duration:0.7,ease:"expo.out"}},{t:.3f});')
        if NP: parts_out(t + 0.05)
        j(f'tl.to("#mach",{{scale:{EXP["scale"]},y:{EXP["y"]},duration:0.55,ease:"expo.out"}},{t:.3f});')
        for n, m_ in enumerate(mods):
            j(f'tl.to(\'#mach [data-mod="{m_["id"]}"]\',{{y:{m_["dy"]:.1f},duration:0.6,ease:"back.out(1.6)"}},{t + 0.04 * n:.3f});')
            j(f'tl.to(\'#mach [data-lid="{m_["id"]}"]\',{{y:{m_["lidDy"] * 1.6:.1f},x:{70 if n % 2 else -70},rotation:{4 if n % 2 else -4},duration:0.7,ease:"back.out(1.4)"}},{t + 0.1 + 0.04 * n:.3f});')
        j(f'tl.fromTo("#root",{{x:0,y:0}},{{x:10,y:-6,duration:0.04,yoyo:true,repeat:5,ease:"none"}},{t:.3f});')
        place(thump(), t, 1.0); place(knock(), t + 0.05, 0.5); place(knock(), t + 0.18, 0.35)
    j(f'tl.to("#hookt",{{opacity:0,y:-60,duration:0.25,ease:"power2.in"}},{lines[1]["start"] - 0.15:.3f});')
    def assemble(t):
        if NP: parts_in(t - 0.1)
        for n, m_ in enumerate(mods):
            tt = t + 0.1 * (5 - n)
            j(f'tl.to(\'#mach [data-lid="{m_["id"]}"]\',{{y:0,x:0,rotation:0,duration:0.22,ease:"power3.in"}},{tt - 0.1:.3f});')
            j(f'tl.to(\'#mach [data-mod="{m_["id"]}"]\',{{y:0,duration:0.25,ease:"power3.in"}},{tt:.3f});')
            place(knock(), tt + 0.24, 0.55)
        j(f'tl.to("#mach",{{scale:{ASM["scale"]},x:0,y:{ASM["y"]},duration:0.7,ease:"power3.inOut"}},{t + 0.1:.3f});')
        j(f'tl.set("#mach [data-mod]",{{opacity:1,filter:"none"}},{t:.3f});')
        j(f'tl.to(["#mchips .mchip","#mcount"],{{opacity:0,duration:0.15}},{t:.3f});')
    def show(t, n, end):
        mid_ = mods[n]["id"]; lx, ly = mods[n]["label"]; k_ = STEP[n]
        cx, cy = cam(510, ly + mods[n]["dy"], 2.0)
        j(f'tl.to("#mach",{{scale:2.0,x:{cx:.0f},y:{cy:.0f},duration:0.45,ease:"expo.inOut"}},{t - 0.2:.3f});')
        j(f'tl.to("#mach [data-mod]",{{opacity:0.5,filter:"none",duration:0.15}},{t - 0.05:.3f});')
        j(f'tl.to(\'#mach [data-mod="{mid_}"]\',{{opacity:1,filter:"drop-shadow(0 0 22px #7C5CFFcc)",duration:0.15}},{t - 0.05:.3f});')
        j(f'tl.set(".mchip",{{opacity:0}},{t - 0.05:.3f});')
        j(f'tl.fromTo("#chip{n}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.25,ease:"back.out(2)"}},{t + 0.15:.3f});')
        j(f'tl.set("#mcount",{{textContent:"{k_}/6",opacity:1}},{t:.3f});')
        j(f'tl.fromTo("#mcount",{{scale:1.4}},{{scale:1,duration:0.25,ease:"back.out(3)"}},{t:.3f});')
        place(pluck((262, 294, 330, 349, 392, 440)[k_ - 1]), t + 0.15, 0.3)
    def run(t):
        j(f'tl.to("#mach .lamp-g circle, #mach .lamp-g path",{{fill:"{GOOD}",duration:0.1}},{t:.3f});')
        j(f'tl.to("#mach .oven-glow .iso-fill",{{fill:"#FF8A3D",duration:0.3}},{t:.3f});')
        j(f'tl.fromTo("#mach .phone",{{x:0,y:0}},{{x:46,y:22,duration:0.5,ease:"back.out(1.8)"}},{t + 0.3:.3f});')
        j(f'tl.fromTo("#mach",{{rotation:0}},{{rotation:0.6,duration:0.05,yoyo:true,repeat:9,ease:"none"}},{t:.3f});')
        px, py = MJ["phone"]; sc = ASM["scale"]
        fx_, fy_ = OX + 510 + (px + 46 - 510) * sc, OY + 1020 + (py + 22 - 1020) * sc + ASM["y"]
        j(f'tl.fromTo("#bigphone",{{x:{fx_ - 540:.0f},y:{fy_ - 820:.0f},scale:0.12,rotation:-25,opacity:0}},{{x:0,y:0,scale:1,rotation:-4,opacity:1,duration:0.7,ease:"back.out(1.4)"}},{t + 0.75:.3f});')
        j(f'tl.to("#mach",{{opacity:0.25,duration:0.4}},{t + 0.8:.3f});')
        j(f'tl.fromTo("#bigphone .bpbar i",{{width:"0%"}},{{width:"100%",duration:3,ease:"none"}},{t + 1.3:.3f});')
        place(thump(), t + 1.35, 0.6)
        place(thump(), t, 0.6)
    if hook.get("burst"):   # 1 line in, reels out: phones shoot out of the machine from frame 0
        NB = hook.get("burst", 7); MHTML += "".join(f'<div class="rcard" id="rc{k}"></div>' for k in range(NB))
        rng_ = np.random.default_rng(5); ox_, oy_ = hook.get("burst_from", (700, 1260))
        for k in range(NB):
            t_ = 0.12 + k * 0.32; tx_ = 80 + rng_.random() * 780; ty_ = 560 + rng_.random() * 500
            j(f'tl.fromTo("#rc{k}",{{x:{ox_ - 75},y:{oy_ - 133},scale:0.15,rotation:0,opacity:1}},{{x:{tx_:.0f},y:{ty_:.0f},scale:{0.75 + rng_.random() * 0.35:.2f},rotation:{(rng_.random() - 0.5) * 50:.0f},duration:0.45,ease:"back.out(1.4)",immediateRender:false}},{t_:.3f});')
            j(f'tl.set("#rc{k}",{{opacity:0}},0);')
            j(f'tl.to("#rc{k}",{{y:"+=1600",rotation:"+=40",opacity:0,duration:0.7,ease:"power2.in"}},{min(t_ + 0.9, lines[1]["start"] - 0.1):.3f});')
            j(f'tl.fromTo("#machwrap",{{x:0}},{{x:8,duration:0.04,yoyo:true,repeat:3,ease:"none"}},{t_:.3f});')
            place(pluck((262, 330, 392, 440, 523, 587, 659, 784)[k % 8]), t_, 0.22)
    for i, L in enumerate(lines):
        mc = L.get("mach") or {}
        if mc.get("explode"): explode(L["start"] + mc.get("at", 0))
        if "show" in mc: show(L["start"] + mc.get("at", 0.05), mc["show"], L["end"])
        if mc.get("assemble"): assemble(L["start"] + mc.get("at", 0))
        if mc.get("run"): run(L["start"] + mc.get("at", 0))
    if lines[0].get("mach", {}).get("explode") is None:
        pass

# cigarette smoke (loops while the bad robot is on screen)
for k in range(5):
    j(f'tl.fromTo("#sm{k}",{{y:0,x:0,opacity:0,scale:0.4}},{{keyframes:[{{opacity:0.7,duration:0.3}},{{opacity:0,duration:1.1}}],y:-150,x:{20 + 12 * k},scale:1.6,duration:1.4,repeat:{int(TOTAL / 1.4) + 1},ease:"none"}},{0.28 * k:.3f});')

# lip sync per robot (25 fps loudness)
def env(v):
    hop = SR // 25
    en = np.array([np.sqrt(np.mean(v[k:k + hop] ** 2)) for k in range(0, len(v) - hop, hop)])
    ref = np.percentile(en[en > 1e-4], 90) if np.any(en > 1e-4) else 1
    mo = np.clip((en / ref - 0.12) / 0.75, 0, 1)
    return np.round(np.maximum(mo, np.concatenate([[0], mo[:-1]]) * 0.55), 2)
j("const MOG=[" + ",".join(f"{v:g}" for v in env(vg)) + "];const MOB=[" + ",".join(f"{v:g}" for v in env(vb)) + "];const LS={t:0};")
j(f'tl.to(LS,{{t:{TOTAL},duration:{TOTAL},ease:"none",onUpdate:()=>{{const f=Math.round(LS.t*25);G.mouth=MOG[f]||0;B.mouth=MOB[f]||0;rigG();rigB();}}}},0);')
bt = 1.5
while bt < TOTAL - 0.3:
    for var in ("G", "B"):
        j(f'tl.fromTo({var},{{blink:0}},{{blink:1,duration:0.06,yoyo:true,repeat:1,onUpdate:rig{var},immediateRender:false}},{bt + (0.6 if var == "B" else 0):.3f});')
    bt += 2.7
j(f'tl.fromTo([G,B],{{bob:0}},{{bob:-10,duration:0.7,ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL / 0.7) + 1},onUpdate:()=>{{rigG();rigB();}}}},0);')

# ------------------------------------------------------------------ captions (chunks of <=4 words, hero in accent)
caps = []
for i, L in enumerate(lines):
    if i == 0 and not SPLIT: continue   # the hook line lives in the big hook text
    words = L["text"].split(); hero = L.get("hero", "")
    col = ACC if L["who"] == "bueno" else MAL
    chunks, cur, ln = [], [], 0
    for k, w_ in enumerate(words):   # greedy: one line of caption, never wraps
        if cur and (ln + len(w_) + 1 > 17 or len(cur) == 4):
            chunks.append(cur); cur, ln = [], 0
        cur.append(k); ln += len(w_) + 1
    if cur: chunks.append(cur)
    ctop = ""   # MACH: captions sit right under the big text (top of screen, safe from the IG/TikTok UI)
    if MACH and L["who"] == "malo" and L.get("enter") == "top": ctop = "top:1030px" if L.get("enter") == "top" else ""
    elif MACH and len(L.get("big", "")) > 12: ctop = "top:520px"   # big text wraps to two lines
    for ci, ch in enumerate(chunks):
        cid = f"c{i}_{ci}"
        spans = "".join(f'<span id="{cid}w{k}" class="cw" style="{"color:" + col if words[k].strip("¿?¡!.,") .lower() == hero.lower() else ""}">{e(words[k])}</span> ' for k in ch)
        caps.append(f'<div id="{cid}" class="cap" style="{ctop}">{spans}</div>')
        a = max(L["start"] + 0.02, L["wt"][ch[0]] - 0.05)
        b = L["wt"][chunks[ci + 1][0]] - 0.05 if ci + 1 < len(chunks) else L["end"] - 0.02
        j(f'tl.fromTo("#{cid}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.12,ease:"power3.out"}},{a:.3f});')
        j(f'tl.set("#{cid}",{{opacity:0}},{b:.3f});')
        for k in ch:
            j(f'tl.fromTo("#{cid}w{k}",{{opacity:0.25,scale:0.9}},{{opacity:1,scale:1,duration:0.1,ease:"back.out(2)"}},{L["wt"][k]:.3f});')

# ------------------------------------------------------------------ big words (1-3 giant words per idea)
bigs = []
for i, L in enumerate(lines):
    if not L.get("big"): continue
    col = MAL if L["who"] == "malo" else (ACC if not MACH else INK)
    top_ = (860 if (MACH and L["who"] == "malo" and L.get("enter") == "top") else None)
    bigs.append(f'<div class="bigw{" bwm" if L["who"] == "malo" else ""}" id="bw{i}" style="color:{col}{";top:" + str(top_) + "px" if top_ else ""}"><span class="bwi">{e(L["big"])}</span></div>')
    if i == 0: j(f'tl.set("#bw{i}",{{opacity:1}},0);')   # frame 0 must read
    else: j(f'tl.fromTo("#bw{i}",{{opacity:0,scale:1.5,rotation:-3}},{{opacity:1,scale:1,rotation:0,duration:0.22,ease:"back.out(2.4)"}},{L["start"] - 0.05:.3f});')
    j(f'tl.set("#bw{i}",{{opacity:0}},{(L["wt"][2] - 0.05) if i == 0 and len(L["wt"]) > 2 else L["end"] - 0.02:.3f});')

# ------------------------------------------------------------------ oblique stomp stamp ("stamp" on a line; on line 0 it reads at frame 0)
for i, L in enumerate(lines):
    if not L.get("stamp"): continue
    bigs.append(f'<div class="stx" id="sx{i}" style="top:{int(L.get("stamp_top", 690))}px">{e(L["stamp"])}</div>')
    t0 = 0 if i == 0 else L["start"] - 0.05
    j(f'tl.fromTo("#sx{i}",{{opacity:1,scale:1.35,rotation:-4}},{{opacity:1,scale:1,rotation:-11,duration:0.14,ease:"power4.in",immediateRender:{"true" if i == 0 else "false"}}},{t0:.3f});')
    j(f'tl.fromTo("#root",{{y:0}},{{y:8,duration:0.04,yoyo:true,repeat:1}},{t0 + 0.14:.3f});')
    place(thud() if "thud" in globals() else pluck(140), t0 + 0.14, 0.6)
    j(f'tl.to("#sx{i}",{{opacity:0,scale:0.9,duration:0.15}},{L["end"] - 0.15:.3f});')

# ------------------------------------------------------------------ top panel scenes
tops = []
CAM = '<svg width="64" height="54" viewBox="0 0 64 54"><rect x="3" y="12" width="58" height="39" rx="9" fill="#141518"/><rect x="20" y="4" width="24" height="12" rx="4" fill="#141518"/><circle cx="32" cy="31" r="12" fill="#fff"/><circle cx="32" cy="31" r="6" fill="#141518"/></svg>'
def top_scene(i, L):
    sid = f"t{i}"; d = L.get("data", {}); kind = L.get("top"); st, en = L["start"], L["end"]
    if kind == "code":
        rows = d.get("code", [])
        body = "".join(f'<div class="cl" id="{sid}l{k}"><span class="ln">{k + 1:02d}</span>{r}</div>' for k, r in enumerate(rows))
        tops.append(f'<div id="{sid}" class="ts"><div class="tbar"><i></i><i></i><i></i><b>{e(d.get("file", "reel.html"))}</b></div><div class="code">{body}</div></div>')
        for k in range(len(rows)):
            j(f'tl.fromTo("#{sid}l{k}",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.22,ease:"none"}},{st + 0.05 + k * (en - st - 0.3) / max(1, len(rows)):.3f});')
    elif kind == "prompt":
        img = d.get("screen", "render")
        tops.append(f'''<div id="{sid}" class="ts"><div class="prompt"><span class="pr">›</span><span id="{sid}p" class="ptxt">{e(d.get("prompt", ""))}</span></div>
        <div class="phone"><div class="scr" id="{sid}s" style="background-image:url(assets/img/screens/{img}.jpg)"></div><div class="pbar"><i id="{sid}b"></i></div><div class="pct" id="{sid}n">0%</div></div></div>''')
        j(f'tl.fromTo("#{sid}p",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:{min(1.0, (en - st) * 0.35):.2f},ease:"steps(24)"}},{st + 0.05:.3f});')
        r0 = st + min(1.0, (en - st) * 0.35) + 0.1
        j(f'tl.fromTo("#{sid}s",{{clipPath:"inset(0 0 100% 0)"}},{{clipPath:"inset(0 0 0% 0)",duration:{en - r0 - 0.1:.2f},ease:"power1.inOut"}},{r0:.3f});')
        j(f'tl.fromTo("#{sid}b",{{width:"0%"}},{{width:"100%",duration:{en - r0 - 0.1:.2f},ease:"power1.inOut"}},{r0:.3f});')
        j(f'(function(){{const o={{v:0}};tl.to(o,{{v:100,duration:{en - r0 - 0.1:.2f},ease:"power1.inOut",onUpdate:()=>{{document.getElementById("{sid}n").textContent=Math.round(o.v)+"%"}}}},{r0:.3f});}})();')
    elif kind == "secret":
        tops.append(f'<div id="{sid}" class="ts sec"><div class="lock"><svg width="170" height="190" viewBox="0 0 170 190"><path d="M40 85 V60 a45 45 0 0 1 90 0 V85" fill="none" stroke="#E5484D" stroke-width="18"/><rect x="15" y="80" width="140" height="105" rx="22" fill="#E5484D"/><circle cx="85" cy="128" r="14" fill="#141518"/></svg></div><div class="q" id="{sid}q">{e(d.get("text", "LO QUE NADIE CUENTA"))}</div><div class="blur"></div></div>')
        j(f'tl.fromTo("#{sid}q",{{x:-8}},{{x:8,duration:0.05,yoyo:true,repeat:{int((en - st) / 0.05)},ease:"steps(1)"}},{st:.3f});')
    elif kind == "lint":
        items = d.get("items", [])
        mark = d.get("mark", "✓")   # "+2" for a scoring checklist
        rows = "".join(f'<div class="li" id="{sid}i{k}"><span class="bx" id="{sid}x{k}"{" style=font-size:38px" if len(mark) > 1 else ""}>{e(mark)}</span>{e(it)}</div>' for k, it in enumerate(items))
        sc = d.get("score")   # {"step": 2, "max": 10}: a running total next to the title
        sch = (f'<div class="lsc"><span id="{sid}sc">0</span><small>/{sc.get("max", 10)}</small></div>' if sc else "")
        tops.append(f'<div id="{sid}" class="ts"><div class="lt">{e(d.get("title", "REVISIÓN AUTOMÁTICA"))}</div>{sch}{rows}</div>')
        low = [w.strip("¿?¡!.,:;«»").lower() for w in L.get("_tx", L["text"]).split()]
        WT = L.get("_wt", L["wt"]); keys = d.get("keys") or []
        for k in range(len(items)):
            at = st + 0.2 + k * (en - st - 0.5) / max(1, len(items))
            if k < len(keys) and keys[k].lower() in low: at = WT[low.index(keys[k].lower())] - 0.1   # appears as the voice says it
            if sc:
                j(f'(function(){{const o={{v:{k * sc.get("step", 2)}}};tl.to(o,{{v:{(k + 1) * sc.get("step", 2)},duration:0.3,ease:"none",onUpdate:()=>{{document.getElementById("{sid}sc").textContent=Math.round(o.v)}},immediateRender:false}},{at + 0.2:.3f});}})();')
                j(f'tl.fromTo("#{sid}sc",{{scale:1}},{{scale:1.35,duration:0.12,yoyo:true,repeat:1}},{at + 0.2:.3f});')
                place(pluck((262, 294, 330, 392, 440)[k % 5]), at + 0.2, 0.3)
            j(f'tl.fromTo("#{sid}i{k}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.25,ease:"expo.out"}},{at:.3f});')
            j(f'tl.fromTo("#{sid}x{k}",{{scale:0,backgroundColor:"#333"}},{{scale:1,backgroundColor:"{GOOD}",duration:0.3,ease:"back.out(3)"}},{at + 0.2:.3f});')
    elif kind == "cta":
        kw = cfg.get("keyword", "MÁQUINA")
        tops.append(f'<div id="{sid}" class="ts cta"><div class="cmt"><div class="av"></div><div><b>tú</b><p id="{sid}k">{e(kw)}</p></div></div><div class="fol" id="{sid}f">+ Seguir a @brcstudio.es</div></div>')
        j(f'tl.fromTo("#{sid}k",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.5,ease:"steps(8)"}},{st + 0.3:.3f});')
        j(f'tl.fromTo("#{sid}f",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.5)"}},{st + 0.9:.3f});')
    elif kind == "promptcard":   # the literal prompt, big enough to screenshot
        rows = "".join(f'<div class="pl" id="{sid}r{k}">{r}</div>' for k, r in enumerate(d.get("rows", [])))
        tops.append(f'<div id="{sid}" class="ts pc"><div class="pch"><span class="dot"></span>{e(d.get("title", "PROMPT"))}</div><div class="pcb">{rows}</div>'
                    f'<div class="shot" id="{sid}shot">{CAM}<span>HAZ CAPTURA</span></div><div class="flash" id="{sid}fl"></div></div>')
        nr = len(d.get("rows", []))
        for k in range(nr):
            j(f'tl.fromTo("#{sid}r{k}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.18,ease:"power3.out"}},{st + 0.1 + k * 0.22:.3f});')
        sh = L["wt"][[w.strip("¿?¡!.,").lower() for w in L["text"].split()].index("captura")] if "captura" in L["text"].lower() else st + 1.5
        j(f'tl.fromTo("#{sid}shot",{{scale:0,rotation:-12}},{{scale:1,rotation:-4,duration:0.35,ease:"back.out(3)"}},{sh - 0.15:.3f});')
        j(f'tl.fromTo("#{sid}fl",{{opacity:0}},{{opacity:0.9,duration:0.05,yoyo:true,repeat:1}},{sh + 0.25:.3f});')
        j(f'tl.to("#{sid}shot",{{scale:1.08,duration:0.25,yoyo:true,repeat:{max(1, int((en - sh) / 0.5))},ease:"sine.inOut"}},{sh + 0.3:.3f});')
    elif kind == "tier":   # malo / bueno / excelente, filled as the robot says each name
        items = d.get("items", [])
        labs = [tuple(x) for x in d["labels"]] if d.get("labels") else [("MALO", MAL), ("BUENO", "#E8B23A"), ("EXCELENTE", GOOD)]
        slots = "".join(f'<div class="tsl"><div class="tlb" style="color:{c}">{t_}</div><div class="tbx" id="{sid}b{k}"><div class="tin" id="{sid}n{k}"><div class="tic{" tic2" if k < len(items) and len(items[k]) > 2 and len(items[k][2]) > 1 else ""}" style="background:{d.get("colors", ["#444"] * 3)[k] if k < len(d.get("colors", [])) else "#444"}">{e(items[k][2] if k < len(items) and len(items[k]) > 2 else (items[k][0] if k < len(items) else "?")[0])}</div><div class="tnm">{e(items[k][0]) if k < len(items) else ""}</div><div class="tvd" style="color:{c}">{e(items[k][1]) if k < len(items) else ""}</div></div><div class="twin" id="{sid}w{k}">GANA</div></div></div>' for k, (t_, c) in enumerate(labs))
        tops.append(f'<div id="{sid}" class="ts tier"><div class="trow">{slots}</div><div class="tcat" id="{sid}c">{e(d.get("cat", ""))}</div></div>')
        j(f'tl.fromTo("#{sid}c",{{scale:1.3,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(2)"}},{0 if i == 0 else st:.3f});' if i else f'tl.set("#{sid}c",{{opacity:1}},0);')
        low = [w.strip("¿?¡!.,:;").lower() for w in L.get("_tx", L["text"]).split()]
        WT = L.get("_wt", L["wt"])
        for k, it in enumerate(items):
            key = it[0].split()[0].lower()
            at = WT[low.index(key)] if key in low else st + 0.4 + k * 0.9
            if d.get("win") is not None: at = st + 0.15 + k * 0.18
            j(f'tl.fromTo("#{sid}n{k}",{{scale:0,opacity:0,rotation:-10}},{{scale:1,opacity:1,rotation:0,duration:0.3,ease:"back.out(2.6)"}},{at - 0.05:.3f});')
            j(f'tl.fromTo("#{sid}b{k}",{{y:0}},{{y:-14,duration:0.1,yoyo:true,repeat:1}},{at - 0.05:.3f});')
            place(pluck((262, 330, 392)[k]), at - 0.05, 0.32)
            pose("G", ["señalar", "arriba", "dos_manos"][k % 3] if L["who"] == "bueno" else "señalar", at - 0.12, 0.2)
        if d.get("win") is not None:   # A, B or C: one box wins, the others fade
            w_ = int(d["win"]); ww = (d.get("win_word") or "").strip("¿?¡!.,:;").lower()
            tw = L["wt"][low.index(ww)] if ww in low else en - 1.2
            for k in range(len(items)):
                if k == w_:
                    j(f'tl.to("#{sid}b{k}",{{scale:1.12,borderColor:"{GOOD}",boxShadow:"0 0 0 10px {GOOD}55",duration:0.25,ease:"back.out(3)"}},{tw:.3f});')
                    j(f'tl.fromTo("#{sid}w{k}",{{opacity:0,scale:2,rotation:-14}},{{opacity:1,scale:1,rotation:-8,duration:0.2,ease:"power4.in"}},{tw:.3f});')
                else:
                    j(f'tl.to("#{sid}b{k}",{{opacity:0.3,scale:0.92,duration:0.25}},{tw:.3f});')
            place(pluck(523), tw, 0.4)
    elif kind == "podium":      # worst → best on a podium: 3rd (right) rises first, then 2nd (left), the winner (centre) last
        items = d.get("items", []); cols = d.get("colors", ["#444"] * 3)
        PL = [(3, 760, 220, MAL), (2, 60, 320, "#E8B23A"), (1, 410, 370, GOOD)]   # (place, x, height, verdict colour) for item 0, 1, 2
        cells = ""
        for k, (pl, x, h, vc) in enumerate(PL):
            it = items[k] if k < len(items) else None
            col = cols[k] if k < len(cols) else "#444"
            cells += (f'<div class="pdo" style="left:{x}px;height:{h}px"><span>{pl}</span></div>'
                      f'<div class="pdb" id="{sid}b{k}" style="left:{x}px;height:{h}px;background:{col}"><span>{pl}º</span></div>')
            if it:
                cells += (f'<div class="pdi" id="{sid}n{k}" style="left:{x}px;bottom:{h + 64}px">'
                          f'<div class="pdc" style="background:{col}">{e(it[2] if len(it) > 2 else it[0][0])}</div>'
                          f'<div class="pdn">{e(it[0])}</div><div class="pdv" style="color:{vc}">{e(it[1])}</div></div>')
        tops.append(f'<div id="{sid}" class="ts pod"><div class="pdt" id="{sid}c">{e(d.get("cat", ""))}</div><div class="pds">{cells}</div></div>')
        j(f'tl.set("#{sid}c",{{opacity:1}},0);' if i == 0 else f'tl.fromTo("#{sid}c",{{y:-30,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"back.out(2)"}},{st:.3f});')
        low = [w.strip("¿?¡!.,:;").lower() for w in L.get("_tx", L["text"]).split()]
        WT = L.get("_wt", L["wt"])
        for k, it in enumerate(items):
            key = it[0].split()[0].lower()
            at = WT[low.index(key)] if key in low else st + 0.4 + k * 0.9
            j(f'tl.fromTo("#{sid}b{k}",{{scaleY:0}},{{scaleY:1,duration:0.35,ease:"back.out(1.6)"}},{at - 0.12:.3f});')
            j(f'tl.fromTo("#{sid}n{k}",{{y:-260,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"bounce.out"}},{at + 0.05:.3f});')
            place(pluck((262, 330, 392)[k]), at - 0.1, 0.32)
            pose("G", ["señalar", "arriba", "dos_manos"][k % 3] if L["who"] == "bueno" else "señalar", at - 0.12, 0.2)
            if k == 2:
                j(f'tl.to("#{sid}b{k}",{{boxShadow:"0 0 0 12px {GOOD}66, 0 0 60px {GOOD}",duration:0.3,yoyo:true,repeat:3}},{at + 0.4:.3f});')
                j(f'tl.fromTo("#{sid}n{k}",{{scale:1}},{{scale:1.08,duration:0.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{at + 0.45:.3f});')
                place(pluck(523), at + 0.4, 0.35)
    elif kind == "chuleta":     # the whole cheat sheet on screen from frame 0; each cell fills as the voice says its key word
        rows = d.get("rows", []); levs = d.get("levels", ["NIVEL 1", "NIVEL 2", "NIVEL 3"])
        LC = [MAL, "#E8B23A", GOOD]
        head = "".join(f'<div class="chl" style="color:{LC[k]}">{e(t_)}</div>' for k, t_ in enumerate(levs))
        body = ""
        for r, row in enumerate(rows):
            cells = "".join(f'<div class="chc chc{k}" id="{sid}c{r}_{k}"><span class="chq">?</span><span class="cht" id="{sid}t{r}_{k}">{e(c[0])}</span></div>' for k, c in enumerate(row["cells"]))
            body += f'<div class="chr" id="{sid}r{r}"><div class="chk" id="{sid}k{r}">{e(row["task"])}</div>{cells}</div>'
        tops.append(f'<div id="{sid}" class="ts chu"><div class="chT">{e(d.get("title", ""))}</div><div class="chr chH"><div></div>{head}</div>{body}'
                    f'<div class="shot chs" id="{sid}shot">{CAM}<span>HAZ CAPTURA</span></div><div class="flash" id="{sid}fl"></div></div>')
        low = [w.strip("¿?¡!.,:;«»()").lower() for w in L.get("_tx", L["text"]).split()]
        WT = L.get("_wt", L["wt"]); cur = 0; tlast = st + 1.0
        for r, row in enumerate(rows):
            for k, c in enumerate(row["cells"]):
                key = (c[1] if len(c) > 1 else c[0].split()[0]).strip("¿?¡!.,:;«»()").lower()
                hit = next((q for q in range(cur, len(low)) if low[q] == key), None)
                if hit is None: at = tlast + 0.9
                else: at = WT[hit] - 0.05; cur = hit + 1
                tlast = at
                if k == 0:
                    j(f'tl.fromTo("#{sid}r{r}",{{backgroundColor:"#ffffff00"}},{{backgroundColor:"#ffffff14",duration:0.15}},{at - 0.35:.3f});')
                    j(f'tl.fromTo("#{sid}k{r}",{{scale:1,color:"#ffffff"}},{{scale:1.12,color:"{ACC}",duration:0.15,yoyo:true,repeat:1}},{at - 0.35:.3f});')
                    if r > 0: j(f'tl.to("#{sid}r{r - 1}",{{backgroundColor:"#ffffff00",duration:0.2}},{at - 0.35:.3f});')
                j(f'tl.set("#{sid}c{r}_{k} .chq",{{opacity:0}},{at:.3f});')
                j(f'tl.fromTo("#{sid}t{r}_{k}",{{scale:0,opacity:0,rotation:-8}},{{scale:1,opacity:1,rotation:0,duration:0.28,ease:"back.out(2.6)"}},{at:.3f});')
                j(f'tl.to("#{sid}c{r}_{k}",{{backgroundColor:"{["#E5484D33", "#E8B23A33", GOOD][k]}",borderColor:"{LC[k]}",duration:0.2}},{at:.3f});')
                place(pluck((262, 330, 392)[k]), at, 0.3)
                if k == 2:
                    j(f'tl.fromTo("#{sid}c{r}_{k}",{{boxShadow:"0 0 0 0px {GOOD}00"}},{{boxShadow:"0 0 0 8px {GOOD}66",scale:1.06,duration:0.2,yoyo:true,repeat:1}},{at + 0.1:.3f});')
                    place(pluck(523), at + 0.15, 0.3)
                if L["who"] == "bueno" or True: pose("G", ["señalar", "arriba", "dos_manos"][k], at - 0.1, 0.2)
        if "captura" in low:
            sh = WT[low.index("captura")]
            j(f'tl.to("#{sid}r{len(rows) - 1}",{{backgroundColor:"#ffffff00",duration:0.2}},{sh - 0.3:.3f});')
            j(f'tl.fromTo("#{sid}shot",{{scale:0,rotation:-14}},{{scale:0.72,rotation:-5,duration:0.35,ease:"back.out(3)"}},{sh - 0.15:.3f});')
            j(f'tl.fromTo("#{sid}fl",{{opacity:0}},{{opacity:0.9,duration:0.05,yoyo:true,repeat:1}},{sh + 0.25:.3f});')
            j(f'tl.to("#{sid}shot",{{scale:0.78,duration:0.25,yoyo:true,repeat:{max(1, int((en - sh) / 0.5))},ease:"sine.inOut"}},{sh + 0.3:.3f});')
    elif kind == "myth":        # statement card + MITO / VERDAD stamp
        ver = d.get("verdict", "MITO").upper(); vc = MAL if ver == "MITO" else GOOD
        tops.append(f'<div id="{sid}" class="ts my"><div class="myn">{e(d.get("n", ""))}</div><div class="myc" id="{sid}c">«{e(d.get("text", ""))}»</div>'
                    f'<div class="mys" id="{sid}s" style="color:{vc};border-color:{vc}">{ver}</div><div class="myw" id="{sid}w">{e(d.get("why", ""))}</div></div>')
        low = [w.strip("¿?¡!.,:;«»").lower() for w in L["text"].split()]
        tv = L["wt"][low.index(ver.lower())] if ver.lower() in low else st + (en - st) * 0.45
        j(f'tl.fromTo("#{sid}c",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:"power3.out"}},{st + 0.02:.3f});')
        j(f'tl.fromTo("#{sid}s",{{opacity:0,scale:2.6,rotation:-4}},{{opacity:1,scale:1,rotation:-10,duration:0.16,ease:"power4.in"}},{tv - 0.12:.3f});')
        j(f'tl.to("#{sid}c",{{opacity:0.35,duration:0.2}},{tv:.3f});')
        j(f'tl.fromTo("#{sid}w",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.25}},{tv + 0.35:.3f});')
        place(thud() if "thud" in globals() else pluck(140), tv, 0.7)
    elif kind == "diagram":     # an Archify diagram, revealed step by step (stills per step), camera eases onto the new part
        base, k_ = d["img"], int(d.get("step", 0)); fx, fy = d.get("focus", [0.5, 0.5]); z = float(d.get("zoom", 1.3))
        prev = f'<img class="dgi" src="assets/img/diagrams/{base}{k_ - 1}.jpg">' if k_ > 0 and not d.get("still") else ""
        tops.append(f'<div id="{sid}" class="ts dgw"><div class="dg" id="{sid}g" style="transform-origin:{fx * 100:.1f}% {fy * 100:.1f}%">{prev}'
                    f'<img class="dgi" id="{sid}n" src="assets/img/diagrams/{base}{k_}.jpg"></div>'
                    f'{"<div class=dgt>" + e(d["label"]) + "</div>" if d.get("label") else ""}</div>')
        if k_ > 0 and not d.get("still"):
            j(f'tl.fromTo("#{sid}n",{{opacity:0}},{{opacity:1,duration:0.35,ease:"power2.out"}},{st + 0.15:.3f});')
            place(pluck((330, 392, 440, 523, 587)[k_ % 5]), st + 0.15, 0.3)
        if z > 1:
            j(f'tl.fromTo("#{sid}g",{{scale:1}},{{scale:{z},duration:{max(0.6, en - st - 0.6):.2f},ease:"power2.inOut"}},{st + 0.35:.3f});')
        else:
            j(f'tl.fromTo("#{sid}g",{{scale:1.25}},{{scale:1,duration:{max(0.6, en - st - 0.6):.2f},ease:"power2.out"}},{st + 0.1:.3f});')
    elif kind == "question":    # the bad brother's objection, as a big open question
        tops.append(f'<div id="{sid}" class="ts qn"><div class="qq" id="{sid}q">{e(d.get("text", ""))}</div><div class="qs">{e(d.get("sub", ""))}</div></div>')
        j(f'tl.set("#{sid}q",{{opacity:1}},0);' if i == 0 else f'tl.fromTo("#{sid}q",{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"}},{st + 0.05:.3f});')
        j(f'tl.fromTo("#{sid}q",{{x:-6}},{{x:6,duration:0.06,yoyo:true,repeat:5,ease:"steps(1)"}},{st + 0.35:.3f});')
    elif kind == "chat":        # asking Claude for changes like you would ask an editor
        msgs = d.get("msgs", [])
        rows = "".join(f'<div class="bub {"me" if k % 2 == 0 else "cl"}" id="{sid}m{k}">{e(m)}</div>' for k, m in enumerate(msgs))
        tops.append(f'<div id="{sid}" class="ts ch">{rows}</div>')
        for k in range(len(msgs)):
            j(f'tl.fromTo("#{sid}m{k}",{{opacity:0,y:40,scale:0.9}},{{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(2)"}},{st + 0.15 + k * (en - st - 0.4) / max(1, len(msgs)):.3f});')
    else:
        tops.append(f'<div id="{sid}" class="ts"></div>')
    if i == 0:
        j(f'tl.set("#{sid}",{{opacity:1}},0);')
    else:
        j(f'tl.fromTo("#{sid}",{{opacity:0,scale:0.96}},{{opacity:1,scale:1,duration:0.2,ease:"power3.out"}},{st - 0.05:.3f});')
    j(f'tl.set("#{sid}",{{opacity:0}},{en - 0.03:.3f});')
for i, L in enumerate(lines):
    if L.get("top") == "keep": continue
    k = i + 1
    L["_wt"], L["_tx"] = list(L["wt"]), L["text"]
    while k < len(lines) and lines[k].get("top") == "keep":
        L["end"] = lines[k]["end"]; L["_wt"] += lines[k]["wt"]; L["_tx"] += " " + lines[k]["text"]; k += 1
    if i > 0 or SPLIT: top_scene(i, L)

wav(os.path.join(ROOT, "assets/audio/fx.wav"), fx)

page = f'''<!doctype html>
<html lang="es" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2");}}
@font-face{{font-family:"BRC Mono";src:url("assets/fonts/jbmono.woff2") format("woff2");}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
@font-face{{font-family:"BRC Display";src:url("assets/fonts/anton.woff2") format("woff2");}}
@font-face{{font-family:"BRC Display";src:url("assets/fonts/anton-ext.woff2") format("woff2");unicode-range:U+0100-02AF;}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{PAPER}}}
#root{{position:relative;width:100%;height:100%;font-family:"BRC Inter",sans-serif;color:{INK};overflow:hidden}}
#bg{{position:absolute;inset:0;background:{PAPER};background-image:linear-gradient(#14151809 2px,transparent 2px),linear-gradient(90deg,#14151809 2px,transparent 2px);background-size:90px 90px}}
#grain{{position:absolute;inset:0;background:url(assets/img/grain.png);opacity:.25;mix-blend-mode:multiply;z-index:70;pointer-events:none}}
#top{{position:absolute;left:30px;top:40px;width:1020px;height:860px;border-radius:44px;background:#141518;border:6px solid {INK};box-shadow:0 18px 0 {INK}22;z-index:10;overflow:hidden}}
.ts{{position:absolute;inset:0;opacity:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff}}
.tbar{{position:absolute;top:0;left:0;right:0;height:70px;background:#1f2026;display:flex;align-items:center;gap:12px;padding:0 26px}}
.tbar i{{width:18px;height:18px;border-radius:50%;background:#444}} .tbar i:first-child{{background:#E5484D}} .tbar b{{margin-left:16px;font:700 26px "BRC Mono";color:#aaa}}
.code{{position:absolute;top:100px;left:34px;right:34px;font:700 34px/1.65 "BRC Mono";color:#d8d8e0}}
.cl{{white-space:nowrap}} .ln{{color:#555;margin-right:26px}} .k{{color:{ACC}}} .s{{color:{GOOD}}} .c{{color:#E8B23A}}
.prompt{{width:900px;background:#1f2026;border:3px solid #333;border-radius:24px;padding:22px 28px;font:700 36px "BRC Mono";display:flex;gap:18px;margin-bottom:30px}}
.pr{{color:{ACC}}} .ptxt{{color:#fff}}
.phone{{position:relative;width:330px;height:560px;border-radius:40px;border:8px solid #2a2b31;background:#000;overflow:hidden}}
.scr{{position:absolute;inset:0;background-size:cover;background-position:center}}
.pbar{{position:absolute;left:0;right:0;bottom:0;height:10px;background:#333}} .pbar i{{display:block;height:100%;background:{ACC}}}
.pct{{position:absolute;right:-150px;bottom:20px;font:400 70px "BRC Display";color:{ACC}}}
.sec .lock{{margin-bottom:30px}} .sec .q{{font:400 110px/1 "BRC Display";color:{MAL};text-align:center;width:900px}}
.lt{{font:700 34px "BRC Mono";color:#888;letter-spacing:.1em;margin-bottom:34px}}
.lsc{{position:absolute;top:34px;right:44px;font:700 96px "BRC Display";color:{GOOD};line-height:1}} .lsc small{{font-size:48px;color:#888;margin-left:6px}}
.li{{display:flex;align-items:center;gap:26px;width:820px;font:700 52px "BRC Inter";margin:16px 0;opacity:0}}
.bx{{width:70px;height:70px;border-radius:18px;display:grid;place-items:center;font:700 46px "BRC Inter";color:#fff}}
.cta .cmt{{display:flex;gap:26px;align-items:center;background:#fff;color:{INK};border-radius:34px;padding:26px 40px;border:5px solid {INK}}}
.cta .av{{width:110px;height:110px;border-radius:50%;background:linear-gradient(135deg,#ffb36b,#ff6a8a)}}
.cta b{{font:700 34px "BRC Inter";opacity:.6}} .cta p{{font:400 120px/1 "BRC Display";color:{ACC}}}
.fol{{margin-top:40px;font:700 46px "BRC Inter";background:{ACC};color:#fff;padding:18px 40px;border-radius:24px;opacity:0}}
.pc{{justify-content:center;align-items:stretch;padding:30px 26px}}
.pch{{font:700 30px "BRC Mono";color:#aaa;letter-spacing:.08em;display:flex;align-items:center;gap:14px;margin-bottom:26px}} .pch .dot{{width:18px;height:18px;border-radius:50%;background:{GOOD}}}
.pcb{{background:#1f2026;border:3px solid #34353d;border-radius:26px;padding:30px 24px;font:700 38px/1.45 "BRC Mono";color:#fff}}
.pl{{margin:2px 0}} .pl b{{color:#E8B23A}} .pl i{{font-style:normal;color:{ACC}}}
.shot{{position:absolute;right:30px;bottom:34px;display:flex;align-items:center;gap:16px;background:#FFD23F;color:{INK};border:6px solid {INK};border-radius:24px;padding:14px 26px;font:400 58px "BRC Display";transform-origin:50% 50%}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0}}
.pod{{padding:0}} .pdt{{position:absolute;left:0;right:0;top:34px;text-align:center;font:400 96px/1 "BRC Display";color:#fff;text-transform:uppercase;opacity:0}}
.pds{{position:absolute;left:0;right:0;bottom:0;height:860px}}
.pdo{{position:absolute;bottom:40px;width:300px;border:5px dashed #ffffff33;border-bottom:none;border-radius:22px 22px 0 0;display:grid;place-items:center}} .pdo span{{font:400 90px "BRC Display";color:#ffffff22}}
.pdb{{position:absolute;bottom:40px;width:300px;border-radius:22px 22px 0 0;transform-origin:50% 100%;transform:scaleY(0);display:grid;place-items:center}} .pdb span{{font:400 110px "BRC Display";color:#ffffffdd}}
.pdi{{position:absolute;width:300px;text-align:center;opacity:0}} .pdc{{width:130px;height:130px;margin:0 auto 10px;border-radius:30px;display:grid;place-items:center;font:400 64px "BRC Display";color:#fff;box-shadow:0 8px 0 #0006}}
.pdn{{font:700 44px/1.05 "BRC Inter",sans-serif;color:#fff}} .pdv{{font:400 46px/1.05 "BRC Display";text-transform:uppercase;margin-top:6px}}
.tier{{justify-content:space-between;padding:40px 26px 60px}}
.trow{{display:flex;gap:26px;justify-content:center}} .tsl{{display:flex;flex-direction:column;align-items:center;gap:14px}}
.tlb{{font:400 58px "BRC Display";letter-spacing:.02em}}
.tbx{{width:300px;height:360px;border-radius:30px;background:#fff;border:6px solid {INK};display:grid;place-items:center}}
.tin{{display:flex;flex-direction:column;align-items:center;gap:12px;opacity:0}}
.tic{{width:150px;height:150px;border-radius:36px;display:grid;place-items:center;font:400 104px "BRC Display";color:#fff}}
.tic2{{font-size:72px}} .tnm{{font:700 40px "BRC Inter";color:{INK};text-align:center;padding:0 10px;line-height:1.05}} .tvd{{font:400 46px "BRC Display";text-transform:uppercase}}
.tcat{{font:400 120px/1 "BRC Display";color:#fff;text-align:center;text-transform:uppercase;border:6px dashed {ACC};border-radius:24px;padding:14px 40px;align-self:center}}
.twin{{position:absolute;top:-30px;right:-20px;font:400 52px "BRC Display";color:#fff;background:{GOOD};border-radius:14px;padding:4px 16px;opacity:0;transform:rotate(-8deg)}} .tbx{{position:relative}}
.dgw{{padding:0}} .dg{{position:absolute;left:26px;right:26px;top:26px;bottom:26px;border-radius:30px;overflow:hidden;background:#fff}} .dgi{{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}} .dgt{{position:absolute;left:46px;top:44px;font:400 34px "BRC Display";letter-spacing:.04em;color:#fff;background:#141518;padding:8px 26px;border-radius:16px}}
.chu{{justify-content:flex-start;align-items:stretch;padding:26px 22px;gap:10px}}
.chT{{font:400 76px/1 "BRC Display";color:#fff;text-align:center;text-transform:uppercase;margin-bottom:4px}}
.chr{{display:grid;grid-template-columns:176px repeat(3,252px);gap:12px;align-items:stretch;height:116px;border-radius:20px;padding:0 6px}}
.chH{{height:52px}} .chl{{font:400 44px/52px "BRC Display";text-align:center;letter-spacing:.02em}}
.chk{{font:400 44px/1 "BRC Display";color:#fff;text-transform:uppercase;align-self:center;transform-origin:0 50%}}
.chc{{position:relative;border-radius:18px;background:#24252b;border:3px solid #3a3b42;display:grid;place-items:center;text-align:center;padding:4px 10px}}
.chq{{position:absolute;font:400 56px "BRC Display";color:#4a4b52}}
.cht{{font:700 33px/1.06 "BRC Inter";color:#fff;opacity:0;hyphens:auto;-webkit-hyphens:auto;overflow-wrap:anywhere}} .chc2 .cht{{color:#0d1f14}}
.chs{{right:4px;top:-6px;bottom:auto;z-index:5;transform:scale(0)}}
.my{{padding:40px 50px;gap:30px}} .myn{{font:400 54px "BRC Display";color:{ACC};letter-spacing:.06em}}
.myc{{font:700 74px/1.12 "BRC Inter";color:#fff;text-align:center;width:960px}}
.stx{{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:690px;z-index:60;font:400 120px/1 "BRC Display";letter-spacing:.03em;color:{MAL};border:12px solid {MAL};border-radius:26px;padding:6px 36px;background:#fff;box-shadow:0 10px 0 #14151833;opacity:0}}
.mys{{font:400 170px/1 "BRC Display";border:14px solid;border-radius:30px;padding:10px 46px;opacity:0;background:#141518e6}}
.myw{{font:700 46px/1.2 "BRC Inter";color:#ddd;text-align:center;width:920px;opacity:0}}
.qq{{font:400 150px/0.95 "BRC Display";color:{MAL};text-align:center;width:960px;text-transform:uppercase}} .qs{{margin-top:26px;font:700 40px "BRC Inter";color:#aaa}}
.ch{{justify-content:center;gap:22px;padding:0 50px;align-items:stretch}}
.bub{{max-width:780px;padding:22px 30px;border-radius:30px;font:700 44px/1.2 "BRC Inter";opacity:0}}
.bub.me{{align-self:flex-end;background:{ACC};color:#fff;border-bottom-right-radius:8px}} .bub.cl{{align-self:flex-start;background:#2a2b31;color:#fff;border-bottom-left-radius:8px}}
{ISO_CSS if MACH else ""}
#machwrap{{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:540px 900px;transform:translateY({MW_Y}px) scale({MW_S});z-index:8}}
#parts .part{{position:absolute;left:0;top:0;opacity:0;z-index:9;filter:drop-shadow(0 8px 0 #14151822)}}
.rcard{{position:absolute;left:0;top:0;width:150px;height:266px;border-radius:22px;background:#000 url(assets/img/screens/render.jpg) center/cover;border:6px solid {INK};opacity:0;z-index:20;box-shadow:0 12px 0 {INK}33}}
#mach{{position:absolute;width:960px;height:1500px;transform-origin:510px 1020px;z-index:8;background:transparent}}
#mach svg{{width:960px;height:1500px;overflow:visible}} #mach [data-mod],#mach [data-lid],#mach .phone{{transform-box:view-box}}
#mach .band .iso-fill,#mach .band .iso-top{{fill:{ACC}!important}} #mach .band .iso-shade{{fill:#5B3FE0!important;opacity:1}}
.mchip{{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:620px;opacity:0;z-index:45;background:{INK};color:#fff;border-radius:22px;padding:14px 24px;font:400 52px/1 "BRC Display";text-transform:uppercase;display:flex;gap:16px;align-items:center;border:5px solid {ACC}}} .mchip b{{font-weight:400;color:{ACC}}}
#bigphone{{position:absolute;left:330px;top:540px;width:420px;height:760px;border-radius:56px;background:#000;border:12px solid {INK};box-shadow:0 30px 0 {INK}33;overflow:hidden;opacity:0;z-index:44}}
#bigphone .bpscr{{position:absolute;inset:0;background-size:cover;background-position:center}}
#bigphone .bpui{{position:absolute;right:16px;bottom:120px;display:flex;flex-direction:column;gap:26px;font:700 40px "BRC Inter";color:#fff}}
#bigphone .bpcap{{position:absolute;left:20px;bottom:40px;font:700 26px "BRC Inter";color:#fff}}
#bigphone .bpbar{{position:absolute;left:0;right:0;bottom:0;height:10px;background:#ffffff44}} #bigphone .bpbar i{{display:block;height:100%;background:{ACC}}}
.bigw{{position:absolute;left:0;right:0;top:{150 if MACH else 930}px;text-align:center;font:400 {170 if MACH else 120}px/0.95 "BRC Display";text-transform:uppercase;-webkit-text-stroke:8px #fff;paint-order:stroke fill;opacity:0;z-index:46;padding:0 30px}}
#nope{{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:760px;font:400 170px/1 "BRC Display";color:{MAL};border:12px solid {MAL};border-radius:20px;padding:6px 30px;background:#fff;opacity:0;z-index:47}}
#pcard{{position:absolute;left:30px;top:330px;width:1020px;height:900px;border-radius:44px;background:#141518;border:6px solid {INK};opacity:0;z-index:44;overflow:hidden;display:flex;flex-direction:column;color:#fff}}
#mcount{{position:absolute;left:40px;top:40px;font:400 100px/1 "BRC Display";color:{INK};opacity:0;z-index:45}}
.cap{{position:absolute;left:0;right:0;top:{345 if MACH else 930}px;text-align:center;font:400 96px/1.05 "BRC Display";text-transform:uppercase;color:{INK};opacity:0;z-index:40;padding:0 40px;-webkit-text-stroke:0}}
.cw{{display:inline-block}}
.wr{{position:absolute;width:{RW}px;height:{RH}px;transform-origin:{FACE[0]}px {FACE[1]}px;z-index:30}} .wr svg{{width:{RW}px;height:{RH}px}}
#hookt{{position:absolute;left:0;right:0;top:110px;text-align:center;font:400 {hook.get("size", 190)}px/0.95 "BRC Display";color:#fff;-webkit-text-stroke:10px {INK};paint-order:stroke fill;z-index:65;text-shadow:0 14px 0 {INK}}}
#hookt small{{display:block;font:400 64px/1.05 "BRC Display";margin-top:22px;color:#fff;-webkit-text-stroke:7px {INK};padding:0 60px}}
#fist{{position:absolute;left:640px;top:990px;width:300px;height:265px;z-index:55;opacity:0;transform-origin:150px 60px}}
#glass{{position:absolute;inset:0;z-index:50;pointer-events:none;background:linear-gradient(115deg,transparent 30%,#ffffff40 38%,transparent 46%,transparent 60%,#ffffff26 64%,transparent 68%);opacity:0}}
#crack{{position:absolute;left:660px;top:860px;width:420px;height:420px;z-index:52;opacity:0;transform-origin:120px 140px}}
.ring{{position:absolute;left:700px;top:920px;width:160px;height:160px;border-radius:50%;border:8px solid #ffffffcc;z-index:51;opacity:0}}
#fog{{position:absolute;left:330px;top:1000px;width:420px;height:240px;border-radius:50%;background:radial-gradient(#ffffffcc,#ffffff00 70%);z-index:51;opacity:0}}
#pole{{position:absolute;left:{SIDE["B"][0] + RW / 2 - 140:.0f}px;top:0;width:26px;height:1700px;background:linear-gradient(90deg,#888,#eee 40%,#999);border:4px solid {INK};border-radius:13px;transform-origin:50% 0%;z-index:29}}
.sm{{position:absolute;width:46px;height:46px;border-radius:50%;background:#c9c9c9;opacity:0}}
#smoke{{position:absolute;left:{FACE[0] + 105}px;top:{FACE[1] + 95}px;width:1px;height:1px}}
{EXTRA_CSS}
{MACH_CSS}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{OUTER}
<div id="layer" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg"></div>
  <div id="top">{"".join(tops)}</div>
  {MHTML}
  {"".join(bigs)}
  <div id="pole"></div>
  {"".join(caps)}
  <div id="wG" class="wr">{M.svg(ACC, "g")}</div>
  <div id="wB" class="wr">{evil_svg()}<div id="smoke">{"".join(f'<div class="sm" id="sm{k}"></div>' for k in range(5))}</div></div>
  <div id="glass"></div><div id="fog"></div>
  <div class="ring" id="ring0"></div><div class="ring" id="ring1"></div>
  <svg id="crack" viewBox="0 0 420 420"><g stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".9">
   <path d="M120 140 L40 60 M120 140 L230 90 L330 40 M120 140 L260 210 L400 230 M120 140 L150 300 L120 410 M120 140 L20 220 M230 90 L250 20 M260 210 L300 330"/></g></svg>
  <svg id="fist" viewBox="0 0 260 230"><g stroke="#141518" stroke-width="9" stroke-linejoin="round" stroke-linecap="round">
   <rect x="20" y="40" width="220" height="170" rx="56" fill="#fff"/>
   <path d="M78 44 v70 M132 40 v74 M186 44 v70" fill="none"/>
   <path d="M30 150 q60 -26 120 6" fill="none"/><rect x="40" y="196" width="180" height="30" rx="12" fill="#7C5CFF"/></g></svg>
  <div id="hookt"><span class="hkt">{e(hook.get("text", "¿ESTÁS AHÍ?"))}</span><small>{e(hook.get("sub", ""))}</small></div>
  <div id="grain"></div>
</div>
<audio id="voice" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="0.9"></audio>
</div>
<script>
{rig_js("g", "G")}
{rig_js("b", "B")}
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
rigG(); rigB();
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''
open(os.path.join(ROOT, "index.html"), "w").write(page)
json.dump({"total": TOTAL, "scenes": [{"start": L["start"], "dur": round(L["end"] - L["start"], 3), "hero_t": L["start"]} for L in lines]},
          open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
print("built (ugc)", TOTAL, "s")
