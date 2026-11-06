# Extra cards for build.py. Executed inside build.py's namespace (needs js, e, B, cfg, card_in, counter, CHECK, CURSOR).
# Every card: def card_x(s, sid) -> html; animations via js(...) at absolute times; deterministic (no Math.random).

STAR = '<svg viewBox="0 0 24 24" width="34" height="34"><path fill="currentColor" d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8z"/></svg>'
REPO_ICO = '<svg viewBox="0 0 24 24" width="38" height="38"><path fill="none" stroke="currentColor" stroke-width="2" d="M5 4.5A1.5 1.5 0 0 1 6.5 3H19v15H6.5A1.5 1.5 0 0 0 5 19.5zM5 19.5A1.5 1.5 0 0 0 6.5 21H19"/></svg>'
SPARK = '<svg viewBox="0 0 24 24" width="34" height="34"><path fill="currentColor" d="M12 2l1.8 6.2L20 10l-6.2 1.8L12 18l-1.8-6.2L4 10l6.2-1.8zM19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/></svg>'

def fmt_es(n):
    return f"{int(n):,}".replace(",", ".")

def at_hero(s, extra=0.0):
    return s["hero_end"] + extra

# ------------------------------------------------------------------ list: generic rows with chips that can flip
def card_list(s, sid):
    """data: header, theme(light|dark), items:[{t, sub, chip, chip_to, kind, kind_to, badge}], highlight:int, flip:'hero'"""
    d = s["data"]; st = s["start"]; dark = s["theme"] == "dark"
    rows = ""
    items = d["items"]
    for k, it in enumerate(items):
        badge = it.get("badge", "")
        bhtml = f'<span class="ibox{" acc" if d.get("highlight") == k else ""}">{e(badge)}</span>' if badge else ""
        chip = ""
        if it.get("chip"):
            to = it.get("chip_to")
            chip = f'<span class="chipwrap"><span id="{sid}-c{k}" class="chip {it.get("kind", "bad")}">{e(it["chip"])}</span>'
            if to:
                chip += f'<span id="{sid}-c2{k}" class="chip {it.get("kind_to", "good")}">{CHECK if it.get("kind_to", "good") == "good" else ""}{e(to)}</span>'
            chip += "</span>"
        hl = " hl-row" if d.get("highlight") == k else ""
        sub = f'<small>{e(it["sub"])}</small>' if it.get("sub") else ""
        rows += f'<div id="{sid}-r{k}" class="row{" dk" if dark else ""}{hl}">{bhtml}<div class="grow"><b>{e(it["t"])}</b>{sub}</div>{chip}</div>'
    hdr = f'<div class="hdr{"" if dark else " lt"}"><span class="mono">{e(d.get("header", ""))}</span>{"<span class=chip live>" + e(d["tag"]) + "</span>" if d.get("tag") else ""}</div>' if d.get("header") else ""
    html_ = f'<div id="{sid}-card" class="card {"darkcard" if dark else "lightcard"}">{hdr}{rows}</div>'
    card_in(sid, st + 0.05)
    for k, it in enumerate(items):
        js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,x:50}},{{opacity:1,x:0,duration:0.35,ease:"expo.out"}},{st + 0.18 + k * 0.07:.3f});')
        if it.get("chip_to"):
            js(f'tl.set("#{sid}-c2{k}",{{opacity:0}},{st:.3f});')
    t0 = at_hero(s, 0.05) if d.get("flip", "hero") == "hero" else st + float(d["flip"])
    n = 0
    for k, it in enumerate(items):
        if it.get("chip_to"):
            tk = t0 + n * 0.22; n += 1
            js(f'tl.to("#{sid}-c{k}",{{opacity:0,scale:0.7,duration:0.12}},{tk:.3f});')
            js(f'tl.fromTo("#{sid}-c2{k}",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.2)"}},{tk:.3f});')
    if d.get("highlight") is not None:
        js(f'tl.fromTo("#{sid}-r{d["highlight"]}",{{scale:1}},{{keyframes:[{{scale:1.04,duration:0.18}},{{scale:1,duration:0.25}}]}},{at_hero(s):.3f});')
    return html_

# ------------------------------------------------------------------ repo: GitHub-like card with star counter
def card_repo(s, sid):
    """data: owner, name, desc, stars(int), plus(bool), license, lang, alt (what it replaces)"""
    d = s["data"]; st = s["start"]
    alt = f'<div id="{sid}-alt" class="alt"><span class="mono">EN VEZ DE</span><span class="strike">{e(d["alt"])}</span><span class="chip good">Gratis</span></div>' if d.get("alt") else ""
    html_ = f'''<div id="{sid}-card" class="card lightcard repo">
      <div class="rhead">{REPO_ICO}<span class="rname"><span class="own">{e(d["owner"])} /</span> <b>{e(d["name"])}</b></span><span class="pub">Public</span></div>
      <p class="rdesc">{e(d["desc"])}</p>
      <div class="rmeta"><span class="chip neutral">{e(d.get("lang", ""))}</span><span class="chip neutral">{e(d.get("license", ""))}</span></div>
      <div class="stars"><span class="sico">{STAR}</span><span id="{sid}-n">0</span><span class="plus">{"+" if d.get("plus", True) else ""}</span><small>estrellas</small></div>
      {alt}</div>'''
    card_in(sid, st + 0.05)
    js(f'(function(){{const o={{v:0}};tl.to(o,{{v:{int(d["stars"])},duration:1.0,ease:"power2.out",onUpdate:()=>{{document.querySelector("#{sid}-n").textContent=Math.round(o.v).toLocaleString("es-ES")}}}},{st + 0.25:.3f});}})();')
    if d.get("alt"):
        js(f'tl.fromTo("#{sid}-alt",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{at_hero(s, -0.1):.3f});')
        js(f'tl.fromTo("#{sid}-alt .strike",{{"--strike":0}},{{"--strike":1,duration:0.3,ease:"power2.out"}},{at_hero(s, 0.2):.3f});')
    return html_

# ------------------------------------------------------------------ terminal / code editor with typed lines
def card_code(s, sid):
    """data: file (tab title), lines:[str], kind: 'terminal'|'editor', ok: final line in green"""
    d = s["data"]; st = s["start"]; term = d.get("kind", "editor") == "terminal"
    lines = d["lines"]
    body = ""
    for k, ln in enumerate(lines):
        chars = "".join(f'<span class="ch">{e(c)}</span>' for c in ln)
        num = f'<span class="ln">{k + 1}</span>' if not term else '<span class="pr">$</span>' if ln and not ln.startswith(" ") else '<span class="pr"> </span>'
        body += f'<div id="{sid}-l{k}" class="cline">{num}<span class="ctext">{chars}</span></div>'
    ok = f'<div id="{sid}-ok" class="cline okline">{CHECK}<span>{e(d["ok"])}</span></div>' if d.get("ok") else ""
    html_ = f'''<div id="{sid}-card" class="card codecard">
      <div class="cbar"><i></i><i></i><i></i><span class="mono">{e(d.get("file", ""))}</span></div>
      <div class="cbody">{body}{ok}</div></div>'''
    card_in(sid, st + 0.05)
    t = st + 0.3
    total = sum(len(l) for l in lines) or 1
    budget = max(0.7, min(1.5, (s["dur"] - 1.2)))
    per = budget / total
    for k, ln in enumerate(lines):
        js(f'tl.fromTo("#{sid}-l{k}",{{opacity:0}},{{opacity:1,duration:0.01}},{t:.3f});')
        js(f'tl.fromTo("#{sid}-l{k} .ch",{{opacity:0}},{{opacity:1,duration:0.01,stagger:{per:.4f}}},{t:.3f});')
        t += len(ln) * per + 0.05
    if d.get("ok"):
        js(f'tl.fromTo("#{sid}-ok",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.3,ease:"back.out(2)"}},{t + 0.05:.3f});')
    return html_

# ------------------------------------------------------------------ chat with an AI assistant
def card_chat(s, sid):
    """data: title, msgs:[[role('user'|'ai'), text]]; ai text appears word by word"""
    d = s["data"]; st = s["start"]
    body = ""
    for k, (role, txt) in enumerate(d["msgs"]):
        if role == "ai":
            words = " ".join(f'<span class="wd">{e(w)}</span>' for w in txt.split())
            body += f'<div id="{sid}-m{k}" class="msg ai"><span class="aiav">{SPARK}</span><p>{words}</p></div>'
        else:
            body += f'<div id="{sid}-m{k}" class="msg user"><p>{e(txt)}</p></div>'
    html_ = f'''<div id="{sid}-card" class="card lightcard chat">
      <div class="hdr lt"><span class="brandchip"><span class="aiav sm">{SPARK}</span>{e(d.get("title", "Asistente IA"))}</span><span class="chip neutral">en línea</span></div>
      {body}</div>'''
    card_in(sid, st + 0.05)
    t = st + 0.25
    for k, (role, txt) in enumerate(d["msgs"]):
        js(f'tl.fromTo("#{sid}-m{k}",{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.3,ease:"expo.out"}},{t:.3f});')
        if role == "ai":
            n = len(txt.split()); per = min(0.09, max(0.03, (s["dur"] - (t - st) - 0.6) / max(1, n)))
            js(f'tl.fromTo("#{sid}-m{k} .wd",{{opacity:0}},{{opacity:1,duration:0.05,stagger:{per:.3f}}},{t + 0.15:.3f});')
            t += 0.15 + n * per + 0.2
        else:
            t += 0.35
    return html_

# ------------------------------------------------------------------ review card (stars, text, optional owner reply typed)
def card_review(s, sid):
    """data: author, stars(1-5), text, when, reply(optional)"""
    d = s["data"]; st = s["start"]
    stars = "".join(f'<span class="rs{" on" if k < d["stars"] else ""}">{STAR}</span>' for k in range(5))
    reply = ""
    if d.get("reply"):
        words = " ".join(f'<span class="wd">{e(w)}</span>' for w in d["reply"].split())
        reply = f'<div id="{sid}-rep" class="reply"><b>Respuesta del propietario</b><p>{words}</p></div>'
    html_ = f'''<div id="{sid}-card" class="card lightcard review">
      <div class="rvhead"><span class="rvav">{e(d["author"][0])}</span><div class="grow"><b>{e(d["author"])}</b><small>{e(d.get("when", "hace 2 días"))}</small></div></div>
      <div class="rvstars">{stars}</div>
      <p class="rvtext">“{e(d["text"])}”</p>{reply}</div>'''
    card_in(sid, st + 0.05)
    js(f'tl.fromTo("#{sid}-card .rs",{{scale:0.3,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:"back.out(2.5)",stagger:0.06}},{st + 0.3:.3f});')
    if d.get("reply"):
        t = at_hero(s, -0.3)
        js(f'tl.fromTo("#{sid}-rep",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,ease:"expo.out"}},{t:.3f});')
        n = len(d["reply"].split()); per = min(0.08, max(0.03, (s["dur"] - (t - st) - 0.6) / n))
        js(f'tl.fromTo("#{sid}-rep .wd",{{opacity:0}},{{opacity:1,duration:0.05,stagger:{per:.3f}}},{t + 0.2:.3f});')
    return html_

# ------------------------------------------------------------------ big stat with tags
def card_stat(s, sid):
    """data: value(int), prefix, suffix, label, tags:[str|[str,kind]], tags_title"""
    d = s["data"]; st = s["start"]; dark = s["theme"] == "dark"
    tags = ""
    for k, tg in enumerate(d.get("tags", [])):
        txt, kind = (tg, "neutral") if isinstance(tg, str) else tg
        tags += f'<span id="{sid}-t{k}" class="chip {kind}">{e(txt)}</span>'
    tt = f'<div class="mono tt">{e(d["tags_title"])}</div>' if d.get("tags_title") else ""
    html_ = f'''<div id="{sid}-card" class="card {"darkcard" if dark else "lightcard"} stat">
      <div class="bign"><span class="pre">{e(d.get("prefix", ""))}</span><span id="{sid}-n">0</span><span class="suf">{e(d.get("suffix", ""))}</span></div>
      <div class="slabel">{e(d.get("label", ""))}</div>{tt}<div class="tags">{tags}</div></div>'''
    card_in(sid, st + 0.05)
    counter(f"#{sid}-n", 0, d["value"], st + 0.2, 0.8)
    if d.get("tags"):
        js(f'tl.fromTo("#{sid}-card .tags .chip",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)",stagger:0.07}},{at_hero(s, -0.2):.3f});')
    return html_

# ------------------------------------------------------------------ AI answer with sponsored block
def card_ai_answer(s, sid):
    """data: query, answer:[lines], ad_title, ad_url, ad_at:'hero'"""
    d = s["data"]; st = s["start"]
    q = "".join(f'<span class="ch">{e(c)}</span>' for c in d["query"])
    lines = "".join(f'<p id="{sid}-a{k}" class="ans">{e(t)}</p>' for k, t in enumerate(d["answer"]))
    html_ = f'''<div id="{sid}-card" class="card lightcard aians">
      <div class="search">{SPARK}<div class="q">{q}</div></div>
      <div class="mono aimode">MODO IA</div>{lines}
      <div id="{sid}-ad" class="adblock"><span class="spons">Patrocinado</span><b>{e(d["ad_title"])}</b><small>{e(d["ad_url"])}</small></div></div>'''
    card_in(sid, st + 0.05)
    js(f'tl.fromTo("#{sid}-card .q .ch",{{opacity:0}},{{opacity:1,duration:0.01,stagger:0.025}},{st + 0.25:.3f});')
    t = st + 0.3 + len(d["query"]) * 0.025
    for k in range(len(d["answer"])):
        js(f'tl.fromTo("#{sid}-a{k}",{{opacity:0,clipPath:"inset(0 100% 0 0)"}},{{opacity:1,clipPath:"inset(0 0% 0 0)",duration:0.35,ease:"power2.out"}},{t + k * 0.18:.3f});')
    js(f'tl.fromTo("#{sid}-ad",{{opacity:0,y:40,scale:0.95}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"back.out(1.8)"}},{max(at_hero(s, -0.25), t + 0.4):.3f});')
    return html_

# ------------------------------------------------------------------ toggles that switch on by themselves
def card_toggles(s, sid):
    """data: header, items:[str], note"""
    d = s["data"]; st = s["start"]
    rows = "".join(f'<div id="{sid}-r{k}" class="row"><div class="grow"><b>{e(t)}</b></div><span id="{sid}-sw{k}" class="sw"><i></i></span></div>' for k, t in enumerate(d["items"]))
    note = f'<div id="{sid}-note" class="note">{e(d["note"])}</div>' if d.get("note") else ""
    html_ = f'<div id="{sid}-card" class="card lightcard"><div class="hdr lt"><span class="mono">{e(d.get("header", ""))}</span></div>{rows}{note}</div>'
    card_in(sid, st + 0.05)
    for k in range(len(d["items"])):
        js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.35,ease:"expo.out"}},{st + 0.18 + k * 0.07:.3f});')
    t0 = at_hero(s, -0.1)
    for k in range(len(d["items"])):
        js(f'tl.to("#{sid}-sw{k}",{{backgroundColor:"{B["good"]}",duration:0.2}},{t0 + k * 0.2:.3f});')
        js(f'tl.to("#{sid}-sw{k} i",{{x:52,duration:0.25,ease:"back.out(2)"}},{t0 + k * 0.2:.3f});')
    if d.get("note"):
        js(f'tl.fromTo("#{sid}-note",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3}},{t0 + len(d["items"]) * 0.2 + 0.1:.3f});')
    return html_

# ------------------------------------------------------------------ render progress (file -> video)
def card_render(s, sid):
    """data: label, seconds(int), file"""
    d = s["data"]; st = s["start"]
    html_ = f'''<div id="{sid}-card" class="card darkcard renderc">
      <div class="hdr"><span class="mono">{e(d.get("file", "guion.json"))} → vídeo.mp4</span><span class="chip live">RENDER</span></div>
      <div class="frames">{"".join(f'<i id="{sid}-f{k}"></i>' for k in range(12))}</div>
      <div class="pbar"><i id="{sid}-pb"></i></div>
      <div class="plbl"><span id="{sid}-pct">0</span>%<span class="mono tm">1080×1920 · {e(d.get("label", ""))}</span></div></div>'''
    card_in(sid, st + 0.05)
    dur = max(1.2, min(2.4, s["dur"] - 0.8))
    js(f'tl.fromTo("#{sid}-pb",{{scaleX:0}},{{scaleX:1,duration:{dur:.2f},ease:"power1.inOut"}},{st + 0.3:.3f});')
    counter(f"#{sid}-pct", 0, 100, st + 0.3, dur)
    js(f'tl.fromTo("#{sid}-card .frames i",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.2,stagger:{dur / 12:.3f},ease:"back.out(2)"}},{st + 0.3:.3f});')
    return html_

# ------------------------------------------------------------------ voice waveform
def card_wave(s, sid):
    """data: label, sub"""
    d = s["data"]; st = s["start"]
    n = 28
    bars = "".join(f'<i id="{sid}-b{k}"></i>' for k in range(n))
    html_ = f'''<div id="{sid}-card" class="card darkcard wavec"><div class="hdr"><span class="mono">{e(d.get("sub", "VOZ"))}</span><span class="chip live">● REC</span></div>
      <div class="wave">{bars}</div><div class="wlabel">{e(d.get("label", ""))}</div></div>'''
    card_in(sid, st + 0.05)
    import math as _m
    for k in range(n):
        kf = ",".join(f'{{scaleY:{0.2 + 0.8 * abs(_m.sin(k * 0.7 + j * 1.3)) :.2f},duration:0.18}}' for j in range(int((s["dur"]) / 0.18)))
        js(f'tl.to("#{sid}-b{k}",{{keyframes:[{kf}]}},{st + 0.2:.3f});')
    return html_

# ------------------------------------------------------------------ funnel with level bar and two characters
def char_svg(cid, color, face):
    eyes = '<circle cx="38" cy="46" r="6" fill="#141518"/><circle cx="72" cy="46" r="6" fill="#141518"/>'
    mouth = '<path d="M40 70 Q55 82 70 70" stroke="#141518" stroke-width="5" fill="none" stroke-linecap="round"/>' if face == "happy" else '<path d="M42 76 Q55 66 68 76" stroke="#141518" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return f'<svg id="{cid}" class="charsvg" viewBox="0 0 110 120" width="150" height="164"><rect x="5" y="8" width="100" height="104" rx="34" fill="{color}"/>{eyes}{mouth}</svg>'

def card_funnel(s, sid):
    """data: level(1-5), labels:[5], speaker:'A'|'B'|'', a_face, b_face"""
    d = s["data"]; st = s["start"]
    lvl = d.get("level", 0); labels = d["labels"]
    W0, H = 820, 92
    polys = ""
    for k in range(5):
        top = 200 + 0; y = k * (H + 10)
        w1 = W0 - k * 120; w2 = W0 - (k + 1) * 120
        x1 = (W0 - w1) / 2; x2 = (W0 - w2) / 2
        on = k < lvl
        cur = k == lvl - 1
        fill = B["accent"] if cur else (f'color-mix(in srgb,{B["accent"]} 30%,#fff)' if on else '#e4e6e8')
        tcol = "#fff" if cur else "#141518"
        polys += f'<g id="{sid}-lv{k}"><polygon points="{x1},{y} {W0 - x1},{y} {W0 - x2},{y + H} {x2},{y + H}" style="fill:{fill}"/><text x="{W0 / 2}" y="{y + H / 2 + 12}" text-anchor="middle" class="flbl" style="fill:{tcol}">{k + 1} · {e(labels[k])}</text></g>'
    sp = d.get("speaker", "")
    html_ = f'''<div id="{sid}-card" class="card plain funnel">
      <div class="lvlbar"><span class="mono">NIVEL</span>{"".join(f'<i class="{"on" if k < lvl else ""}"></i>' for k in range(5))}<b>{lvl} · 5</b></div>
      <svg width="{W0}" height="{5 * (H + 10)}" viewBox="0 0 {W0} {5 * (H + 10)}" class="fsvg">{polys}</svg>
      <div class="chars"><div class="cw{" talk" if sp == "A" else ""}">{char_svg(f"{sid}-ca", "#FFB36B", d.get("a_face", "sad"))}<span class="mono">ELLA</span></div>
      <div class="cw{" talk" if sp == "B" else ""}">{char_svg(f"{sid}-cb", B["accent"], d.get("b_face", "happy"))}<span class="mono">BRC</span></div></div></div>'''
    js(f'tl.set("#{sid}-card",{{opacity:1}},{st:.3f});')
    js(f'tl.fromTo("#{sid}-card .lvlbar",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.3}},{st + 0.05:.3f});')
    js(f'tl.fromTo("#{sid}-card .fsvg g",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.3,ease:"expo.out",stagger:0.06}},{st + 0.1:.3f});')
    if lvl:
        js(f'tl.fromTo("#{sid}-lv{lvl - 1}",{{scale:1}},{{keyframes:[{{scale:1.05,duration:0.18}},{{scale:1,duration:0.3}}],transformOrigin:"50% 50%"}},{at_hero(s, -0.2):.3f});')
    js(f'tl.fromTo("#{sid}-card .chars .cw",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.4,ease:"back.out(1.8)",stagger:0.08}},{st + 0.15:.3f});')
    if sp:
        who = "ca" if sp == "A" else "cb"
        hops = ",".join('{y:-14,duration:0.14},{y:0,duration:0.16}' for _ in range(max(1, int((s["dur"] - 0.6) / 0.6))))
        js(f'tl.to("#{sid}-{who}",{{keyframes:[{hops}]}},{st + 0.3:.3f});')
    return html_

CARDS_EXTRA = {"list": card_list, "repo": card_repo, "code": card_code, "chat": card_chat, "review": card_review,
               "stat": card_stat, "ai-answer": card_ai_answer, "toggles": card_toggles, "render": card_render,
               "wave": card_wave, "funnel": card_funnel}
CARD_H_EXTRA = {"list": 640, "repo": 620, "code": 560, "chat": 700, "review": 640, "stat": 560, "ai-answer": 760,
                "toggles": 520, "render": 520, "wave": 480, "funnel": 860}
NEED_EXTRA = {"list": 1.2, "repo": 1.1, "code": 1.0, "chat": 1.4, "review": 1.4, "stat": 1.0, "ai-answer": 1.2,
              "toggles": 1.2, "render": 1.0, "wave": 1.0, "funnel": 1.0}

CSS_EXTRA = """
.chip.neutral{background:#eceeef;color:#4a4d52}
.darkcard .chip.neutral{background:#ffffff14;color:#d7d9dc}
.ibox.acc{background:var(--accent)}
.hl-row{box-shadow:inset 0 0 0 3px var(--accent);background:color-mix(in srgb,var(--accent) 8%,#fff)}
.chipwrap{display:inline-grid}.chipwrap>*{grid-area:1/1;justify-self:end}
.repo .rhead{display:flex;align-items:center;gap:16px;color:#57606a}
.repo .rname{font:500 40px "BRC Inter";color:#0969da;flex:1}.repo .rname b{font-weight:700}.repo .own{font-weight:500}
.repo .pub{font:500 24px "BRC Inter";border:2px solid #d0d7de;border-radius:999px;padding:4px 14px;color:#57606a}
.repo .rdesc{font:500 34px/1.35 "BRC Inter";color:#1f2328;margin:24px 0}
.repo .rmeta{display:flex;gap:12px}
.repo .stars{display:flex;align-items:baseline;gap:10px;margin-top:30px;font:400 112px "Cal Sans";letter-spacing:-.03em;color:#141518}
.repo .sico{color:#e3b341;align-self:center}.repo .sico svg{width:84px;height:84px}
.repo .stars small{font:500 32px "BRC Inter";color:#57606a;margin-left:8px}.repo .plus{color:var(--accent)}
.alt{display:flex;align-items:center;gap:18px;margin-top:22px;padding:20px 22px;border-radius:22px;background:#f4f5f5}
.strike{position:relative;font:700 36px "BRC Inter";color:#6a6e73;--strike:0}
.strike:after{content:"";position:absolute;left:-4px;right:-4px;top:52%;height:4px;background:var(--bad);transform-origin:left;transform:scaleX(var(--strike))}
.codecard{background:#17181c;color:#e6e6e6;box-shadow:0 30px 80px #00000055,inset 0 0 0 2px #ffffff12}
.cbar{display:flex;align-items:center;gap:12px;margin-bottom:22px}.cbar i{width:20px;height:20px;border-radius:50%;background:#ff5f57}.cbar i:nth-child(2){background:#febc2e}.cbar i:nth-child(3){background:#28c840}.cbar .mono{margin-left:16px;color:#c9cbd0}
.cline{display:flex;gap:22px;font:500 32px/1.55 "BRC Mono";white-space:pre;opacity:0}
.ln{color:#5d616a;width:40px;text-align:right}.pr{color:var(--accent)}
.okline{color:var(--good);align-items:center;gap:14px;font-family:"BRC Inter";font-weight:700}
.chat .msg{display:flex;gap:16px;margin-top:20px;opacity:0}.chat .msg p{font:500 32px/1.4 "BRC Inter";padding:20px 26px;border-radius:28px;max-width:720px}
.chat .user{justify-content:flex-end}.chat .user p{background:var(--accent);color:#fff;border-bottom-right-radius:8px}
.chat .ai p{background:#f1f2f3;color:#141518;border-bottom-left-radius:8px}
.aiav{width:64px;height:64px;flex:none;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--accent) 16%,#fff);color:var(--accent)}
.aiav.sm{width:48px;height:48px}.aiav.sm svg{width:26px;height:26px}
.review .rvhead{display:flex;align-items:center;gap:20px}.rvav{width:80px;height:80px;border-radius:50%;display:grid;place-items:center;background:#7e57c2;color:#fff;font:700 36px "BRC Inter"}
.review b{font:700 34px "BRC Inter"}.review small{display:block;font:500 28px "BRC Inter";opacity:.55}
.rvstars{display:flex;gap:6px;margin:22px 0 10px}.rs{color:#d9dce0}.rs.on{color:#fbbc04}.rs svg{width:52px;height:52px}
.rvtext{font:500 34px/1.4 "BRC Inter";color:#1f2328}
.reply{margin-top:24px;padding:22px 24px;border-radius:22px;background:#f4f5f5;border-left:6px solid var(--accent);opacity:0}
.reply b{font:700 28px "BRC Inter";display:block;margin-bottom:8px}.reply p{font:500 30px/1.4 "BRC Inter"}
.stat{text-align:center}.bign{font:400 260px/1 "Cal Sans";letter-spacing:-.05em;color:var(--accent)}
.bign .pre,.bign .suf{font-size:140px}
.slabel{font:400 64px "Cal Sans";letter-spacing:-.02em;margin-top:6px}
.tt{margin-top:26px}.tags{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:18px}
.aians .aimode{margin:26px 0 12px;color:var(--accent);opacity:1}
.ans{font:500 32px/1.45 "BRC Inter";color:#2b2e33;margin-bottom:8px}
.adblock{margin-top:22px;padding:24px 26px;border-radius:24px;box-shadow:inset 0 0 0 3px var(--accent);background:color-mix(in srgb,var(--accent) 7%,#fff)}
.adblock .spons{display:inline-block;font:700 24px "BRC Inter";background:#141518;color:#fff;padding:6px 14px;border-radius:10px;margin-bottom:12px}
.adblock b{display:block;font:700 36px "BRC Inter"}.adblock small{font:500 28px "BRC Mono";color:#1a7f37}
.sw{width:112px;height:60px;border-radius:999px;background:#d5d8dc;position:relative;flex:none}
.sw i{position:absolute;left:6px;top:6px;width:48px;height:48px;border-radius:50%;background:#fff;box-shadow:0 3px 8px #0003}
.note{margin-top:22px;font:700 30px "BRC Inter";color:var(--bad);opacity:0}
.renderc .frames{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:10px 0 28px}
.renderc .frames i{aspect-ratio:9/16;border-radius:12px;background:linear-gradient(160deg,color-mix(in srgb,var(--accent) 70%,#fff),#2b2c33)}
.pbar{height:18px;border-radius:99px;background:#ffffff14;overflow:hidden}.pbar i{display:block;height:100%;background:var(--accent);transform-origin:left}
.plbl{display:flex;align-items:baseline;gap:8px;margin-top:18px;font:400 72px "Cal Sans"}.plbl .tm{margin-left:auto}
.wave{display:flex;align-items:center;justify-content:center;gap:10px;height:260px}
.wave i{width:16px;height:220px;border-radius:99px;background:var(--accent);transform:scaleY(.2)}
.wlabel{text-align:center;font:400 56px "Cal Sans";margin-top:10px}
.funnel{text-align:center;top:200px}.flbl{font-family:"Cal Sans";font-size:34px}.funnel .fsvg{display:block;margin:20px auto 0;overflow:visible}
.lvlbar{display:inline-flex;align-items:center;gap:12px;padding:14px 24px;border-radius:999px;background:#141518;color:#fff}
.lvlbar .mono{opacity:.7;color:#fff}.lvlbar i{width:46px;height:14px;border-radius:99px;background:#ffffff2a}.lvlbar i.on{background:var(--accent)}
.lvlbar b{font:400 34px "Cal Sans";margin-left:6px}
.chars{display:flex;justify-content:center;gap:220px;margin-top:-10px}
.cw{display:flex;flex-direction:column;align-items:center;gap:6px;opacity:.55}.cw.talk{opacity:1}
"""
