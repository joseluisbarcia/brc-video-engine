#!/usr/bin/env python3
"""Formato "film" (19-nov, Jose): un clip 3D a pantalla completa (Teardown u otro), sin robots, voz del locutor.

Estética limpia: fondo blanco roto del propio clip, texto carbón, palabra clave en serif itálica roja, latón de apoyo.
Cada línea dice qué tramo del clip se ve ("seg"); tramos seguidos iguales siguen el mismo vídeo (corte duro al cambiar).

Uso: python3 engine/film.py scripts/<guion>.json   (luego: cd engine && npx hyperframes render)
Guion: {"type": "film", "clips": {"open": "radial-open.mp4", ...}, "hook": {"text": "GUARDA ESTO", "sub": "..."},
        "lines": [{"text": "...", "seg": "open", "hero": "palabra",
                   "order": ["1","3",...], "photo": "img.jpg", "toy": true, "repo": {"name","stars","lic"},
                   "cta": "RADIAL"}], "keyword": "RADIAL"}
"""
import json, os, sys, wave, subprocess, hashlib, html, base64, re, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
W, H, SR = 1080, 1920, 24000
cfg = json.load(open(sys.argv[1]))
conf = json.load(open(os.path.join(ROOT, "..", "config.json")))
KEY = os.environ.get("ELEVENLABS_API_KEY")
USE_EL = bool(KEY) and not os.environ.get("DRAFT_VOICE")
VOICE = cfg.get("voice", "jO0J4JPBYECaqJV4pJud")          # locutor (19-nov)
SET = {"stability": 0.62, "similarity_boost": 0.80, "style": 0.12, "use_speaker_boost": True, "speed": 1.0}
PAPER, INK, RED, BRASS = "#EDEBE7", "#1C1D21", "#D7263D", "#B8862B"
CACHE = os.path.join(ROOT, "assets/audio/cache"); os.makedirs(CACHE, exist_ok=True)
e = html.escape


def read_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if sr != SR:
        x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr)), np.arange(len(x)), x)
    return x


def fix_es(t):
    return re.sub(r"\b([vV])ideo", lambda m: m.group(1) + "ídeo", t) if t else t


def tts(text, prev, nxt):
    text, prev, nxt = fix_es(text), fix_es(prev), fix_es(nxt)
    eng = ("el" + VOICE + json.dumps(SET, sort_keys=True)) if USE_EL else "koem_alex"
    h = hashlib.sha1((text + eng + "bueno").encode()).hexdigest()[:12]
    raw, out = f"{CACHE}/u{h}.raw.wav", f"{CACHE}/u{h}.wav"
    if not os.path.exists(out):
        if USE_EL:
            body = {"text": text, "model_id": conf.get("elevenlabs_model", "eleven_multilingual_v2"), "voice_settings": SET}
            if prev: body["previous_text"] = prev
            if nxt: body["next_text"] = nxt
            req = urllib.request.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=pcm_24000",
                data=json.dumps(body).encode(), headers={**({} if KEY == "proxy" else {"xi-api-key": KEY}), "Content-Type": "application/json"})
            res = json.loads(urllib.request.urlopen(req, timeout=120).read())
            json.dump(res.get("alignment") or {}, open(out[:-4] + ".json", "w"))
            with wave.open(raw, "w") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(base64.b64decode(res["audio_base64"]))
        else:
            subprocess.run(["npx", "--yes", "hyperframes@0.9.10", "tts", text, "--voice", "em_alex", "-o", raw],
                           cwd=ROOT, check=True, capture_output=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-ar", str(SR), "-ac", "1", out], check=True)
    al = json.load(open(out[:-4] + ".json")) if os.path.exists(out[:-4] + ".json") else None
    x = read_wav(out)
    if al and al.get("character_end_times_seconds"):
        x = breath_gate(x, al)
    return x, al


def breath_gate(x, al):
    cs, ts, te = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    keep = np.zeros(len(x)); ws = None; pe = 0
    for c, a, b in zip(cs + [" "], ts + [0], te + [0]):
        if not c.isspace() and ws is None: ws = a
        if c.isspace() and ws is not None:
            keep[max(0, int((ws - 0.035) * SR)): min(len(x), int((pe + 0.06) * SR))] = 1; ws = None
        if not c.isspace(): pe = b
    f = int(0.012 * SR)
    return x * np.clip(np.convolve(keep, np.ones(f) / f, "same"), 0, 1)


def word_times(text, x, al, cut):
    words = text.split(); starts = []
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
    a = max(0, idx[0] - 200); tail = np.where(np.abs(x) > 0.03)[0]
    return x[a: max(idx[0] + 1, tail[-1]) + int(0.06 * SR)], a


# ------------------------------------------------------------------ voice timeline
lines = cfg["lines"]
t = 0.25
v = np.zeros(int(180 * SR))
for i, L in enumerate(lines):
    x, al = tts(L["text"], lines[i - 1]["text"] if i else "", lines[i + 1]["text"] if i + 1 < len(lines) else "")
    x, cut = trim(x)
    if i: t += L.get("gap", 0.12)
    L["start"] = round(t, 3)
    L["wt"] = [round(t + r, 3) for r in word_times(L["text"], x, al, cut)]
    v[int(t * SR): int(t * SR) + len(x)] += x
    t += len(x) / SR
TOTAL = round(t + 0.8, 3)
n = int(TOTAL * SR); v = v[:n]
for i, L in enumerate(lines):
    L["end"] = lines[i + 1]["start"] if i + 1 < len(lines) else TOTAL

# ------------------------------------------------------------------ sound bed: low engine pulse + soft pad (no whooshes, no beeps)
tt = np.arange(n) / SR
fx = np.zeros(n)
def place(sig, at, g):
    a = int(at * SR); b = min(n, a + len(sig)); fx[a:b] += sig[:b - a] * g
def thump(f=52):
    m = int(0.22 * SR); k = np.arange(m) / SR
    return np.sin(2 * np.pi * (f + 40 * np.exp(-k * 30)) * k) * np.minimum(k / 0.003, 1) * np.exp(-k / 0.07)
def pluck(f0):
    m = int(0.35 * SR); k = np.arange(m) / SR
    return (np.sin(2 * np.pi * f0 * k) + 0.3 * np.sin(2 * np.pi * f0 * 4 * k) * np.exp(-k / 0.02)) * np.minimum(k / 0.004, 1) * np.exp(-k / 0.11)
FIRE_DT = cfg.get("fire_dt", 0.35)                        # seconds between firings at cruise in the clip
for k in range(int(TOTAL / FIRE_DT)):
    place(thump(48 + (k % 9) * 1.5), 0.1 + k * FIRE_DT, 0.16)
pad = sum(np.sin(2 * np.pi * f * tt) for f in (55, 82.4, 110)) / 3
fx += pad * 0.03 * np.minimum(tt / 1.0, 1) * np.clip((TOTAL - tt) / 0.8, 0, 1)

# ------------------------------------------------------------------ clips
# The 3D clips are NOT in the page: HyperFrames (BeginFrame mode in Actions) draws injected video frames above the
# overlays. The page renders as a transparent MOV and tools/film_compose.py lays it over the clips with ffmpeg.
JS = []
def j(s): JS.append(s)
clips = cfg["clips"]
groups = []
for L in lines:
    if groups and groups[-1][0] == L["seg"]: groups[-1][2] = L["end"]
    else: groups.append([L["seg"], L["start"] if groups else 0.0, L["end"]])
outer = ""
for gi, (seg, a, b) in enumerate(groups):
    if gi: place(thump(70), a, 0.35)

# ------------------------------------------------------------------ overlays
ov = []
# hook: readable at frame 0
hook = cfg.get("hook", {})
ov.append(f'<div id="hk"><div class="hk1">{e(hook.get("text", "GUARDA ESTO"))}</div><div class="hk2">{hook.get("sub", "")}</div></div>')
j(f'tl.to("#hk",{{opacity:0,y:-40,duration:0.2,ease:"power2.in"}},{lines[1]["start"] - 0.2:.3f});')

# captions: one line, <=4 words, hero in red serif italic
for i, L in enumerate(lines):
    if i == 0: continue
    words = L["text"].split(); hero = L.get("hero", "").lower()
    chunks, cur, ln = [], [], 0
    for k, w_ in enumerate(words):
        if cur and (ln + len(w_) + 1 > 20 or len(cur) == 4):
            chunks.append(cur); cur, ln = [], 0
        cur.append(k); ln += len(w_) + 1
    if cur: chunks.append(cur)
    for ci, ch in enumerate(chunks):
        cid = f"c{i}_{ci}"
        spans = "".join(f'<span id="{cid}w{k}" class="cw{" hero" if words[k].strip("¿?¡!.,:…").lower() == hero else ""}">{e(words[k])}</span> ' for k in ch)
        ov.append(f'<div id="{cid}" class="cap">{spans}</div>')
        a = max(L["start"], L["wt"][ch[0]] - 0.05)
        b = L["wt"][chunks[ci + 1][0]] - 0.05 if ci + 1 < len(chunks) else L["end"] - 0.02
        j(f'tl.fromTo("#{cid}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.12,ease:"power3.out"}},{a:.3f});tl.set("#{cid}",{{opacity:0}},{b:.3f});')
        for k in ch:
            j(f'tl.fromTo("#{cid}w{k}",{{opacity:0.25}},{{opacity:1,duration:0.08}},{L["wt"][k]:.3f});')


def word_at(L, *keys):
    for k, w_ in enumerate(L["text"].split()):
        if w_.strip("¿?¡!.,:…").lower() in keys: return L["wt"][k]
    return None


for i, L in enumerate(lines):
    st, en = L["start"], L["end"]
    if L.get("order"):          # firing order chips, lit as the voice says them
        o = L["order"]; names = {"1": "uno", "2": "dos", "3": "tres", "4": "cuatro", "5": "cinco", "6": "seis", "7": "siete", "8": "ocho", "9": "nueve"}
        ov.append(f'<div id="ord{i}" class="ord">' + "".join(f'<b id="o{i}_{k}">{c}</b>' for k, c in enumerate(o)) + '</div>')
        j(f'tl.fromTo("#ord{i}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.2,ease:"back.out(2)"}},{st:.3f});tl.to("#ord{i}",{{opacity:0,duration:0.15}},{en - 0.1:.3f});')
        pares = word_at(L, "pares")
        for k, c in enumerate(o):
            tk = word_at(L, names[c]) or (pares if pares and int(c) % 2 == 0 else None) or st + 0.3 + k * 0.25
            if pares and int(c) % 2 == 0: tk = pares + 0.08 * (k - 5)
            j(f'tl.to("#o{i}_{k}",{{backgroundColor:"{RED}",color:"#fff",borderColor:"{RED}",scale:1.12,duration:0.1}},{tk:.3f});tl.to("#o{i}_{k}",{{scale:1,duration:0.2}},{tk + 0.12:.3f});')
            place(pluck((392, 440, 494, 523, 587, 659, 698, 784, 880)[k]), tk, 0.18)
    if L.get("chip"):           # small label under the captions
        ov.append(f'<div id="chip{i}" class="chip">{e(L["chip"])}</div>')
        j(f'tl.fromTo("#chip{i}",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.2,ease:"back.out(2)"}},{st + 0.15:.3f});tl.to("#chip{i}",{{opacity:0,duration:0.15}},{en - 0.1:.3f});')
    if L.get("repo"):
        r = L["repo"]
        ov.append(f'<div id="repo{i}" class="repo"><div class="rh"><svg width="44" height="44" viewBox="0 0 16 16"><path fill="{INK}" d="M8 0C3.6 0 0 3.6 0 8c0 3.5 2.3 6.5 5.5 7.6.4.1.5-.2.5-.4v-1.4c-2.2.5-2.7-1-2.7-1-.4-.9-.9-1.2-.9-1.2-.7-.5.1-.5.1-.5.8.1 1.2.8 1.2.8.7 1.3 1.9.9 2.4.7.1-.5.3-.9.5-1.1-1.8-.2-3.6-.9-3.6-4 0-.9.3-1.6.8-2.1-.1-.2-.4-1 .1-2.1 0 0 .7-.2 2.2.8.6-.2 1.3-.3 2-.3s1.4.1 2 .3c1.5-1 2.2-.8 2.2-.8.4 1.1.2 1.9.1 2.1.5.6.8 1.3.8 2.1 0 3.1-1.9 3.7-3.6 3.9.3.3.5.8.5 1.5v2.2c0 .2.1.5.6.4C13.7 14.5 16 11.5 16 8c0-4.4-3.6-8-8-8z"/></svg>'
                  f'<span>{e(r["name"])}</span></div><div class="rr"><i>★ {e(r["stars"])}</i><i>{e(r["lic"])}</i><i class="free">GRATIS</i></div></div>')
        j(f'tl.fromTo("#repo{i}",{{opacity:0,y:60,scale:0.9}},{{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(1.8)"}},{st + 0.1:.3f});tl.to("#repo{i}",{{opacity:0,duration:0.15}},{en - 0.1:.3f});')
    if L.get("toy"):            # "without a photo: a toy" stamp, then the photo arrives
        tt_ = word_at(L, "juguete") or st + 0.8
        ov.append(f'<div id="toy{i}" class="toy"><div class="blk"><i></i><i></i><i></i><i></i></div><div class="stamp">JUGUETE</div></div>')
        j(f'tl.fromTo("#toy{i}",{{opacity:0,scale:0.6,rotation:-6}},{{opacity:1,scale:1,rotation:-3,duration:0.25,ease:"back.out(2)"}},{tt_ - 0.6:.3f});')
        j(f'tl.fromTo("#toy{i} .stamp",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:0.18,ease:"back.out(2.5)"}},{tt_:.3f});')
        tp = word_at(L, "foto") if L["text"].lower().count("foto") < 2 else None
        tp = L.get("photo_at") and st + L["photo_at"] or (L["wt"][[w_.strip(",.").lower() for w_ in L["text"].split()].index("con")] if "con" in [w_.strip(",.").lower() for w_ in L["text"].split()] else st + 2)
        j(f'tl.to("#toy{i}",{{opacity:0,x:-200,rotation:-14,duration:0.25,ease:"power2.in"}},{tp - 0.1:.3f});')
        L["_photo_t"] = tp
    if L.get("photo"):
        tp = L.get("_photo_t", st + 0.1)
        ov.append(f'<div id="ph{i}" class="pol"><div class="pimg" style="background-image:url(assets/clips/{e(L["photo"])})"></div><div class="pcap">TU FOTO DE REFERENCIA</div></div>')
        j(f'tl.fromTo("#ph{i}",{{opacity:0,y:120,rotation:8,scale:0.8}},{{opacity:1,y:0,rotation:4,scale:1,duration:0.35,ease:"back.out(1.6)"}},{tp:.3f});')
        j(f'tl.to("#ph{i}",{{opacity:0,y:-60,duration:0.2}},{en - 0.15:.3f});')
        place(thump(80), tp, 0.4)
    if L.get("cta"):
        ov.append(f'<div id="cta{i}" class="ctab"><span>COMENTA</span><b>{e(L["cta"])}</b></div>')
        tk = word_at(L, L["cta"].lower()) or st + 0.6
        j(f'tl.fromTo("#cta{i}",{{opacity:0,scale:0.5,rotation:-8}},{{opacity:1,scale:1,rotation:-3,duration:0.3,ease:"back.out(2.2)"}},{tk - 0.1:.3f});')
        j(f'tl.fromTo("#cta{i}",{{scale:1}},{{scale:1.05,duration:0.4,yoyo:true,repeat:{max(1, int((TOTAL - tk) / 0.4))},ease:"sine.inOut"}},{tk + 0.3:.3f});')
        place(thump(90), tk, 0.45)


def wav(p, x):
    with wave.open(p, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
os.makedirs(os.path.join(ROOT, "assets/audio"), exist_ok=True)
wav(os.path.join(ROOT, "assets/audio/voice.wav"), v * 0.95)
wav(os.path.join(ROOT, "assets/audio/fx.wav"), fx)

page = f'''<!doctype html>
<html lang="es" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
@font-face{{font-family:"BRC Serif";src:url("assets/fonts/iserif-it.woff2") format("woff2");font-style:italic;}}
@font-face{{font-family:"BRC Serif";src:url("assets/fonts/iserif-it-ext.woff2") format("woff2");font-style:italic;unicode-range:U+0100-02AF;}}
@font-face{{font-family:"BRC Mono";src:url("assets/fonts/jbmono.woff2") format("woff2");}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body,#root{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
#layer{{z-index:10;position:absolute;inset:0}}
#hk{{position:absolute;left:0;right:0;top:120px;text-align:center;z-index:50}}
.hk1{{font:700 86px/1 "BRC Inter";letter-spacing:-.03em;color:{INK}}}
.hk2{{margin-top:18px;font:700 62px/1.12 "BRC Inter";color:{INK};letter-spacing:-.01em;padding:0 70px}}
.hk2 em{{font:italic 400 74px/1 "BRC Serif";color:{RED}}}
.cap{{position:absolute;left:0;right:0;top:170px;text-align:center;font:700 80px/1.1 "BRC Inter";letter-spacing:-.02em;color:{INK};opacity:0;z-index:40;padding:0 50px}}
.cw{{display:inline-block}} .cw.hero{{font:italic 400 96px/1 "BRC Serif";color:{RED}}}
.ord{{position:absolute;left:0;right:0;top:330px;display:flex;justify-content:center;gap:12px;opacity:0;z-index:41}}
.ord b{{width:96px;height:96px;border-radius:22px;border:5px solid {INK};background:#fff;color:{INK};display:grid;place-items:center;font:700 54px "BRC Inter"}}
.chip{{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:330px;padding:14px 30px;border-radius:999px;background:{INK};color:#fff;font:700 44px "BRC Inter";opacity:0;z-index:41}}
.repo{{position:absolute;left:90px;right:90px;top:330px;padding:30px 36px;border-radius:30px;background:#fff;border:4px solid {INK};box-shadow:0 18px 40px #1c1d2122;opacity:0;z-index:42}}
.rh{{display:flex;align-items:center;gap:18px;font:700 50px "BRC Mono";color:{INK}}}
.rr{{display:flex;gap:16px;margin-top:22px}} .rr i{{font:700 40px "BRC Inter";font-style:normal;padding:8px 22px;border-radius:999px;background:#efede8;color:{INK}}}
.rr i.free{{background:{RED};color:#fff}}
.toy{{position:absolute;left:300px;top:360px;width:480px;height:360px;border-radius:30px;background:#fff;border:4px solid {INK};opacity:0;z-index:42;display:grid;place-items:center}}
.blk{{display:grid;grid-template-columns:110px 110px;gap:14px}} .blk i{{height:110px;border-radius:14px;background:#cfcac0;border:4px solid {INK}}} .blk i:nth-child(2){{background:{BRASS}}}
.stamp{{position:absolute;font:700 78px "BRC Inter";color:{RED};border:8px solid {RED};border-radius:16px;padding:2px 22px;transform:rotate(-10deg);background:#fffffff0;opacity:0}}
.pol{{position:absolute;left:250px;top:340px;width:580px;padding:22px 22px 0;background:#fff;border-radius:10px;box-shadow:0 26px 60px #1c1d2133;opacity:0;z-index:43}}
.pimg{{width:536px;height:560px;background-size:cover;background-position:center;border-radius:4px}}
.pcap{{font:italic 400 46px/1 "BRC Serif";color:{INK};text-align:center;padding:22px 0 26px}}
.ctab{{position:absolute;left:0;right:0;margin:0 auto;width:max-content;top:340px;display:flex;align-items:center;gap:20px;padding:20px 40px;border-radius:28px;background:{RED};color:#fff;opacity:0;z-index:44;box-shadow:0 18px 0 {INK}}}
.ctab span{{font:700 54px "BRC Inter"}} .ctab b{{font:700 92px "BRC Inter";letter-spacing:.02em}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{outer}
<div id="layer" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="99" data-layout-allow-overflow data-layout-allow-overlap>
  {"".join(ov)}
</div>
<audio id="voice" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="0.9"></audio>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''
open(os.path.join(ROOT, "index.html"), "w").write(page)
json.dump({"total": TOTAL, "scenes": [{"start": L["start"], "dur": round(L["end"] - L["start"], 3), "hero_t": L["start"]} for L in lines]},
          open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
json.dump({"total": TOTAL, "groups": [{"src": clips[g[0]], "start": round(g[1], 3), "end": round(g[2], 3)} for g in groups]},
          open(os.path.join(ROOT, "film_groups.json"), "w"), indent=1)
print("built (film)", TOTAL, "s", [(g[0], round(g[1], 2), round(g[2], 2)) for g in groups])
