#!/usr/bin/env python3
"""BRC Studio reel generator: script.json -> TTS voice + SFX/music bed + HyperFrames index.html.

Usage: python3 build.py script.json   (then: npx hyperframes render -o out.mp4)
"""
import json, sys, subprocess, wave, math, random, html, os
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SR = 24000

cfg = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "script.json")))
# repo-wide defaults (voice etc.); a script can override any key
_conf = os.path.join(ROOT, "..", "config.json")
if os.path.exists(_conf):
    for k, v in json.load(open(_conf)).items():
        cfg.setdefault(k, v)
# Serie "elegante" (12-nov noche, Jose): plantilla dark sin robot con una paleta negra (A/B en TikTok) y voz
# natural, sin acelerar. "palette": "burdeos" | "ambar". El guion puede sobrescribir cualquier clave.
PALETTES = {
    "burdeos": {"bg": "#0A0807", "bg2": "#171211", "card": "#171211", "line": "#2E2422", "gold": "#B8975A",
                "accent2": "#A33A48", "ink": "#F1E9DF", "mute": "#806F66", "good": "#5E8C6A", "bad": "#A33A48"},
    "ambar": {"bg": "#0D0D0D", "bg2": "#181818", "card": "#181818", "line": "#2C2C2C", "gold": "#E8A33D",
              "accent2": "#C77F2A", "ink": "#FAFAF7", "mute": "#7D7D78", "good": "#4FB286", "bad": "#E25C4E"},
}
PAL = PALETTES.get(cfg.get("palette", ""))
if PAL:
    cfg.setdefault("template", "dark"); cfg.setdefault("gold", PAL["gold"]); cfg.setdefault("sfx", "clean")
    cfg.setdefault("brand", {}); cfg["brand"].update({"accent": PAL["gold"], "good": PAL["good"], "bad": PAL["bad"],
                                                      "dark": PAL["bg"], "light": PAL["ink"]})
USE_EL = bool(os.environ.get("ELEVENLABS_API_KEY")) and bool(cfg.get("elevenlabs_voice_id") or os.environ.get("ELEVENLABS_VOICE_ID"))
if os.environ.get("DRAFT_VOICE"):
    USE_EL = False  # force free Kokoro for drafts

B = cfg["brand"]
os.makedirs(os.path.join(ROOT, "assets/audio"), exist_ok=True)

# ---------------------------------------------------------------- voice
VOICE_SETTINGS = {"stability": 0.30, "similarity_boost": 0.80, "style": 0.60, "use_speaker_boost": True}
if PAL:  # serie elegante: voz natural y modulada, no forzada, a velocidad normal (Jose: "no la quiero acelerada")
    VOICE_SETTINGS = {"stability": 0.50, "similarity_boost": 0.80, "style": 0.25, "use_speaker_boost": True, "speed": 1.0}
VOICE_SETTINGS.update(cfg.get("voice_settings", {}))
def tts(text, out, prev="", nxt=""):
    """ElevenLabs if ELEVENLABS_API_KEY + voice id are set, else local Kokoro (free, draft quality)."""
    key = os.environ.get("ELEVENLABS_API_KEY")
    el_voice = cfg.get("elevenlabs_voice_id") or os.environ.get("ELEVENLABS_VOICE_ID")
    if not os.path.exists(out) or os.environ.get("REBUILD_TTS"):
        if USE_EL:
            import urllib.request
            import base64
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{el_voice}/with-timestamps?output_format=pcm_24000",
                data=json.dumps({"text": text, "model_id": cfg.get("elevenlabs_model", "eleven_multilingual_v2"),
                                 "voice_settings": VOICE_SETTINGS,
                                 **({"previous_text": prev} if prev else {}), **({"next_text": nxt} if nxt else {})}).encode(),
                headers={**({} if key == "proxy" else {"xi-api-key": key}), "Content-Type": "application/json"})
            res = json.loads(urllib.request.urlopen(req, timeout=120).read())
            pcm = base64.b64decode(res["audio_base64"])
            json.dump(res.get("alignment") or {}, open(out[:-4] + ".json", "w"))
            with wave.open(out, "w") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        else:
            subprocess.run(["npx", "--yes", "hyperframes@0.9.10", "tts", text, "--voice", cfg.get("voice", "ef_dora"),
                            "--speed", str(cfg.get("speed", 1.0)), "-o", out], cwd=ROOT, check=True, capture_output=True)
    with wave.open(out) as w:
        return w.getnframes() / w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768, w.getframerate()

def trim_silence(x, thr=0.01):
    """Returns (trimmed audio, samples cut from the start)."""
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0: return x, 0
    a = max(0, idx[0] - 240)
    return x[a: idx[-1] + 600], a

def compress_pauses(x, sr, max_gap=0.16, min_gap=0.24, thr=0.012):
    """Ritmo (12-nov): ElevenLabs leaves 0.4-0.75 s pauses at every full stop. Shorten every internal
    pause longer than min_gap to max_gap. Returns (audio, cuts) with cuts = [(t_in_original, seconds_removed)]."""
    win = int(0.01 * sr); n = len(x) // win
    if n < 3: return x, []
    loud = np.array([np.sqrt(np.mean(x[k * win:(k + 1) * win] ** 2)) > thr for k in range(n)])
    out, cuts, k, last = [], [], 0, 0
    while k < n:
        if not loud[k]:
            j = k
            while j < n and not loud[j]: j += 1
            gap = (j - k) * win / sr
            if 0 < k and j < n and gap > min_gap:
                keep = int(max_gap * sr); a = k * win + keep // 2; b = j * win - keep // 2
                out.append(x[last:a]); cuts.append(((a + b) / 2 / sr, (b - a) / sr)); last = b
            k = j
        else:
            k += 1
    out.append(x[last:])
    return np.concatenate(out), cuts

def word_starts(path):
    """Word start times (s) from an ElevenLabs alignment file, or None."""
    if not os.path.exists(path): return None
    al = json.load(open(path))
    ch, st = al.get("characters") or [], al.get("character_start_times_seconds") or []
    out, prev = [], " "
    for c, t in zip(ch, st):
        if not c.isspace() and prev.isspace(): out.append(t)
        prev = c
    return out or None

LEAD, TAIL, END_HOLD = 0.06, 0.10, 0.35  # ritmo (12-nov): casi sin hueco entre frases; END_HOLD 1.0→0.35 (12-nov noche: el final quedaba vacío antes del bucle)
NEED = {"maps-search": 1.0, "ranking": 1.1, "score": 1.9, "checklist": 1.7, "follow": 2.9}
exec(open(os.path.join(ROOT, "cards_extra.py")).read())  # extra card library
NEED.update(NEED_EXTRA)
BASE = cfg.get("template") == "base"
DARK = cfg.get("template") == "dark"
if BASE:  # cream + mascot template (tpl_base.py)
    exec(open(os.path.join(ROOT, "tpl_base.py")).read()); NEED.update(NEED_BASE)
if DARK:  # navy editor template (tpl_dark.py)
    exec(open(os.path.join(ROOT, "tpl_dark.py")).read()); NEED.update(NEED_DARK)
voices = []
for i, s in enumerate(cfg["scenes"]):
    import hashlib
    engine_id = ("el:" + str(cfg.get("elevenlabs_voice_id") or os.environ.get("ELEVENLABS_VOICE_ID")) + str(cfg.get("elevenlabs_model")) + json.dumps(VOICE_SETTINGS, sort_keys=True)) if USE_EL else ("kokoro:" + str(cfg.get("voice")) + str(cfg.get("speed")))
    h = hashlib.sha1((s["tts"] + engine_id).encode()).hexdigest()[:12]
    os.makedirs(os.path.join(ROOT, "assets/audio/cache"), exist_ok=True)
    wav = os.path.join(ROOT, f"assets/audio/cache/{h}.wav")
    _sc = cfg["scenes"]
    _, x, sr = tts(s["tts"], wav, _sc[i - 1]["tts"] if i > 0 else "", _sc[i + 1]["tts"] if i + 1 < len(_sc) else "")
    x, cut = trim_silence(x)
    x, pcuts = (x, []) if cfg.get("tight_voice") is False else compress_pauses(x, sr, max_gap=0.30 if PAL else 0.16)
    voices.append((x, sr)); s["vo_dur"] = len(x) / sr
    words = s["text"].split(); hero = s["hero"].split()
    hi = next(k for k in range(len(words)) if words[k:k + len(hero)] == hero)
    s["words"], s["hero_idx"] = words, list(range(hi, hi + len(hero)))
    ws = word_starts(wav[:-4] + ".json")
    if ws:  # real timing from ElevenLabs; map on-screen words onto spoken words proportionally
        n, m = len(words), len(ws)
        rel = [max(0.0, ws[min(m - 1, round(k * (m - 1) / max(1, n - 1)) if n == m else int(k * m / n))] - cut / sr) for k in range(n)]
        rel = [r - sum(d for c, d in pcuts if c < r) for r in rel]
    else:
        weights = [len(w) + 2 for w in words]; tot = sum(weights); acc = 0; rel = []
        for w_ in weights:
            rel.append(s["vo_dur"] * 0.9 * acc / tot); acc += w_
    s["_rel"], s["_hi"] = rel, hi

t = 0.0
vo_parts = []
for i, s in enumerate(cfg["scenes"]):
    lead = 0.0 if i == 0 else (HT_LEAD if BASE and s.get("block") in ("step", "alert", "end") else LEAD)
    if DARK and i > 0: lead = DK_LEAD.get(s["card"], LEAD)
    s["start"] = round(t, 3); s["vo_start"] = round(t + lead, 3)
    hi = s["_hi"]
    s["hero_t"] = s["vo_start"] + s["_rel"][hi]
    s["hero_end"] = s["hero_t"] + 0.62
    wt = []
    for k, r in enumerate(s["_rel"]):
        tt = s["vo_start"] + r
        if i == 0 and k < hi: tt = 0.0
        if k > s["hero_idx"][-1]: tt = max(tt, s["hero_end"] + 0.03 * (k - hi))
        wt.append(round(tt, 3))
    s["wtimes"] = wt
    # ritmo (12-nov): the card may hold at most MAX_DEAD s of silence after the voice; the next scene
    # starts right away (before, NEED after a sentence-final hero word left ~2 s of dead air per cut)
    MAX_DEAD = float(s.get("max_dead", cfg.get("max_dead", 0.25)))
    spoken = lead + s["vo_dur"] + TAIL
    dur = max(spoken, min(s["hero_end"] - s["start"] + NEED[s["card"]], spoken + MAX_DEAD))
    if i == len(cfg["scenes"]) - 1:  # ritmo 12-nov: ~1 s of CTA hold after the voice (was up to 3.7 s static)
        dur = max(spoken + END_HOLD, min(s["hero_end"] - s["start"] + NEED[s["card"]], spoken + END_HOLD + 0.15))
    s["dur"] = round(dur, 3)
    vo_parts.append((s["vo_start"],) + voices[i])
    t += s["dur"]
TOTAL = round(t, 3)

vo = np.zeros(int(TOTAL * SR) + SR)
for st, x, sr in vo_parts:
    if sr != SR:
        x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr)), np.arange(len(x)), x)
    a = int(st * SR); vo[a:a + len(x)] += x

# ---------------------------------------------------------------- SFX + music bed (procedural, deterministic)
rng = np.random.default_rng(7)
mix = np.zeros_like(vo)
def place(sig, at, gain):
    a = int(at * SR); b = min(len(mix), a + len(sig)); mix[a:b] += sig[:b - a] * gain
def env(n, attack=0.002, decay=0.05):
    tt = np.arange(n) / SR
    return np.minimum(tt / attack, 1) * np.exp(-tt / decay)
def tick():
    n = int(0.05 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 2400 * tt) * env(n, 0.0005, 0.008)
def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 700 * np.exp(-tt * 18) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04)
def whoosh(d=0.45):
    n = int(d * SR); noise = rng.standard_normal(n)
    k = np.linspace(0, 1, n); shape = np.sin(np.pi * k) ** 2
    lp = np.convolve(noise, np.ones(24) / 24, mode="same")
    return (noise * 0.25 + lp) * shape * 0.6
def glitch():
    n = int(0.28 * SR); g = np.zeros(n)
    for _ in range(14):
        a = rng.integers(0, n - 400); g[a:a + 300] += np.sign(np.sin(np.arange(300) * rng.uniform(0.2, 0.9))) * rng.uniform(0.2, 0.5)
    return g
def kick():
    n = int(0.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (52 + 90 * np.exp(-tt * 30)) * tt) * env(n, 0.001, 0.12)
def bong():  # struck metal bell (inharmonic partials, long ring): transitions / new item
    n = int(0.9 * SR); tt = np.arange(n) / SR
    parts = ((220, 1.0, 0.5), (440 * 1.19, 0.5, 0.32), (220 * 2.76, 0.35, 0.2), (220 * 5.4, 0.18, 0.09))
    return sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in parts) * np.minimum(tt / 0.002, 1) * 0.55
def crash():  # cymbal crash + low boom: key facts, stamps, the big reveal
    n = int(1.1 * SR); tt = np.arange(n) / SR; no = rng.standard_normal(n)
    hi = no - np.convolve(no, np.ones(8) / 8, mode="same")
    boom = np.sin(2 * np.pi * (48 + 70 * np.exp(-tt * 25)) * tt) * np.exp(-tt / 0.18)
    return (hi * np.exp(-tt / 0.35) * 0.55 + boom * 0.8) * np.minimum(tt / 0.001, 1)
def riser(d=0.6):  # noise sweep up into a moment (CTA)
    n = int(d * SR); k = np.linspace(0, 1, n); no = rng.standard_normal(n)
    lp = np.convolve(no, np.ones(30) / 30, mode="same")
    return (lp * (1 - k) + (no - lp) * k) * k ** 2 * 0.8
def hat():
    n = int(0.04 * SR); return rng.standard_normal(n) * env(n, 0.0005, 0.01)

# SFX: "minimal" (default, feedback 10-nov): no whoosh/pop/tick/click/swish on transitions or words;
# only isolated accents (thud on stamps, sparkle on the CTA). "full" restores the old dense layer.
SFX_MODE = cfg.get("sfx", "clean")   # clean (default, 12-nov noche, Jose: menos sonidos): punch's structure, softer set
SFX_MIN, SFX_FULL = SFX_MODE == "minimal", SFX_MODE == "full"
SFX_CLEAN = SFX_MODE == "clean"
SFX_PUNCH = SFX_MODE in ("punch", "clean")
if SFX_CLEAN:
    # Jose (12-nov noche): fewer sounds; keep the transition swish; the bong becomes a short soft tap,
    # the cymbal crash a soft low thump, no riser, no constant kick bed, no tick/glitch.
    def bong():  # soft wooden tap (~70 ms), replaces the ringing bell
        n = int(0.09 * SR); tt = np.arange(n) / SR
        return (np.sin(2 * np.pi * 880 * tt) * 0.7 + np.sin(2 * np.pi * 1760 * tt) * 0.15) * env(n, 0.001, 0.018) * 0.8
    def crash():  # soft low thump, no cymbal
        n = int(0.28 * SR); tt = np.arange(n) / SR
        return np.sin(2 * np.pi * (58 + 60 * np.exp(-tt * 30)) * tt) * env(n, 0.002, 0.08) * 0.75
    def riser(d=0.6): return np.zeros(1)
    def tick(): return np.zeros(1)
    def glitch(): return np.zeros(1)
    _kick0, _pop0 = kick, pop
    def kick(): return _kick0() * 0.45
    def pop(): return _pop0() * 0.6
BPM = 116; beat = 60 / BPM
for k in range(int(TOTAL / beat)):
    bt = k * beat
    if bt > TOTAL - 1.0: break
    if k % 2 == 0 and not SFX_CLEAN: place(kick(), bt, 0.22)
    if SFX_FULL: place(hat(), bt + beat / 2, 0.035)
# soft pad (Am7-ish), slow swell
tt = np.arange(len(mix)) / SR
pad = sum(np.sin(2 * np.pi * f * tt) for f in (110, 164.8, 196, 261.6)) / 4
pad *= (0.5 + 0.5 * np.sin(2 * np.pi * tt / 8)) * np.minimum(tt / 1.5, 1) * np.clip((TOTAL - tt) / 1.5, 0, 1)
mix += pad * 0.03

for i, s in enumerate(cfg["scenes"]):
    for k, wt in enumerate(s["wtimes"]):
        pass  # sin tic por palabra (feedback 6 nov)
    if not SFX_FULL: continue
    place(pop(), s["hero_t"], 0.35)
    place(pop(), s["start"] + 0.2, 0.18)
    if i > 0:
        prev = cfg["scenes"][i - 1]
        place(whoosh(0.7), s["start"] - 0.5, 0.22)

def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
write_wav(os.path.join(ROOT, "assets/audio/voice.wav"), vo * 0.95)
write_wav(os.path.join(ROOT, "assets/audio/fx.wav"), mix)
if SFX_MIN:  # from here on (templates), these accents are silent
    _sil = lambda *a, **k: np.zeros(1)
    pop = tick = whoosh = glitch = kick = _sil

if BASE:
    build_base(); sys.exit(0)
if DARK:
    build_dark(); sys.exit(0)

# ---------------------------------------------------------------- HTML builders
R = random.Random(11)
JS = []  # timeline lines
def js(line): JS.append(line)
e = html.escape

def headline(s, sid):
    spans = []
    for k, w in enumerate(s["words"]):
        cls = "w hero" if k in s["hero_idx"] else "w"
        spans.append(f'<span id="{sid}-w{k}" class="{cls}">{e(w)}</span>')
    return f'<h1 id="{sid}-hl" class="hl">{" ".join(spans)}</h1>'

def anim_headline(s, sid):
    """Bottom captions: word by word in sync with the voice; the hero word lands in the accent with a pop."""
    st = s["start"]
    for k, wt in enumerate(s["wtimes"]):
        if k in s["hero_idx"]:
            continue
        if wt == 0.0:
            js(f'tl.set("#{sid}-w{k}",{{opacity:1}},0);'); continue
        js(f'tl.fromTo("#{sid}-w{k}",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:0.14,ease:"power4.out"}},{wt});')
    ht = s["hero_t"]
    for n, k in enumerate(s["hero_idx"]):
        js(f'tl.fromTo("#{sid}-w{k}",{{opacity:0,scale:1.45,filter:"blur(10px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.3,ease:"back.out(2.2)"}},{ht + 0.06 * n:.3f});')
    end = st + s["dur"]
    js(f'tl.to("#{sid}-hl",{{opacity:0,filter:"blur(8px)",duration:0.16,ease:"power2.in"}},{end - 0.17});')

def card_in(sid, at):
    js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:60,scale:0.94,filter:"blur(12px)"}},{{opacity:1,y:0,scale:1,filter:"blur(0px)",duration:0.5,ease:"expo.out"}},{at});')
def card_out(s, sid):
    pass  # one take: a card stays where it lives; the camera leaves it
def counter(sel, a, b, at, dur, fmt="v"):
    js(f'(function(){{const o={{v:{a}}};tl.to(o,{{v:{b},duration:{dur},ease:"power2.out",onUpdate:()=>{{document.querySelector("{sel}").textContent=Math.round(o.v)}}}},{at});}})();')

ICON_PIN = '<svg viewBox="0 0 24 24" width="30" height="30"><path fill="currentColor" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z"/></svg>'
ICON_SEARCH = '<svg viewBox="0 0 24 24" width="34" height="34"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CURSOR = '<svg viewBox="0 0 24 24" width="64" height="64"><path d="M4 2l15 11-6.5 1.2 3.8 7.3-2.7 1.4-3.8-7.4L5 20z" fill="#111" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>'

def card_maps(s, sid):
    d = s["data"]; st = s["start"]
    q = "".join(f'<span id="{sid}-q{k}" class="ch">{e(c)}</span>' for k, c in enumerate(d["query"]))
    rows = ""
    for k, name in enumerate(d["results"]):
        rows += f'''<div id="{sid}-r{k}" class="row"><span class="badge" style="background:{B["accent"]}">{"ABC"[k]}</span>
        <div class="grow"><b>{e(name)}</b><small>★ {4.9 - k * 0.2:.1f} · Abierto</small></div><span class="chip good">Top {k + 1}</span></div>'''
    rows += f'''<div id="{sid}-you" class="row you"><span class="badge ghost">?</span>
      <div class="grow"><b>{e(d["you"])}</b><small>No aparece en el mapa</small></div><span class="chip bad">✕ Fuera</span></div>'''
    pins = "".join(f'<span id="{sid}-pin{k}" class="pin" style="left:{[180, 470, 690][k]}px;top:{[30, 70, 10][k]}px;color:{B["accent"]}">{ICON_PIN}</span>' for k in range(3))
    html_ = f'''<div id="{sid}-card" class="card lightcard">
      <div class="search">{ICON_SEARCH}<div class="q">{q}<span id="{sid}-caret" class="caret"></span></div></div>
      <div class="map"><svg width="100%" height="100%" viewBox="0 0 860 150" preserveAspectRatio="none"><path d="M0 100 C200 80 300 130 520 90 S760 40 860 60" stroke="#dfe2e2" stroke-width="22" fill="none"/><path d="M300 0 L360 150 M640 0 L600 150" stroke="#e6e8e8" stroke-width="14"/></svg>{pins}</div>
      {rows}</div>'''
    js(f'tl.set("#{sid}-card",{{opacity:1}},0);') if st == 0 else card_in(sid, st + 0.08)
    for k in range(len(d["query"])):
        js(f'tl.fromTo("#{sid}-q{k}",{{opacity:0}},{{opacity:1,duration:0.01}},{st + 0.25 + k * 0.028:.3f});')
    t0 = st + 0.3 + len(d["query"]) * 0.028
    for k in range(3):
        js(f'tl.fromTo("#{sid}-pin{k}",{{opacity:0,y:-30,scale:0.6}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(2)"}},{t0 + k * 0.07:.3f});')
        js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,x:-40,filter:"blur(6px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.35,ease:"expo.out"}},{t0 + 0.1 + k * 0.07:.3f});')
    ty = s["hero_end"] + 0.05
    js(f'tl.fromTo("#{sid}-you",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.35,ease:"expo.out"}},{ty:.3f});')
    js(f'tl.fromTo("#{sid}-you",{{x:0}},{{keyframes:[{{x:-14,duration:0.05}},{{x:12,duration:0.05}},{{x:-8,duration:0.05}},{{x:0,duration:0.05}}]}},{ty + 0.35:.3f});')
    card_out(s, sid)
    return html_

def card_ranking(s, sid):
    d = s["data"]; st = s["start"]
    names = ["Fontanería Ruiz", "Aguas Express", "Tubos Martín"]
    rows = "".join(f'''<div id="{sid}-r{k}" class="row dk"><span class="pos good">{k + 1}</span><div class="grow"><b>{names[k]}</b>
      <div class="bar"><i id="{sid}-b{k}" style="width:{[92, 80, 71][k]}%;background:{B["good"]}"></i></div></div><span class="mono">{[312, 204, 166][k]} clics/mes</span></div>''' for k in range(3))
    html_ = f'''<div id="{sid}-card" class="card darkcard">
      <div class="hdr"><span class="mono">POSICIÓN EN MAPS · RADIO 3 KM</span><span class="chip live">● LIVE</span></div>
      {rows}<div class="dots">· · ·</div>
      <div id="{sid}-you" class="row dk youdk"><span class="pos bad">#<span id="{sid}-n">1</span></span><div class="grow"><b>Tu negocio</b>
      <div class="bar"><i id="{sid}-by" style="width:6%;background:{B["bad"]}"></i></div></div><span class="mono">4 clics/mes</span></div></div>'''
    card_in(sid, st + 0.05)
    for k in range(3):
        js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,ease:"expo.out"}},{st + 0.2 + k * 0.07:.3f});')
        js(f'tl.fromTo("#{sid}-b{k}",{{scaleX:0}},{{scaleX:1,duration:0.6,ease:"expo.out"}},{st + 0.3 + k * 0.07:.3f});')
    ty = s["hero_end"]
    js(f'tl.fromTo("#{sid}-you",{{opacity:0,y:120}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{ty:.3f});')
    counter(f"#{sid}-n", 1, d["rank"], ty, 0.7)
    card_out(s, sid)
    return html_

def card_score(s, sid):
    d = s["data"]; st = s["start"]
    R_ = 260; L = math.pi * R_
    html_ = f'''<div id="{sid}-card" class="card darkcard">
      <div class="hdr"><span class="brandchip"><span class="logo sm">brc</span>BRC Local · Diagnóstico</span><span class="chip live">ANALIZANDO</span></div>
      <div class="gauge"><svg width="620" height="330" viewBox="0 0 620 330">
        <path d="M50 300 A260 260 0 0 1 570 300" stroke="#ffffff14" stroke-width="34" fill="none" stroke-linecap="round"/>
        <path id="{sid}-arc" d="M50 300 A260 260 0 0 1 570 300" stroke="{B["accent"]}" stroke-width="34" fill="none" stroke-linecap="round" stroke-dasharray="{L:.1f}" stroke-dashoffset="{L:.1f}"/>
        </svg>
        <div class="gnum"><span id="{sid}-n">0</span><small>/100</small></div></div>
      <div class="lbl"><span class="mono">VISIBILIDAD LOCAL</span><span id="{sid}-verdict" class="chip bad">Mejorable</span></div>
      <div class="minis">{"".join(f'<div id="{sid}-m{k}" class="mini"><span class="mono">{a}</span><b>{b}</b></div>' for k, (a, b) in enumerate([("RESEÑAS", "12"), ("FOTOS", "3"), ("WEB", "—")]))}</div></div>'''
    card_in(sid, st + 0.05)
    at = s["hero_end"] - 0.1
    frac = d["score"] / 100
    js(f'tl.fromTo("#{sid}-arc",{{strokeDashoffset:{L:.1f}}},{{strokeDashoffset:{L * (1 - frac):.1f},duration:1.1,ease:"power3.out"}},{at:.3f});')
    counter(f"#{sid}-n", 0, d["score"], at, 1.1)
    js(f'tl.fromTo("#{sid}-verdict",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{at + 1.0:.3f});')
    for k in range(3):
        js(f'tl.fromTo("#{sid}-m{k}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{at + 0.3 + k * 0.07:.3f});')
    card_out(s, sid)
    return html_

def card_checklist(s, sid):
    d = s["data"]; st = s["start"]
    rows = ""
    for k, (a, b) in enumerate(d["items"]):
        done = k == 3
        rows += f'''<div id="{sid}-r{k}" class="row"><span class="ibox">{k + 1:02d}</span><div class="grow"><b>{e(a)}</b><small>{e(b)}</small></div>
          <span class="chipwrap"><span id="{sid}-bad{k}" class="chip bad">{"OK" if done else "Arreglar"}</span><span id="{sid}-ok{k}" class="chip good abs">{CHECK} Hecho</span></span></div>'''
    html_ = f'''<div id="{sid}-card" class="card lightcard">
      <div class="hdr lt"><span class="mono">PLAN DE ACCIÓN · POR IMPACTO</span><span id="{sid}-pill" class="scorepill"><span id="{sid}-n">{d["from"]}</span>/100</span></div>{rows}</div>'''
    card_in(sid, st + 0.05)
    for k in range(4):
        js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,x:50}},{{opacity:1,x:0,duration:0.35,ease:"expo.out"}},{st + 0.18 + k * 0.06:.3f});')
        js(f'tl.set("#{sid}-ok{k}",{{opacity:0}},{st:.3f});')
    t0 = s["hero_end"] + 0.05
    for k in range(4):
        tk = t0 + k * 0.22
        js(f'tl.to("#{sid}-bad{k}",{{opacity:0,scale:0.7,duration:0.12}},{tk:.3f});')
        js(f'tl.fromTo("#{sid}-ok{k}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.2)"}},{tk:.3f});')
    counter(f"#{sid}-n", d["from"], d["to"], t0, 0.95)
    js(f'tl.to("#{sid}-pill",{{backgroundColor:"{B["good"]}",color:"#fff",duration:0.25}},{t0 + 0.8:.3f});')
    card_out(s, sid)
    return html_

def card_follow(s, sid):
    d = s["data"]; st = s["start"]
    html_ = f'''<div id="{sid}-card" class="card plain">
      <div id="{sid}-logo" class="logo big">brc</div>
      <div id="{sid}-name" class="bname">{e(d["name"])}</div><div class="mono site">{e(d["site"])}</div>
      <div id="{sid}-comment" class="comment"><span class="av"></span><div><b>{e(d.get("commenter", "tu_negocio"))}</b><p>{e(d.get("keyword", "MAPS"))}</p></div></div>
      <div id="{sid}-prof" class="prof"><span class="logo av2">brc</span><div class="grow"><b>{e(cfg["handle"].lstrip("@"))}</b><small>{e(d.get("tagline", "Webs · SEO local · IA"))}</small></div>
        <span class="btnwrap"><span id="{sid}-btn" class="btn">Seguir</span><span id="{sid}-btn2" class="btn on">Siguiendo</span></span></div>
      <span id="{sid}-cur" class="cursor">{CURSOR}</span></div>'''
    js(f'tl.fromTo("#{sid}-logo",{{opacity:0,scale:0.4,rotation:-12,filter:"blur(12px)"}},{{opacity:1,scale:1,rotation:0,filter:"blur(0px)",duration:0.55,ease:"back.out(1.8)"}},{st + 0.05:.3f});')
    js(f'tl.fromTo(["#{sid}-name",".site"],{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.35,ease:"expo.out",stagger:0.06}},{st + 0.2:.3f});')
    js(f'tl.set("#{sid}-card",{{opacity:1}},{st:.3f});')
    ht = s["hero_end"]
    js(f'tl.fromTo("#{sid}-comment",{{opacity:0,y:30,scale:0.9}},{{opacity:1,y:0,scale:1,duration:0.4,ease:"back.out(1.7)"}},{s["hero_t"]:.3f});')
    js(f'tl.fromTo("#{sid}-prof",{{opacity:0,y:50}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{ht + 0.2:.3f});')
    tc = st + s["dur"] - 1.6
    js(f'tl.fromTo("#{sid}-cur",{{opacity:0,x:260,y:260}},{{opacity:1,x:0,y:0,duration:0.6,ease:"power3.out"}},{tc - 0.6:.3f});')
    js(f'tl.to("#{sid}-cur",{{scale:0.85,duration:0.08,yoyo:true,repeat:1}},{tc:.3f});')
    js(f'tl.set("#{sid}-btn2",{{opacity:0}},{st:.3f});')
    js(f'tl.to("#{sid}-btn",{{opacity:0,duration:0.1}},{tc + 0.1:.3f});')
    js(f'tl.fromTo("#{sid}-btn2",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{tc + 0.1:.3f});')
    return html_

CARDS = {"maps-search": card_maps, "ranking": card_ranking, "score": card_score, "checklist": card_checklist, "follow": card_follow}
CARDS.update(CARDS_EXTRA)

# ---------------------------------------------------------------- one take
# Every card lives on one big world. A camera rides a thread that grows from each card to the next,
# so nothing is replaced: each beat comes out of the one before (no cuts, no wipes).
CARD_TOP = 230                       # card top inside its stop, in screen px
CARD_H = {"maps-search": 760, "ranking": 640, "score": 720, "checklist": 600, "follow": 760}
CARD_H.update(CARD_H_EXTRA)
STEP_Y = 1500
XS = [0, 430, -40, 470, 30, 400, -60, 450]
MOVE = 0.78                          # camera travel per boundary (s)
stops = [(XS[i % len(XS)], i * STEP_Y) for i in range(len(cfg["scenes"]))]
bgcol = lambda th: B["dark"] if th == "dark" else B["light"]

stops_html, caps_html, threads = [], [], []
for i, s in enumerate(cfg["scenes"]):
    sid = f"s{i}"
    X, Y = stops[i]
    stops_html.append(f'<div id="{sid}" class="stop {s["theme"]}" style="left:{X}px;top:{Y}px">{CARDS[s["card"]](s, sid)}</div>')
    caps_html.append(f'<div id="{sid}-cap" class="clip cap {s["theme"]}" data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="{2 + i % 2}">{headline(s, sid)}</div>')
    anim_headline(s, sid)
    if i == 0:
        continue
    # thread from the bottom of the previous card to the top of this one
    pX, pY = stops[i - 1]
    x0, y0 = pX + 540, pY + CARD_TOP + CARD_H[cfg["scenes"][i - 1]["card"]] + 10
    x1, y1 = X + 540, Y + CARD_TOP - 24
    c0, c1 = (x0, y0 + (y1 - y0) * 0.55), (x1, y1 - (y1 - y0) * 0.55)
    threads.append(f'<path id="th{i}" d="M{x0} {y0} C{c0[0]} {c0[1]} {c1[0]} {c1[1]} {x1} {y1}" pathLength="1" class="thread"/>')
    threads.append(f'<circle id="dot{i}" r="14" class="tdot" cx="0" cy="0"/>')
    t0 = s["start"] - MOVE * 0.62
    js(f'tl.fromTo("#th{i}",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:{MOVE},ease:"power2.inOut"}},{t0:.3f});')
    pts = []
    for n in range(13):
        u = n / 12
        bx = (1-u)**3*x0 + 3*(1-u)**2*u*c0[0] + 3*(1-u)*u**2*c1[0] + u**3*x1
        by = (1-u)**3*y0 + 3*(1-u)**2*u*c0[1] + 3*(1-u)*u**2*c1[1] + u**3*y1
        pts.append(f'{{x:{bx:.1f},y:{by:.1f},duration:{MOVE/12:.4f}}}')
    js(f'tl.set("#dot{i}",{{x:{x0},y:{y0},opacity:0}},{t0 - 0.01:.3f});tl.to("#dot{i}",{{opacity:1,duration:0.08}},{t0:.3f});')
    js(f'tl.to("#dot{i}",{{keyframes:[{",".join(pts)}],ease:"power2.inOut"}},{t0:.3f});')
    js(f'tl.to("#dot{i}",{{opacity:0,scale:2.4,duration:0.25,ease:"power2.out"}},{t0 + MOVE:.3f});')
    # camera: travel + a slight pull-back mid move
    js(f'tl.to("#world",{{x:{-X},y:{-Y},duration:{MOVE},ease:"power3.inOut"}},{t0:.3f});')
    js(f'tl.to("#cam",{{keyframes:[{{scale:0.86,duration:{MOVE/2:.3f},ease:"power2.out"}},{{scale:1,duration:{MOVE/2:.3f},ease:"power2.in"}}]}},{t0:.3f});')
    if cfg["scenes"][i - 1]["theme"] != s["theme"]:
        js(f'tl.to("#bg",{{backgroundColor:"{bgcol(s["theme"])}",duration:{MOVE},ease:"power2.inOut"}},{t0:.3f});')
        js(f'tl.to("#glow",{{opacity:{1 if s["theme"] == "dark" else 0},duration:{MOVE},ease:"power2.inOut"}},{t0:.3f});')
first = cfg["scenes"][0]["theme"]
js(f'tl.set("#world",{{x:{-stops[0][0]},y:{-stops[0][1]}}},0);')
WORLD_H = stops[-1][1] + H + 400

page = f'''<!doctype html>
<html lang="es" data-resolution="portrait">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;}}
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans-ext.woff2") format("woff2");unicode-range:U+0100-02AF,U+1E00-1EFF;}}
@font-face{{font-family:"BRC Mono";src:url("assets/fonts/jbmono.woff2") format("woff2");}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter500.woff2") format("woff2");font-weight:500;}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
:root{{--accent:{B["accent"]};--good:{B["good"]};--bad:{B["bad"]};--dark:{B["dark"]};--light:{B["light"]};}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--dark)}}
#root{{position:relative;width:100%;height:100%;font-family:"BRC Inter",sans-serif;}}
#bg{{position:absolute;inset:0;background:{bgcol(first)}}}
#glow{{position:absolute;inset:0;opacity:{1 if first == "dark" else 0};background:radial-gradient(1100px 760px at 50% 112%, color-mix(in srgb,var(--accent) 34%,transparent),transparent 70%),radial-gradient(900px 500px at 50% -10%, #ffffff0d,transparent 70%)}}
#cam{{position:absolute;inset:0;transform-origin:540px 760px}}
#world{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
.dotgrid{{position:absolute;left:-1600px;top:-1200px;width:4300px;height:{WORLD_H + 2400}px;background-image:radial-gradient(circle, #8a8f96 2.2px, transparent 2.6px);background-size:64px 64px;opacity:.16}}
.stop{{position:absolute;width:{W}px;height:{H}px}}
.stop.dark{{color:#fff}} .stop.light{{color:#141518}}
#threads{{position:absolute;left:0;top:0;overflow:visible}}
.thread{{fill:none;stroke:var(--accent);stroke-width:6;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:1;opacity:.85}}
.tdot{{fill:var(--accent);opacity:0}}
.cap{{position:absolute;inset:0}}
.cap.dark{{color:#fff}} .cap.light{{color:#141518}}
.hl{{position:absolute;left:70px;right:70px;top:1150px;text-align:center;font-family:"Cal Sans";font-weight:400;font-size:76px;line-height:1.04;letter-spacing:-0.03em;}}
.w{{display:inline-block;opacity:0;margin:0 0.035em}}
.w.hero{{color:var(--accent)}}
.card{{position:absolute;left:80px;right:80px;top:{CARD_TOP}px;border-radius:40px;padding:36px;opacity:0}}
.lightcard{{background:#fff;box-shadow:0 30px 80px #0000001f,0 0 0 2px #00000008}}
.darkcard{{background:#26272cee;box-shadow:0 30px 80px #00000066,inset 0 0 0 2px #ffffff12;color:#fff}}
.card.plain{{background:none;text-align:center;top:{CARD_TOP - 30}px}}
.mono{{font-family:"BRC Mono";font-size:28px;letter-spacing:.05em;opacity:.6}}
.hdr{{display:flex;justify-content:space-between;align-items:center;margin-bottom:26px}}
.chip{{display:inline-flex;align-items:center;gap:6px;font:700 28px "BRC Inter";padding:10px 20px;border-radius:999px}}
.chip.good{{background:color-mix(in srgb,var(--good) 16%,transparent);color:var(--good)}}
.chip.bad{{background:color-mix(in srgb,var(--bad) 16%,transparent);color:var(--bad)}}
.chip.live{{background:color-mix(in srgb,var(--accent) 22%,transparent);color:color-mix(in srgb,var(--accent) 60%,#fff);font-family:"BRC Mono";font-size:26px}}
.row{{display:flex;align-items:center;gap:22px;padding:20px 18px;border-radius:24px;margin-top:12px;background:#f4f5f5}}
.row b{{display:block;font:700 34px "BRC Inter";letter-spacing:-.01em}}
.row small{{display:block;font:500 28px "BRC Inter";opacity:.55;margin-top:4px}}
.row.dk{{background:#ffffff0a}}
.row.you{{background:color-mix(in srgb,var(--bad) 8%,#fff);box-shadow:inset 0 0 0 2px color-mix(in srgb,var(--bad) 35%,transparent)}}
.row.youdk{{box-shadow:inset 0 0 0 2px color-mix(in srgb,var(--bad) 55%,transparent);background:color-mix(in srgb,var(--bad) 10%,transparent)}}
.grow{{flex:1;min-width:0}}
.badge{{width:56px;height:56px;border-radius:18px;display:grid;place-items:center;color:#fff;font:700 28px "BRC Inter"}}
.badge.ghost{{background:#d9dcdc;color:#777}}
.search{{display:flex;align-items:center;gap:18px;height:96px;padding:0 30px;border-radius:999px;background:#f1f2f2;color:#555;font:500 36px "BRC Inter"}}
.q{{display:flex;align-items:center;color:#111}} .ch{{opacity:0;white-space:pre}}
.caret{{width:3px;height:40px;background:var(--accent);margin-left:4px}}
.map{{position:relative;height:150px;margin:22px 0 8px;border-radius:26px;background:#f6f7f7;overflow:hidden}}
.pin{{position:absolute;opacity:0}} .pin svg{{width:54px;height:54px}}
.pos{{width:78px;height:78px;border-radius:22px;display:grid;place-items:center;font:400 40px "Cal Sans"}}
.pos.good{{background:color-mix(in srgb,var(--good) 20%,transparent);color:var(--good)}}
.pos.bad{{background:color-mix(in srgb,var(--bad) 22%,transparent);color:var(--bad);width:140px;white-space:nowrap;display:flex;justify-content:center;align-items:center}}
.bar{{height:12px;border-radius:99px;background:#ffffff10;margin-top:12px;overflow:hidden}}
.bar i{{display:block;height:100%;border-radius:99px;transform-origin:left}}
.dots{{text-align:center;font:700 40px "BRC Inter";opacity:.35;margin:8px 0 -4px}}
.brandchip{{display:flex;align-items:center;gap:14px;font:700 28px "BRC Inter"}}
.logo{{display:grid;place-items:center;background:#141518;color:#fff;font-family:"Cal Sans";letter-spacing:-.04em;box-shadow:inset 0 0 0 2px #ffffff22}}
.logo.sm{{width:52px;height:52px;border-radius:15px;font-size:24px;background:var(--accent)}}
.logo.big{{width:210px;height:210px;border-radius:58px;font-size:92px;margin:0 auto;opacity:0}}
.logo.av2{{width:96px;height:96px;border-radius:50%;font-size:38px}}
.gauge{{position:relative;width:620px;height:380px;margin:0 auto}}
.gnum{{position:absolute;left:0;right:0;top:165px;text-align:center;font:400 130px "Cal Sans";letter-spacing:-.04em}}
.gnum small{{font-size:44px;opacity:.45;margin-left:6px}}
.lbl{{display:flex;justify-content:space-between;align-items:center;margin-top:-6px}}
.minis{{display:flex;gap:16px;margin-top:24px}}
.mini{{flex:1;background:#ffffff0a;border-radius:22px;padding:20px 22px}} .mini b{{display:block;font:400 54px "Cal Sans";margin-top:6px}}
.hdr.lt .mono{{color:#141518}}
.scorepill{{font:400 40px "Cal Sans";padding:10px 22px;border-radius:999px;background:color-mix(in srgb,var(--bad) 14%,#fff);color:var(--bad)}}
.ibox{{width:64px;height:64px;border-radius:18px;background:#141518;color:#fff;display:grid;place-items:center;font:500 28px "BRC Mono"}}
.chipwrap{{position:relative;display:inline-grid}} .chipwrap>*{{grid-area:1/1;justify-self:end}}
.bname{{font:400 84px "Cal Sans";letter-spacing:-.03em;margin-top:26px;opacity:0}}
.site{{margin-top:6px;opacity:0;color:#141518}}
.comment{{display:flex;gap:20px;align-items:center;text-align:left;margin:46px auto 0;width:620px;padding:22px 28px;border-radius:30px;background:#fff;box-shadow:0 20px 60px #0000001a;opacity:0}}
.comment .av{{width:72px;height:72px;border-radius:50%;background:linear-gradient(135deg,#ffb36b,#ff6a8a)}}
.comment b{{font:700 28px "BRC Inter";opacity:.6}} .comment p{{font:400 60px "Cal Sans";color:var(--accent);letter-spacing:-.02em}}
.prof{{display:flex;align-items:center;gap:22px;text-align:left;margin:26px auto 0;width:840px;padding:26px;border-radius:34px;background:#fff;box-shadow:0 20px 60px #0000001a;opacity:0}}
.prof b{{font:700 36px "BRC Inter"}} .prof small{{display:block;font:500 28px "BRC Inter";opacity:.55}}
.btnwrap{{display:inline-grid}} .btnwrap>*{{grid-area:1/1}}
.btn{{font:700 30px "BRC Inter";padding:20px 38px;border-radius:20px;background:var(--accent);color:#fff;text-align:center}}
.btn.on{{background:#eceeee;color:#141518}}
.cursor{{position:absolute;left:780px;top:880px;opacity:0}}
{CSS_EXTRA}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="stage" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg"></div><div id="glow"></div>
  <div id="cam"><div id="world"><div class="dotgrid"></div>
    <svg id="threads" width="1" height="1">{"".join(threads)}</svg>
    {"".join(stops_html)}
  </div></div>
</div>
{"".join(caps_html)}
<audio id="voice" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="0.9"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body></html>'''
open(os.path.join(ROOT, "index.html"), "w").write(page)
json.dump({"total": TOTAL, "scenes": [{k: s[k] for k in ("start", "dur", "hero_t")} for s in cfg["scenes"]]}, open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
print("built", TOTAL, "s")
