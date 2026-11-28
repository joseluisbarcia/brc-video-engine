#!/usr/bin/env python3
"""Dub an existing BRC video: new BRC voice (ElevenLabs) fitted sentence by sentence to the original
timing (burned-in subtitles stay in sync), plus light motion: frame-0 hook badge, zoom punches,
pops/whooshes and the BRC follow CTA (optionally covering the last burned-in subtitle).

Usage: python3 dub.py scripts/<dub>.json   (then: npx hyperframes render -o out.mp4)
JSON: {"type":"dub","source":"assets/clips/src/x.mp4","sentences":[{"at":0,"end":3.1,"tts":"..."}],
       "hook":{...},"zooms":[t],"pops":[t],"whooshes":[t],"cta":{...},"cover_subs":{...}}
"""
import json, sys, os, wave, subprocess, hashlib, html
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, SR = 1080, 1920, 24000
cfg = json.load(open(sys.argv[1]))
for k, v in json.load(open(os.path.join(ROOT, "..", "config.json"))).items():
    cfg.setdefault(k, v)
KEY = os.environ.get("ELEVENLABS_API_KEY")
VOICE = cfg.get("elevenlabs_voice_id") or os.environ.get("ELEVENLABS_VOICE_ID")
USE_EL = bool(KEY and VOICE) and not os.environ.get("DRAFT_VOICE")
esc = html.escape
ACC = cfg.get("accent", "#7C5CFF")

def probe_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def tts(text, out):
    if not os.path.exists(out):
        if USE_EL:
            import urllib.request, base64
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=pcm_24000",
                data=json.dumps({"text": text, "model_id": cfg.get("elevenlabs_model", "eleven_multilingual_v2"),
                                 "voice_settings": {"stability": 0.30, "similarity_boost": 0.80, "style": 0.60, "use_speaker_boost": True, **cfg.get("voice_settings", {})}}).encode(),
                headers={**({} if KEY == "proxy" else {"xi-api-key": KEY}), "Content-Type": "application/json"})
            res = json.loads(urllib.request.urlopen(req, timeout=120).read())
            with wave.open(out, "w") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(base64.b64decode(res["audio_base64"]))
        else:
            subprocess.run(["npx", "--yes", "hyperframes@0.9.10", "tts", text, "--voice", cfg.get("voice", "ef_dora"),
                            "--speed", "1.1", "-o", out], cwd=ROOT, check=True, capture_output=True)
    with wave.open(out) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        sr = w.getframerate()
    if sr != SR:
        x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr)), np.arange(len(x)), x)
    idx = np.where(np.abs(x) > 0.01)[0]
    return x[max(0, idx[0] - 120): idx[-1] + 400] if len(idx) else x

def atempo(x, r):
    """Time-stretch keeping pitch (ffmpeg atempo); r > 1 = faster."""
    if abs(r - 1) < 0.02: return x
    a, b = "/tmp/_dub_in.wav", "/tmp/_dub_out.wav"
    with wave.open(a, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-filter:a", f"atempo={r:.4f}", "-ar", str(SR), b], check=True)
    with wave.open(b) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

SRC = cfg["source"]; TOTAL = round(probe_dur(os.path.join(ROOT, SRC)), 3)
os.makedirs(os.path.join(ROOT, "assets/audio/cache"), exist_ok=True)
vo = np.zeros(int((TOTAL + 1) * SR))
report = []
for s in cfg["sentences"]:
    h = hashlib.sha1((s["tts"] + ("el:" + str(VOICE) if USE_EL else "kokoro")).encode()).hexdigest()[:12]
    x = tts(s["tts"], os.path.join(ROOT, f"assets/audio/cache/{h}.wav"))
    slot = s["end"] - s["at"]; d = len(x) / SR
    r = min(cfg.get("max_speedup", 1.3), max(cfg.get("max_slowdown", 0.85), d / slot)) if slot > 0 else 1
    x = atempo(x, r)
    a = int(s["at"] * SR); vo[a:a + len(x)] += x[:len(vo) - a]
    report.append({"at": s["at"], "slot": round(slot, 2), "tts": round(d, 2), "tempo": round(r, 3), "fit": round(len(x) / SR, 2)})

# ---------------------------------------------------------------- SFX (procedural, deterministic)
rng = np.random.default_rng(7)
fx = np.zeros_like(vo)
def place(sig, at, g):
    a = int(at * SR); b = min(len(fx), a + len(sig)); fx[a:b] += sig[:b - a] * g
def env(n, at=0.002, dc=0.05):
    t = np.arange(n) / SR; return np.minimum(t / at, 1) * np.exp(-t / dc)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 700 * np.exp(-t * 18) + 180
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04)
def whoosh(d=0.7):
    n = int(d * SR); no = rng.standard_normal(n); k = np.linspace(0, 1, n)
    return (no * 0.25 + np.convolve(no, np.ones(24) / 24, mode="same")) * np.sin(np.pi * k) ** 2 * 0.6
def kick():
    n = int(0.3 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (52 + 90 * np.exp(-t * 30)) * t) * env(n, 0.001, 0.12)
for t in cfg.get("pops", []): place(pop(), t, 0.32)
for t in cfg.get("whooshes", []): place(whoosh(), t - 0.15, 0.16)
for t in cfg.get("zooms", []): place(kick(), t, 0.22)

def write_wav(p, x):
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
write_wav(os.path.join(ROOT, "assets/audio/voice.wav"), vo * 0.95)
write_wav(os.path.join(ROOT, "assets/audio/fx.wav"), fx)

# ---------------------------------------------------------------- composition
sys.path.insert(0, ROOT)
from mascot import static_svg
JS = []
def js(l): JS.append(l)
CURSOR = '<svg viewBox="0 0 24 24" width="64" height="64"><path d="M4 2l15 11-6.5 1.2 3.8 7.3-2.7 1.4-3.8-7.4L5 20z" fill="#111" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>'

for t in cfg.get("zooms", []):  # quick punch-in on the whole picture
    js(f'tl.to("#cam",{{scale:1.045,duration:0.16,ease:"power2.out"}},{t:.3f});')
    js(f'tl.to("#cam",{{scale:1,duration:0.7,ease:"power2.inOut"}},{t + 0.16:.3f});')

hk = cfg.get("hook")
hook_html = ""
if hk:  # visible from frame 0, then folds away
    hook_html = f'''<div id="hook" style="top:{hk.get("top", 1270)}px"><span class="hk1">{esc(hk["big"])}</span><span class="hk2">{esc(hk.get("small", ""))}</span></div>'''
    js('tl.fromTo("#hook",{opacity:1,scale:1.12,rotation:-6},{opacity:1,scale:1,rotation:-4,duration:0.45,ease:"back.out(2.2)"},0);')
    js(f'tl.to("#hook",{{opacity:0,y:-40,scale:0.8,duration:0.35,ease:"power2.in"}},{hk.get("out", 2.8):.3f});')

cv = cfg.get("cover_subs")
cover_html = ""
if cv:  # hide the burned-in subtitle from `at` and show our own line
    words = cv["text"].split(); kw = set(cv.get("bold", []))
    spans = "".join(f'<span id="cw{k}" class="cw{" b" if w.strip(".,:!") in kw else ""}">{esc(w)}</span>' for k, w in enumerate(words))
    cover_html = f'<div id="cover" style="top:{cv.get("top", 240)}px;height:{cv.get("h", 190)}px;background:{cv.get("bg", "#EEEFF1")}"><p>{spans}</p></div>'
    js(f'tl.fromTo("#cover",{{opacity:0}},{{opacity:1,duration:0.15}},{cv["at"]:.3f});')
    times = cv.get("word_times") or [cv.get("words_from", cv["at"]) + cv.get("step", 0.25) * k for k in range(len(words))]
    for k, t in enumerate(times):
        js(f'tl.fromTo("#cw{k}",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.18,ease:"power2.out"}},{t:.3f});')

ct = cfg.get("cta")
cta_html = ""
if ct:
    a = ct["at"]; kw = ct["keyword"]; tc = ct.get("click", a + 0.9)
    chars = "".join(f'<span id="ck{k}" class="ch">{esc(c)}</span>' for k, c in enumerate(kw))
    cta_html = f'''<div id="cta"><div class="ctah"><b class="f1">SÍGUEME</b><span class="f2">y comenta <b>{esc(kw)}</b></span></div>
      <div class="prof"><span class="logo">brc</span><div class="grow"><b>{esc(cfg["handle"])}</b><small>IA para negocios</small></div>
        <span class="bw"><span id="b1" class="btn">Seguir</span><span id="b2" class="btn on">Siguiendo ✓</span></span></div>
      <div id="cm" class="cm"><span class="av"></span><div><b>tu_negocio</b><p>{chars}</p></div></div>
      <span id="ccur" class="cur">{CURSOR}</span></div>
    <div id="robot">{static_svg("saludo", ACC)}</div>'''
    js(f'tl.fromTo("#cta",{{opacity:0,y:120}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{a:.3f});')
    js(f'tl.fromTo("#robot",{{opacity:0,x:-260}},{{opacity:1,x:0,duration:0.55,ease:"back.out(1.6)"}},{a + 0.1:.3f});')
    js(f'tl.fromTo("#robot",{{rotation:0}},{{rotation:-6,duration:0.35,yoyo:true,repeat:5,ease:"sine.inOut"}},{a + 0.7:.3f});')
    js('tl.set("#b2",{opacity:0},0);')
    js(f'tl.fromTo("#ccur",{{opacity:0,x:200,y:200}},{{opacity:1,x:0,y:0,duration:0.45,ease:"power3.out"}},{tc - 0.45:.3f});')
    js(f'tl.to("#ccur",{{scale:0.85,duration:0.08,yoyo:true,repeat:1}},{tc:.3f});')
    js(f'tl.to("#b1",{{opacity:0,duration:0.1}},{tc + 0.05:.3f});')
    js(f'tl.fromTo("#b2",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{tc + 0.05:.3f});')
    js(f'tl.to("#ccur",{{opacity:0,duration:0.25}},{tc + 0.5:.3f});')
    tk = ct.get("type_at", tc + 0.6)
    js(f'tl.fromTo("#cm",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,ease:"back.out(1.8)"}},{tk - 0.3:.3f});')
    for k in range(len(kw)):
        js(f'tl.fromTo("#ck{k}",{{opacity:0}},{{opacity:1,duration:0.01}},{tk + 0.07 * k:.3f});')
    place(pop(), tc, 0.4)
    write_wav(os.path.join(ROOT, "assets/audio/fx.wav"), fx)

FONTS = "".join(f'@font-face{{font-family:"{f}";src:url("assets/fonts/{s}") format("woff2");{x}}}' for f, s, x in [
    ("Cal Sans", "calsans.woff2", ""), ("BRC Inter", "inter500.woff2", "font-weight:500;"), ("BRC Inter", "inter700.woff2", "font-weight:700;"),
    ("BRC Display", "anton.woff2", ""), ("BRC Display", "anton-ext.woff2", "unicode-range:U+0100-02AF;")])
doc = f'''<!doctype html>
<html lang="es" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>{FONTS}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#EEEFF1}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%}}
#src{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover}}
#ov{{position:absolute;inset:0;font-family:"BRC Inter";color:#141518}}
#hook{{position:absolute;left:110px;display:flex;flex-direction:column;align-items:flex-start;transform-origin:20% 50%}}
.hk1{{font:400 132px/0.95 "BRC Display";color:#fff;background:{ACC};padding:18px 34px 10px;border:6px solid #141518;border-radius:26px;box-shadow:10px 12px 0 #141518;letter-spacing:.01em}}
.hk2{{margin-top:22px;font:700 40px "BRC Inter";background:#141518;color:#fff;padding:12px 22px;border-radius:14px}}
#cover{{position:absolute;left:0;right:0;display:grid;place-items:center;opacity:0}}
#cover p{{font:500 50px/1.2 "BRC Inter";text-align:center;padding:0 110px}}
.cw{{display:inline-block;opacity:0;margin-right:.26em}} .cw.b{{font-weight:700;color:{ACC}}}
#cta{{position:absolute;left:390px;right:110px;top:{ct.get("top", 1000) if ct else 1000}px;opacity:0;background:#fff;border:4px solid #141518;border-radius:34px;box-shadow:10px 12px 0 #141518;padding:28px 28px}}
.ctah{{text-align:center}} .f1{{display:block;font:400 96px/1 "BRC Display";letter-spacing:.01em}}
.f2{{font:700 38px "BRC Inter"}} .f2 b{{color:{ACC}}}
.prof{{display:flex;align-items:center;gap:18px;margin-top:26px;background:#F4F0E8;border-radius:22px;padding:16px 18px}}
.logo{{width:62px;height:62px;flex:none;border-radius:22px;display:grid;place-items:center;background:{ACC};color:#fff;font:400 30px "Cal Sans";border:3px solid #141518}}
.grow{{flex:1;display:flex;flex-direction:column}} .grow b{{font-size:26px}} .grow small{{font-size:22px;opacity:.6}}
.bw{{position:relative;width:170px;height:62px;flex:none}} .btn{{position:absolute;inset:0;display:grid;place-items:center;border-radius:16px;font:700 26px "BRC Inter";background:{ACC};color:#fff}}
.btn.on{{background:#E9E6F7;color:#141518}}
.cm{{display:flex;gap:16px;align-items:center;margin-top:18px;opacity:0;font-size:32px}} .cm .av{{width:58px;height:58px;border-radius:50%;background:#FFB86B;border:3px solid #141518}}
.cm p{{font:700 40px "BRC Inter";color:{ACC}}} .ch{{opacity:0}}
.cur{{position:absolute;right:50px;top:250px;opacity:0}}
#robot{{position:absolute;left:60px;top:1220px;width:270px;height:549px;opacity:0;transform-origin:50% 100%}}
#robot svg{{width:100%;height:100%}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="{W}" data-height="{H}" style="position:relative;width:{W}px;height:{H}px">
<div id="cam"><video id="src" src="{esc(SRC)}" muted playsinline data-start="0" data-duration="{TOTAL:.3f}" data-track-index="1"></video></div>
<div id="ov">{cover_html}{hook_html}{cta_html}</div>
<audio id="voice" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="0.9"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.set({{}}, {{}}, {TOTAL:.3f});
{chr(10).join(JS)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''
open(os.path.join(ROOT, "index.html"), "w").write(doc)
json.dump({"total": TOTAL, "fit": report}, open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
print(f"built (dub) {TOTAL} s, {'ElevenLabs' if USE_EL else 'Kokoro draft'}")
for r in report: print(r)
