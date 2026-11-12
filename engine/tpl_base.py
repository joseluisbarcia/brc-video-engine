# BRC base template ("template": "base" in the script).
# Cream paper + one accent, sentence on top with the key word in serif italic, BRC robot bottom right,
# a persistent checklist bottom left, halftone wipes + a numbered chip between blocks, stamps.
# exec'd by build.py: uses its globals (cfg, B, W, H, TOTAL, mix, place, pop, whoosh, kick, write_wav, e...).
import mascot as _mascot
import rich_base as _rb
from types import SimpleNamespace as _NS

NEED_BASE = {"claude": 2.2, "chart": 1.8, "slots": 1.8, "calendar": 1.6, "profile": 1.8, "noentry": 1.8, "clip": 1.0, "versus": 1.0, "subs": 1.5, "repo2": 1.5, "term": 1.6, "cta": 3.0}
HT_LEAD = 0.16     # voice starts this long after a halftone block boundary (ritmo 12-nov: wipe is 0.35 s)


def build_base():
    CREAM, INK = cfg.get("paper", "#F4F0E8"), "#141518"
    ACC, GOOD, BAD, DARK = B["accent"], B["good"], B["bad"], B["dark"]
    scenes = cfg["scenes"]
    JS = []
    js = JS.append
    esc = html.escape

    # ------------------------------------------------------------ helpers
    def words_html(s, sid):
        out = []
        for k, w in enumerate(s["words"]):
            cls = "w kw" if k in s["hero_idx"] else "w"
            out.append(f'<span id="{sid}-w{k}" class="{cls}">{esc(w)}</span>')
        return " ".join(out)

    def wtime(s, k):
        return round(s["vo_start"] + s["_rel"][k], 3)

    def counter(sel, a, b, at, dur):
        js(f'(function(){{const o={{v:{a}}};tl.to(o,{{v:{b},duration:{dur},ease:"power2.out",onUpdate:()=>{{document.querySelector("{sel}").textContent=Math.round(o.v).toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g,".")}}}},{at:.3f});}})();')

    def typed(sel_prefix, n, at, step=0.03):
        for k in range(n):
            js(f'tl.set("#{sel_prefix}{k}",{{opacity:1}},{at + k * step:.3f});')

    def chars(text, pid):
        return "".join(f'<span id="{pid}{k}" class="ch">{esc(c)}</span>' for k, c in enumerate(text))

    def stamp_html(sid, st):
        col = {"good": GOOD, "bad": BAD}.get(st.get("color"), ACC)
        pos = f'top:{st["top"]}px;justify-content:flex-end;padding-right:110px;' if "top" in st else ""
        return f'<div id="{sid}-stamp" class="stamp" style="--c:{col};{pos}transform:rotate({st.get("rot", -8)}deg)"><span>{esc(st["text"])}</span></div>'

    _rb.make_textures(os.path.join(ROOT, "assets/img"))
    RB = _rb.Rich(_NS(js=js, place=place, pop=pop, kick=kick, whoosh=whoosh, tick=tick, wtime=wtime, esc=esc,
                      chars=chars, typed=typed, counter=counter, W=W, H=H, ACC=ACC, INK=INK, GOOD=GOOD, BAD=BAD,
                      CREAM=CREAM, SR=SR, CURSOR=CURSOR))
    if SFX_CLEAN:  # "clean" (default): no typing clicks, paper or boing; keep thud, swish and sparkle
        for _k in ("click", "paper", "boing"): RB.sfx[_k] = lambda *a, **k: np.zeros(1)
    if SFX_MIN:  # "minimal": keep only isolated accents: thud (stamps/key facts) and sparkle (CTA)
        for _k in list(RB.sfx):
            if _k not in ("thud", "sparkle"): RB.sfx[_k] = lambda *a, **k: np.zeros(1)

    # ------------------------------------------------------------ cards
    def card_subs(s, sid):
        d = s["data"]; st = s["start"]
        tiles = ""
        for k, it in enumerate(d["items"]):
            col = ["#E2552F", "#2D5BD8", "#1270C4", "#B8860B", "#0B83B5"][k % 5]
            tiles += f'''<div id="{sid}-t{k}" class="tile"><span class="ini" style="background:{col}">{esc(it["t"][0])}</span>
              <b>{esc(it["t"])}</b><small>{esc(it["sub"])}</small>
              <span class="chipwrap"><span id="{sid}-p{k}" class="chip bad">de pago</span><span id="{sid}-f{k}" class="chip good">gratis</span></span></div>'''
        h = f'<div id="{sid}-card" class="stagecard tiles">{tiles}</div>'
        for k in range(len(d["items"])):
            rot = [-6, 4, -3, 5, -4][k]
            js(f'tl.fromTo("#{sid}-t{k}",{{opacity:0,y:-140,rotation:{rot * 3}}},{{opacity:1,y:0,rotation:{rot},duration:0.5,ease:"back.out(1.5)"}},{st + 0.05 + k * 0.13:.3f});')
            js(f'tl.set("#{sid}-f{k}",{{opacity:0}},0);')
        ht = s["hero_t"]
        for k in range(len(d["items"])):
            js(f'tl.to("#{sid}-p{k}",{{opacity:0,scale:0.6,duration:0.1}},{ht + 0.12 + k * 0.06:.3f});')
            js(f'tl.fromTo("#{sid}-f{k}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.5)"}},{ht + 0.12 + k * 0.06:.3f});')
        return h

    def card_repo2(s, sid):
        d = s["data"]; st = s["start"]
        url = f'github.com/{d["owner"]}/{d["name"]}'
        h = f'''<div id="{sid}-card" class="stagecard repo">
          <div class="url"><span class="gh">{GH}</span><span class="mono">{chars(url, sid + "-u")}</span></div>
          <div class="rname"><span id="{sid}-rn">{esc(d["name"])}</span><i id="{sid}-ul"></i></div>
          <p class="rdesc">{esc(d["desc"])}</p>
          <div class="pills"><span id="{sid}-pa" class="pill star">★ <b id="{sid}-n">0</b></span>
            <span id="{sid}-pb" class="pill">{esc(d["license"])}</span>
            <span id="{sid}-pc" class="pill"><i class="dot"></i>{esc(d["lang"])}</span></div>
          <div class="swap"><span class="alt"><span>{esc(d["alt"])}</span><i id="{sid}-st"></i></span>
            <span id="{sid}-ar" class="arrow">→</span><span id="{sid}-new" class="newpill">{esc(d["name"])}<small>{esc(d.get("new_sub", "código abierto"))}</small></span></div>
        </div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:90,rotation:2}},{{opacity:1,y:0,rotation:0,duration:0.55,ease:"expo.out"}},{st + 0.3:.3f});')
        typed(f"{sid}-u", len(url), st + 0.5, 0.018)
        for k, p in enumerate("abc"):
            js(f'tl.fromTo("#{sid}-p{p}",{{opacity:0,y:20,scale:0.8}},{{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(2)"}},{st + 0.75 + k * 0.08:.3f});')
        counter(f"#{sid}-n", 0, d["stars"], st + 0.8, 1.2)
        ht, he = s["hero_t"], s["hero_end"]
        js(f'tl.fromTo("#{sid}-rn",{{color:"{INK}"}},{{color:"{ACC}",duration:0.2}},{ht:.3f});')
        js(f'tl.fromTo("#{sid}-ul",{{scaleX:0}},{{scaleX:1,duration:0.35,ease:"power3.out"}},{ht:.3f});')
        js(f'tl.fromTo("#{sid}-st",{{scaleX:0}},{{scaleX:1,duration:0.28,ease:"power2.inOut"}},{he:.3f});')
        js(f'tl.to("#{sid}-card .alt span",{{opacity:0.35,duration:0.2}},{he + 0.2:.3f});')
        js(f'tl.fromTo("#{sid}-ar",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.25,ease:"power2.out"}},{he + 0.25:.3f});')
        js(f'tl.fromTo("#{sid}-new",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2.4)"}},{he + 0.35:.3f});')
        return h

    def card_term(s, sid):
        d = s["data"]; st = s["start"]
        rows = ""
        for k, ln in enumerate(d["lines"]):
            rows += f'<div id="{sid}-l{k}" class="tl"><span class="ok">✓</span>{esc(ln)}<span class="okt">ok</span></div>'
        cmd = d["cmd"]
        h = f'''<div id="{sid}-card" class="stagecard term"><div class="bar"><i></i><i></i><i></i><span class="mono">{esc(d.get("file", "tu servidor"))}</span></div>
          <div class="cmd">$ {chars(cmd, sid + "-c")}</div>{rows}
          <div id="{sid}-pill" class="tpill">✓ {esc(d["ok"])}</div></div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:90}},{{opacity:1,y:0,duration:0.55,ease:"expo.out"}},{st + 0.3:.3f});')
        typed(f"{sid}-c", len(cmd), st + 0.6, 0.035)
        t0 = st + 0.7 + len(cmd) * 0.035
        for k in range(len(d["lines"])):
            js(f'tl.fromTo("#{sid}-l{k}",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.22,ease:"power2.out"}},{t0 + k * 0.22:.3f});')
        js(f'tl.fromTo("#{sid}-pill",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2.4)"}},{max(s["hero_end"], t0 + len(d["lines"]) * 0.22 + 0.1):.3f});')
        return h

    def cta_times(s):
        """Follow-first CTA timing, synced to the voice: SÍGUEME on its spoken word, click before the keyword."""
        st, ht = s["start"], s["hero_t"]
        ws = [w.lower().strip("¡!,.:") for w in s["words"]]
        k_sig = next((k for k, w in enumerate(ws) if w.startswith(("sígueme", "sigueme"))), None)
        k_com = next((k for k, w in enumerate(ws) if w.startswith("comenta")), None)
        t_sig = wtime(s, k_sig) if k_sig is not None else st + 0.15
        t_com = wtime(s, k_com) if k_com is not None else max(t_sig + 0.3, ht - 0.35)
        tc = max(st + 0.75, ht - 0.4)          # "Seguir" click, always before the keyword is typed
        tk = max(ht, tc + 0.3)                 # keyword typed in the comment
        return t_sig, t_com, tc, tk

    def card_versus(s, sid):
        """Hook card visible from frame 0: generic AI site (bad) vs designed site (good), both animating."""
        d = s["data"]; st = s["start"]
        a, b = d.get("bad", {}), d.get("good", {})
        h = f'''<div id="{sid}-card" class="stagecard vs">
          <div class="vsp bad" id="{sid}-pa"><span class="vtag">{esc(a.get("tag", "SIN"))}</span><b class="vt">{esc(a.get("title", ""))}</b>
            <div class="mk mkbad"><i class="g" id="{sid}-a0"><em>{esc(a.get("hero", "Welcome to the future"))}</em></i>
              <span class="row"><i id="{sid}-a1">✨</i><i id="{sid}-a2">🚀</i><i id="{sid}-a3">💡</i></span></div>
            <span class="flag" id="{sid}-af">{esc(a.get("flag", "¿HECHA CON IA?"))}</span></div>
          <div class="vsp good" id="{sid}-pb"><span class="vtag">{esc(b.get("tag", "CON"))}</span><b class="vt">{esc(b.get("title", ""))}</b>
            <div class="mk mkgood"><i class="hd" id="{sid}-b0">{esc(b.get("hero", "Estudio Nora"))}</i><i class="ln" id="{sid}-b1"></i>
              <span class="row2"><i class="ph" id="{sid}-b2"></i><i class="tx" id="{sid}-b3"></i></span></div>
            <span class="flag ok" id="{sid}-bf">{esc(b.get("flag", "✓ PROFESIONAL"))}</span></div></div>'''
        js(f'tl.set("#{sid}-card",{{opacity:1}},0);')
        js(f'tl.fromTo("#{sid}-pa",{{x:-60,rotation:-3}},{{x:0,rotation:-1.5,duration:0.5,ease:"expo.out"}},0);')
        js(f'tl.fromTo("#{sid}-pb",{{x:60,rotation:3}},{{x:0,rotation:1.2,duration:0.5,ease:"expo.out"}},0.08);')
        for k in range(4):
            js(f'tl.fromTo("#{sid}-a{k}",{{opacity:0.55,scale:0.8}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.5)"}},{0.02 + k * 0.1:.3f});')
            js(f'tl.fromTo("#{sid}-b{k}",{{opacity:0.55,y:16}},{{opacity:1,y:0,duration:0.35,ease:"expo.out"}},{0.05 + k * 0.1:.3f});')
        js(f'tl.fromTo("#{sid}-af",{{opacity:1,scale:1.5}},{{opacity:1,scale:1,duration:0.25,ease:"expo.out"}},0);')
        js(f'tl.fromTo("#{sid}-bf",{{opacity:1,scale:1.5}},{{opacity:1,scale:1,duration:0.25,ease:"expo.out"}},0.1);')
        js(f'tl.to("#{sid}-af",{{rotation:-10,duration:0.12,yoyo:true,repeat:7,ease:"sine.inOut"}},0.3);')
        js(f'tl.to("#{sid}-pa",{{opacity:0.35,filter:"grayscale(1)",duration:0.3}},{s["hero_t"]:.3f});')
        js(f'tl.to("#{sid}-pb",{{scale:1.04,duration:0.3,ease:"back.out(2)"}},{s["hero_t"]:.3f});')
        place(kick(), 0.05, 0.4)
        return h

    CLIPV = []   # <video> elements live outside the timed #layer (HyperFrames: never nest a timed video in a timed element)

    def card_clip(s, sid):
        """Pre-rendered MP4 (e.g. an Anatomy figure) in a framed card. Scene 0: visible from frame 0."""
        d = s["data"]; st = s["start"]; en = s["end"]
        tag = d.get("tag", ""); cred = d.get("credit", "")
        top, bh = d.get("top", 520), d.get("h", 610)
        h = f'''<div id="{sid}-card" class="stagecard clipcard" style="top:{top}px">
          <div class="clipbox" style="height:{bh}px;background:{d.get("bg", "#FAFAF7")}"></div></div>'''
        # optional sync: the clip's event (e.g. the click that takes it apart, at d["event"] s into the clip)
        # lands on the spoken word d["sync_word"]; done with a trim (data-media-start), never a seek.
        ms, t_ev = 0.0, None
        if "event" in d:
            ws = [w.lower().strip("¡!¿?,.:;") for w in s["words"]]
            k = next((k for k, w in enumerate(ws) if w == str(d.get("sync_word", "")).lower()), None)
            t_ev = wtime(s, k) if k is not None else s["hero_t"]
            ms = max(0.0, float(d["event"]) - (t_ev - st))
            t_ev = st + float(d["event"]) - ms
        CLIPV.append(f'<video id="{sid}-v" class="clipv" src="assets/clips/{esc(d["src"])}" muted playsinline data-media-start="{ms:.3f}" '
                     f'data-start="{st:.3f}" data-duration="{en - st:.3f}" data-track-index="{2 + len(CLIPV)}" '
                     f'data-layout-allow-overlap style="left:113px;top:{top + 3}px;width:{W - 226}px;height:{bh - 6}px"></video>')
        # overlays must sit above the video, so they also live outside #layer
        CLIPV.append(f'<div id="{sid}-ov" class="clipov" data-start="{st:.3f}" data-duration="{en - st:.3f}" data-track-index="{2 + len(CLIPV)}" '
                     f'data-layout-allow-overlap data-layout-allow-overflow style="top:{top + 3}px;height:{bh - 6}px">'
                     + (f'<span id="{sid}-tag" class="cliptag">{esc(tag)}</span>' if tag else "")
                     + (f'<span class="clipcred">{esc(cred)}</span>' if cred else "")
                     + (f'<span id="{sid}-cur" class="clipcur">{CURSOR}</span>' if t_ev is not None and d.get("cursor") else "") + '</div>')
        if t_ev is not None and d.get("cursor"):
            js(f'tl.fromTo("#{sid}-cur",{{opacity:0,x:260,y:220}},{{opacity:1,x:0,y:0,duration:0.5,ease:"power3.out"}},{t_ev - 0.6:.3f});')
            js(f'tl.to("#{sid}-cur",{{scale:0.8,duration:0.08,yoyo:true,repeat:1}},{t_ev - 0.05:.3f});')
            js(f'tl.to("#{sid}-cur",{{opacity:0,duration:0.3}},{t_ev + 0.6:.3f});')
            place(pop(), t_ev - 0.05, 0.4)
        if s.get("_i", 1) != 0:
            for sel in (f"#{sid}-card", f"#{sid}-v", f"#{sid}-ov"):
                js(f'tl.fromTo("{sel}",{{opacity:0,y:80}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{st + 0.02:.3f});')
        if tag:
            js(f'tl.fromTo("#{sid}-tag",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.4)"}},{s["hero_t"]:.3f});')
        return h

    def card_cta(s, sid):
        d = s["data"]; st = s["start"]
        kw = d["keyword"]; fol = d.get("follow", "SÍGUEME")
        fs = 118 if len(kw) <= 7 else max(78, int(118 * 7 / len(kw)))
        t_sig, t_com, tc, tk = cta_times(s)
        h = f'''<div id="{sid}-card" class="stagecard ctacard">
          <div class="ctah"><div id="{sid}-fh" class="fh1">{esc(fol)}</div>
            <div class="fh2"><span id="{sid}-fy">y comenta</span> <b id="{sid}-fk" style="font-size:{fs}px">{esc(kw)}</b></div></div>
          <div id="{sid}-prof" class="prof"><span class="logo av2">brc</span><div class="grow"><b>{esc(cfg["handle"])}</b><small>{esc(d.get("tagline", ""))}</small></div>
            <span class="btnwrap"><span id="{sid}-b1" class="btn">Seguir</span><span id="{sid}-b2" class="btn on">Siguiendo ✓</span></span></div>
          <div id="{sid}-cm" class="cm"><span class="av"></span><div><b>{esc(d.get("commenter", "tu_negocio"))}</b><p>{chars(kw, sid + "-k")}<span class="caret"></span></p></div></div>
          <div id="{sid}-doc" class="doc"><span class="dicon">PDF</span><div><b>{esc(d.get("doc", ""))}</b><small>{esc(d.get("doc_sub", ""))}</small></div><span class="send">Enviado ✓</span></div>
          <span id="{sid}-cur" class="cursor">{CURSOR}</span></div>'''
        js(f'tl.fromTo("#{sid}-fh",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:0.28,ease:"expo.in"}},{t_sig:.3f});')
        js(f'tl.fromTo("#{sid}-fy",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.25,ease:"power3.out"}},{t_com:.3f});')
        js(f'tl.fromTo("#{sid}-fk",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.28,ease:"expo.in"}},{s["hero_t"]:.3f});')
        js(f'tl.fromTo("#{sid}-prof",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.4,ease:"expo.out"}},{st + 0.2:.3f});')
        js(f'tl.set("#{sid}-b2",{{opacity:0}},0);')
        js(f'tl.fromTo("#{sid}-cur",{{opacity:0,x:200,y:200}},{{opacity:1,x:0,y:0,duration:0.45,ease:"power3.out"}},{tc - 0.45:.3f});')
        js(f'tl.to("#{sid}-cur",{{scale:0.85,duration:0.08,yoyo:true,repeat:1}},{tc:.3f});')
        js(f'tl.to("#{sid}-b1",{{opacity:0,duration:0.1}},{tc + 0.05:.3f});')
        js(f'tl.fromTo("#{sid}-b2",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{tc + 0.05:.3f});')
        js(f'tl.to("#{sid}-cur",{{opacity:0,duration:0.25}},{tc + 0.5:.3f});')
        js(f'tl.fromTo("#{sid}-cm",{{opacity:0,y:30,scale:0.92}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(1.8)"}},{tc + 0.12:.3f});')
        typed(f"{sid}-k", len(kw), tk, 0.07)
        td = max(s["hero_end"], tk + len(kw) * 0.07) + 0.3
        js(f'tl.fromTo("#{sid}-doc",{{opacity:0,x:-220,rotation:-5}},{{opacity:1,x:0,rotation:-2,duration:0.5,ease:"expo.out"}},{td:.3f});')
        place(pop(), tc, 0.4); place(kick(), t_sig + 0.26, 0.4)
        # keep the end alive while the CTA holds: pulses, the PDF flies in with confetti, keyword wiggles
        RB.confetti(540, 1000, td + 0.35, 16)
        RB.pose_events.append((td + 0.35, "celebra"))
        t = td + 0.9; k = 0
        while t < s["end"] - 0.6:
            sel = [f"#{sid}-fh", f"#{sid}-fk", f"#{sid}-doc"][k % 3]
            js(f'tl.to("{sel}",{{keyframes:[{{scale:1.08,rotation:{2 if k % 2 else -2},duration:0.12}},{{scale:1,rotation:0,duration:0.4,ease:"elastic.out(1,0.4)"}}]}},{t:.3f});')
            place(pop(), t, 0.15); t += 0.75; k += 1
        return h

    CARDSB = {**RB.cards, "clip": card_clip, "versus": card_versus, "subs": card_subs, "repo2": card_repo2, "term": card_term, "cta": card_cta}

    # ------------------------------------------------------------ halftone wipe (one shared dot field)
    SP = 72; COLS, ROWS = W // SP + 1, H // SP + 1
    dots = "".join(f'<circle class="htc" cx="{c * SP + SP / 2}" cy="{r * SP + SP / 2}" r="0"/>' for r in range(ROWS) for c in range(COLS))

    def halftone(at, color, frm):
        """Dots grow from one corner to cover the frame by `at`, then shrink away from the same corner."""
        js(f'tl.set("#ht",{{attr:{{fill:"{color}"}}}},{at - 0.3:.3f});')
        js(f'tl.fromTo(".htc",{{attr:{{r:0}}}},{{attr:{{r:{SP * 0.74:.1f}}},duration:0.12,ease:"power2.in",stagger:{{grid:[{ROWS},{COLS}],from:"{frm}",amount:0.14}},immediateRender:false}},{at - 0.26:.3f});')
        js(f'tl.to(".htc",{{attr:{{r:0}},duration:0.14,ease:"power2.out",stagger:{{grid:[{ROWS},{COLS}],from:"{frm}",amount:0.14}}}},{at + 0.01:.3f});')

    def hl_size(s, i):
        """Long sentences (re-hooks + loop phrase) shrink so they stay in 2-3 lines above the card."""
        n = len(s.get("text", ""))
        if i == 0 or n <= 50: return ""
        if s.get("card") == "cta": return ' style="font-size:42px"'  # CTA card sits right below: keep 2 lines
        if n <= 58: return ""
        return f' style="font-size:{52 if n <= 68 else 46}px"'

    # ------------------------------------------------------------ build scenes
    stage, tops, chips, stamps = [], [], [], []
    ck_items = [s for s in scenes if "check" in s]
    step_n = sum(1 for s in scenes if s.get("block") == "step")
    step_i = 0
    corners = ["end", "start", "edges", "end", "start", "edges", "end", "start"]
    bgnow = CREAM
    for i, s in enumerate(scenes):
        sid = f"s{i}"; st = s["start"]; en = st + s["dur"]
        s["_i"] = i; s["end"] = en
        dark = s.get("theme") == "dark"
        # sentence on top
        chap = s.get("chapter") or (s.get("check") or s.get("title") or ("el gancho" if i == 0 else ("comenta" if s.get("card") == "cta" else s.get("label", "").strip("/ ")))).lower()
        chap_txt = f"// {i + 1:02d} · {chap}"
        tops.append(f'<div id="{sid}-top" class="top {"dk" if dark else ""} {"hook" if i == 0 else ""}"><div class="lbl chap">{chars(chap_txt, sid + "-lc")}</div><h1 class="hl"{hl_size(s, i)}>{words_html(s, sid)}</h1></div>')
        typed(f"{sid}-lc", len(chap_txt), st + (0.0 if i == 0 else 0.12), 0.018)
        hook0 = i == 0 and cfg.get("hook_instant", True)
        for k in range(len(s["words"])):
            t = wtime(s, k)
            if hook0:  # first frame already carries the whole hook sentence; hero word pulses when spoken
                js(f'tl.set("#{sid}-w{k}",{{opacity:1}},0);')
                if k in s["hero_idx"]:
                    js(f'tl.to("#{sid}-w{k}",{{keyframes:[{{scale:1.35,duration:0.14,ease:"power2.out"}},{{scale:1,duration:0.22,ease:"back.out(2)"}}]}},{s["hero_t"]:.3f});')
                continue
            if k in s["hero_idx"]:  # key word lands a beat (0.3 s) before it is said, never before the previous word
                h0 = s["hero_idx"][0]
                t_kw = max(wtime(s, h0 - 1) + 0.06 if h0 > 0 else st, s["hero_t"] - 0.3)
                js(f'tl.fromTo("#{sid}-w{k}",{{opacity:0,scale:1.6,rotation:-4,filter:"blur(10px)"}},{{opacity:1,scale:1,rotation:0,filter:"blur(0px)",duration:0.34,ease:"back.out(2.6)"}},{t_kw + 0.05 * (k - h0):.3f});')
            else:
                js(f'tl.fromTo("#{sid}-w{k}",{{opacity:0,y:14,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.2,ease:"power3.out"}},{t:.3f});')
        js(f'tl.set("#{sid}-top",{{opacity:1}},{st:.3f});tl.set("#{sid}-top",{{opacity:0}},{en:.3f});')
        js(f'tl.set("#{sid}-top .lbl",{{opacity:0.5}},0);')
        # stage block
        title = s.get("title")
        th = ""
        if title:
            th = f'<div id="{sid}-ttl" class="ttl {"red" if s.get("block") == "alert" else ""}">{esc(title)}</div>'
            js(f'tl.fromTo("#{sid}-ttl",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.45,ease:"power3.out"}},{st + 0.55:.3f});')
        _n0 = len(JS)
        stage.append(f'<div id="{sid}-blk" class="blk {"withbadge" if s.get("block") == "step" else ""}">{th}{CARDSB[s["card"]](s, sid)}</div>')
        if hook0:  # frame 0 = thumbnail: the hook card is already in place at t=0 (no entrance tween)
            import re as _re
            for _k in range(_n0, len(JS)):
                if JS[_k].startswith(f'tl.fromTo("#{sid}-card",'):
                    JS[_k] = f'tl.set("#{sid}-card",{{opacity:1,x:0,y:0,scale:1,rotation:0}},0);'
        RB.noc = s.get("card") == "clip"
        RB.beats(s, sid)
        js(f'tl.set("#{sid}-blk",{{opacity:0}},0);tl.set("#{sid}-blk",{{opacity:1}},{st:.3f});tl.set("#{sid}-blk",{{opacity:0}},{en:.3f});')
        # transition into this block
        if i > 0 and s.get("block") in ("step", "alert", "end"):
            nb = DARK if dark else CREAM
            tr = s.get("transition") or ("whip" if (s.get("block") == "step" and i % 2 == 0) else "halftone")
            if s.get("card") == "clip" or scenes[i - 1].get("card") == "clip": tr = "halftone"
            if tr == "whip":
                RB.whip(f"s{i - 1}", sid, st)
            else:
                halftone(st, INK if nb == CREAM else (CREAM if bgnow == DARK else INK), corners[i % len(corners)])
                place(whoosh(0.6), st - 0.45, 0.25) if SFX_FULL else (place(RB.sfx["swish"](0.24), st - 0.26, 0.45) if SFX_PUNCH else None)
            if SFX_PUNCH:  # every transition lands on a hit: bong on new items, crash on alerts and the CTA
                place(crash() if s.get("block") in ("alert", "end") else bong(), st, 0.32 if s.get("block") != "end" else 0.3)
                if s.get("block") == "end": place(riser(0.6), st - 0.6, 0.22)
            if nb != bgnow:
                js(f'tl.set("#bg",{{backgroundColor:"{nb}"}},{st:.3f});tl.set("#brand",{{color:"{"#fff" if nb == DARK else INK}"}},{st:.3f});tl.set("#grid",{{opacity:{0.3 if nb == DARK else 1}}},{st:.3f});')
                bgnow = nb
        if s.get("block") == "step":
            step_i += 1
            dots_ = "".join(f'<i class="{"on" if k < step_i else ""}"></i>' for k in range(step_n))
            chips.append(f'<div id="{sid}-chip" class="chip0"><b>{step_i}</b><div class="cdots">{dots_}</div></div>')
            js(f'tl.set("#{sid}-chip",{{opacity:0}},0);')
            js(f'tl.fromTo("#{sid}-chip",{{opacity:1,scale:0}},{{scale:1,duration:0.32,ease:"back.out(2.2)"}},{st - 0.12:.3f});')
            js(f'tl.to("#{sid}-chip",{{x:-384,y:-398,scale:0.42,duration:0.45,ease:"power3.inOut"}},{st + 0.45:.3f});')
            js(f'tl.to("#{sid}-chip .cdots",{{opacity:0,duration:0.15}},{st + 0.45:.3f});')
            js(f'tl.set("#{sid}-chip",{{opacity:0}},{en:.3f});')
            place(pop(), st - 0.1, 0.4)
        if "stamp" in s:
            sp = s["stamp"]
            at = s["hero_t"] + 0.1 if sp.get("at") == "hero" else st + float(sp.get("at", 0.6))
            stamps.append(stamp_html(sid, sp))
            js(f'tl.set("#{sid}-stamp",{{opacity:0}},0);')
            js(f'tl.fromTo("#{sid}-stamp",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:0.26,ease:"expo.in"}},{at:.3f});')
            js(f'tl.to("#stage",{{keyframes:[{{x:-10,y:6,duration:0.04}},{{x:8,y:-5,duration:0.04}},{{x:-4,y:2,duration:0.04}},{{x:0,y:0,duration:0.04}}]}},{at + 0.26:.3f});')
            js(f'tl.to("#{sid}-stamp",{{opacity:0,scale:0.9,duration:0.2}},{min(en - 0.05, at + float(sp.get("hold", 1.3))):.3f});')
            place(kick(), at + 0.24, 0.55); place(whoosh(0.25), at, 0.15); place(RB.sfx["thud"](), at + 0.24, 0.4)
            if SFX_PUNCH: place(crash(), at + 0.24, 0.3)
            RB.splatter(540, sp.get("top", 800) + 90, at + 0.25, {"good": GOOD, "bad": BAD}.get(sp.get("color"), ACC), n=12, spread=320)
            RB.pose_events.append((at + 0.2, "sorpresa"))

    # ------------------------------------------------------------ early follow ask (optional)
    ft = cfg.get("follow_toast")
    ft_html = ""
    if ft:
        at = float(ft.get("at", 6)); hold = float(ft.get("hold", 2.2))
        ft_html = f'<div id="ftoast">{esc(ft.get("text", "Sígueme para más 🤖"))}</div>'
        js(f'tl.fromTo("#ftoast",{{opacity:0,y:30,scale:0.8}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(2.2)"}},{at:.3f});')
        js(f'tl.to("#ftoast",{{opacity:0,y:-20,duration:0.25}},{at + hold:.3f});')
        place(pop(), at, 0.3)

    # ------------------------------------------------------------ persistent checklist
    ck_rows = "".join(f'''<div id="ck{k}" class="ckr"><span class="box"><svg viewBox="0 0 24 24"><path id="ckp{k}" d="M5 12.5l4.2 4.2L19 7" pathLength="1"/></svg></span>{esc(s["check"])}</div>''' for k, s in enumerate(ck_items))
    first_ck = next((s for s in scenes if "check" in s), None)
    if first_ck:
        js(f'tl.fromTo("#ck",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.5,ease:"expo.out"}},{first_ck["start"] + 0.4:.3f});')
        for k, s in enumerate(ck_items):
            at = s["hero_end"] + 0.55
            js(f'tl.set("#ckp{k}",{{strokeDashoffset:1}},0);')
            js(f'tl.to("#ck{k} .box",{{backgroundColor:"{ACC}",borderColor:"{ACC}",scale:1.25,duration:0.12}},{at:.3f});tl.to("#ck{k} .box",{{scale:1,duration:0.2}},{at + 0.12:.3f});')
            js(f'tl.to("#ckp{k}",{{strokeDashoffset:0,duration:0.25,ease:"power2.out"}},{at + 0.04:.3f});')
            js(f'tl.to("#ck{k}",{{color:"{INK}",duration:0.2}},{at:.3f});')
            js(f'tl.set("#ckn",{{textContent:"{k + 1}/{len(ck_items)}"}},{at:.3f});')
            place(pop(), at, 0.22)
        last = ck_items[-1]["hero_end"] + 0.6
        js(f'tl.to("#ckn",{{backgroundColor:"{GOOD}",color:"#06240f",duration:0.25}},{last:.3f});')

    # ------------------------------------------------------------ mascot: acting, lip sync, blinking, secondary motion
    P = _mascot.POSES
    cur = dict(P["idle"])
    def to_pose(name, at, dur=0.26):
        nonlocal cur
        nxt = dict(P[name])
        frm = ",".join(f"{k}:{v}" for k, v in cur.items()); too = ",".join(f"{k}:{v}" for k, v in nxt.items())
        js(f'tl.fromTo(R,{{{frm}}},{{{too},duration:{dur},ease:"back.out(1.9)",onUpdate:rig,immediateRender:false}},{at:.3f});')
        # secondary motion: antenna spring + a quick squash/stretch on every new pose
        js(f'tl.fromTo(R,{{ant:{14 if (int(at * 10) % 2) else -14}}},{{ant:0,duration:0.9,ease:"elastic.out(1.2,0.25)",onUpdate:rig,immediateRender:false}},{at:.3f});')
        js(f'tl.fromTo(R,{{sq:{nxt["sq"] * 0.93:.3f}}},{{sq:{nxt["sq"]},duration:0.4,ease:"elastic.out(1,0.35)",onUpdate:rig,immediateRender:false}},{at + 0.04:.3f});')
        cur = nxt
    sched = []
    for s in scenes:
        for when, name in s.get("poses", []):
            t = {"start": s["start"] + 0.05, "hero": s["hero_t"], "end": s["hero_end"] + 0.35}.get(when)
            if t is None: t = s["start"] + float(when)
            sched.append((t, name))
    for s in scenes:
        if s["card"] == "cta" and not any(n == "saludo" for _, n in s.get("poses", [])):
            sched.append((cta_times(s)[2] - 0.25, "saludo"))
    sched += [(t, n) for t, n in RB.pose_events if n in P]
    # automatic acting: a new gesture every ~1.2-1.7 s wherever the script did not ask for one
    if cfg.get("auto_acting", True):
        cycle = ["explica", "señalar", "dos_manos", "mira", "idle", "inclina", "explica", "arriba", "idle", "señalar"]
        taken = sorted(t for t, _ in sched); ci = 0
        for s in scenes:
            if s["card"] == "cta": continue
            q = "?" in s.get("text", "")
            t = s["start"] + 0.55
            while t < s["end"] - 0.45:
                if all(abs(t - u) > 0.8 for u in taken):
                    name = "pensar" if (q and t < s["hero_t"]) else cycle[ci % len(cycle)]; ci += 1
                    sched.append((t, name)); taken.append(t); taken.sort()
                t += 1.2 + 0.5 * _rb.h01(t, ci)
    last_t = -9
    for t, name in sorted(sched):
        if t - last_t < 0.3: continue  # never fight two poses at once
        to_pose(name, t); last_t = t
        if name == "saludo":  # wave the raised hand a few times
            a = cur["bF"]
            js(f'tl.fromTo(R,{{bF:{a}}},{{bF:{a - 34},duration:0.22,ease:"sine.inOut",yoyo:true,repeat:5,onUpdate:rig,immediateRender:false}},{t + 0.3:.3f});')
        if name == "celebra":  # little jump
            js(f'tl.fromTo(R,{{bob:0}},{{bob:-36,duration:0.18,ease:"power2.out",yoyo:true,repeat:3,onUpdate:rig,immediateRender:false}},{t:.3f});')
    for t, ex, ey in RB.look_events:  # eyes dart to whatever just happened on screen
        js(f'tl.fromTo(R,{{look_x:0,look_y:0}},{{look_x:{ex},look_y:{ey},duration:0.12,ease:"power2.out",onUpdate:rig,immediateRender:false}},{t:.3f});')
        js(f'tl.to(R,{{look_x:0,look_y:0,duration:0.25,ease:"power2.inOut",onUpdate:rig}},{t + 0.7:.3f});')
    # lip sync from the real voice: mouth opening = voice loudness at 25 fps
    fps_m = 25; hop = SR // fps_m
    env_ = np.array([np.sqrt(np.mean(vo[k:k + hop] ** 2)) for k in range(0, len(vo) - hop, hop)])
    ref = np.percentile(env_[env_ > 1e-4], 90) if np.any(env_ > 1e-4) else 1
    mo = np.clip((env_ / ref - 0.12) / 0.75, 0, 1)
    mo = np.round(np.maximum(mo, np.concatenate([[0], mo[:-1]]) * 0.55), 2)  # a bit of hold so it does not flicker
    js("const MO=[" + ",".join(f"{v:g}" for v in mo) + "];const LS={t:0};")
    js(f'tl.to(LS,{{t:{TOTAL},duration:{TOTAL},ease:"none",onUpdate:()=>{{R.mouth=MO[Math.min(MO.length-1,Math.round(LS.t*{fps_m}))]||0;rig();}}}},0);')
    t = 1.7
    while t < TOTAL - 0.3:
        js(f'tl.fromTo(R,{{blink:0}},{{blink:1,duration:0.06,yoyo:true,repeat:{3 if int(t) % 3 == 0 else 1},onUpdate:rig,immediateRender:false}},{t:.3f});')
        t += 2.3 if int(t * 10) % 2 else 3.1
    reps = int(TOTAL / 0.8) + 1
    js(f'tl.fromTo(R,{{bob:0}},{{bob:-10,duration:0.8,ease:"sine.inOut",yoyo:true,repeat:{reps},onUpdate:rig}},0);')

    # ------------------------------------------------------------ audio (template SFX are on top of the shared bed)
    write_wav(os.path.join(ROOT, "assets/audio/fx.wav"), mix)

    SEL = ".repo,.tile,.vsp,#ck,.prof,.cm,.doc,.slots,.chartc,.ne,.igp,.cl"
    pre = lambda suf: ",".join(x + suf for x in SEL.split(","))
    RICH_CSS = _rb.CSS + (f"{SEL}{{isolation:isolate;background:transparent !important}}"
                          ".tile,.prof,.cm,.doc,.ne,.vsp{position:relative}"
                          f'{pre("::before")}{{content:"";position:absolute;inset:0;transform:translate(20px,24px);border-radius:inherit;z-index:-2;pointer-events:none;'
                          'background-image:radial-gradient(circle,#141518 1.7px,transparent 2.3px);background-size:8px 8px;opacity:.5}'
                          f'{pre("::after")}{{content:"";position:absolute;inset:0;border-radius:inherit;z-index:-1;background:var(--cbg,#fff);pointer-events:none}}'
                          ".tl{}")
    page = f'''<!doctype html>
<html lang="es" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2");}}
@font-face{{font-family:"BRC Mono";src:url("assets/fonts/jbmono.woff2") format("woff2");}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter500.woff2") format("woff2");font-weight:500;}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
@font-face{{font-family:"BRC Serif";src:url("assets/fonts/iserif-it.woff2") format("woff2");font-style:italic;}}
@font-face{{font-family:"BRC Serif";src:url("assets/fonts/iserif-it-ext.woff2") format("woff2");font-style:italic;unicode-range:U+0100-02AF;}}
@font-face{{font-family:"BRC Display";src:url("assets/fonts/anton.woff2") format("woff2");}}
@font-face{{font-family:"BRC Display";src:url("assets/fonts/anton-ext.woff2") format("woff2");unicode-range:U+0100-02AF;}}
:root{{--acc:{ACC};--good:{GOOD};--bad:{BAD};--ink:{INK};--paper:{CREAM}}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--paper)}}
#root{{position:relative;width:100%;height:100%;font-family:"BRC Inter",sans-serif;color:var(--ink)}}
#bg{{position:absolute;inset:0;background:var(--paper)}}
#grid{{position:absolute;inset:0;background-image:linear-gradient(#14151809 2px,transparent 2px),linear-gradient(90deg,#14151809 2px,transparent 2px);background-size:90px 90px}}
.mono{{font-family:"BRC Mono";font-size:26px;letter-spacing:.04em}}
#brand{{display:none;position:absolute;right:56px;top:52px;display:flex;align-items:center;gap:12px;font:700 28px "BRC Mono";letter-spacing:.08em;opacity:.8}}
#brand .logo{{width:44px;height:44px;border-radius:13px;font-size:21px;background:var(--acc)}}
.logo{{display:grid;place-items:center;color:#fff;font-family:"Cal Sans";letter-spacing:-.04em;background:var(--ink)}}
.top{{position:absolute;left:110px;right:110px;top:270px;opacity:0}}
.top .lbl{{display:none}}
.top.dk{{color:#fff}}
.hl{{font:700 60px/1.12 "BRC Inter";letter-spacing:-.025em}}
.w{{display:inline-block;opacity:0}}
.top.hook .hl{{font-size:70px}} .top.hook .w.kw{{font-size:96px}}
.w.kw{{font-family:"BRC Serif";font-style:italic;font-weight:400;font-size:78px;letter-spacing:-.01em;color:var(--acc);line-height:.9}}
#stage{{position:absolute;left:0;top:0;width:{W}px;height:{H}px}}
.blk{{position:absolute;inset:0;opacity:0}}
.ttl{{position:absolute;left:110px;top:500px;padding-top:20px;font:400 96px/1 "BRC Display";letter-spacing:.005em;text-transform:uppercase}}
.blk.withbadge .ttl{{left:220px}}
.ttl.red{{color:var(--bad)}}
.stagecard{{position:absolute;left:110px;right:110px;top:645px}}
.tiles{{top:560px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px 20px}}
.tile{{background:#fff;border:3px solid var(--ink);border-radius:28px;padding:26px 20px;box-shadow:8px 10px 0 var(--ink);display:flex;flex-direction:column;align-items:flex-start;gap:8px;opacity:0}}
.tile .ini{{width:76px;height:76px;border-radius:22px;display:grid;place-items:center;color:#fff;font:400 44px "Cal Sans";border:3px solid var(--ink)}}
.tile b{{font:700 34px "BRC Inter";margin-top:6px}} .tile small{{font:500 28px "BRC Inter";opacity:.7}}
.chipwrap{{display:inline-grid;margin-top:6px}} .chipwrap>*{{grid-area:1/1}}
.chip{{font:700 28px "BRC Inter";padding:8px 16px;border-radius:99px;white-space:nowrap}}
.chip.bad{{background:color-mix(in srgb,var(--bad) 15%,#fff);color:var(--bad)}}
.chip.good{{background:color-mix(in srgb,var(--good) 18%,#fff);color:#13803f}}
.repo{{background:#fff;border:3px solid var(--ink);border-radius:34px;padding:30px 34px;box-shadow:10px 12px 0 var(--ink);opacity:0}}
.url{{display:flex;align-items:center;gap:14px;opacity:.7}} .gh svg{{width:38px;height:38px}}
.ch{{opacity:0;white-space:pre}}
.rname{{position:relative;display:inline-block;font:400 84px/1.05 "Cal Sans";letter-spacing:-.03em;margin-top:18px}}
.rname i{{position:absolute;left:0;right:0;bottom:-4px;height:10px;border-radius:9px;background:var(--acc);transform-origin:left;transform:scaleX(0)}}
.rdesc{{font:500 32px/1.3 "BRC Inter";opacity:.72;margin-top:16px}}
.pills{{display:flex;gap:14px;margin-top:26px;flex-wrap:wrap}}
.pill{{display:inline-flex;align-items:center;gap:10px;font:700 28px "BRC Inter";padding:12px 22px;border-radius:99px;background:#F1EEE7;border:2px solid #1415181a;opacity:0}}
.pill.star{{background:#FFF4CF;border-color:#E9B400}} .pill .dot{{width:16px;height:16px;border-radius:50%;background:#3178C6}}
.swap{{display:flex;align-items:center;gap:22px;margin-top:24px;padding-top:22px;border-top:3px dashed #1415182a}}
.alt{{position:relative;font:700 44px "BRC Inter"}} .alt i{{position:absolute;left:-6px;right:-6px;top:52%;height:6px;background:var(--bad);transform-origin:left;transform:scaleX(0);border-radius:4px}}
.arrow{{font:700 48px "BRC Inter";opacity:0}}
.newpill{{display:flex;flex-direction:column;font:400 44px/1 "Cal Sans";background:var(--acc);color:#fff;padding:16px 24px;border-radius:22px;border:3px solid var(--ink);opacity:0}}
.newpill small{{font:700 24px "BRC Mono";opacity:.8;margin-top:6px;letter-spacing:.05em}}
.term{{background:#0E0F12;color:#E8E8E8;border:3px solid #ffffff22;border-radius:30px;padding:0 0 30px;overflow:hidden;font:500 32px "BRC Mono";box-shadow:0 30px 80px #0008;opacity:0}}
.term .bar{{display:flex;align-items:center;gap:10px;padding:20px 24px;background:#ffffff0c;margin-bottom:22px}} .term .bar i{{width:18px;height:18px;border-radius:50%;background:#ffffff30}} .term .bar span{{margin-left:12px;opacity:.75;font-size:28px}}
.cmd{{padding:0 30px 14px;color:#fff}} .tl{{padding:6px 30px;display:flex;gap:16px;opacity:0}} .tl .ok{{color:var(--good)}} .tl .okt{{margin-left:auto;color:var(--good)}}
.tpill{{margin:24px 30px 0;display:inline-block;font:700 30px "BRC Inter";background:var(--good);color:#06240f;padding:16px 26px;border-radius:99px;opacity:0}}
.clipcard{{opacity:1}}
.clipbox{{position:relative;border:3px solid var(--ink);border-radius:34px;box-shadow:10px 12px 0 var(--ink);overflow:hidden;display:grid;place-items:center}}
.clipcur{{position:absolute;left:52%;top:46%;opacity:0}} .clipcur svg{{width:84px;height:84px}}
.clipov{{position:absolute;left:113px;width:{W - 226}px;z-index:16;pointer-events:none}}
.clipv{{position:absolute;z-index:15;object-fit:contain;border-radius:31px}}
.cliptag{{position:absolute;right:22px;top:22px;z-index:24;white-space:nowrap;font:700 30px "BRC Inter";background:var(--acc);color:#fff;padding:12px 22px;border-radius:99px;border:3px solid var(--ink);opacity:0}}
.clipcred{{position:absolute;right:20px;bottom:16px;z-index:24;font:500 22px "BRC Mono";color:#141518;background:#ffffffd0;padding:6px 12px;border-radius:10px;white-space:nowrap}}
.ctacard{{top:450px}}
.ctah{{margin-bottom:16px}}
.fh1{{font:400 118px/0.98 "BRC Display";color:var(--acc);letter-spacing:.01em;opacity:0;transform-origin:left center}}
.fh2{{display:flex;align-items:center;gap:22px;margin-top:6px;white-space:nowrap}}
.fh2 span{{font:700 54px "BRC Inter";letter-spacing:-.02em;opacity:0}}
.fh2 b{{font-family:"BRC Display";font-weight:400;line-height:1;color:#fff;background:var(--acc);border:4px solid var(--ink);border-radius:22px;padding:6px 22px 10px;box-shadow:6px 7px 0 var(--ink);opacity:0}}
.prof{{display:flex;align-items:center;gap:20px;width:860px;padding:16px 20px;border-radius:28px;background:#fff;border:3px solid var(--ink);box-shadow:6px 8px 0 var(--ink);opacity:0}}
.prof .av2{{width:78px;height:78px;border-radius:50%;font-size:30px;background:var(--acc)}}
.prof b{{font:700 32px "BRC Inter"}} .prof small{{display:block;font:500 28px "BRC Inter";opacity:.6}} .grow{{flex:1}}
.btnwrap{{display:inline-grid}} .btnwrap>*{{grid-area:1/1}}
.btn{{font:700 30px "BRC Inter";padding:16px 30px;border-radius:16px;background:var(--acc);color:#fff;text-align:center;white-space:nowrap}} .btn.on{{background:#ECE9E2;color:var(--ink)}}
.cm{{display:flex;gap:20px;align-items:center;width:640px;margin-top:14px;padding:16px 24px;border-radius:28px;background:#fff;border:3px solid var(--ink);box-shadow:6px 8px 0 var(--ink);opacity:0}}
.cm .av{{width:70px;height:70px;border-radius:50%;background:linear-gradient(135deg,#ffb36b,#ff6a8a);border:3px solid var(--ink)}}
.cm b{{font:700 28px "BRC Inter";opacity:.6}} .cm p{{font:400 58px/1.05 "Cal Sans";color:var(--acc);display:flex;align-items:center}}
.caret{{width:5px;height:54px;background:var(--acc);margin-left:6px}}
.doc{{display:flex;gap:20px;align-items:center;margin:14px 0 0 60px;width:780px;padding:16px 24px;border-radius:26px;background:#fff;border:3px solid var(--ink);box-shadow:6px 8px 0 var(--ink);opacity:0}}
.doc .dicon{{width:66px;height:80px;border-radius:12px;background:var(--bad);color:#fff;display:grid;place-items:center;font:700 26px "BRC Mono";border:3px solid var(--ink)}}
.doc b{{font:700 32px "BRC Inter"}} .doc small{{display:block;font:500 28px "BRC Inter";opacity:.6;margin-top:2px}} .doc .send{{margin-left:auto;font:700 28px "BRC Inter";color:#13803f;white-space:nowrap}}
.cursor{{position:absolute;left:740px;top:300px;opacity:0;z-index:5}}
.vs{{top:590px;display:flex;flex-direction:column;gap:30px}}
.vsp{{position:relative;background:#fff;border:3px solid var(--ink);border-radius:30px;padding:18px 22px 20px;box-shadow:7px 9px 0 var(--ink)}}
.vsp.bad{{border-color:var(--bad);box-shadow:7px 9px 0 var(--bad)}} .vsp.good{{border-color:#13803f;box-shadow:7px 9px 0 #13803f}}
.vtag{{font:400 34px "BRC Display";padding:2px 14px 4px;border-radius:10px;color:#fff;background:var(--bad);margin-right:14px}} .good .vtag{{background:#13803f}}
.vt{{font:700 34px "BRC Inter"}}
.mk{{margin-top:12px;height:170px;border-radius:18px;overflow:hidden;position:relative}}
.mkbad{{background:#EEF0FF}} .mkbad .g{{position:absolute;left:14px;right:14px;top:12px;height:80px;border-radius:14px;background:linear-gradient(90deg,#7B61FF,#00C2FF);display:grid;place-items:center}}
.mkbad .g em{{font:700 34px "BRC Inter";color:#fff;font-style:normal}}
.mkbad .row{{position:absolute;left:14px;right:14px;bottom:12px;display:flex;gap:12px}} .mkbad .row i{{flex:1;height:58px;border-radius:12px;background:#fff;display:grid;place-items:center;font-size:30px;font-style:normal;box-shadow:0 4px 12px #7B61FF33}}
.mkgood{{background:#F4F0E8}} .mkgood .hd{{position:absolute;left:18px;top:14px;font:italic 400 72px "BRC Serif";font-style:italic;color:var(--ink)}}
.mkgood .ln{{position:absolute;left:18px;top:104px;width:200px;height:6px;background:var(--acc);border-radius:3px}}
.mkgood .row2 .ph{{position:absolute;right:16px;top:14px;width:270px;height:142px;border-radius:12px;background:linear-gradient(160deg,#1C1D21,#3a3550)}}
.mkgood .row2 .tx{{position:absolute;left:18px;top:124px;width:330px;height:32px;border-radius:6px;background:repeating-linear-gradient(#14151833 0 6px,transparent 6px 12px)}}
.flag{{position:absolute;right:18px;top:-24px;font:400 40px "BRC Display";color:#fff;background:var(--bad);padding:4px 16px 6px;border-radius:12px;border:3px solid var(--ink);transform:rotate(-6deg)}}
.flag.ok{{background:#13803f;transform:rotate(4deg)}}
#ftoast{{position:absolute;left:452px;top:1250px;z-index:23;font:700 34px "BRC Inter";color:#fff;background:var(--acc);border:3px solid var(--ink);border-radius:22px;padding:12px 24px;box-shadow:5px 6px 0 var(--ink);opacity:0;white-space:nowrap}}
.chip0{{position:absolute;left:430px;top:850px;width:220px;height:240px;border-radius:52px;background:var(--ink);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 0 0 8px #ffffff,0 30px 60px #0005;opacity:0;z-index:45}}
.chip0 b{{font:400 150px/1 "BRC Display"}} .cdots{{display:flex;gap:10px;margin-top:12px}} .cdots i{{width:14px;height:14px;border-radius:50%;background:#ffffff40}} .cdots i.on{{background:var(--bad)}}
.stamp{{position:absolute;left:0;right:0;top:800px;display:flex;justify-content:center;opacity:0;z-index:25;pointer-events:none}}
.stamp span{{font:400 150px/1 "BRC Display";color:var(--c);padding:10px 34px 16px;border:12px solid var(--c);border-radius:26px;background:#ffffffe6;letter-spacing:.01em;box-shadow:0 20px 50px #0003}}
#ck{{position:absolute;left:440px;top:1180px;width:440px;background:#fff;border:3px solid var(--ink);border-radius:30px;padding:22px 26px 14px;box-shadow:8px 10px 0 var(--ink);opacity:0;z-index:20}}
#ck .h{{display:flex;justify-content:space-between;align-items:center;font:700 26px "BRC Mono";letter-spacing:.06em;margin-bottom:8px}}
#ckn{{font:700 28px "BRC Mono";padding:4px 14px;border-radius:99px;background:#F1EEE7}}
.ckr{{display:flex;align-items:center;gap:16px;font:700 30px "BRC Inter";height:44px;color:#141518a6}}
.box{{width:34px;height:34px;border-radius:10px;border:3px solid #14151855;display:grid;place-items:center}}
.box svg{{width:26px;height:26px}} .box path{{fill:none;stroke:#fff;stroke-width:3.6;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1}}
#masc{{position:absolute;left:96px;top:1150px;width:330px;height:667px;z-index:22}} #masc svg{{width:330px;height:667px}}
#ht{{position:absolute;inset:0;z-index:40;pointer-events:none}} #brand{{display:none !important}}
#bg,#grid{{z-index:-3}}
.repo,.tile,.vsp,#ck,.prof,.cm,.doc{{isolation:isolate}}
.stamp span{{-webkit-mask-image:url("assets/img/grunge.png");mask-image:url("assets/img/grunge.png");-webkit-mask-size:520px;mask-size:520px}}
{RICH_CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="layer" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg"></div><div id="grid"></div><div id="grain"></div>
  <div id="brand"><span class="logo">brc</span>BRC STUDIO</div>
  <div id="cam">{"".join(tops)}
  <div id="stage">{"".join(stage)}{"".join(stamps)}</div></div>
  <div id="ck"><div class="h"><span>{esc(cfg.get("checklist_title", ""))}</span><span id="ckn">0/{len(ck_items)}</span></div>{ck_rows}</div>
  <div id="masc">{_mascot.svg(ACC)}</div>
  <div id="fxl">{"".join(RB.fx_html)}</div>
  {ft_html}
  {"".join(chips)}
  <div id="streak"></div>
  <svg id="ht" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{dots}</svg>
</div>
{"".join(CLIPV)}
<audio id="voice" src="assets/audio/voice.wav" data-start="0" data-volume="1"></audio>
<audio id="fx" src="assets/audio/fx.wav" data-start="0" data-volume="0.9"></audio>
</div>
<script>
{_mascot.render_js()}
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(JS)}
rig();
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>'''
    open(os.path.join(ROOT, "index.html"), "w").write(page)
    json.dump({"total": TOTAL, "scenes": [{k: s[k] for k in ("start", "dur", "hero_t")} for s in scenes]}, open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
    print("built (base)", TOTAL, "s")


GH = '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12 .5a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.1c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.9 1.3 1.9 1.3 1.1 1.8 2.9 1.3 3.6 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.4 11.4 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.7 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .5z"/></svg>'
CURSOR = '<svg viewBox="0 0 24 24" width="64" height="64"><path d="M4 2l15 11-6.5 1.2 3.8 7.3-2.7 1.4-3.8-7.4L5 20z" fill="#111" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>'
