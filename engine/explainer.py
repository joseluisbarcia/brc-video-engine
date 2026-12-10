#!/usr/bin/env python3
"""Formato "explainer" (25-nov, Jose): serie "IA desde cero · 30 días".

Estilo de referencia: reels de reelfactory.dev (ver claude/estilo-ia-desde-cero.md en el proyecto).
Un solo lienzo claro con cuadrícula tenue, sin cortes: las tarjetas entran y salen con un barrido con
desenfoque, subtítulo arriba palabra a palabra (dicho en gris, palabra actual en negrita negra, palabras
clave en serif cursiva azul), pastillas de capítulo, cuenta atrás arriba a la derecha, golpes en negro,
fondo musical suave y micro-efectos (clics, tecleo, pops). Voz: robot bueno (locutor). Sin robots.

Uso: python3 engine/explainer.py scripts/<guion>.json   (luego: cd engine && npx hyperframes render)
Guion: {"type": "explainer", "series": {"name": "IA desde cero", "day": 1, "of": 30},
        "chapters": ["QUÉ ES", ...], "keyword": "PIEZAS",
        "beats": [{"text": "Todo el mundo usa *ChatGPT*...", "ch": -1, "vis": {"kind": "wall", ...}}, ...]}
Una beat sin "vis" sigue en el grupo visual de la anterior. *palabra* = palabra clave (azul serif).
"""
import json, os, sys, wave, subprocess, hashlib, html, base64, urllib.request, re
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, SR = 1080, 1920, 24000
cfg = json.load(open(sys.argv[1]))
conf = json.load(open(os.path.join(ROOT, "..", "config.json")))
KEY = os.environ.get("ELEVENLABS_API_KEY")
USE_EL = bool(KEY) and not os.environ.get("DRAFT_VOICE")
VOICE = cfg.get("voice", "jO0J4JPBYECaqJV4pJud")      # robot bueno (locutor), decisión 21-nov
SETTINGS = {"stability": 0.62, "similarity_boost": 0.80, "style": 0.12, "use_speaker_boost": True, "speed": 1.0}
SETTINGS.update(cfg.get("voice_settings", {}))   # p. ej. Salva: stability 0.50, style 0.25 (sin acelerar)
CACHE = os.path.join(ROOT, "assets/audio/cache"); os.makedirs(CACHE, exist_ok=True)
e = html.escape
BLUE, LAV, LAV2, INK, GREY, LINE, RED, GREEN, ORANGE = ("#2F5BEA", "#DCE3FD", "#EEF1FE", "#121214",
                                                         "#B9BAC2", "#E4E6ED", "#E5484D", "#22B573", "#F26B3A")


# ------------------------------------------------------------------ voice
def clean(t):
    return re.sub(r"\b([vV])ideo", lambda m: m.group(1) + "ídeo", t.replace("*", ""))


def read_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if sr != SR:
        x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr)), np.arange(len(x)), x)
    return x


SAY = cfg.get("say", {})   # palabra escrita -> cómo se le pasa a la voz (una sola palabra, sin espacios)
def spoken(t):
    for a_, b_ in SAY.items():
        t = re.sub(r"(?<![\wáéíóúñ])" + re.escape(a_) + r"(?![\wáéíóúñ])", b_, t)
    return t


def tighten(x, al, maxp):
    """recorta las pausas entre palabras a maxp s como mucho; devuelve audio e inicios de palabra nuevos."""
    cs, ts, te = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    ws = []; a = None; b = 0
    for c, s_, e_ in zip(cs + [" "], ts + [0], te + [0]):
        if not c.isspace():
            if a is None: a = s_
            b = e_
        elif a is not None:
            ws.append((a, b)); a = None
    out = []; cur = 0; shift = 0.0; st = []
    for i_, (a, b) in enumerate(ws):
        st.append(a - shift)
        if i_ + 1 < len(ws) and ws[i_ + 1][0] - b > maxp:
            ca, cb = b + maxp * 0.45, ws[i_ + 1][0] - maxp * 0.55
            out.append(x[cur:int(ca * SR)]); cur = int(cb * SR); shift += cb - ca
    out.append(x[cur:])
    return np.concatenate(out), st


def tts(text, prev, nxt):
    text = spoken(clean(text)); prev = spoken(prev); nxt = spoken(nxt)
    h = hashlib.sha1((text + VOICE + json.dumps(SETTINGS, sort_keys=True) + "x").encode()).hexdigest()[:12]
    out = f"{CACHE}/x{h}.wav"
    if USE_EL:
        if not os.path.exists(out):
            body = {"text": text, "model_id": conf.get("elevenlabs_model", "eleven_multilingual_v2"), "voice_settings": SETTINGS}
            if prev: body["previous_text"] = clean(prev)
            if nxt: body["next_text"] = clean(nxt)
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=pcm_24000",
                data=json.dumps(body).encode(), headers={**({} if KEY == "proxy" else {"xi-api-key": KEY}), "Content-Type": "application/json"})
            res = json.loads(urllib.request.urlopen(req, timeout=120).read())
            json.dump(res.get("alignment") or {}, open(out[:-4] + ".json", "w"))
            with wave.open(out, "w") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(base64.b64decode(res["audio_base64"]))
        return read_wav(out), json.load(open(out[:-4] + ".json"))
    # borrador local sin clave: silencio con la duración estimada (2,9 palabras/s)
    n = len(text.split()); d = n / 2.9 + 0.25
    return np.zeros(int(d * SR)), None


def gate(x, al):   # silencio entre palabras (respiraciones), palabras intactas
    cs, ts, te = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    keep = np.zeros(len(x)); ws = None; pe = 0
    for c, a, b in zip(cs + [" "], ts + [0], te + [0]):
        if not c.isspace() and ws is None: ws = a
        if c.isspace() and ws is not None:
            keep[max(0, int((ws - 0.035) * SR)): min(len(x), int((pe + 0.06) * SR))] = 1; ws = None
        if not c.isspace(): pe = b
    f = int(0.012 * SR)
    return x * np.clip(np.convolve(keep, np.ones(f) / f, "same"), 0, 1)


def word_starts(text, x, al):
    words = clean(text).split()
    st = []
    if al:
        prev = " "
        for c, t in zip(al.get("characters") or [], al.get("character_start_times_seconds") or []):
            if not c.isspace() and prev.isspace(): st.append(t)
            prev = c
    if len(st) == len(words):
        return st
    dur = len(x) / SR; wts = [len(w) + 2 for w in words]; tot = sum(wts); acc = 0; out = []
    for w_ in wts:
        out.append(0.05 + (dur - 0.3) * acc / tot); acc += w_
    return out


def trim(x, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x, 0
    a = max(0, idx[0] - 200); tail = np.where(np.abs(x) > 0.03)[0]
    return x[a: max(idx[0] + 1, tail[-1]) + int(0.06 * SR)], a


beats = cfg["beats"]
t = 0.12
voice = np.zeros(int(200 * SR))
for i, B in enumerate(beats):
    x, al = tts(B["text"], beats[i - 1]["text"] if i else "", beats[i + 1]["text"] if i + 1 < len(beats) else "")
    if al and al.get("character_end_times_seconds"):
        x = gate(x, al)
    st = word_starts(B["text"], x, al)
    if cfg.get("tight") and al and al.get("character_end_times_seconds") and len(st) == len(clean(B["text"]).split()):
        x, st2 = tighten(x, al, float(cfg["tight"]))
        if len(st2) == len(st): st = st2
    x, cut = trim(x) if USE_EL else (x, 0)
    if i: t += B.get("gap", 0.10)
    B["t0"] = round(t, 3)
    B["wt"] = [round(t + max(0.0, s - cut / SR), 3) for s in st]
    B["words"] = B["text"].split()
    voice[int(t * SR): int(t * SR) + len(x)] += x
    t += len(x) / SR
    B["t1"] = round(t, 3)
TOTAL = round(t + cfg.get("tail", 1.4), 3)
N = int(TOTAL * SR); voice = voice[:N]
for i, B in enumerate(beats):
    B["end"] = beats[i + 1]["t0"] if i + 1 < len(beats) else TOTAL


def key_t(B, k, default=None):
    """time of the first word in beat B that starts with k (case/accents loose)."""
    k = k.lower().strip("*")
    for w, tt in zip(B["words"], B["wt"]):
        if re.sub(r"[^\wáéíóúñü]", "", w.lower()).startswith(k):
            return tt
    return B["t0"] if default is None else default


# ------------------------------------------------------------------ sound
tt = np.arange(N) / SR
fx = np.zeros(N)
EV = []
def sfx(kind, at, g=1.0): EV.append((kind, at, g))
def env_exp(m, tau): k = np.arange(m) / SR; return k, np.exp(-k / tau)
rng = np.random.default_rng(3)
def s_click():
    k, d = env_exp(int(0.03 * SR), 0.004)
    return (np.sin(2 * np.pi * 3200 * k) * 0.6 + rng.standard_normal(len(k)) * 0.4) * d
def s_tick():
    k, d = env_exp(int(0.02 * SR), 0.0025)
    return (np.sin(2 * np.pi * (2400 + rng.uniform(-300, 300)) * k) * 0.5 + rng.standard_normal(len(k)) * 0.5) * d
def s_pop():
    k, d = env_exp(int(0.09 * SR), 0.03)
    return np.sin(2 * np.pi * (380 + 520 * np.exp(-k * 45)) * k) * d * np.minimum(k / 0.002, 1)
def s_tock():
    k, d = env_exp(int(0.08 * SR), 0.018)
    return (np.sin(2 * np.pi * 1050 * k) + 0.4 * np.sin(2 * np.pi * 2630 * k)) * d
def s_swoosh(dur=0.26):
    m = int(dur * SR); k = np.arange(m) / SR
    nz = rng.standard_normal(m); out = np.zeros(m); y = 0.0
    a = 0.08
    for j in range(m):   # one-pole low-pass, cutoff rises then falls
        c = a + 0.25 * np.sin(np.pi * j / m)
        y += c * (nz[j] - y); out[j] = y
    return out * np.sin(np.pi * k / dur) ** 2 * 1.6
def s_thud():
    k, d = env_exp(int(0.35 * SR), 0.11)
    return np.sin(2 * np.pi * (48 + 70 * np.exp(-k * 28)) * k) * d * np.minimum(k / 0.002, 1)
def s_ring():   # tono de móvil: arpegio de marimba, dos veces
    out = np.zeros(int(1.15 * SR))
    for r_ in range(2):
        for k_, f_ in enumerate((784.0, 988.0, 1175.0, 988.0)):
            m = int(0.22 * SR); k = np.arange(m) / SR; d = np.exp(-k / 0.07)
            sig = (np.sin(2 * np.pi * f_ * k) + 0.25 * np.sin(2 * np.pi * f_ * 4 * k) * np.exp(-k / 0.01)) * d
            a = int((r_ * 0.6 + k_ * 0.1) * SR); out[a:a + m] += sig[: len(out) - a]
    return out
def s_ding():
    k, d = env_exp(int(0.6 * SR), 0.16)
    return (np.sin(2 * np.pi * 1568 * k) + 0.5 * np.sin(2 * np.pi * 2349 * k) + 0.2 * np.sin(2 * np.pi * 3136 * k)) * d
SND = {"ring": (s_ring, 0.30), "ding": (s_ding, 0.22), "click": (s_click, 0.22), "tick": (s_tick, 0.10), "pop": (s_pop, 0.30), "tock": (s_tock, 0.20),
       "swoosh": (s_swoosh, 0.10), "thud": (s_thud, 0.55)}


# Norma de Jose (4-dic): «no saturamos con tantos sonidos agudos». Por defecto los sonidos agudos van más bajos,
# el «ding» es más grave y todo el fx pasa por un filtro paso bajo suave (~4,5 kHz). "sfx_soft": false lo desactiva.
SOFT = cfg.get("sfx_soft", True)
SOFT_GAIN = {"click": 0.35, "tick": 0.35, "ding": 0.45, "tock": 0.5, "ring": 0.6, "pop": 0.7, "swoosh": 0.8, "thud": 1.0}
def s_ding_soft():
    k, d = env_exp(int(0.5 * SR), 0.12)
    return (np.sin(2 * np.pi * 784 * k) + 0.3 * np.sin(2 * np.pi * 1176 * k)) * d * np.minimum(k / 0.004, 1)
if SOFT: SND["ding"] = (s_ding_soft, 0.22)


def _lowpass(x, fc=4500.0, width=2500.0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.clip(1 - (f - fc) / width, 0, 1) ** 2   # rampa suave por encima de fc
    return np.fft.irfft(X, len(x))


def mix_sfx():
    for kind, at, g in EV:
        f, base = SND[kind]; sig = f(); a = int(max(0, at) * SR); b = min(N, a + len(sig))
        if b > a: fx[a:b] += sig[: b - a] * base * g * (SOFT_GAIN.get(kind, 1.0) if SOFT else 1.0)
    if SOFT: fx[:] = _lowpass(fx)
    # music bed: soft electric-piano chords + sub, 96 bpm, very low under the voice
    beat = 60 / 96; bar = beat * 4
    chords = [(220.0, 261.6, 329.6, 392.0), (174.6, 220.0, 261.6, 329.6), (130.8, 196.0, 261.6, 329.6), (196.0, 246.9, 293.7, 392.0)]
    bed = np.zeros(N)
    for bi in range(int(TOTAL / bar) + 2):
        ch = chords[bi % 4]
        for q in range(4):
            a = int((bi * bar + q * beat) * SR)
            if a >= N: break
            m = min(N - a, int(beat * 1.6 * SR)); k = np.arange(m) / SR
            note = sum(np.sin(2 * np.pi * f * k) * (1 if j else 1.2) for j, f in enumerate(ch)) / 4
            note += 0.25 * np.sin(2 * np.pi * ch[0] / 2 * k)
            bed[a: a + m] += note * np.exp(-k / 0.45) * np.minimum(k / 0.006, 1) * (1.0 if q in (0, 2) else 0.6)
        a = int(bi * bar * SR); m = min(max(0, N - a), int(bar * SR)); k = np.arange(m) / SR
        if m: bed[a: a + m] += np.sin(2 * np.pi * ch[0] / 4 * k) * 0.5 * np.minimum(k / 0.05, 1) * np.exp(-k / 1.4)
    fade = np.minimum(tt / 0.6, 1) * np.clip((TOTAL - tt) / 1.0, 0, 1)
    return fx + bed * fade * 0.028 * (1 if cfg.get("bed", True) else 0)


# ------------------------------------------------------------------ html helpers
JS, CSS_EXTRA = [], []
def j(s): JS.append(s)
def fr(sel, at, frm, to, dur=0.45, ease="back.out(1.5)"):
    j(f'tl.fromTo("{sel}",{json.dumps(frm)},Object.assign({json.dumps(to)},{{duration:{dur},ease:"{ease}",immediateRender:false}}),{at:.3f});')
def to(sel, at, vars, dur=0.4, ease="expo.out"):
    j(f'tl.to("{sel}",Object.assign({json.dumps(vars)},{{duration:{dur},ease:"{ease}"}}),{at:.3f});')
def st_(sel, at, vars):
    j(f'tl.set("{sel}",{json.dumps(vars)},{at:.3f});')
def pop(sel, at, s=True, y=26):
    fr(sel, at, {"opacity": 0, "scale": 0.86, "y": y}, {"opacity": 1, "scale": 1, "y": 0}, 0.42)
    if s: sfx("pop", at)


ICON = {
    "user": '<svg viewBox="0 0 48 48"><circle cx="24" cy="17" r="9" fill="currentColor"/><path d="M7 43c2-10 9-15 17-15s15 5 17 15z" fill="currentColor"/></svg>',
    "target": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="4"><circle cx="24" cy="24" r="18"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="3" fill="currentColor"/></svg>',
    "users": '<svg viewBox="0 0 48 48"><circle cx="17" cy="16" r="7" fill="currentColor"/><circle cx="33" cy="18" r="6" fill="currentColor" opacity=".55"/><path d="M3 40c1-8 7-12 14-12s13 4 14 12z" fill="currentColor"/><path d="M30 40c0-5-2-8-4-10 2-1 4-2 7-2 6 0 11 4 12 12z" fill="currentColor" opacity=".55"/></svg>',
    "chat": '<svg viewBox="0 0 48 48"><path d="M6 10h36v22H20l-9 8v-8H6z" fill="currentColor"/><circle cx="16" cy="21" r="2.6" fill="#fff"/><circle cx="24" cy="21" r="2.6" fill="#fff"/><circle cx="32" cy="21" r="2.6" fill="#fff"/></svg>',
    "spark": '<svg viewBox="0 0 48 48"><path d="M24 2c1.6 11 5 14.4 16 16-11 1.6-14.4 5-16 16-1.6-11-5-14.4-16-16 11-1.6 14.4-5 16-16z" fill="currentColor"/><path d="M39 30c.7 4.6 2.1 6 6.7 6.7-4.6.7-6 2.1-6.7 6.7-.7-4.6-2.1-6-6.7-6.7 4.6-.7 6-2.1 6.7-6.7z" fill="currentColor"/></svg>',
    "check": '<svg viewBox="0 0 48 48" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 25l8 8 16-17"/></svg>',
    "x": '<svg viewBox="0 0 48 48" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"><path d="M15 15l18 18M33 15L15 33"/></svg>',
    "send": '<svg viewBox="0 0 48 48" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M24 36V12M13 22l11-11 11 11"/></svg>',
    "doc": '<svg viewBox="0 0 48 48"><path d="M10 4h20l10 10v30H10z" fill="currentColor"/><path d="M30 4v10h10" fill="#fff" opacity=".5"/><rect x="16" y="22" width="18" height="3" rx="1.5" fill="#fff"/><rect x="16" y="29" width="18" height="3" rx="1.5" fill="#fff"/><rect x="16" y="36" width="11" height="3" rx="1.5" fill="#fff"/></svg>',
    "heart": '<svg viewBox="0 0 48 48"><path d="M24 42S5 30 5 17a9.5 9.5 0 0119-3 9.5 9.5 0 0119 3c0 13-19 25-19 25z" fill="currentColor"/></svg>',
    "q": '<svg viewBox="0 0 48 48"><text x="24" y="38" text-anchor="middle" font-family="BRC Inter" font-weight="700" font-size="38" fill="currentColor">?</text></svg>',
}
def ic(name, size, color=INK, extra=""):
    return f'<span class="ic" style="width:{size}px;height:{size}px;color:{color};{extra}">{ICON[name]}</span>'


def em(t):   # *palabra* -> <em>palabra</em>
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", e(t))


def win(inner, w, h, x=None, y=None, cls="", tab="Chat", style=""):
    pos = f"left:{(W - w) / 2 if x is None else x}px;top:{y}px;" if y is not None else ""
    return (f'<div class="win {cls}" style="{pos}width:{w}px;height:{h}px;{style}">'
            f'<div class="wbar"><i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i><i style="background:#28C840"></i>'
            f'<span class="tabs"><b>{tab}</b></span>{ic("spark", 34, ORANGE, "margin-left:auto")}</div>{inner}</div>')


def typed(gid, text, at, cps=26, sound=True):
    """text typed char by char into spans; returns (html, end time)."""
    spans = []; t_ = at
    for k, ch in enumerate(text):
        spans.append(f'<span class="ch" id="{gid}c{k}">{e(ch)}</span>')
        st_(f"#{gid}c{k}", t_, {"display": "inline"})
        if sound and ch != " " and k % 2 == 0: sfx("tick", t_)
        t_ += 1 / cps
    return "".join(spans), t_


# ------------------------------------------------------------------ visual groups
groups = []
for i, B in enumerate(beats):
    if B.get("vis") or not groups:
        groups.append({"id": f"g{len(groups)}", "vis": B.get("vis", {"kind": "blank"}), "beats": [B]})
    else:
        groups[-1]["beats"].append(B)


DAY = int(cfg.get("series", {}).get("day", 1)); OF = int(cfg.get("series", {}).get("of", 30))
def cellxy(d):
    return 100 + ((d - 1) % 6) * 142, 104 + ((d - 1) // 6) * 132


def V_wall(G):
    B0 = G["beats"][0]; gid = G["id"]
    prompts = G["vis"].get("prompts") or ["hazme un email", "resume este PDF", "ideas para Instagram", "traduce esto", "un post para LinkedIn",
               "responde a este cliente", "escribe la carta", "dame 10 nombres", "corrige el texto", "plan de la semana",
               "explícame esto", "un anuncio para la tienda"]
    cards = []
    for k, p in enumerate(prompts):
        c, r = k % 3, k // 3
        dark = (k * 7) % 5 == 0
        x, y = 40 + c * 340, 330 + r * 300 + (60 if c == 1 else 0)
        bg = INK if dark else "#fff"; fg = "#fff" if dark else INK
        cards.append(f'<div class="mini" id="{gid}m{k}" style="left:{x}px;top:{y}px;background:{bg};color:{fg}">'
                     f'<div class="mdots"><i></i><i></i><i></i></div>'
                     f'<div class="mbub" style="background:{BLUE if not dark else "#2a2d36"}">{e(p)}</div>'
                     f'<div class="mline" style="width:80%;background:{"#3a3d47" if dark else LINE}"></div>'
                     f'<div class="mline" style="width:62%;background:{"#3a3d47" if dark else LINE}"></div>'
                     f'<div class="mline" style="width:70%;background:{"#3a3d47" if dark else LINE}"></div></div>')
    big = (f'<div class="bigcard" id="{gid}big">{ic("spark", 120, ORANGE)}<div class="bct">{e(G["vis"].get("big", "Prompt"))}</div>'
           f'<div class="bcq">?</div></div>')
    stick = f'<div class="sticker" id="{gid}st" style="left:640px;top:318px;transform:rotate(6deg)">DÍA {DAY} / {OF}</div>'
    j(f'tl.fromTo("#{gid} .wallw",{{scale:1.0,y:0}},{{scale:1.07,y:-30,duration:{B0["end"]:.2f},ease:"none",immediateRender:false}},0);')
    for k in range(len(prompts)):
        fr(f"#{gid}m{k}", 0, {"y": 0}, {"y": -12 if k % 2 else 12}, 2.0, "sine.inOut")
    tp = key_t(B0, G["vis"].get("big_at", "prompt"))
    to(f"#{gid} .wallw", tp - 0.1, {"opacity": 0.28, "filter": "blur(3px)"}, 0.35)
    pop(f"#{gid}big", tp - 0.08)
    fr(f"#{gid}big .bcq", tp + 0.25, {"opacity": 0, "scale": 0.3, "rotation": -30}, {"opacity": 1, "scale": 1, "rotation": 8}, 0.5, "back.out(3)")
    sfx("tock", tp + 0.25)
    sfx("click", key_t(B0, "chatgpt"))
    return f'<div class="wallw">{"".join(cards)}</div>{stick}{big}'


def V_calendar(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    mode = v.get("mode", "intro")
    cells = []
    for d in range(1, 31):
        c, r = (d - 1) % 6, (d - 1) // 6
        cells.append(f'<div class="cell" id="{gid}d{d}" style="left:{c * 142}px;top:{r * 132}px"><span>{d}</span></div>')
    head = (f'<div class="calh"><span class="mono">IA DESDE CERO</span><b>30 días</b></div>')
    out = (f'<div class="cal" id="{gid}cal">{head}<div class="cgrid">{"".join(cells)}</div></div>')
    if mode == "intro":
        tc = key_t(B0, "treinta") - 0.05
        for d in range(1, 31):
            fr(f"#{gid}d{d}", tc + d * 0.022, {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1}, 0.35)
            if d % 3 == 0: sfx("tick", tc + d * 0.022, 1.6)
        pop(f"#{gid}cal .calh", B0["t0"], s=False)
        tu = key_t(B0, v.get("at", "uno"))
        for d in range(1, DAY):
            st_(f"#{gid}d{d}", tu - 0.05, {"backgroundColor": BLUE, "color": "#fff"})
        to(f"#{gid}d{DAY}", tu - 0.05, {"backgroundColor": BLUE, "color": "#fff", "scale": 1.12}, 0.35, "back.out(2)")
        out += f'<div class="ring" id="{gid}ring" style="left:{cellxy(DAY)[0]}px;top:{cellxy(DAY)[1]}px"></div><div class="sticker" id="{gid}hoy" style="left:{cellxy(DAY)[0] + 50}px;top:{cellxy(DAY)[1] - 34}px;transform:rotate(-6deg);font-size:24px;opacity:0">HOY</div>'
        pop(f"#{gid}hoy", tu + 0.1, s=False)
        fr(f"#{gid}ring", tu, {"opacity": 0.9, "scale": 0.6}, {"opacity": 0, "scale": 2.2}, 0.7, "power2.out")
        sfx("tock", tu)
    else:   # next: día 1 hecho, día 2 mañana + seguir
        st_(f"#{gid} .cell", 0, {"opacity": 1})
        for d in range(1, DAY + 1):
            out = out.replace(f'id="{gid}d{d}" style="', f'id="{gid}d{d}" style="background:{BLUE};color:#fff;')
        out += f'<div class="ck" id="{gid}ck" style="left:{cellxy(DAY)[0] + 96}px;top:{cellxy(DAY)[1] - 20}px">{ic("check", 40)}</div>'
        pop(f"#{gid}ck", B0["t0"] + 0.15)
        td = key_t(B0, v.get("at", "dos"))
        to(f"#{gid}d{min(DAY + 1, OF)}", td - 0.05, {"backgroundColor": LAV, "borderColor": BLUE, "scale": 1.12, "color": BLUE}, 0.35, "back.out(2)")
        sfx("tock", td)
        out += (f'<div class="tip" id="{gid}tip"><span class="mono">MAÑANA · DÍA {DAY + 1}</span>'
                f'<b>{em(v.get("next", ""))}</b></div>')
        pop(f"#{gid}tip", key_t(B0, v.get("tip_at", "por")) - 0.05)
        out += f'<div class="follow" id="{gid}fol">Seguir <b>+</b></div>'
        tf = key_t(B0, "sígueme", G["beats"][-1]["wt"][-4] if len(G["beats"][-1]["wt"]) > 4 else B0["t1"])
        pop(f"#{gid}fol", tf - 0.1)
        to(f"#{gid}fol", tf + 0.5, {"scale": 0.92}, 0.08, "power1.in")
        to(f"#{gid}fol", tf + 0.58, {"scale": 1, "backgroundColor": INK}, 0.25, "back.out(2)")
        j(f'tl.set("#{gid}fol",{{innerHTML:"Siguiendo ✓"}},{tf + 0.58:.3f});')
        sfx("click", tf + 0.5)
    return f'<div class="stage">{out}</div>'


def V_window(G):
    """chat window; beat 0 types a short prompt, later beats can add a reply (generic or good)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    full = v.get("parts")   # list of [label, text] -> long prompt with coloured chips
    t_type = key_t(B0, v.get("type_at", "")) if v.get("type_at") else B0["t0"] + 0.3
    if full:
        body = []; tcur = t_type; cols = [BLUE, "#8A5CF6", "#E8833A", GREEN]
        for k, (lab, txt) in enumerate(full):
            h_, tend = typed(f"{gid}p{k}", txt + " ", tcur, cps=v.get("cps", 34))
            body.append(f'<span class="part" id="{gid}pt{k}" style="--c:{cols[k]}">{h_}<span class="chip" id="{gid}chip{k}" style="background:{cols[k]}">{e(lab)}</span></span>')
            pop(f"#{gid}chip{k}", tend - 0.05)
            to(f"#{gid}pt{k}", tend - 0.05, {"backgroundColor": cols[k] + "22"}, 0.3)
            tcur = tend + 0.05
        inp = "".join(body); tsend = tcur + 0.15
        h_win = 820
    else:
        inp, tsend = typed(f"{gid}p", v.get("prompt", "Hazme un email"), t_type, cps=v.get("cps", 16))
        tsend += 0.25; h_win = 760
    reply = v.get("reply")        # "generic" | "good"
    rh = ""
    if G["beats"][1:] or reply:
        Bn = G["beats"][1] if len(G["beats"]) > 1 else B0
        tr = key_t(Bn, v.get("reply_at", "responde")) if len(G["beats"]) > 1 else tsend + 0.3
        good = reply == "good"
        lines = "".join(f'<div class="rl" id="{gid}r{k}" style="width:{w}%;{"background:" + LAV if good else ""}"></div>'
                        for k, w in enumerate([92, 84, 96, 60] if good else [88, 70, 80]))
        txt = (f'<div class="rtxt">{e(v.get("reply_text", ""))}</div>' if v.get("reply_text") else "")
        rh = f'<div class="reply" id="{gid}rep">{ic("spark", 40, ORANGE)}<div style="flex:1">{txt}{lines}</div></div>'
        pop(f"#{gid}rep", tr)
        for k in range(4 if good else 3):
            fr(f"#{gid}r{k}", tr + 0.15 + k * 0.08, {"scaleX": 0}, {"scaleX": 1}, 0.35, "power3.out")
        if v.get("sticker"):
            ts = key_t(Bn, v.get("sticker_at", v["sticker"].lower())) if (len(G["beats"]) > 1 or v.get("sticker_at")) else tr + 0.6
            col = GREEN if good else RED
            rh += f'<div class="sticker big" id="{gid}stk" style="background:{col};left:560px;top:{v.get("sticker_top", 300 if good else 330)}px;opacity:0">{e(v["sticker"])}</div>'
            fr(f"#{gid}stk", ts, {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -7}, 0.32, "power4.in")
            sfx("thud", ts + 0.25, 0.5); sfx("click", ts + 0.27)
    send = f'<div class="sendb" id="{gid}send">{ic("send", 40)}</div>'
    to(f"#{gid}send", tsend, {"scale": 0.85}, 0.08, "power1.in"); to(f"#{gid}send", tsend + 0.08, {"scale": 1}, 0.25, "back.out(3)")
    sfx("click", tsend)
    ph = "" if full else f'<div class="ph0" id="{gid}ph">{ic("spark", 110, ORANGE)}<b>¿En qué te ayudo hoy?</b></div>'
    if rh and not full: to(f"#{gid}ph", B0["t0"] + 0.01 if False else (key_t(G["beats"][1], v.get("reply_at", "responde")) if len(G["beats"]) > 1 else tsend), {"opacity": 0, "scale": 0.9}, 0.25)
    inner = (f'{ph}<div class="wbody">{rh}<div class="inp {"long" if full else ""}" id="{gid}inp"><div class="itxt">{inp}<span class="caret"></span></div>{send}</div></div>')
    return f'<div class="stage">{win(inner, 940, h_win, y=0, tab=v.get("tab", "Chat"))}</div>'


def V_intern(G):
    gid = G["id"]; B0 = G["beats"][0]
    tb = key_t(B0, "becario"); tc = key_t(B0, "contexto")
    out = (f'<div class="av" id="{gid}a1" style="left:80px;top:180px">{ic("user", 120, BLUE)}<span>Tú</span></div>'
           f'<div class="av" id="{gid}a2" style="left:700px;top:180px">{ic("user", 120, INK)}<span>Becario nuevo</span></div>'
           f'<div class="note" id="{gid}n">“Hazme un email”</div>'
           f'<div class="bubble" id="{gid}bub">{ic("q", 70, BLUE)}{ic("q", 54, BLUE)}{ic("q", 40, BLUE)}</div>'
           f'<div class="ctxbox" id="{gid}ctx"><span class="mono">CONTEXTO</span>{ic("x", 30, "#fff", f"background:{RED};border-radius:50%;padding:6px;position:absolute;right:-18px;top:-18px")}</div>')
    pop(f"#{gid}a1", B0["t0"]); pop(f"#{gid}a2", tb - 0.05)
    fr(f"#{gid}n", B0["t0"] + 0.35, {"opacity": 0, "x": -40, "y": 0}, {"opacity": 1, "x": 0, "y": 0}, 0.4)
    to(f"#{gid}n", tb + 0.2, {"x": 330, "y": 40, "rotation": 4}, 0.6, "power3.inOut"); sfx("swoosh", tb + 0.2)
    pop(f"#{gid}ctx", tc - 0.05); pop(f"#{gid}bub", tc + 0.3)
    j(f'tl.to("#{gid}bub .ic",{{y:-14,duration:.35,ease:"sine.inOut",yoyo:true,repeat:5,stagger:.12}},{tc + 0.6:.3f});')
    return f'<div class="stage">{out}</div>'


def V_bignum(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    tn = key_t(B0, v.get("at", "cuatro"))
    icons = v.get("icons", ["user", "target", "users", "chat"])
    x0 = (W - (len(icons) * 230 - 40)) / 2
    tiles = "".join(f'<div class="tile" id="{gid}t{k}" style="left:{x0 + k * 230:.0f}px">{ic(n, 96, BLUE)}</div>' for k, n in enumerate(icons))
    out = f'<div class="bign" id="{gid}n">{e(v.get("n", "4"))}</div>{tiles}'
    fr(f"#{gid}n", tn - 0.08, {"opacity": 0, "scale": 0.4, "y": 60}, {"opacity": 1, "scale": 1, "y": 0}, 0.5, "back.out(2.2)")
    sfx("pop", tn - 0.05, 1.4)
    tp = key_t(B0, v.get("tiles_at", "piezas"), tn + 0.4)
    for k in range(len(icons)):
        pop(f"#{gid}t{k}", tp + k * 0.09, s=(k % 2 == 0))
    return f'<div class="stage">{out}</div>'


def V_checklist(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    items = v["items"]   # [[icon, label, key], ...]
    rows = "".join(f'<div class="row" id="{gid}r{k}">{ic(n, 64, BLUE, "background:#fff;border-radius:18px;padding:14px")}'
                   f'<b>{e(lab)}</b><span class="cc" id="{gid}c{k}">{ic("check", 34)}</span></div>' for k, (n, lab, _) in enumerate(items))
    out = f'<div class="list" id="{gid}l"><div class="lh"><span class="mono">{e(v.get("head", "TU PROMPT"))}</span><b>{e(v.get("title", "4 piezas"))}</b></div>{rows}</div>'
    pop(f"#{gid}l", B0["t0"], s=False)
    for k, (_, _, key) in enumerate(items):
        tk = key_t(B0, key)
        to(f"#{gid}r{k}", tk - 0.05, {"backgroundColor": LAV, "borderColor": BLUE, "x": 0}, 0.3)
        fr(f"#{gid}c{k}", tk + 0.05, {"scale": 0, "backgroundColor": GREEN}, {"scale": 1, "backgroundColor": GREEN}, 0.4, "back.out(3)")
        sfx("tock", tk + 0.05)
    return f'<div class="stage">{out}</div>'


def V_compare(G):
    gid = G["id"]; B0 = G["beats"][0]
    td = key_t(B0, "diferencia")
    left = (f'<div class="col" id="{gid}L"><span class="mono lab">SIN PIEZAS</span>'
            f'<div class="pp">Hazme un email</div><div class="arrow">↓</div>'
            f'<div class="rr">{"".join(f"<i style=width:{w}%></i>" for w in (90, 70, 80))}</div>'
            f'<div class="sticker" id="{gid}s1" style="background:{RED};left:60px;top:560px;transform:rotate(-8deg);opacity:0">GENÉRICO</div></div>')
    right = (f'<div class="col" id="{gid}R" style="left:530px"><span class="mono lab" style="color:{BLUE}">CON 4 PIEZAS</span>'
             f'<div class="pp long"><em style="background:{BLUE}"></em>Soy dentista… <em style="background:#8A5CF6"></em>recordar la cita <em style="background:#E8833A"></em>a un paciente mayor <em style="background:{GREEN}"></em>tono cercano</div>'
             f'<div class="arrow" style="color:{BLUE}">↓</div>'
             f'<div class="rr good"><b>Hola, Carmen:</b> le recordamos su cita de mañana a las 10:00. Si necesita cambiarla, llámenos. ¡Un saludo!</div>'
             f'<div class="sticker" id="{gid}s2" style="background:{GREEN};left:250px;top:610px;transform:rotate(7deg);opacity:0">ÚTIL</div></div>')
    pop(f"#{gid}L", B0["t0"]); pop(f"#{gid}R", td)
    for k, (s, tt_) in enumerate([("s1", td - 0.25), ("s2", td + 0.7)]):
        fr(f"#{gid}{s}", tt_, {"opacity": 0, "scale": 2.2}, {"opacity": 1, "scale": 1}, 0.3, "power4.in")
        sfx("thud", tt_ + 0.22, 0.45); sfx("click", tt_ + 0.25)
    return f'<div class="stage">{left}{right}</div>'


def V_punch(G):
    gid = G["id"]; B0 = G["beats"][0]
    lines = G["vis"]["lines"]   # list of strings with *keyword*
    out = []; k = 0
    for li, ln in enumerate(lines):
        ws = []
        for w in ln.split():
            kw = w.startswith("*")
            ws.append(f'<span class="pw{" kw" if kw else ""}" id="{gid}w{k}">{e(w.strip("*"))}</span>'); k += 1
        out.append(f'<div class="pl">{" ".join(ws)}</div>')
    for i_ in range(k):
        tw = B0["wt"][i_] if i_ < len(B0["wt"]) else B0["t1"]
        fr(f"#{gid}w{i_}", tw - 0.03, {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, 0.25, "power3.out")
    sfx("thud", B0["t0"] - 0.05, 0.9)
    return f'<div class="punchin">{"".join(out)}</div>'


def V_cta(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    kw = cfg["keyword"]
    tk = key_t(B0, "comenta")
    txt, tend = typed(f"{gid}k", v.get("typed", kw), tk + 0.05, cps=v.get("cps", 11))
    post = (f'<div class="post" id="{gid}post"><div class="ph">{ic("spark", 70, ORANGE)}<b>{e(v.get("post_title", "IA desde cero"))}</b><span class="mono">{e(v.get("post_sub", f"DÍA {DAY} / {OF}"))}</span></div>'
            f'<div class="acts">{ic("heart", 46, RED)}{ic("chat", 46, INK)}</div></div>')
    box = (f'<div class="cbox" id="{gid}box">{ic("user", 52, BLUE, "background:" + LAV + ";border-radius:50%;padding:8px")}'
           f'<div class="ctxt">{txt}<span class="caret"></span></div><div class="sendb sm" id="{gid}sb">{ic("send", 30)}</div></div>')
    pdf = (f'<div class="pdf" id="{gid}pdf">{ic("doc", 84, BLUE)}<div><span class="mono">{e(v.get("label", "PLANTILLA GRATIS"))}</span>'
           f'<b>{e(v.get("pdf", "Las 4 piezas de un buen prompt"))}</b></div>{ic("check", 34, "#fff", f"background:{GREEN};border-radius:50%;padding:6px;margin-left:auto")}</div>')
    pop(f"#{gid}post", B0["t0"] - 0.1, s=False); pop(f"#{gid}box", B0["t0"] + 0.1)
    to(f"#{gid}sb", tend + 0.1, {"scale": 0.85}, 0.08); to(f"#{gid}sb", tend + 0.18, {"scale": 1}, 0.25, "back.out(3)")
    sfx("click", tend + 0.1)
    tp = key_t(B0, v.get("at", "plantilla"), tend + 0.5)
    pop(f"#{gid}pdf", tp - 0.05)
    return f'<div class="stage">{post}{box}{pdf}</div>'


def V_exam(G):
    """hoja de examen: el alumno escribe una respuesta inventada con seguridad (sello) y, en la beat siguiente,
    dos casillas de puntuación: arriesgar (+1 si acierta) frente a «no lo sé» (0)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    ta = key_t(B0, v.get("type_at", "respuesta"))
    ans, tend = typed(f"{gid}a", v.get("a", "Sídney"), ta, cps=v.get("cps", 12))
    lines = "".join(f'<div class="exl" style="top:{y}px"></div>' for y in (330, 420))
    paper = (f'<div class="exam" id="{gid}p"><div class="exh"><span class="mono">{e(v.get("head", "EXAMEN"))}</span>'
             f'<span class="exn">Nombre: <i>{e(v.get("name", "La IA"))}</i></span></div>'
             f'<div class="exq">{e(v.get("q", "3. ¿Capital de Australia?"))}</div>'
             f'<div class="exa">{ans}<span class="caret"></span></div>{lines}'
             f'<div class="exg" id="{gid}g">?</div></div>')
    pop(f"#{gid}p", B0["t0"] - 0.05, s=False)
    fr(f"#{gid}p", B0["t0"] + 0.2, {"rotation": -1.5}, {"rotation": 1}, 2.4, "sine.inOut")
    tj = key_t(B0, v.get("sticker_at", "juega"))
    stk = f'<div class="sticker big" id="{gid}stk" style="background:{RED};left:520px;top:470px;opacity:0">{e(v.get("sticker", "SE LA JUEGA"))}</div>'
    fr(f"#{gid}stk", tj, {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -7}, 0.32, "power4.in")
    sfx("thud", tj + 0.25, 0.5); sfx("click", tj + 0.27)
    fr(f"#{gid}g", tj + 0.5, {"opacity": 0, "scale": 0.3, "rotation": -30}, {"opacity": 1, "scale": 1, "rotation": 10}, 0.45, "back.out(3)")
    sfx("tock", tj + 0.5)
    boxes = ""
    if len(G["beats"]) > 1:
        B1 = G["beats"][1]
        L, R = v.get("left", ["Se la juega", "+1 si acierta"]), v.get("right", ["«No lo sé»", "0 puntos"])
        boxes = (f'<div class="sbox" id="{gid}L" style="left:110px"><span class="mono">{e(L[0])}</span><b style="color:{GREEN}">{e(L[1])}</b></div>'
                 f'<div class="sbox" id="{gid}R" style="left:560px"><span class="mono">{e(R[0])}</span><b style="color:#9a9aa3">{e(R[1])}</b></div>')
        tl_ = key_t(B1, v.get("left_at", "acertar")); tr_ = key_t(B1, v.get("right_at", "no"))
        pop(f"#{gid}L", tl_ - 0.1); pop(f"#{gid}R", tr_ - 0.1)
        to(f"#{gid}L", tr_ + 0.45, {"scale": 1.06, "borderColor": GREEN}, 0.3, "back.out(2)")
        to(f"#{gid}p", tl_ - 0.15, {"scale": 0.86, "y": -40}, 0.4, "power3.out")
    return f'<div class="stage">{paper}{stk}{boxes}</div>'


TKCOL = ["#DCE3FD", "#FFE2C7", "#D3F4E4", "#F7D9F0", "#FFF1B8", "#DDEBFF", "#E8DEFF"]
def V_tokens(G):
    """texto que se parte en tokens de colores (como el Tokenizer), con piezas tipo Lego y contador.
    data: toks [trozos con su espacio], head, tag, type_at, split_at, studs_at, pair (índices de una palabra en 2 piezas),
    pair_at, pair_label, count_at, tool (true = ventana del Tokenizer con contador de tokens y caracteres)."""
    v = G["vis"]; gid = G["id"]; Bs = G["beats"]; B0 = Bs[0]
    def kt(k, d=None):
        for B in Bs:
            if any(re.sub(r"[^\wáéíóúñü]", "", w.lower()).startswith(k.lower()) for w in B["words"]):
                return key_t(B, k)
        return d if d is not None else B0["t0"]
    toks = v["toks"]
    t_type = kt(v["type_at"]) if v.get("type_at") else None
    t_split = kt(v.get("split_at", "trozos"))
    spans = []; tcur = t_type if t_type is not None else 0
    for k, tk in enumerate(toks):
        txt = tk.replace(" ", " ")
        spans.append(f'<span class="tk" id="{gid}k{k}">{e(txt)}<i class="stud" style="left:18%"></i><i class="stud" style="right:18%"></i></span>')
        if t_type is not None:
            st_(f"#{gid}k{k}", tcur, {"display": "inline-block"}); tcur += max(0.05, len(tk) / 30)
            if k % 2 == 0: sfx("tick", tcur)
    for k in range(len(toks)):
        tk_ = t_split + k * 0.07
        to(f"#{gid}k{k}", tk_, {"backgroundColor": TKCOL[k % len(TKCOL)], "marginRight": 12, "marginBottom": 22, "paddingLeft": 10, "paddingRight": 10}, 0.32, "back.out(2)")
        if k % 2 == 0: sfx("tock", tk_, 0.7)
    if v.get("studs_at"):
        ts = kt(v["studs_at"])
        j(f'tl.fromTo("#{gid} .stud",{{opacity:0,y:8}},{{opacity:1,y:0,duration:.25,stagger:.03,ease:"back.out(3)",immediateRender:false}},{ts - 0.05:.3f});')
        j(f'tl.to("#{gid} .tk",{{y:-10,duration:.18,yoyo:true,repeat:1,stagger:.05,ease:"sine.inOut"}},{ts + 0.1:.3f});')
        sfx("pop", ts)
    extra = ""
    if v.get("pair"):
        tp = kt(v.get("pair_at", "varias"))
        for k in v["pair"]:
            to(f"#{gid}k{k}", tp - 0.05, {"scale": 1.12, "boxShadow": f"0 0 0 5px {BLUE}"}, 0.3, "back.out(3)")
        extra += f'<div class="sticker big" id="{gid}pr" style="background:{BLUE};left:500px;top:{v.get("pair_top", 560)}px;opacity:0">{e(v.get("pair_label", "1 PALABRA = 2 PIEZAS"))}</div>'
        fr(f"#{gid}pr", tp + 0.15, {"opacity": 0, "scale": 2.2, "rotation": -16}, {"opacity": 1, "scale": 1, "rotation": -6}, 0.32, "power4.in")
        sfx("thud", tp + 0.4, 0.5); sfx("click", tp + 0.42)
    cnt = ""
    if v.get("count_at"):
        tc = kt(v["count_at"])
        nch = len("".join(toks))
        cnt = (f'<div class="tkc" id="{gid}cnt"><div><span class="mono">TOKENS</span><b id="{gid}cn">0</b></div>'
               f'<div><span class="mono">CARACTERES</span><b>{nch}</b></div></div>')
        pop(f"#{gid}cnt", tc - 0.1, s=False)
        for k in range(len(toks)):
            j(f'tl.set("#{gid}cn",{{innerHTML:"{k + 1}"}},{tc + k * 0.06:.3f});')
        sfx("pop", tc)
    tag = f'<span class="tktag mono">{e(v.get("tag", "EJEMPLO"))}</span>'
    head = f'<div class="tkh"><span class="mono">{e(v.get("head", "LO QUE TÚ ESCRIBES"))}</span>{tag}</div>'
    body = f'<div class="tkbox" id="{gid}box">{head}<div class="tkt{" typed" if t_type is not None else ""}">{"".join(spans)}</div>{cnt}</div>'
    if v.get("tool"):
        inner = f'<div class="wbody" style="justify-content:flex-start">{body}</div>'
        out = win(inner, 940, v.get("h", 760), y=0, tab="Tokenizer")
        fr(f"#{gid} .win", B0["t0"] - 0.1, {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, 0.4)
    else:
        out = body
        pop(f"#{gid}box", B0["t0"] - 0.08, s=False)
    return f'<div class="stage">{out}{extra}</div>'


def V_meter(G):
    """taxímetro de tokens: cada burbuja (pregunta, respuesta…) que entra suma tokens al contador.
    data: title, bubbles [[quién, texto, n, palabra]], sticker, sticker_at, sticker_col, coin_at."""
    v = G["vis"]; gid = G["id"]; Bs = G["beats"]; B0 = Bs[0]
    def kt(k):
        for B in Bs:
            if any(re.sub(r"[^\wáéíóúñü]", "", w.lower()).startswith(k.lower()) for w in B["words"]):
                return key_t(B, k)
        return B0["t0"] + 0.4
    meter = (f'<div class="meter" id="{gid}m"><div class="mtop"><span class="mono">{e(v.get("title", "TAXÍMETRO DE LA IA"))}</span>'
             f'<i class="led" id="{gid}led"></i></div><div class="mdig"><b id="{gid}n">0</b><span class="mono">tokens</span></div>'
             f'<div class="mbar"><i id="{gid}bar"></i></div></div>')
    pop(f"#{gid}m", B0["t0"] - 0.08, s=False)
    j(f'tl.to("#{gid}led",{{opacity:.25,duration:.3,yoyo:true,repeat:{int((G["b"] - G["a"]) / 0.6)},ease:"none"}},{B0["t0"]:.3f});')
    bub = []; total = 0; tot_all = sum(b[2] for b in v["bubbles"])
    j(f'const _m{gid}={{v:0}};')
    for k, (who, txt, n, at) in enumerate(v["bubbles"]):
        tb = kt(at); right = k % 2 == 1
        bub.append(f'<div class="mb{" r" if right else ""}" id="{gid}b{k}" style="top:{380 + k * 160}px"><span class="mono">{e(who)}</span>{e(txt)}'
                   f'<em class="plus" id="{gid}p{k}">+{n}</em></div>')
        fr(f"#{gid}b{k}", tb - 0.1, {"opacity": 0, "x": 80 if right else -80}, {"opacity": 1, "x": 0}, 0.4, "back.out(1.6)")
        fr(f"#{gid}p{k}", tb + 0.25, {"opacity": 0, "scale": 0.3}, {"opacity": 1, "scale": 1}, 0.35, "back.out(3)")
        to(f"#{gid}p{k}", tb + 0.75, {"y": -260 - k * 160, "x": -40 if right else 40, "opacity": 0, "scale": 0.6}, 0.5, "power2.in")
        total += n
        j(f'tl.to(_m{gid},{{v:{total},duration:.6,ease:"power2.out",onUpdate:()=>{{document.getElementById("{gid}n").textContent=Math.round(_m{gid}.v)}}}},{tb + 1.15:.3f});')
        fr(f"#{gid}bar", tb + 1.15, {"scaleX": (total - n) / tot_all}, {"scaleX": total / tot_all}, 0.6, "power2.out")
        to(f"#{gid}m", tb + 1.15, {"scale": 1.04}, 0.1, "power1.out"); to(f"#{gid}m", tb + 1.25, {"scale": 1}, 0.3, "back.out(3)")
        sfx("pop", tb + 0.25); sfx("tick", tb + 1.15, 1.4); sfx("tick", tb + 1.3, 1.4); sfx("tick", tb + 1.45, 1.4)
    stk = ""
    if v.get("sticker"):
        ts = kt(v.get("sticker_at", "paga"))
        stk = f'<div class="sticker big" id="{gid}stk" style="background:{v.get("sticker_col", RED)};left:{v.get("sticker_left", 470)}px;top:{v.get("sticker_top", 250)}px;opacity:0">{e(v["sticker"])}</div>'
        fr(f"#{gid}stk", ts, {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -7}, 0.32, "power4.in")
        sfx("thud", ts + 0.25, 0.5); sfx("click", ts + 0.27)
    return f'<div class="stage">{meter}{"".join(bub)}{stk}</div>'



# ------------------------------------------------------------------ "Te reviso el negocio" (1-dic): búsqueda, cuadrícula 3x3, web caída, reseñas
def V_search(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    rows = v.get("rows", [["Clínica dental ████", "4,7", 0], ["Dental ███ Centro", "4,6", 0], ["Esta clínica", "4,8", 1]])
    pins = "".join(f'<i class="pin" id="{gid}pin{k}" style="left:{x}px;top:{y}px;background:{BLUE if hl else RED}"></i>'
                   for k, (x, y, hl) in enumerate([(150, 90, 0), (330, 150, 0), (440, 70, 1), (90, 200, 0), (520, 210, 0)]))
    res = "".join(f'<div class="srow{" me" if hl else ""}" id="{gid}r{k}"><span class="sn">{k + 1}</span><div><b>{e(n)}</b>'
                  f'<span class="st">★★★★★ <em>{e(sc)}</em></span></div></div>' for k, (n, sc, hl) in enumerate(rows))
    out = (f'<div class="phone" id="{gid}ph"><div class="sbar">{ic("q", 34, "#8E8F98")}<span>{e(v.get("query", "dentista cerca de mí"))}</span></div>'
           f'<div class="map">{pins}</div>{res}</div>')
    for k in range(len(rows)):
        fr(f"#{gid}r{k}", 0.15 + k * 0.12, {"opacity": 0, "x": 40}, {"opacity": 1, "x": 0}, 0.35, "power3.out")
    if v.get("sticker"):
        ts = key_t(B0, v.get("sticker_at", "calle"))
        out += f'<div class="sticker big" id="{gid}stk" style="background:{RED};left:560px;top:600px;opacity:0">{e(v["sticker"])}</div>'
        fr(f"#{gid}stk", ts - 0.1, {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -7}, 0.3, "power4.in")
        sfx("thud", ts + 0.15, 0.5); sfx("click", ts + 0.17)
    if v.get("hook"):   # pregunta-gancho grande, visible ya en el fotograma 0
        out += f'<div class="hookq" id="{gid}hq">{em(v["hook"])}</div>'
        j(f'tl.fromTo("#{gid}hq",{{scale:1}},{{scale:1.04,duration:.6,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}},0.2);')
    j(f'tl.to("#{gid} .me",{{boxShadow:"0 0 0 6px {BLUE}55",duration:.5,yoyo:true,repeat:5,ease:"sine.inOut"}},{key_t(B0, v.get("me_at", "clínica")):.3f});')
    return f'<div class="stage">{out}</div>'


def V_grid9(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    cols = v.get("grids", [["ESTA CLÍNICA", [1, 0, 0, 0, 0, 0, 0, 0, 0]], ["SU COMPETIDOR", [1, 1, 1, 1, 0, 1, 1, 1, 1]]])
    tn = key_t(B0, v.get("at", "nueve")); tr = key_t(B0, v.get("reveal_at", "ocho"))
    out = []
    for gi_, (lab, cells) in enumerate(cols):
        x0 = 70 + gi_ * 490 if len(cols) > 1 else 340   # una sola cuadrícula: centrada (5-dic)
        cs = "".join(f'<div class="g9" id="{gid}g{gi_}c{k}" style="left:{(k % 3) * 136}px;top:{(k // 3) * 136}px"></div>' for k in range(9))
        n = sum(cells)
        out.append(f'<div class="g9w" style="left:{x0}px"><span class="mono g9l">{e(lab)}</span><div class="g9g">{cs}</div>'
                   f'<div class="g9n" id="{gid}n{gi_}" style="color:{GREEN if n >= 5 else RED}">{n}/9</div></div>')
        for k in range(9):
            fr(f"#{gid}g{gi_}c{k}", tn + k * 0.04 + gi_ * 0.05, {"opacity": 0, "scale": 0.4}, {"opacity": 1, "scale": 1}, 0.3, "back.out(2)")
            if k % 3 == 0: sfx("tick", tn + k * 0.04, 1.5)
        for k, good in enumerate(cells):
            to(f"#{gid}g{gi_}c{k}", tr + gi_ * 0.45 + k * 0.05, {"backgroundColor": GREEN if good else RED, "borderColor": "#ffffff"}, 0.25)
        pop(f"#{gid}n{gi_}", tr + gi_ * 0.45 + 0.5)
    out.append(f'<div class="g9cap mono">{e(v.get("cap", "TOP 3 DE GOOGLE MAPS EN 9 PUNTOS A SU ALREDEDOR"))}</div>')
    return f'<div class="stage">{"".join(out)}</div>'


def V_weberr(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    tk = key_t(B0, v.get("at", "abre"))
    inner = (f'<div class="url">{ic("q", 30, "#8E8F98")}<span>{e(v.get("url", "www.clinica-████.es"))}</span></div>'
             f'<div class="spin" id="{gid}sp"></div>'
             f'<div class="err" id="{gid}err">{ic("doc", 120, "#C4C7D2")}<b>{e(v.get("msg", "No se puede acceder a este sitio web"))}</b><span class="mono">{e(v.get("code", "ERR_CONNECTION_REFUSED"))}</span></div>')
    j(f'tl.to("#{gid}sp",{{rotation:720,duration:{max(0.4, tk - B0["t0"]):.2f},ease:"none"}},{B0["t0"]:.3f});')
    st_(f"#{gid}sp", tk - 0.05, {"opacity": 0})
    fr(f"#{gid}err", tk - 0.05, {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, 0.35, "power3.out")
    out = win(inner, 900, 640, y=40, tab="Web")
    out += f'<div class="sticker big" id="{gid}stk" style="background:{RED};left:600px;top:20px;opacity:0">{e(v.get("sticker", "WEB CAÍDA"))}</div>'
    fr(f"#{gid}stk", tk + 0.35, {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": 6}, 0.3, "power4.in")
    sfx("thud", tk + 0.6, 0.5); sfx("click", tk + 0.62)
    return f'<div class="stage">{out}</div>'


def V_reviews(G):
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    tk = key_t(B0, v.get("at", "reseña"))
    revs = v.get("reviews", [["5", "Muy buen trato, repetiré"], ["5", "Rápidos y amables"], ["2", "Me cambiaron la cita sin avisar"]])
    cards = "".join(f'<div class="rv" id="{gid}v{k}"><div class="rvh">{ic("user", 54, BLUE, "background:" + LAV + ";border-radius:50%;padding:8px")}'
                    f'<span class="rst">{"★" * int(n)}<i>{"★" * (5 - int(n))}</i></span></div><p>{e(t)}</p>'
                    f'<span class="nr" id="{gid}nr{k}">SIN RESPUESTA</span></div>' for k, (n, t) in enumerate(revs))
    for k in range(len(revs)):
        fr(f"#{gid}v{k}", B0["t0"] + k * 0.12, {"opacity": 0, "y": 40}, {"opacity": 1, "y": 0}, 0.35, "power3.out")
        fr(f"#{gid}nr{k}", tk + k * 0.22, {"opacity": 0, "scale": 1.8}, {"opacity": 1, "scale": 1}, 0.25, "power4.in")
        sfx("tock", tk + k * 0.22)
    return f'<div class="stage"><div class="rvs">{cards}</div></div>'


def V_vs(G):
    """Dos columnas: este negocio frente a su competidor. Cada lado: lab, big, sub, rows [[texto, n, max]] (barras), good (bool)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    tl_ = key_t(B0, v.get("left_at", "")) if v.get("left_at") else B0["t0"] + 0.05
    tr_ = key_t(B0, v.get("at", "competidor"))
    out = []
    for si, (side, t_) in enumerate([(v["left"], tl_), (v["right"], tr_)]):
        col = GREEN if side.get("good") else RED
        rows = ""
        for k, (lab, n, mx) in enumerate(side.get("rows", [])):
            w = max(2, round(100 * n / max(1, mx)))
            rows += (f'<div class="vsr"><span class="mono">{e(lab)}</span><div class="vsb"><i id="{gid}b{si}{k}" style="width:{w}%;background:{col if k == side.get("hl", -1) else "#C9CCD6"}"></i></div>'
                     f'<b>{e(str(n))}</b></div>')
        out.append(f'<div class="vsc" id="{gid}c{si}" style="left:{60 + si * 490}px;border-color:{col}"><span class="mono vsl">{e(side["lab"])}</span>'
                   f'<div class="vsbig" style="color:{col}">{e(side["big"])}</div><div class="vss">{e(side.get("sub", ""))}</div>{rows}</div>')
        fr(f"#{gid}c{si}", t_ - 0.1, {"opacity": 0, "y": 50, "scale": 0.92}, {"opacity": 1, "y": 0, "scale": 1}, 0.4, "back.out(1.6)")
        sfx("tock", t_)
        for k in range(len(side.get("rows", []))):
            fr(f"#{gid}b{si}{k}", t_ + 0.15 + k * 0.06, {"scaleX": 0}, {"scaleX": 1}, 0.35, "power3.out")
    if v.get("sticker"):
        ts = key_t(G["beats"][-1], v.get("sticker_at", "")) if v.get("sticker_at") else tr_ + 0.6
        out.append(f'<div class="sticker big" id="{gid}stk" style="background:{RED};left:{v.get("sticker_left", 80)}px;top:{v.get("sticker_top", 600)}px;opacity:0">{e(v["sticker"])}</div>')
        fr(f"#{gid}stk", ts - 0.1, {"opacity": 0, "scale": 2.2, "rotation": -18}, {"opacity": 1, "scale": 1, "rotation": -6}, 0.3, "power4.in")
        sfx("thud", ts + 0.15, 0.5); sfx("click", ts + 0.17)
    return f'<div class="stage">{"".join(out)}</div>'

# ------------------------------------------------------------------ recopilatorio / VSL (1-dic noche): ficha realista, reseña, IA, llamadas, informe en el móvil, cierre
ICON.update({
    "phone": '<svg viewBox="0 0 48 48"><path d="M13 5h8l3 10-5 4c2 5 5 8 10 10l4-5 10 3v8c0 3-2 5-5 5C20 40 8 28 8 10c0-3 2-5 5-5z" fill="currentColor"/></svg>',
    "globe": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="3.5"><circle cx="24" cy="24" r="18"/><path d="M6 24h36M24 6c7 6 7 30 0 36M24 6c-7 6-7 30 0 36"/></svg>',
    "pin": '<svg viewBox="0 0 48 48"><path d="M24 4c8 0 14 6 14 14 0 10-14 26-14 26S10 28 10 18c0-8 6-14 14-14z" fill="currentColor"/><circle cx="24" cy="18" r="5" fill="#fff"/></svg>',
    "clock": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round"><circle cx="24" cy="24" r="18"/><path d="M24 13v12l8 5"/></svg>',
    "shield": '<svg viewBox="0 0 48 48"><path d="M24 4l16 6v12c0 11-7 18-16 22C15 40 8 33 8 22V10z" fill="currentColor"/><path d="M16 24l6 6 11-12" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "store": '<svg viewBox="0 0 48 48"><path d="M6 18l4-12h28l4 12c0 4-3 6-6 6s-6-2-6-6c0 4-3 6-6 6s-6-2-6-6c0 4-3 6-6 6s-6-2-6-6z" fill="currentColor"/><path d="M10 26v16h28V26" fill="none" stroke="currentColor" stroke-width="4"/></svg>',
    "nav": '<svg viewBox="0 0 48 48"><path d="M24 4l20 20-20 20L4 24z" fill="currentColor"/><path d="M17 28v-6h10v-4l6 6-6 6v-4h-6v2z" fill="#fff"/></svg>',
    "bookmark": '<svg viewBox="0 0 48 48"><path d="M12 5h24v38L24 33 12 43z" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round"/></svg>',
    "down": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M24 8v30M11 26l13 13 13-13"/></svg>',
    "up": '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"><path d="M24 40V10M11 22l13-13 13 13"/></svg>',
})
GBLUE = "#1A73E8"; COLS = {"red": RED, "green": GREEN, "blue": BLUE, "ink": INK, "orange": ORANGE, "gblue": GBLUE}


def gkt(G, k, default=None):
    """tiempo de la primera palabra que empieza por k en cualquier beat del grupo; número = segundos tras el inicio del grupo."""
    if isinstance(k, (int, float)): return G["beats"][0]["t0"] + k
    for B in G["beats"]:
        t_ = key_t(B, k, -1)
        if t_ >= 0: return t_
    return G["beats"][0]["t0"] + 0.3 if default is None else default


def slam(sel, at, rot=-6, thud=True):
    fr(sel, at, {"opacity": 0, "scale": 2.2, "rotation": rot - 12}, {"opacity": 1, "scale": 1, "rotation": rot}, 0.28, "power4.in")
    if thud: sfx("thud", at + 0.24, 0.5); sfx("click", at + 0.26)


def fx_layer(G):
    """extras sobre cualquier tarjeta: [{"t","at","x","y","col","rot","big","chip","sub"}] (x,y relativos al escenario)."""
    out = []
    for k, f in enumerate(G["vis"].get("fx", [])):
        fid = f'{G["id"]}fx{k}'; at = gkt(G, f.get("at", 0.2)); col = COLS.get(f.get("col", "red"), f.get("col", RED))
        if f.get("chip"):
            out.append(f'<div class="chipx" id="{fid}" style="left:{f["x"]}px;top:{f["y"]}px"><i style="background:{col}"></i><b>{e(f["t"])}</b>'
                       + (f'<span>{e(f["sub"])}</span>' if f.get("sub") else "") + '</div>')
            fr(f"#{fid}", at, {"opacity": 0, "y": 24, "scale": 0.9}, {"opacity": 1, "y": 0, "scale": 1}, 0.32, "back.out(2.2)"); sfx("pop", at, 0.8)
        else:
            out.append(f'<div class="sticker{" big" if f.get("big", True) else ""}" id="{fid}" style="background:{col};left:{f["x"]}px;top:{f["y"]}px;opacity:0">{e(f["t"])}</div>')
            slam(f"#{fid}", at, f.get("rot", -6))
    return f'<div class="stage fxl">{"".join(out)}</div>' if out else ""


def bars(ws, col="#D9DBE3", h=18):
    return "".join(f'<i class="bar" style="width:{w}%;height:{h}px;background:{col}"></i>' for w in ws)


def V_gbp(G):
    """ficha de Google realista (anonimizada). rows [[icono, texto, clave, link?]]; hl = clave de la fila que se marca en `at`."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    rating = v.get("rating"); n = v.get("n", 0)
    stars = (f'<b>{e(rating)}</b><span class="gst">★★★★★</span><span class="gn">({e(str(n))})</span>' if rating
             else '<span class="gst off">★★★★★</span><span class="gn">Sin reseñas</span>')
    acts = "".join(f'<div class="gact{" p" if k == 0 else ""}">{ic(i_, 40, "#fff" if k == 0 else GBLUE)}<span>{e(t_)}</span></div>'
                   for k, (i_, t_) in enumerate([("nav", "Cómo llegar"), ("phone", "Llamar"), ("globe", "Sitio web"), ("bookmark", "Guardar")]))
    rows = ""
    for k, r in enumerate(v.get("rows", [])):
        link = len(r) > 3 and r[3]
        rows += (f'<div class="grow" id="{gid}r{r[2]}">{ic(r[0], 44, GBLUE if link else "#5F6368")}'
                 f'<span style="color:{GBLUE if link else "#202124"}">{em(r[1])}</span></div>')
    photos = '<div class="gph"><i style="flex:2;background:linear-gradient(135deg,#cfd6e4,#aab4c8)"></i><i style="background:linear-gradient(135deg,#dfe3ea,#c3cad8)"></i><i style="background:linear-gradient(135deg,#d5dae6,#b7bfd0)"></i></div>'
    out = (f'<div class="gbp" id="{gid}card" style="top:{v.get("top", 0)}px">{photos}<div class="gbody"><div class="gname">{e(v.get("name", "Clínica dental ██████"))}</div>'
           f'<div class="grate">{stars}</div><div class="gcat">{e(v.get("cat", "Clínica dental"))} · <em>{e(v.get("open", "Abierto"))}</em></div>'
           f'<div class="gacts">{acts}</div>{rows}</div></div>')
    if G is not groups[0]:
        fr(f"#{gid}card", B0["t0"] - 0.05, {"y": 40, "scale": 0.96}, {"y": 0, "scale": 1}, 0.4, "back.out(1.6)")
    if v.get("hl"):
        th = gkt(G, v.get("at", 0.3)); sel = f'#{gid}r{v["hl"]}'
        to(sel, th - 0.05, {"backgroundColor": "#FDECEC", "boxShadow": f"0 0 0 5px {RED}", "scale": 1.04}, 0.25, "back.out(2)")
        j(f'tl.to("{sel}",{{boxShadow:"0 0 0 12px {RED}33",duration:.4,yoyo:true,repeat:5,ease:"sine.inOut"}},{th + 0.25:.3f});')
        sfx("tock", th)
    if v.get("hook"):
        out += f'<div class="hookq" id="{gid}hq" style="top:{v.get("hook_top", 300)}px">{em(v["hook"])}</div>'
        j(f'tl.fromTo("#{gid}hq",{{scale:1}},{{scale:1.05,duration:.45,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},0.1);')
        if len(G["beats"]) > 1: to(f"#{gid}hq", G["beats"][1]["t0"] - 0.12, {"opacity": 0, "scale": 0.8, "y": -40}, 0.2, "power2.in")
    return f'<div class="stage">{out}</div>'


def V_rev1(G):
    """una reseña grande de Google con el hueco de la respuesta vacío."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    s = int(v.get("stars", 1)); ta = gkt(G, v.get("at", 0.4))
    out = (f'<div class="rv1" id="{gid}c"><div class="rv1h">{ic("user", 84, "#fff", "background:#7B8CDE;border-radius:50%;padding:14px")}'
           f'<div><b>██████ ████</b><span>{e(v.get("meta", "Local Guide · 12 reseñas"))}</span></div></div>'
           f'<div class="rv1s"><span class="on">{"★" * s}</span><span class="off">{"★" * (5 - s)}</span><em id="{gid}ago">{e(v.get("ago", "Hace 4 años"))}</em></div>'
           f'<div class="rv1t">{bars([96, 88, 92, 62], h=22)}</div>'
           f'<div class="rv1r" id="{gid}rep"><span class="mono">RESPUESTA DEL PROPIETARIO</span><div class="rv1e"><i class="caret2" id="{gid}car"></i>{bars([0], "#fff")}</div></div></div>')
    fr(f"#{gid}c", B0["t0"] - 0.05, {"y": 50, "scale": 0.95}, {"y": 0, "scale": 1}, 0.4, "back.out(1.6)")
    j(f'tl.to("#{gid}car",{{opacity:0,duration:.3,yoyo:true,repeat:{int((G["b"] - G["a"]) / 0.3)},ease:"steps(1)"}},{B0["t0"]:.3f});')
    for k in range(s, 5): pass
    to(f"#{gid}ago", ta - 0.05, {"backgroundColor": RED, "color": "#fff", "scale": 1.15}, 0.25, "back.out(2.5)"); sfx("tock", ta)
    to(f"#{gid}rep", ta + 0.3, {"borderColor": RED}, 0.2)
    return f'<div class="stage">{out}</div>'


def V_ai4(G):
    """cuatro asistentes de IA; cada uno recibe su «NO LO NOMBRA» y al final el marcador."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    names = v.get("names", ["ChatGPT", "Gemini", "IA de Google", "Modo IA de Google"])
    ta = gkt(G, v.get("at", 0.3)); step = v.get("step", 0.22)
    rows = ""
    for k, nm in enumerate(names):
        rows += (f'<div class="ai4r" id="{gid}r{k}">{ic("spark", 56, [ORANGE, BLUE, GREEN, "#8A5CF6"][k % 4])}<div><b>{e(nm)}</b>'
                 f'<span>Recomienda: {bars([34, 28, 22], "#C9CCD6", 14)}</span></div><em id="{gid}x{k}">{e(v.get("tag", "NO LO NOMBRA"))}</em></div>')
        fr(f"#{gid}r{k}", B0["t0"] + k * 0.07, {"opacity": 0, "x": 60}, {"opacity": 1, "x": 0}, 0.3, "power3.out")
        fr(f"#{gid}x{k}", ta + k * step, {"opacity": 0, "scale": 2}, {"opacity": 1, "scale": 1}, 0.22, "power4.in"); sfx("tock", ta + k * step + 0.18)
    sc = f'<div class="ai4n" id="{gid}n"><b>{e(v.get("score", "0"))}</b><span>{e(v.get("of", "de 12 respuestas"))}</span></div>'
    pop(f"#{gid}n", ta + len(names) * step + 0.1)
    return f'<div class="stage"><div class="ai4">{rows}</div>{sc}</div>'


def V_calls(G):
    """registro de llamadas de un negocio: todos venden lo mismo. rows [[quién, qué dice]]; la última fila eres tú."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    rows_ = v.get("rows", [["Agencia web ████", "«Te hago una web»"], ["Diseño ████ Studio", "«Te hago una web»"], ["SEO ██████", "«Te posiciono en Google»"], ["Tú", "«Te hago una web»"]])
    out = ""
    for k, (who, what) in enumerate(rows_):
        last = k == len(rows_) - 1
        out += (f'<div class="callr{" me" if last else ""}" id="{gid}r{k}"{' style="opacity:1"' if G is groups[0] else ""}>{ic("phone", 54, "#fff", f"background:{RED if not last else INK};border-radius:50%;padding:13px")}'
                f'<div><b>{e(who)}</b><span>{e(what)}</span></div><em class="mono">{k + 1}.º</em></div>')
        t_ = (0.0 if G is groups[0] else B0["t0"]) + 0.08 + k * 0.16
        if G is groups[0]: st_(f"#{gid}r{k}", 0, {"opacity": 1}); j(f'tl.fromTo("#{gid}r{k}",{{x:-26}},{{x:0,duration:.3,ease:"back.out(2)",immediateRender:false}},{t_:.3f});'); sfx("tick", t_, 1.6)
        else: fr(f"#{gid}r{k}", t_, {"opacity": 0, "x": -70}, {"opacity": 1, "x": 0}, 0.3, "power3.out"); sfx("tick", t_, 1.6)
    card = f'<div class="calls" id="{gid}c"><div class="callh"><b>Llamadas de hoy</b><span class="mono">RECEPCIÓN</span></div>{out}</div>'
    tm = gkt(G, v.get("at", "cuarto"))
    to(f"#{gid}r{len(rows_) - 1}", tm - 0.05, {"backgroundColor": "#FDECEC", "boxShadow": f"0 0 0 5px {RED}", "scale": 1.04}, 0.25, "back.out(2)"); sfx("tock", tm)
    if v.get("hook"):
        card += f'<div class="hookq" id="{gid}hq" style="top:{v.get("hook_top", 640)}px">{em(v["hook"])}</div>'
        j(f'tl.fromTo("#{gid}hq",{{scale:1}},{{scale:1.05,duration:.45,yoyo:true,repeat:5,ease:"sine.inOut",immediateRender:false}},0.1);')
        if len(G["beats"]) > 1: to(f"#{gid}hq", G["beats"][1]["t0"] - 0.12, {"opacity": 0, "scale": 0.8, "y": -40}, 0.2, "power2.in")
    return f'<div class="stage">{card}</div>'


def V_phone(G):
    """móvil con el informe de ejemplo (imagen alta anonimizada) que se desplaza. stops = [[y_px_en_la_imagen, palabra|segundos], ...]"""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    w = v.get("w", 500); k_ = w / 488.0; stops = v.get("stops", [[0, 0]])
    out = (f'<div class="ph2" id="{gid}ph" style="left:{v.get("x", (W - w - 28) // 2)}px;top:{v.get("top", -10)}px;width:{w + 28}px;height:{v.get("h", 900)}px">'
           f'<div class="ph2s"><img id="{gid}im" src="assets/img/{e(v.get("img", "informe-tall.jpg"))}" style="width:{w}px;transform:translateY({-stops[0][0] * k_:.0f}px)"></div><i class="ph2n"></i></div>')
    fr(f"#{gid}ph", B0["t0"] - 0.05, {"y": 120, "rotation": 4}, {"y": 0, "rotation": 0}, 0.5, "back.out(1.4)")
    for y_, at in stops[1:]:
        t_ = gkt(G, at)
        to(f"#{gid}im", t_ - 0.1, {"y": -y_ * k_}, v.get("move", 0.55), "power3.inOut"); sfx("swoosh", t_ - 0.1, 0.6)
    return f'<div class="stage">{out}</div>'


def V_endcard(G):
    """cierre de landing: titular, lo que incluye y flecha al formulario."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    items = v.get("items", ["Maps", "Web", "Reseñas", "IA"])
    chips = "".join(f'<span id="{gid}i{k}">{ic("check", 30, "#fff", f"background:{GREEN};border-radius:50%;padding:5px")}{e(t_)}</span>' for k, t_ in enumerate(items))
    out = (f'<div class="endc" id="{gid}c"><span class="mono">{e(v.get("kicker", "DIAGNÓSTICO GRATIS"))}</span><h2>{em(v.get("title", ""))}</h2>'
           f'<div class="endi">{chips}</div><div class="endb" id="{gid}b">{e(v.get("button", "Rellena el formulario"))}{ic(v.get("arrow", "down"), 54, "#fff")}</div>'
           f'<p>{e(v.get("note", "Sin tarjeta · Sin compromiso"))}</p></div>')
    fr(f"#{gid}c", B0["t0"] - 0.05, {"y": 60, "scale": 0.94}, {"y": 0, "scale": 1}, 0.4, "back.out(1.6)"); sfx("thud", B0["t0"], 0.6)
    for k in range(len(items)):
        fr(f"#{gid}i{k}", B0["t0"] + 0.25 + k * 0.1, {"opacity": 0, "scale": 0.5}, {"opacity": 1, "scale": 1}, 0.3, "back.out(2.5)"); sfx("tick", B0["t0"] + 0.25 + k * 0.1, 1.5)
    tb = gkt(G, v.get("at", "formulario"))
    to(f"#{gid}b", tb - 0.05, {"scale": 1.08}, 0.2, "back.out(3)")
    j(f'tl.to("#{gid}b .ic",{{y:{-14 if v.get("arrow") == "up" else 14},duration:.32,yoyo:true,repeat:{max(2, int((G["b"] - tb) / 0.32))},ease:"sine.inOut"}},{tb:.3f});')
    return f'<div class="stage">{out}</div>'


EXTRA_CSS = f'''
.fxl{{z-index:40;pointer-events:none}}
.bar{{display:block;border-radius:9px;margin:10px 0}}
.chipx{{position:absolute;display:flex;align-items:center;gap:14px;padding:16px 24px;border-radius:22px;background:#fff;border:2px solid {LINE};box-shadow:0 16px 34px rgba(20,30,80,.14);opacity:0;z-index:25;white-space:nowrap}}
.chipx i{{width:18px;height:18px;border-radius:50%}} .chipx b{{font-size:38px;letter-spacing:-.02em}} .chipx span{{font-size:26px;color:#6b6c75}}
.gbp{{position:absolute;left:110px;width:860px;border-radius:38px;background:#fff;border:2px solid {LINE};box-shadow:0 34px 80px rgba(20,30,80,.18);overflow:hidden}}
.gph{{display:flex;gap:6px;height:210px}} .gph i{{flex:1;display:block}}
.gbody{{padding:30px 36px 34px}} .gname{{font-size:58px;font-weight:700;letter-spacing:-.02em}}
.grate{{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:38px;color:#5F6368}} .grate b{{color:#202124}}
.gst{{color:#FBBC04;letter-spacing:2px}} .gst.off{{color:#DADCE0}} .gcat{{font-size:34px;color:#5F6368;margin-top:6px}} .gcat em{{font-style:normal;color:#188038}}
.gacts{{display:flex;gap:16px;margin:28px 0 18px}} .gact{{flex:1;display:flex;flex-direction:column;align-items:center;gap:10px;font-size:26px;color:{GBLUE};font-weight:700}}
.gact .ic{{width:92px!important;height:92px!important;padding:22px;border-radius:50%;border:2px solid #DADCE0}} .gact.p .ic{{background:{GBLUE};border-color:{GBLUE}}}
.grow{{display:flex;align-items:center;gap:22px;padding:26px 16px;border-top:2px solid #F1F3F4;font-size:37px;border-radius:16px}} .grow em{{font-style:normal;font-weight:700}}
.rv1{{position:absolute;left:100px;top:20px;width:880px;border-radius:38px;background:#fff;border:2px solid {LINE};box-shadow:0 34px 80px rgba(20,30,80,.18);padding:38px 40px}}
.rv1h{{display:flex;align-items:center;gap:22px}} .rv1h b{{display:block;font-size:44px}} .rv1h span{{font-size:30px;color:#5F6368}}
.rv1s{{display:flex;align-items:center;gap:6px;font-size:84px;margin:26px 0 14px}} .rv1s .on{{color:#FBBC04}} .rv1s .off{{color:#DADCE0}}
.rv1s em{{font-style:normal;font-size:40px;font-weight:700;color:#5F6368;margin-left:22px;padding:8px 20px;border-radius:14px;display:inline-block}}
.rv1r{{margin-top:26px;border:4px dashed #C9CCD6;border-radius:24px;padding:22px 26px}} .rv1r .mono{{font-size:22px;color:#8E8F98}}
.rv1e{{height:170px;position:relative}} .caret2{{position:absolute;left:4px;top:22px;width:4px;height:50px;background:{INK};display:block}}
.ai4{{position:absolute;left:90px;top:0;width:900px}} .ai4r{{display:flex;align-items:center;gap:22px;background:#fff;border:2px solid {LINE};border-radius:28px;padding:30px 28px;margin-bottom:20px;box-shadow:0 12px 28px rgba(20,30,80,.08);opacity:0}}
.ai4r div{{flex:1}} .ai4r b{{font-size:40px;display:block}} .ai4r span{{display:flex;align-items:center;gap:10px;font-size:24px;color:#8E8F98}} .ai4r span .bar{{width:auto;flex:0 0 14%;margin:0}}
.ai4r em{{font-style:normal;font-family:"BRC Mono";font-size:26px;letter-spacing:.06em;background:{RED};color:#fff;padding:10px 18px;border-radius:12px;opacity:0;transform:rotate(-3deg)}}
.ai4n{{position:absolute;left:0;right:0;top:700px;text-align:center;opacity:0}} .ai4n b{{font-size:210px;line-height:1;color:{RED};letter-spacing:-.04em}} .ai4n span{{font-size:44px;font-weight:700;margin-left:18px}}
.calls{{position:absolute;left:110px;top:0;width:860px;border-radius:38px;background:#fff;border:2px solid {LINE};box-shadow:0 34px 80px rgba(20,30,80,.18);padding:30px 30px 14px}}
.callh{{display:flex;justify-content:space-between;align-items:baseline;margin:0 8px 18px}} .callh b{{font-size:44px}} .callh span{{font-size:22px;color:#8E8F98}}
.callr{{display:flex;align-items:center;gap:22px;padding:20px 18px;border-radius:22px;margin-bottom:14px;background:#F6F7FA;opacity:0}} .callr div{{flex:1}}
.callr b{{display:block;font-size:36px}} .callr span{{font-size:28px;color:#6b6c75}} .callr em{{font-style:normal;font-size:34px;color:#8E8F98}} .callr.me em{{color:{RED};font-weight:700}}
.ph2{{position:absolute;border-radius:64px;background:#121214;padding:14px;box-shadow:0 40px 90px rgba(20,30,80,.28)}}
.ph2s{{width:100%;height:100%;border-radius:52px;overflow:hidden;background:#fff;position:relative}} .ph2s:before{{content:"9:41";position:absolute;left:0;right:0;top:0;height:62px;background:#F3F1EC;z-index:2;font-size:24px;font-weight:700;padding:20px 0 0 44px;border-bottom:1px solid #E2DFD8}} .ph2s img{{display:block}}
.ph2n{{position:absolute;left:50%;top:26px;width:130px;height:30px;margin-left:-65px;border-radius:15px;background:#121214}}
.endc{{position:absolute;left:80px;top:30px;width:920px;border-radius:44px;background:{INK};color:#fff;padding:70px 50px;text-align:center;box-shadow:0 40px 90px rgba(0,0,0,.3)}}
.endc .mono{{font-size:26px;color:#9fb3ff}} .endc h2{{font-size:108px;line-height:1.02;letter-spacing:-.035em;margin:18px 0 26px}} .endc h2 em{{font-family:"BRC Serif";font-weight:400;color:#9fb3ff}}
.endi{{display:flex;justify-content:center;gap:14px;flex-wrap:wrap}} .endi span{{display:flex;align-items:center;gap:10px;background:#24262e;border-radius:40px;padding:12px 22px;font-size:30px;font-weight:700;opacity:0}}
.endb{{display:inline-flex;align-items:center;gap:18px;margin-top:50px;background:{GREEN};border-radius:60px;padding:26px 44px;font-size:48px;font-weight:700}} .endc p{{margin-top:22px;font-size:28px;color:#9a9aa3}}
'''


def V_ring(G):
    """dos móviles: el que recibe la llamada suena y vibra; el otro, apagado. who = "comp" | "me"."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    who = v.get("who", "comp"); tr = gkt(G, v.get("at", 0.25))
    out = ""
    for si, (side, lab) in enumerate([("me", v.get("me", "TU NEGOCIO")), ("comp", v.get("comp", "TU COMPETENCIA"))]):
        on = side == who; x = 60 + si * 500
        col = GREEN if on else "#8E8F98"
        if on:
            scr = (f'<div class="rgs on"><span class="rgt">{e(v.get("caller_top", "Llamada entrante"))}</span><div class="rga" id="{gid}a{si}">{ic("user", 120, "#fff")}<i id="{gid}w{si}"></i><i id="{gid}w{si}b"></i></div>'
                   f'<b>{e(v.get("caller", "Cliente nuevo"))}</b><span>{e(v.get("caller_sub", "Te ha encontrado en Google Maps"))}</span>'
                   f'<div class="rgb"><em style="background:{RED}">{ic("phone", 54, "#fff", "transform:rotate(135deg)")}</em><em id="{gid}acc" style="background:{GREEN}">{ic("phone", 54, "#fff")}</em></div></div>')
        else:
            scr = (f'<div class="rgs"><span class="rgclock">9:41</span><span class="rgdate">{e(v.get("date", "martes, 2 de diciembre"))}</span>'
                   f'<div class="rgn" id="{gid}n{si}">{ic("phone", 40, "#fff")}<div><b>{e(v.get("idle", "0 llamadas"))}</b><span>hoy</span></div></div></div>')
        out += (f'<div class="rgw" style="left:{x}px"><span class="mono rgl" style="color:{col}">{e(lab)}</span>'
                f'<div class="rgp" id="{gid}p{si}">{scr}<i class="rgnotch"></i></div></div>')
        fr(f"#{gid}p{si}", B0["t0"] - 0.05 + si * 0.08, {"y": 90, "opacity": 0}, {"y": 0, "opacity": 1}, 0.4, "back.out(1.5)")
        if on:
            reps = max(3, int((G["b"] - tr) / 0.12))
            j(f'tl.fromTo("#{gid}p{si}",{{rotation:-2.2}},{{rotation:2.2,duration:.06,yoyo:true,repeat:{reps},ease:"none",immediateRender:false}},{tr:.3f});')
            for wv in ("", "b"):
                j(f'tl.fromTo("#{gid}w{si}{wv}",{{scale:1,opacity:.7}},{{scale:2.1,opacity:0,duration:.9,repeat:{max(1, int((G["b"] - tr) / 0.9))},ease:"power1.out",immediateRender:false}},{tr + (0.45 if wv else 0):.3f});')
            sfx("ring", tr, 1.0)
            if G["b"] - tr > 1.6: sfx("ring", tr + 1.2, 0.8)
        else:
            pop(f"#{gid}n{si}", tr + 0.2, s=False)
    stk = ""
    if v.get("sticker"):
        ts = gkt(G, v.get("sticker_at", 0.8))
        stk = f'<div class="sticker big" id="{gid}stk" style="background:{COLS.get(v.get("sticker_col", "red"))};left:{v.get("sx", 300)}px;top:{v.get("sy", 860)}px;opacity:0">{e(v["sticker"])}</div>'
        slam(f"#{gid}stk", ts, v.get("rot", -6))
    return f'<div class="stage">{out}{stk}</div>'


def V_gauge(G):
    """velocímetro de visibilidad. to = valor final (0-100) o None con sweep [desde, hasta] sin número."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    ta = gkt(G, v.get("at", 0.3))
    R = 300; cx, cy = 450, 420
    def arc(a0, a1, col, w=54):
        import math
        p0 = (cx + R * math.cos(math.radians(180 + a0 * 1.8)), cy + R * math.sin(math.radians(180 + a0 * 1.8)))
        p1 = (cx + R * math.cos(math.radians(180 + a1 * 1.8)), cy + R * math.sin(math.radians(180 + a1 * 1.8)))
        return f'<path d="M{p0[0]:.1f} {p0[1]:.1f} A{R} {R} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}" stroke="{col}" stroke-width="{w}" fill="none"/>'
    ticks = "".join(f'<line x1="{cx}" y1="{cy - R + 46}" x2="{cx}" y2="{cy - R + (78 if k % 2 == 0 else 64)}" stroke="#1C1D21" stroke-width="{5 if k % 2 == 0 else 3}" transform="rotate({-90 + k * 18} {cx} {cy})"/>' for k in range(11))
    nums = "".join(f'<text x="{cx}" y="{cy - R + 118}" text-anchor="middle" font-family="BRC Inter" font-weight="700" font-size="30" fill="#55565e" transform="rotate({-90 + k * 36} {cx} {cy})">{k * 20}</text>' for k in range(6))
    svg = (f'<svg viewBox="0 0 900 520" width="900" height="520">{arc(0, 39.5, RED)}{arc(40.5, 69.5, "#F2A33A")}{arc(70.5, 100, GREEN)}{ticks}{nums}'
           f'<g id="{gid}nd" style="transform-origin:{cx}px {cy}px;transform:rotate(-90deg)"><path d="M{cx - 14} {cy} L{cx} {cy - R + 40} L{cx + 14} {cy} Z" fill="#1C1D21"/></g>'
           f'<circle cx="{cx}" cy="{cy}" r="34" fill="#1C1D21"/><circle cx="{cx}" cy="{cy}" r="12" fill="#fff"/></svg>')
    lab = e(v.get("label", "VISIBILIDAD EN GOOGLE"))
    big = ""
    if v.get("to") is not None:
        to_ = float(v["to"]); col = RED if to_ < 40 else ("#F2A33A" if to_ < 70 else GREEN)
        big = f'<div class="gzn"><b id="{gid}v" style="color:{col}">0</b><span>/100</span></div>'
        fr(f"#{gid}nd", ta, {"rotation": -90}, {"rotation": -90 + to_ * 1.8}, 1.0, "elastic.out(1,0.45)")
        j(f'const _g{gid}={{v:0}}; tl.to(_g{gid},{{v:{to_},duration:.8,ease:"power2.out",onUpdate:()=>{{document.getElementById("{gid}v").textContent=Math.round(_g{gid}.v)}}}},{ta:.3f});')
        for k in range(4): sfx("tick", ta + k * 0.08, 1.5)
        sfx("thud", ta + 0.6, 0.5)
    else:
        a0, a1 = v.get("sweep", [8, 92])
        st_(f"#{gid}nd", 0, {"rotation": -90 + a0 * 1.8})
        fr(f"#{gid}nd", ta, {"rotation": -90 + a0 * 1.8}, {"rotation": -90 + a1 * 1.8}, 1.3, "power2.inOut")
        for k in range(8): sfx("tick", ta + k * 0.13, 1.3)
        sfx("ding", ta + 1.2, 1.0)
    out = (f'<div class="gz" id="{gid}c"><span class="mono gzl">{lab}</span>{svg}{big}'
           + (f'<div class="gzs">{em(v["sub"])}</div>' if v.get("sub") else "") + '</div>')
    fr(f"#{gid}c", B0["t0"] - 0.05, {"y": 60, "scale": 0.94}, {"y": 0, "scale": 1}, 0.4, "back.out(1.6)")
    return f'<div class="stage">{out}</div>'


def V_big(G):
    """pantalla de texto gigante a color, palabra a palabra (como punch pero más grande y con fondo de color)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    bg = COLS.get(v.get("bg", "red"), v.get("bg", RED)); out = []; k = 0
    for ln in v["lines"]:
        ws = []
        for w in ln.split():
            kw = w.startswith("*")
            ws.append(f'<span class="bw{" kw" if kw else ""}" id="{gid}w{k}">{e(w.strip("*"))}</span>'); k += 1
        out.append(f'<div class="bl">{" ".join(ws)}</div>')
    for i_ in range(k):
        tw = B0["wt"][i_] if i_ < len(B0["wt"]) else B0["t1"]
        fr(f"#{gid}w{i_}", tw - 0.05, {"opacity": 0, "y": 60, "scale": 1.25}, {"opacity": 1, "y": 0, "scale": 1}, 0.22, "back.out(2.5)")
        sfx("tick", tw - 0.03, 1.2)
    fr(f"#{gid}bgc", B0["t0"] - 0.08, {"scale": 1.25, "rotation": -4}, {"scale": 1, "rotation": 0}, 0.3, "power3.out")
    sfx("thud", B0["t0"] - 0.05, 0.9)
    return f'<div class="bigbg" id="{gid}bgc" style="background:{bg}"></div><div class="bigin">{"".join(out)}</div>'


EXTRA_CSS += f"""
.rgw{{position:absolute;top:0;width:460px;text-align:center}} .rgl{{display:block;font-size:30px;font-weight:700;margin-bottom:18px}}
.rgp{{position:relative;width:440px;height:820px;margin:0 auto;border-radius:66px;background:#121214;padding:14px;box-shadow:0 40px 90px rgba(20,30,80,.3)}}
.rgnotch{{position:absolute;left:50%;top:28px;width:120px;height:32px;margin-left:-60px;border-radius:16px;background:#000;display:block}}
.rgs{{width:100%;height:100%;border-radius:54px;overflow:hidden;background:linear-gradient(180deg,#3a3f4f,#1b1e27);color:#fff;display:flex;flex-direction:column;align-items:center;padding-top:90px}}
.rgs.on{{background:linear-gradient(180deg,#2c6e49,#123824)}}
.rgt{{font-size:26px;opacity:.8}} .rga{{position:relative;margin:40px 0 26px;width:170px;height:170px;border-radius:50%;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center}}
.rga i{{position:absolute;inset:0;border-radius:50%;border:4px solid #fff;opacity:0}}
.rgs b{{font-size:44px;letter-spacing:-.02em}} .rgs.on span{{font-size:24px;opacity:.8;margin-top:8px;padding:0 30px;text-align:center}}
.rgb{{margin-top:auto;margin-bottom:70px;display:flex;gap:120px}} .rgb em{{width:110px;height:110px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.rgclock{{font-size:120px;font-weight:700;letter-spacing:-.03em;line-height:1}} .rgdate{{font-size:26px;opacity:.75;margin-top:6px}}
.rgn{{margin-top:70px;width:360px;display:flex;gap:18px;align-items:center;background:rgba(255,255,255,.16);border-radius:28px;padding:22px;text-align:left;opacity:0}}
.rgn .ic{{background:#8E8F98;border-radius:12px;padding:8px;width:58px!important;height:58px!important}} .rgn b{{display:block;font-size:32px}} .rgn span{{font-size:22px;opacity:.7}}
.gz{{position:absolute;left:70px;top:20px;width:940px;border-radius:44px;background:#fff;border:2px solid {LINE};box-shadow:0 34px 80px rgba(20,30,80,.18);padding:34px 20px 30px;text-align:center}}
.gzl{{font-size:28px;color:#55565e}} .gz svg{{display:block;margin:10px auto 0}}
.gzn{{margin-top:-60px}} .gzn b{{font-size:150px;letter-spacing:-.04em;line-height:1}} .gzn span{{font-size:48px;color:#8E8F98;font-weight:700}}
.gzs{{font-size:44px;font-weight:700;margin-top:8px;letter-spacing:-.02em}} .gzs em{{font-family:"BRC Serif";font-weight:400;color:{GREEN}}}
.bigbg{{position:absolute;inset:-40px;z-index:0}} .bigin{{position:absolute;left:70px;right:60px;top:560px;color:#fff;z-index:1}}
.bl{{font-size:150px;font-weight:700;letter-spacing:-.05em;line-height:1.0}} .bw{{display:inline-block;opacity:0}} .bw.kw{{font-family:"BRC Serif";font-weight:400;font-style:italic;color:#FFE27A;letter-spacing:-.02em}}
"""


def V_imgedit(G):
    """editor de fotos con IA (ilustrativo, sin marcas): seleccionar un objeto y cambiar solo ese, borrar otro y fondo transparente.
    vis: hook, sel_at, color_at, erase_at, bg_at (palabra o segundos), stamp (sello sobre el objeto cambiado)."""
    v = G["vis"]; gid = G["id"]; B0 = G["beats"][0]
    photo = (f'<div class="ie-ph" id="{gid}ph"><div class="ie-chk" id="{gid}chk"></div><div class="ie-wall" id="{gid}wall"></div>'
             f'<div class="ie-tab" id="{gid}tab"></div><div class="ie-sign" id="{gid}sign"><b>CAFÉ</b><span>desde 1998</span></div>'
             f'<div class="ie-plant" id="{gid}pl"><i></i><i></i><i></i><em></em></div>'
             f'<div class="ie-mug" id="{gid}mug"><div class="ie-mb" id="{gid}mb"></div><div class="ie-mh" id="{gid}mh"></div><i></i><i></i></div>'
             f'<div class="ie-selbox" id="{gid}sel"><span class="mono">TAZA</span></div><div class="ie-cur" id="{gid}cur"></div>'
             f'<div class="ie-poof" id="{gid}poof"></div></div>')
    tools = "".join(f'<span class="ie-tl" id="{gid}t{k}">{e(n)}</span>' for k, n in enumerate(["Seleccionar", "Cambiar", "Borrar", "Fondo"]))
    out = (f'<div class="ie" id="{gid}w"><div class="ie-bar">{ic("spark", 40, ORANGE)}<b>Editor de imágenes</b><span class="mono">IA</span></div>'
           f'{photo}<div class="ie-tools">{tools}</div></div>')
    if v.get("hook"):
        out += f'<div class="hookq ie-hook" id="{gid}hq" style="top:{v.get("hook_top", -160)}px">{em(v["hook"])}</div>'
        j(f'tl.fromTo("#{gid}hq",{{scale:1}},{{scale:1.05,duration:.5,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false}},0.15);')
        to(f"#{gid}hq", gkt(G, v.get("hook_out", 2.4)), {"opacity": 0, "y": -40}, 0.3, "power2.in")
    def tool(k, t_):
        to(f"#{gid}t{k}", t_ - 0.05, {"backgroundColor": INK, "color": "#fff", "scale": 1.08}, 0.2, "back.out(3)")
        to(f"#{gid}t{k}", t_ + 0.9, {"backgroundColor": "#F1F2F5", "color": INK, "scale": 1}, 0.3)
        sfx("click", t_ - 0.05, 0.8)
    ts = gkt(G, v.get("sel_at", 1.0))
    fr(f"#{gid}cur", ts - 0.35, {"opacity": 0, "x": 160, "y": 140}, {"opacity": 1, "x": 0, "y": 0}, 0.35, "power3.out")
    to(f"#{gid}cur", ts, {"scale": 0.8}, 0.08, "power1.in"); to(f"#{gid}cur", ts + 0.08, {"scale": 1}, 0.2, "back.out(3)")
    fr(f"#{gid}sel", ts + 0.02, {"opacity": 0, "scale": 1.25}, {"opacity": 1, "scale": 1}, 0.3, "back.out(2)"); tool(0, ts)
    j(f'tl.to("#{gid}w .ie-plant, #{gid}w .ie-sign, #{gid}w .ie-tab, #{gid}w .ie-wall",{{filter:"saturate(.35) brightness(.92)",duration:.25}},{ts + 0.05:.3f});')
    tc = gkt(G, v.get("color_at", 2.0))
    to(f"#{gid}mb", tc, {"backgroundColor": BLUE}, 0.35, "power2.out"); to(f"#{gid}mh", tc, {"borderColor": BLUE}, 0.35, "power2.out")
    fr(f"#{gid}mug", tc, {"scale": 1}, {"scale": 1.12}, 0.18, "power2.out"); to(f"#{gid}mug", tc + 0.18, {"scale": 1}, 0.3, "back.out(3)")
    tool(1, tc); sfx("pop", tc, 1.0)
    if v.get("stamp"):
        out += f'<div class="sticker big" id="{gid}stk" style="background:{GREEN};left:560px;top:160px;opacity:0">{e(v["stamp"])}</div>'
        slam(f"#{gid}stk", tc + 0.15, -7)
        to(f"#{gid}stk", gkt(G, v.get("erase_at", 4.0)) - 0.3, {"opacity": 0}, 0.2)
    te = gkt(G, v.get("erase_at", 4.0))
    to(f"#{gid}sel", te - 0.25, {"opacity": 0}, 0.15)
    j(f'tl.to("#{gid}w .ie-plant, #{gid}w .ie-sign, #{gid}w .ie-tab, #{gid}w .ie-wall",{{filter:"saturate(1) brightness(1)",duration:.25}},{te - 0.25:.3f});')
    to(f"#{gid}cur", te - 0.25, {"x": -420, "y": -40}, 0.3, "power3.inOut")
    tool(2, te)
    fr(f"#{gid}poof", te + 0.02, {"opacity": 0.9, "scale": 0.4}, {"opacity": 0, "scale": 1.8}, 0.5, "power2.out")
    to(f"#{gid}pl", te, {"opacity": 0, "scale": 0.6, "filter": "blur(10px)"}, 0.35, "power2.in"); sfx("swoosh", te, 0.7)
    if v.get("erase_stamp"):
        out += f'<div class="sticker big" id="{gid}stk2" style="background:{RED};left:90px;top:170px;opacity:0">{e(v["erase_stamp"])}</div>'
        slam(f"#{gid}stk2", te + 0.2, 6)
        to(f"#{gid}stk2", gkt(G, v.get("bg_at", 6.0)) - 0.3, {"opacity": 0}, 0.2)
    tb = gkt(G, v.get("bg_at", 6.0))
    tool(3, tb); to(f"#{gid}cur", tb - 0.2, {"opacity": 0}, 0.2)
    j(f'tl.to("#{gid}wall, #{gid}tab, #{gid}sign",{{opacity:0,duration:.45,stagger:.08,ease:"power2.in"}},{tb:.3f});')
    fr(f"#{gid}chk", tb, {"opacity": 0}, {"opacity": 1}, 0.4, "power2.out"); sfx("swoosh", tb, 0.6)
    fr(f"#{gid}mug", tb + 0.45, {"y": 0}, {"y": -90, "scale": 1.25}, 0.5, "back.out(1.6)")
    if v.get("bg_stamp"):
        out += f'<div class="sticker big" id="{gid}stk3" style="background:{BLUE};left:520px;top:620px;opacity:0">{e(v["bg_stamp"])}</div>'
        slam(f"#{gid}stk3", tb + 0.55, -5)
    return f'<div class="stage">{out}</div>'


EXTRA_CSS += f"""
.ie{{position:absolute;left:100px;top:10px;width:880px;border-radius:40px;background:#fff;border:2px solid {LINE};box-shadow:0 34px 80px rgba(20,30,80,.18);overflow:hidden}}
.ie-bar{{display:flex;align-items:center;gap:16px;padding:24px 32px;border-bottom:2px solid #F1F2F5}} .ie-bar b{{font-size:38px;letter-spacing:-.02em}}
.ie-bar .mono{{margin-left:auto;font-size:24px;background:{LAV};color:{BLUE};padding:8px 16px;border-radius:12px}}
.ie-ph{{position:relative;margin:24px 32px 0;height:560px;border-radius:26px;overflow:hidden}}
.ie-chk{{position:absolute;inset:0;opacity:0;background-color:#fff;background-image:linear-gradient(45deg,#D9DBE3 25%,transparent 25%,transparent 75%,#D9DBE3 75%),linear-gradient(45deg,#D9DBE3 25%,transparent 25%,transparent 75%,#D9DBE3 75%);background-size:56px 56px;background-position:0 0,28px 28px}}
.ie-wall{{position:absolute;inset:0;background:linear-gradient(180deg,#F4D9B8,#E9C39A)}}
.ie-tab{{position:absolute;left:0;right:0;bottom:0;height:170px;background:linear-gradient(180deg,#9A6B47,#7B5236)}}
.ie-sign{{position:absolute;left:56px;top:60px;width:250px;padding:26px 20px;border-radius:18px;background:#2B2D33;color:#F4E7D2;text-align:center;transform:rotate(-3deg)}}
.ie-sign b{{display:block;font-size:56px;letter-spacing:.08em}} .ie-sign span{{font-size:24px;opacity:.75}}
.ie-plant{{position:absolute;left:96px;bottom:150px;width:190px;height:250px}}
.ie-plant em{{position:absolute;left:45px;bottom:0;width:100px;height:96px;background:#C8643C;border-radius:8px 8px 28px 28px}}
.ie-plant i{{position:absolute;bottom:80px;width:70px;height:150px;border-radius:50%;background:#3E8E5A}}
.ie-plant i:nth-child(1){{left:20px;transform:rotate(-28deg)}} .ie-plant i:nth-child(2){{left:60px;height:180px;background:#4FA36B}} .ie-plant i:nth-child(3){{left:100px;transform:rotate(28deg)}}
.ie-mug{{position:absolute;left:470px;bottom:140px;width:230px;height:230px}}
.ie-mb{{position:absolute;left:0;bottom:0;width:170px;height:190px;border-radius:14px 14px 40px 40px;background:{RED}}}
.ie-mh{{position:absolute;left:146px;bottom:50px;width:80px;height:96px;border:24px solid {RED};border-radius:50%;box-sizing:border-box}}
.ie-mug i{{position:absolute;bottom:200px;width:16px;height:70px;border-radius:8px;background:rgba(255,255,255,.75)}} .ie-mug i:nth-child(3){{left:50px}} .ie-mug i:nth-child(4){{left:100px;height:50px}}
.ie-selbox{{position:absolute;left:440px;top:150px;width:300px;height:290px;border:5px dashed {BLUE};border-radius:22px;background:rgba(47,91,234,.08);opacity:0}}
.ie-selbox span{{position:absolute;left:-5px;top:-48px;background:{BLUE};color:#fff;font-size:24px;padding:6px 14px;border-radius:10px}}
.ie-cur{{position:absolute;left:640px;top:330px;width:64px;height:64px;border-radius:50%;background:rgba(18,18,20,.18);border:5px solid #fff;box-shadow:0 6px 18px rgba(0,0,0,.25);opacity:0;z-index:5}}
.ie-poof{{position:absolute;left:120px;top:200px;width:160px;height:160px;border-radius:50%;background:radial-gradient(circle,#fff 0,rgba(255,255,255,.6) 45%,transparent 70%);opacity:0}}
.ie-tools{{display:flex;gap:14px;padding:22px 32px 28px}} .ie-tl{{flex:1;text-align:center;font-size:28px;font-weight:700;padding:16px 0;border-radius:18px;background:#F1F2F5;color:{INK}}}
.ie-hook{{font-size:96px;line-height:1.02;padding:30px 34px}} .ie-hook em{{font-size:104px}}
"""


NEON = cfg.get("theme") == "neon"   # tema oscuro con brillos (anuncio 2 de María, 4-dic); sin "theme" no cambia nada
exec(open(os.path.join(ROOT, "neon_cards.py"), encoding="utf-8").read())
BUILD = {"vs": V_vs, "search": V_search, "grid9": V_grid9, "weberr": V_weberr, "reviews": V_reviews, "tokens": V_tokens, "meter": V_meter, "exam": V_exam, "wall": V_wall, "calendar": V_calendar, "window": V_window, "intern": V_intern, "bignum": V_bignum,
         "checklist": V_checklist, "compare": V_compare, "punch": V_punch, "cta": V_cta,
         "gbp": V_gbp, "rev1": V_rev1, "ai4": V_ai4, "calls": V_calls, "phone": V_phone, "endcard": V_endcard, "ring": V_ring, "gauge": V_gauge, "big": V_big,
         "rank": V_rank, "audit": V_audit, "growth": V_growth, "notif": V_notif, "searchtype": V_searchtype, "imgedit": V_imgedit}

group_html = []
for gi, G in enumerate(groups):
    a, b = G["beats"][0]["t0"] - (0.0 if gi == 0 else 0.12), G["beats"][-1]["end"] - 0.05
    G["a"], G["b"] = a, b
    kind = G["vis"].get("kind", "blank")
    inner = (BUILD[kind](G) if kind in BUILD else "") + (fx_layer(G) if G["vis"].get("fx") else "")
    dark = kind in ("punch", "big")
    if cfg.get("drift") and not dark:
        j(f'tl.fromTo("#{G["id"]} .stage",{{scale:1}},{{scale:{1 + float(cfg["drift"])},duration:{b - a:.2f},ease:"none",immediateRender:false}},{a:.3f});')
    group_html.append(f'<div class="grp{" dark" if dark else ""}" id="{G["id"]}"{' style="opacity:1"' if gi == 0 else ""}>{inner}</div>')   # grupo 0 visible ya en el fotograma 0
    if gi:   # whip in from the right with blur
        if dark:
            fr(f"#{G['id']}", a, {"opacity": 0}, {"opacity": 1}, 0.12, "none")
        elif NEON:   # zoom a través: la tarjeta llega desde lejos y desenfocada
            fr(f"#{G['id']}", a, {"opacity": 0, "scale": 0.8, "filter": "blur(14px)"}, {"opacity": 1, "scale": 1, "filter": "blur(0px)"}, 0.32, "expo.out")
            sfx("swoosh", a - 0.05)
        else:
            fr(f"#{G['id']}", a, {"opacity": 0, "x": 220, "filter": "blur(18px)"}, {"opacity": 1, "x": 0, "filter": "blur(0px)"}, 0.34, "expo.out")
            sfx("swoosh", a - 0.05)
    else:
        st_(f"#{G['id']}", 0, {"opacity": 1})
    if gi + 1 < len(groups):
        nxt_dark = groups[gi + 1]["vis"].get("kind") in ("punch", "big")
        if dark or nxt_dark:
            to(f"#{G['id']}", b + 0.02, {"opacity": 0}, 0.1, "none")
        elif NEON:
            to(f"#{G['id']}", b - 0.04, {"opacity": 0, "scale": 1.18, "filter": "blur(14px)"}, 0.24, "power2.in")
        else:
            to(f"#{G['id']}", b - 0.04, {"opacity": 0, "x": -220, "filter": "blur(18px)"}, 0.24, "power2.in")
    if dark:   # chrome goes dark too
        to("#chrome", a, {"color": "#ffffff"}, 0.1, "none"); to("#chrome", b, {"color": "#9a9aa3"}, 0.1, "none")
        to("#bgdark", a, {"opacity": 1}, 0.1, "none"); to("#bgdark", b + 0.02, {"opacity": 0}, 0.12, "none")

# ------------------------------------------------------------------ captions (top, word by word)
caps = []; ci = 0
TYPECAP = cfg.get("cap_style") == "type_bottom"
CAPS = int(cfg.get("cap_size", 74)); CAPW = int(cfg.get("cap_words", 5))
for bi, B in enumerate(beats):
    if B.get("nocap"):
        continue
    words, wt = B["words"], B["wt"]
    chunks, cur = [], []
    for k, w in enumerate(words):
        cur.append(k)
        if len(cur) >= CAPW or (len(cur) >= 3 and re.search(r"[,.:;?!]$", w.strip("*")) and k < len(words) - 1):
            chunks.append(cur); cur = []
    if cur:
        if chunks and len(cur) <= 2: chunks[-1] += cur
        else: chunks.append(cur)
    for c_i, ch in enumerate(chunks):
        cid = f"cap{ci}"; ci += 1
        t_in = wt[ch[0]] - 0.06
        t_out = wt[chunks[c_i + 1][0]] - 0.08 if c_i + 1 < len(chunks) else B["end"] - 0.04
        spans = []
        for k in ch:
            w = words[k]; kw = "*" in w
            if TYPECAP:   # subtítulo abajo, letra a letra (anuncio b-roll v2, 4-dic): cada letra aparece repartida en lo que dura la palabra
                txt_ = w.replace("*", ""); nxt_ = wt[k + 1] if k + 1 < len(words) else wt[k] + 0.35
                step_ = min(0.045, max(0.012, (nxt_ - wt[k] - 0.04) / max(1, len(txt_))))
                spans.append(f'<span class="cw tw{" kw" if kw else ""}" id="{cid}w{k}">' + "".join(f'<i id="{cid}w{k}c{q}">{e(c_)}</i>' for q, c_ in enumerate(txt_)) + '</span>')
                st_(f"#{cid}w{k}", wt[k] - 0.05, {"opacity": 1})
                for q in range(len(txt_)):
                    fr(f"#{cid}w{k}c{q}", wt[k] - 0.04 + q * step_, {"opacity": 0, "y": 18, "scale": 1.3}, {"opacity": 1, "y": 0, "scale": 1}, 0.12, "back.out(2)")
                continue
            spans.append(f'<span class="cw{" kw" if kw else ""}" id="{cid}w{k}">{e(w.replace("*", ""))}</span>')
            fr(f"#{cid}w{k}", wt[k] - 0.04, {"opacity": 0, "y": 10}, {"opacity": 1, "y": 0}, 0.16, "power2.out")
            if not kw:
                st_(f"#{cid}w{k}", wt[k] - 0.04, {"color": "#FFFFFF" if NEON else INK, "fontWeight": 700})
                nxt = wt[k + 1] - 0.04 if k + 1 < len(words) else t_out
                st_(f"#{cid}w{k}", nxt, {"color": "#5d6170" if NEON else "#8E8F98", "fontWeight": 500})
        caps.append(f'<div class="cap" id="{cid}">{" ".join(spans)}</div>')
        st_(f"#{cid}", t_in, {"opacity": 1}); st_(f"#{cid}", t_out, {"opacity": 0})

# ------------------------------------------------------------------ chapters + countdown
chs = cfg.get("chapters", [])
pills = []
for k, name in enumerate(chs):
    pills.append(f'<span class="pill" id="pill{k}"><b class="pn">{k + 1:02d}</b><b class="pt" id="pillt{k}">&nbsp;·&nbsp;{e(name)}</b></span>')
prev_ch = None
for B in beats:
    c = B.get("ch", -1)
    if c != prev_ch:
        if prev_ch is not None and prev_ch >= 0:
            to(f"#pill{prev_ch}", B["t0"] - 0.1, {"backgroundColor": "#E9EAEE", "color": "#A3A4AD"}, 0.25)
            to(f"#pillt{prev_ch}", B["t0"] - 0.1, {"maxWidth": 0, "opacity": 0}, 0.3, "power2.inOut")
        if c >= 0:
            to("#pills", B["t0"] - 0.15, {"opacity": 1, "y": 0}, 0.3)
            to(f"#pill{c}", B["t0"] - 0.1, {"backgroundColor": INK, "color": "#fff"}, 0.25)
            to(f"#pillt{c}", B["t0"] - 0.1, {"maxWidth": 420, "opacity": 1}, 0.35, "power2.out")
            sfx("click", B["t0"] - 0.1, 0.8)
        else:
            to("#pills", B["t0"] - 0.15, {"opacity": 0}, 0.2)
        prev_ch = c

sr = cfg.get("series", {})
series_lbl = cfg.get("label") or f'{sr.get("name", "IA desde cero").upper()} · DÍA {sr.get("day", 1)}/{sr.get("of", 30)}'
j(f'const _cd={{v:0}}; const _el=document.getElementById("cd"); '
  f'tl.to(_cd,{{v:{TOTAL},duration:{TOTAL},ease:"none",onUpdate:()=>{{const r=Math.max(0,Math.ceil({TOTAL}-_cd.v));_el.textContent="0:"+String(r).padStart(2,"0");}}}},0);')

fxmix = mix_sfx()


def wav(p, x):
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
os.makedirs(os.path.join(ROOT, "assets/audio"), exist_ok=True)
wav(os.path.join(ROOT, "assets/audio/voice.wav"), voice * 0.95)
wav(os.path.join(ROOT, "assets/audio/fx.wav"), fxmix)

CSS = f'''
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter500.woff2") format("woff2");font-weight:500;}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
@font-face{{font-family:"BRC Serif";src:url("assets/fonts/iserif-it.woff2") format("woff2");font-style:italic;}}
@font-face{{font-family:"BRC Serif";src:url("assets/fonts/iserif-it-ext.woff2") format("woff2");font-style:italic;unicode-range:U+0100-02AF;}}
@font-face{{font-family:"BRC Mono";src:url("assets/fonts/jbmono.woff2") format("woff2");}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#F7F7F5}}
#root{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:"BRC Inter";color:{INK}}}
#bg{{position:absolute;inset:0;background:
  linear-gradient(180deg,#E9E9EC 0px,#F4F4F3 260px,rgba(247,247,245,0) 420px),
  repeating-linear-gradient(0deg,rgba(20,20,40,.035) 0 2px,transparent 2px 72px),
  repeating-linear-gradient(90deg,rgba(20,20,40,.035) 0 2px,transparent 2px 72px),#F7F7F5}}
#bgdark{{position:absolute;inset:0;background:#141416;opacity:0;z-index:3}}
#chrome{{position:absolute;left:0;top:0;width:100%;z-index:70;color:#9a9aa3}}
.mono{{font-family:"BRC Mono";letter-spacing:.06em}}
#lbl{{position:absolute;left:48px;top:84px;font-size:24px}}
#cd{{position:absolute;right:48px;top:84px;font-size:26px;font-family:"BRC Mono"}}
#pills{{position:absolute;left:0;right:0;top:146px;display:flex;justify-content:center;gap:12px;opacity:0;transform:translateY(-10px)}}
.pill{{display:flex;align-items:center;height:48px;padding:0 18px;border-radius:24px;background:#E9EAEE;color:#A3A4AD;font-family:"BRC Mono";font-size:23px;letter-spacing:.08em;white-space:nowrap}}
.pill b{{font-weight:400}}
.pt{{display:inline-block;max-width:0;overflow:hidden;opacity:0;vertical-align:middle}}
.cap{{position:absolute;left:52px;right:52px;top:222px;text-align:center;font-size:{CAPS}px;line-height:1.1;font-weight:500;color:#8E8F98;opacity:0;z-index:71;letter-spacing:-.01em}}
.cw{{display:inline-block;opacity:0}}
.cw.kw{{font-family:"BRC Serif";font-style:italic;font-weight:400;font-size:{round(CAPS*1.18)}px;color:{BLUE};letter-spacing:0}}
#foot{{position:absolute;left:0;right:0;top:1640px;text-align:center;font-size:22px;color:#B5B6BE;z-index:70}}
.grp{{position:absolute;inset:0;opacity:0;z-index:10}}
.grp.dark{{z-index:60}}
.stage{{position:absolute;left:0;right:0;top:430px;height:900px}}
.ic{{display:inline-flex;align-items:center;justify-content:center;flex:none}}
.ic svg{{width:100%;height:100%}}
.sticker{{position:absolute;padding:10px 22px;border-radius:14px;background:{BLUE};color:#fff;font-family:"BRC Mono";font-size:30px;letter-spacing:.1em;box-shadow:0 10px 24px rgba(30,40,90,.18);z-index:20}}
.sticker.big{{font-size:44px;padding:14px 30px;border-radius:18px}}
/* wall */
.wallw{{position:absolute;inset:0;transform-origin:50% 40%}}
.mini{{position:absolute;width:310px;height:250px;border-radius:24px;border:2px solid {LINE};padding:20px;box-shadow:0 14px 30px rgba(20,30,80,.07)}}
.mdots{{display:flex;gap:7px;margin-bottom:22px}} .mdots i{{width:12px;height:12px;border-radius:50%;background:#d7d8de}}
.mbub{{display:inline-block;color:#fff;font-size:24px;font-weight:700;padding:10px 16px;border-radius:16px 16px 4px 16px;margin-bottom:22px;max-width:270px}}
.mline{{height:12px;border-radius:6px;margin-bottom:12px}}
.bigcard{{position:absolute;left:190px;top:620px;width:700px;height:440px;border-radius:40px;background:{LAV};border:3px solid #fff;box-shadow:0 30px 70px rgba(30,50,140,.22);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;opacity:0;z-index:5}}
.bct{{font-size:110px;font-weight:700;letter-spacing:-.03em}}
.bcq{{position:absolute;right:-30px;top:-46px;width:140px;height:140px;border-radius:50%;background:{BLUE};color:#fff;font-size:100px;font-weight:700;display:flex;align-items:center;justify-content:center;opacity:0}}
/* calendar */
.cal{{position:absolute;left:100px;top:0px;width:880px}}
.calh{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:26px;padding:0 6px}}
.calh span{{font-size:26px;color:#8E8F98}} .calh b{{font-size:64px;letter-spacing:-.02em}}
.cgrid{{position:relative;height:660px}}
.cell{{position:absolute;width:126px;height:116px;border-radius:22px;background:#fff;border:2px solid {LINE};display:flex;align-items:flex-start;justify-content:flex-start;padding:14px 16px;font-family:"BRC Mono";font-size:30px;color:#9a9aa3;opacity:0;box-shadow:0 8px 18px rgba(20,30,80,.05)}}
.ring{{position:absolute;width:126px;height:126px;border-radius:30px;border:6px solid {BLUE};opacity:0}}
.ck{{position:absolute;width:56px;height:56px;border-radius:50%;background:{GREEN};display:flex;align-items:center;justify-content:center;opacity:0;padding:8px;z-index:3}}
.tip{{position:absolute;left:60px;top:790px;width:600px;padding:26px 34px;border-radius:28px;background:{INK};color:#fff;opacity:0;box-shadow:0 20px 44px rgba(0,0,0,.2)}}
.tip span{{font-size:24px;color:#9fb3ff}} .tip b{{display:block;font-size:38px;margin-top:8px;letter-spacing:-.01em}}
.tip em{{font-family:"BRC Serif";font-weight:400;color:#9fb3ff;font-size:54px}}
.follow{{position:absolute;left:690px;top:812px;width:330px;height:100px;border-radius:50px;background:{BLUE};color:#fff;font-size:40px;font-weight:700;display:flex;align-items:center;justify-content:center;gap:14px;opacity:0;box-shadow:0 16px 36px rgba(47,91,234,.35);z-index:4}}
/* window */
.win{{position:absolute;border-radius:34px;background:#fff;border:2px solid {LINE};box-shadow:0 30px 70px rgba(20,30,80,.12);overflow:hidden}}
.wbar{{display:flex;align-items:center;gap:12px;height:86px;padding:0 30px;border-bottom:2px solid #F0F1F5}}
.wbar i{{width:18px;height:18px;border-radius:50%}}
.tabs{{margin-left:28px;background:#EEF0F6;border-radius:18px;padding:6px}} .tabs b{{display:inline-block;background:{BLUE};color:#fff;border-radius:14px;padding:6px 22px;font-size:28px}}
.wbody{{position:absolute;left:0;right:0;top:86px;bottom:0;padding:34px;display:flex;flex-direction:column;justify-content:flex-end;gap:26px}}
.inp{{position:relative;min-height:150px;border-radius:26px;border:3px solid {BLUE};background:#FBFCFF;padding:28px 120px 28px 30px;font-size:44px;font-weight:500;line-height:1.3}}
.inp.long{{font-size:38px;line-height:2.05;padding-top:34px}}
.ch{{display:none}}
.caret{{display:inline-block;width:4px;height:46px;background:{BLUE};vertical-align:middle;margin-left:3px}}
.sendb{{position:absolute;right:22px;bottom:22px;width:84px;height:84px;border-radius:50%;background:{BLUE};display:flex;align-items:center;justify-content:center;padding:18px}}
.sendb.sm{{width:64px;height:64px;padding:14px;position:static}}
.part{{position:relative;border-radius:10px;padding:2px 4px}}
.chip{{position:absolute;left:4px;top:-30px;font-family:"BRC Mono";font-size:19px;color:#fff;padding:2px 10px;border-radius:8px;white-space:nowrap;opacity:0;line-height:1.3}}
.reply{{display:flex;gap:22px;align-items:flex-start;background:#F6F7FA;border-radius:26px;padding:28px;opacity:0}}
.rl{{height:22px;border-radius:11px;background:{LINE};margin-bottom:16px;transform-origin:0 50%}}
.rtxt{{font-size:34px;line-height:1.35;margin-bottom:14px}}
.ph0{{position:absolute;left:0;right:0;top:200px;display:flex;flex-direction:column;align-items:center;gap:24px}} .ph0 b{{font-size:46px;color:#A3A4AD;font-weight:500}}
/* te reviso el negocio */
.phone{{position:absolute;left:230px;top:0;width:620px;height:860px;border-radius:56px;background:#fff;border:10px solid #121214;box-shadow:0 30px 70px rgba(20,30,80,.18);overflow:hidden;padding:26px}}
.sbar{{display:flex;align-items:center;gap:14px;height:76px;border-radius:38px;background:#F1F2F5;padding:0 24px;font-size:30px;font-weight:700}}
.map{{position:relative;height:300px;margin:20px -26px;background:{LAV2};background-image:linear-gradient(30deg,transparent 46%,#fff 47%,#fff 53%,transparent 54%),linear-gradient(-60deg,transparent 46%,#fff 47%,#fff 53%,transparent 54%);background-size:220px 220px}}
.pin{{position:absolute;width:34px;height:34px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);box-shadow:0 6px 12px rgba(0,0,0,.2)}}
.srow{{display:flex;gap:18px;align-items:center;padding:16px 18px;border-radius:22px;margin-bottom:10px;border:2px solid {LINE};opacity:0}}
.srow b{{display:block;font-size:30px}} .st{{font-size:24px;color:#E8A33A}} .st em{{font-style:normal;color:#55565e;margin-left:6px}}
.sn{{width:46px;height:46px;border-radius:50%;background:#EEF0F6;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:26px;flex:none}}
.srow.me{{border-color:{BLUE};background:{LAV2}}} .srow.me .sn{{background:{BLUE};color:#fff}}
.g9w{{position:absolute;top:30px;width:440px}} .g9l{{display:block;font-size:26px;color:#55565e;margin:0 0 18px 4px}}
.g9g{{position:relative;height:400px}}
.g9{{position:absolute;width:124px;height:124px;border-radius:24px;background:#fff;border:3px solid {LINE};opacity:0;box-shadow:0 8px 18px rgba(20,30,80,.06)}}
.g9n{{font-size:96px;font-weight:700;letter-spacing:-.03em;margin-top:6px;opacity:0}}
.g9cap{{position:absolute;left:0;right:0;top:700px;text-align:center;font-size:24px;color:#8E8F98}}
.url{{display:flex;align-items:center;gap:12px;margin:26px 30px;height:64px;border-radius:32px;background:#F1F2F5;padding:0 22px;font-size:28px;color:#55565e}}
.spin{{position:absolute;left:410px;top:300px;width:80px;height:80px;border-radius:50%;border:8px solid {LINE};border-top-color:{BLUE}}}
.err{{position:absolute;left:0;right:0;top:220px;display:flex;flex-direction:column;align-items:center;gap:18px;opacity:0}}
.err b{{font-size:40px;text-align:center;max-width:700px}} .err span{{font-size:22px;color:#A3A4AD}}
.rvs{{position:absolute;left:110px;top:10px;width:860px}}
.rv{{position:relative;background:#fff;border:2px solid {LINE};border-radius:28px;padding:24px 28px;margin-bottom:22px;box-shadow:0 14px 30px rgba(20,30,80,.07);opacity:0}}
.rvh{{display:flex;align-items:center;gap:18px}} .rst{{font-size:34px;color:#E8A33A}} .rst i{{font-style:normal;color:#D9DBE3}}
.rv p{{font-size:36px;margin:14px 0 0;font-weight:500}}
.nr{{position:absolute;right:24px;top:24px;font-family:"BRC Mono";font-size:22px;color:#fff;background:{RED};padding:8px 14px;border-radius:10px;opacity:0}}
.hookq{{position:absolute;left:70px;right:70px;top:360px;padding:26px 30px;border-radius:26px;background:{INK};color:#fff;font-size:62px;font-weight:700;line-height:1.08;letter-spacing:-.02em;text-align:center;transform:rotate(-3deg);box-shadow:0 24px 50px rgba(0,0,0,.25);z-index:30}}
.hookq em{{font-family:"BRC Serif";font-weight:400;color:#9fb3ff;font-size:70px}}
.vsc{{position:absolute;top:20px;width:470px;min-height:300px;background:#fff;border:4px solid {LINE};border-radius:30px;padding:28px 28px;box-sizing:border-box;box-shadow:0 14px 30px rgba(20,30,80,.08);opacity:0}}
.vsl{{display:block;font-size:24px;color:#55565e}} .vsbig{{font-size:84px;font-weight:700;letter-spacing:-.03em;line-height:1;margin:18px 0 10px}}
.vss{{font-size:30px;font-weight:600;line-height:1.2;margin-bottom:18px}}
.vsr{{display:flex;align-items:center;gap:12px;margin:10px 0}} .vsr span{{width:70px;font-size:24px;color:#55565e}} .vsr b{{width:64px;text-align:right;font-size:28px}}
.vsb{{flex:1;height:22px;border-radius:11px;background:#F1F2F5;overflow:hidden}} .vsb i{{display:block;height:100%;border-radius:11px;transform-origin:left center}}
/* intern */
.av{{position:absolute;width:300px;display:flex;flex-direction:column;align-items:center;gap:16px;opacity:0}}
.av .ic{{width:200px!important;height:200px!important;background:#fff;border:2px solid {LINE};border-radius:50%;padding:40px;box-shadow:0 14px 30px rgba(20,30,80,.08)}}
.av span{{font-size:36px;font-weight:700}}
.note{{position:absolute;left:150px;top:520px;padding:26px 30px;background:#FFF6C9;border-radius:10px;font-size:40px;font-weight:700;box-shadow:0 14px 30px rgba(20,30,80,.12);transform:rotate(-3deg);opacity:0}}
.bubble{{position:absolute;left:720px;top:-20px;display:flex;gap:6px;align-items:flex-end;background:#fff;border:2px solid {LINE};border-radius:40px;padding:14px 26px;opacity:0;box-shadow:0 14px 30px rgba(20,30,80,.08)}}
.ctxbox{{position:absolute;left:260px;top:720px;width:560px;height:130px;border:4px dashed #C4C7D2;border-radius:26px;display:flex;align-items:center;justify-content:center;font-size:36px;color:#A3A4AD;opacity:0}}
/* bignum */
.bign{{position:absolute;left:0;right:0;top:-40px;text-align:center;font-size:560px;font-weight:700;color:{BLUE};letter-spacing:-.05em;line-height:1;opacity:0}}
.tile{{position:absolute;top:600px;width:190px;height:190px;border-radius:36px;background:{LAV};border:3px solid #fff;display:flex;align-items:center;justify-content:center;opacity:0;box-shadow:0 18px 36px rgba(30,50,140,.14)}}
/* checklist */
.list{{position:absolute;left:110px;top:20px;width:860px;padding:34px;border-radius:36px;background:#fff;border:2px solid {LINE};box-shadow:0 30px 70px rgba(20,30,80,.10);opacity:0}}
.lh{{display:flex;justify-content:space-between;align-items:baseline;margin:0 8px 26px}} .lh span{{font-size:24px;color:#8E8F98}} .lh b{{font-size:52px}}
.row{{display:flex;align-items:center;gap:26px;padding:22px 26px;margin-bottom:18px;border-radius:26px;background:#F6F7FA;border:3px solid transparent}}
.row b{{font-size:48px;letter-spacing:-.01em}}
.cc{{margin-left:auto;width:60px;height:60px;border-radius:50%;background:#E3E5EC;display:flex;align-items:center;justify-content:center;padding:12px;transform:scale(0)}}
/* compare */
.col{{position:absolute;left:50px;top:0;width:480px}}
.lab{{display:block;font-size:26px;color:#8E8F98;margin:0 0 18px 6px}}
.pp{{background:#fff;border:3px solid {LINE};border-radius:24px;padding:24px;font-size:38px;font-weight:700;min-height:120px;box-shadow:0 14px 30px rgba(20,30,80,.07)}}
.pp.long{{font-size:31px;line-height:1.45;border-color:{BLUE}}}
.pp em{{display:inline-block;width:14px;height:14px;border-radius:4px;margin-right:6px;vertical-align:middle}}
.arrow{{font-size:60px;text-align:center;color:#C4C7D2;margin:6px 0}}
.rr{{background:#F1F2F5;border-radius:24px;padding:26px;min-height:240px}} .rr i{{display:block;height:22px;border-radius:11px;background:#D9DBE3;margin-bottom:16px}}
.rr.good{{background:{LAV};font-size:31px;line-height:1.45}}
/* exam */
.exam{{position:absolute;left:110px;top:0;width:860px;height:540px;border-radius:20px;background:#fff;border:2px solid {LINE};box-shadow:0 30px 70px rgba(20,30,80,.12);padding:40px 48px;opacity:0;transform-origin:50% 0;
  background-image:linear-gradient(90deg,transparent 86px,rgba(229,72,77,.35) 86px,rgba(229,72,77,.35) 89px,transparent 89px)}}
.exh{{display:flex;justify-content:space-between;align-items:baseline;padding-left:70px}} .exh span.mono{{font-size:30px;color:#8E8F98}}
.exn{{font-size:30px;color:#8E8F98}} .exn i{{font-family:"BRC Serif";color:{BLUE};font-size:38px}}
.exq{{margin:56px 0 0 70px;font-size:50px;font-weight:700;letter-spacing:-.01em}}
.exa{{position:absolute;left:150px;top:300px;font-family:"BRC Serif";font-style:italic;font-size:96px;color:{BLUE};line-height:1}}
.exl{{position:absolute;left:140px;right:48px;height:3px;background:#E1E4EE}}
.exg{{position:absolute;right:60px;top:270px;width:130px;height:130px;border-radius:50%;border:6px solid {RED};color:{RED};font-size:90px;font-weight:700;display:flex;align-items:center;justify-content:center;opacity:0}}
.sbox{{position:absolute;top:610px;width:410px;height:190px;border-radius:30px;background:#fff;border:3px solid {LINE};display:flex;flex-direction:column;justify-content:center;gap:12px;padding:0 34px;opacity:0;box-shadow:0 18px 40px rgba(20,30,80,.10)}}
.sbox span{{font-size:28px;color:#8E8F98}} .sbox b{{font-size:58px;letter-spacing:-.02em}}
/* tokens */
.tkbox{{position:absolute;left:90px;top:0;width:900px;padding:34px 36px 40px;border-radius:36px;background:#fff;border:2px solid {LINE};box-shadow:0 30px 70px rgba(20,30,80,.10);opacity:0}}
.wbody .tkbox{{position:relative;left:0;width:auto;border:none;box-shadow:none;padding:6px 4px;opacity:1}}
.tkh{{display:flex;justify-content:space-between;align-items:center;margin-bottom:34px}} .tkh span{{font-size:24px;color:#8E8F98}}
.tktag{{background:#F1F2F5;border-radius:10px;padding:6px 14px;font-size:20px!important}}
.tkt{{font-size:66px;font-weight:700;letter-spacing:-.02em;line-height:1.15;display:flex;flex-wrap:wrap;align-items:flex-end;padding-top:14px}}
.tk{{position:relative;display:inline-block;padding:6px 0;border-radius:14px;background:rgba(255,255,255,0);transform-origin:50% 100%}}
.tkt.typed .tk{{display:none}}
.stud{{position:absolute;top:-16px;width:34px;height:16px;border-radius:7px 7px 0 0;background:inherit;opacity:0;filter:brightness(.93)}}
.tkc{{display:flex;gap:28px;margin-top:30px;opacity:0}}
.tkc div{{flex:1;background:{LAV2};border-radius:24px;padding:20px 26px}} .tkc span{{display:block;font-size:22px;color:#8E8F98}} .tkc b{{font-size:72px;color:{BLUE};letter-spacing:-.02em}}
/* meter */
.meter{{position:absolute;left:150px;top:0;width:780px;height:330px;border-radius:40px;background:{INK};color:#fff;padding:30px 40px;opacity:0;box-shadow:0 30px 60px rgba(0,0,0,.22)}}
.mtop{{display:flex;justify-content:space-between;align-items:center}} .mtop span{{font-size:24px;color:#9a9aa3}}
.led{{width:22px;height:22px;border-radius:50%;background:{GREEN};box-shadow:0 0 18px {GREEN}}}
.mdig{{display:flex;align-items:baseline;gap:20px;margin-top:6px}} .mdig b{{font-family:"BRC Mono";font-size:150px;color:#6CF2A8;letter-spacing:.02em;text-shadow:0 0 24px rgba(108,242,168,.45)}} .mdig span{{font-size:32px;color:#9a9aa3}}
.mbar{{height:16px;border-radius:8px;background:#2a2c33;overflow:hidden}} .mbar i{{display:block;height:100%;background:#6CF2A8;transform-origin:0 50%;transform:scaleX(0)}}
.mb{{position:absolute;left:110px;max-width:700px;padding:22px 30px;border-radius:30px 30px 30px 8px;background:#fff;border:2px solid {LINE};font-size:40px;font-weight:700;box-shadow:0 16px 34px rgba(20,30,80,.09);opacity:0}}
.mb.r{{left:auto;right:110px;border-radius:30px 30px 8px 30px;background:{LAV};border-color:#fff}}
.mb span{{display:block;font-size:20px;color:#8E8F98;margin-bottom:6px;font-weight:400}}
.plus{{position:absolute;right:-26px;top:-30px;font-style:normal;font-family:"BRC Mono";font-size:30px;background:{GREEN};color:#fff;border-radius:14px;padding:6px 14px;opacity:0}}
/* punch */
.punchin{{position:absolute;left:70px;right:70px;top:640px;text-align:left;color:#fff}}
.pl{{font-size:128px;font-weight:700;letter-spacing:-.04em;line-height:1.08}}
.pw{{display:inline-block;opacity:0}} .pw.kw{{font-family:"BRC Serif";font-weight:400;color:#7F9BFF;font-size:140px}}
/* cta */
.post{{position:absolute;left:220px;top:0;width:640px;height:440px;border-radius:36px;background:{INK};color:#fff;padding:40px;opacity:0;box-shadow:0 30px 60px rgba(0,0,0,.2)}}
.ph{{display:flex;flex-direction:column;gap:12px}} .ph b{{font-size:64px;letter-spacing:-.02em}} .ph span{{font-size:26px;color:#9fb3ff}}
.acts{{position:absolute;left:40px;bottom:34px;display:flex;gap:24px}}
.cbox{{position:absolute;left:110px;top:500px;width:860px;height:120px;border-radius:60px;background:#fff;border:3px solid {BLUE};display:flex;align-items:center;gap:22px;padding:0 24px;opacity:0;box-shadow:0 18px 40px rgba(47,91,234,.18)}}
.ctxt{{flex:1;font-family:"BRC Serif";font-style:italic;font-size:62px;color:{BLUE}}}
.pdf{{position:absolute;left:150px;top:680px;width:780px;display:flex;align-items:center;gap:24px;padding:26px 30px;border-radius:28px;background:#fff;border:2px solid {LINE};box-shadow:0 20px 44px rgba(20,30,80,.12);opacity:0}}
.pdf span{{font-size:22px;color:{GREEN}}} .pdf b{{display:block;font-size:36px;margin-top:6px}}
'''

CSS += EXTRA_CSS
if NEON: CSS += NEON_CSS
if cfg.get("cap_style") == "type_bottom":
    CSS += f""".cap{{top:auto;bottom:400px;font-size:{CAPS}px;font-weight:700;color:#fff;line-height:1.08;text-shadow:0 4px 0 rgba(0,0,0,.55),0 0 26px rgba(0,0,0,.6)}}
.cw.tw i{{display:inline-block;font-style:normal;opacity:0}} .cw.kw{{color:#FFE27A;text-shadow:0 0 24px rgba(255,226,122,.35)}} .cw.kw i{{font-style:italic}}"""
page = f'''<!doctype html>
<html lang="es" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="layer" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg"></div><div id="bgdark"></div>
  {"".join(group_html)}
  <div id="chrome"><span id="lbl" class="mono">{e(series_lbl)}</span><span id="cd">0:{int(TOTAL):02d}</span>
    <div id="pills">{"".join(pills)}</div></div>
  {"".join(caps)}
  <div id="foot" class="mono">Hecho por {e(cfg.get("domain", "brcstudio.es"))}</div>
</div>
<audio id="voice" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="1"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''
open(os.path.join(ROOT, "index.html"), "w").write(page)
json.dump({"total": TOTAL, "scenes": [{"start": B["t0"], "dur": round(B["end"] - B["t0"], 3), "hero_t": B["t0"]} for B in beats]},
          open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
print("built (explainer)", TOTAL, "s", "voz:", "ElevenLabs" if USE_EL else "borrador sin voz")
