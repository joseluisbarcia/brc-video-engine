# BRC "editor oscuro" template ("template": "dark").
# Navy + gold, word-synced captions in pages with an editor-style selection box on the spoken word,
# persistent 01/02/03 progress pills, push transitions between cards and a gold razor wipe before each numbered step.
# exec'd by build.py; uses its globals (cfg, B, W, H, TOTAL, mix, place, pop, whoosh, kick, write_wav...).

NEED_DARK = {"hook": 0.8, "machine": 1.6, "three": 1.3, "num": 0.35, "ficha": 1.8, "diff": 1.7, "render": 2.2, "human": 1.6, "cta": 3.0}
DK_LEAD = {"num": 0.3}

GH = '<svg viewBox="0 0 24 24" width="30" height="30"><path fill="currentColor" d="M12 .5a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.1c-3.3.7-4-1.6-4-1.6-.6-1.4-1.4-1.8-1.4-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.9 1.3 1.9 1.3 1.1 1.8 2.9 1.3 3.6 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.4 11.4 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.7 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 12 .5z"/></svg>'
CUR = '<svg viewBox="0 0 24 24" width="60" height="60"><path d="M4 2l15 11-6.5 1.2 3.8 7.3-2.7 1.4-3.8-7.4L5 20z" fill="#fff" stroke="#0B1020" stroke-width="1.4" stroke-linejoin="round"/></svg>'


def build_dark():
    NAVY, NAVY2, GOLD = "#0B1020", "#141C33", cfg.get("gold", "#F5B841")
    GOOD, BAD = B["good"], B["bad"]
    scenes = cfg["scenes"]
    JS = []; js = JS.append; esc = html.escape

    def wt(s, k): return round(s["vo_start"] + s["_rel"][k], 3)

    def chars(text, pid): return "".join(f'<span id="{pid}{k}" class="ch">{esc(c)}</span>' for k, c in enumerate(text))

    def typed(pfx, n, at, step=0.03):
        for k in range(n): js(f'tl.set("#{pfx}{k}",{{opacity:1}},{at + k * step:.3f});')

    def counter(sel, a, b, at, dur, suf=""):
        js(f'(function(){{const o={{v:{a}}};tl.to(o,{{v:{b},duration:{dur},ease:"power2.inOut",onUpdate:()=>{{document.querySelector("{sel}").textContent=Math.round(o.v)+"{suf}"}}}},{at:.3f});}})();')

    def inn(sel, at, dy=40, d=0.4):
        js(f'tl.fromTo("{sel}",{{opacity:0,y:{dy}}},{{opacity:1,y:0,duration:{d},ease:"expo.out"}},{at:.3f});')

    def popin(sel, at):
        js(f'tl.fromTo("{sel}",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.34,ease:"back.out(2.4)"}},{at:.3f});')

    # ------------------------------------------------------------ real phone screens (12-nov noche, Jose: "quiero ver algo en el móvil")
    SCREENS = ["render", "publicar", "cta", "analizador"]   # frames of our own reels (serie elegante; anatomy/repos/plugins = robot), engine/assets/img/screens
    HEART = '<svg viewBox="0 0 24 24"><path fill="#fff" d="M12 21s-7.5-4.6-10-9.3C.4 8.4 2.3 4.5 6 4.5c2.2 0 3.6 1.2 4.4 2.4h3.2c.8-1.2 2.2-2.4 4.4-2.4 3.7 0 5.6 3.9 4 7.2C19.5 16.4 12 21 12 21z"/></svg>'
    BUBBLE = '<svg viewBox="0 0 24 24"><path fill="#fff" d="M12 3C6.5 3 2 6.9 2 11.6c0 2.4 1.2 4.6 3.1 6.1L4 21.5l4.4-2.1c1.1.3 2.3.5 3.6.5 5.5 0 10-3.9 10-8.3S17.5 3 12 3z"/></svg>'
    SHARE = '<svg viewBox="0 0 24 24"><path fill="#fff" d="M13 4.5V9C6 9.5 3 14 2.5 20c2.3-3.4 5.5-5 10.5-5v4.5l8.5-7.5z"/></svg>'
    def screen(sid, d, n_ui=True):
        name = d.get("screen") or SCREENS[sum(map(ord, sid)) % len(SCREENS)]
        cap = esc(d.get("screen_caption", "Así hago mis vídeos con Claude"))
        ui = (f'<div class="ui" id="{sid}-ui"><div class="rail"><b>{HEART}</b><b>{BUBBLE}</b><b>{SHARE}</b></div>'
              f'<div class="pcap"><b>{esc(cfg["handle"])}</b><span>{cap}</span></div><i class="tbar"></i></div>') if n_ui else ""
        return f'<img class="shot" src="assets/img/screens/{name}.jpg">{ui}'

    # ------------------------------------------------------------ cards
    def card_machine(s, sid):
        d = s["data"]; st = s["start"]; p = d["prompt"]
        mini = "".join(f'<i id="{sid}-m{k}" class="mini m{k}"></i>' for k in range(6))
        h = f'''<div class="ccard prompt" id="{sid}-pr"><span class="clogo">✳</span><span class="mono pt">{chars(p, sid + "-p")}</span><span id="{sid}-go" class="go">↵</span></div>
        <div class="phone" id="{sid}-ph"><div class="scr">{screen(sid, d)}<div class="veil" id="{sid}-vl"><i></i></div></div><div class="bar"><i id="{sid}-pb"></i></div><div class="pct mono" id="{sid}-pc">0%</div></div>'''
        js(f'tl.set("#{sid}-pr",{{opacity:1}},0);')
        fast = st == 0 and cfg.get("hook_instant", True)
        step = 0.012 if fast else 0.035
        typed(f"{sid}-p", len(p), st + (0.0 if fast else 0.15), step)
        t1 = st + (0.05 if fast else 0.2) + len(p) * step
        popin(f"#{sid}-go", t1)
        if fast: js(f'tl.set("#{sid}-ph",{{opacity:1}},0);')
        else: inn(f"#{sid}-ph", t1 + 0.1, 80, 0.5)
        t_m = st + 0.02 if fast else t1 + 0.35
        # the render "develops" the real frame top to bottom with the progress bar; the app UI lands at 100 %
        js(f'tl.fromTo("#{sid}-vl",{{yPercent:{62 if fast else 0}}},{{yPercent:100,duration:1.6,ease:"none"}},{t1 + 0.3:.3f});')
        js(f'tl.fromTo("#{sid}-ph .shot",{{scale:1.12}},{{scale:1,duration:1.9,ease:"power2.out"}},{st:.3f});')
        js(f'tl.fromTo("#{sid}-ui",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.35,ease:"expo.out"}},{t1 + 1.95:.3f});')
        js(f'tl.fromTo("#{sid}-ui .rail b",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.3,stagger:0.08,ease:"back.out(2.4)"}},{t1 + 2.0:.3f});')
        js(f'tl.fromTo("#{sid}-ui .tbar",{{scaleX:0}},{{scaleX:1,duration:{max(1.0, s["dur"] - 2.2):.2f},ease:"none"}},{t1 + 2.0:.3f});')
        js(f'tl.fromTo("#{sid}-pb",{{scaleX:0}},{{scaleX:1,duration:{1.6:.2f},ease:"none"}},{t1 + 0.3:.3f});')
        counter(f"#{sid}-pc", 0, 100, t1 + 0.3, 1.6, "%")
        js(f'tl.to("#{sid}-ph",{{boxShadow:"0 0 0 6px {GOLD}, 0 0 90px {GOLD}88",duration:0.3}},{s["hero_t"]:.3f});')
        return h

    def card_three(s, sid):
        d = s["data"]; st = s["start"]
        rows = "".join(f'''<div class="trow" id="{sid}-r{k}"><b class="tn">0{k + 1}</b><div><h3>{esc(it["t"])}</h3><p>{esc(it["sub"])}</p></div></div>''' for k, it in enumerate(d["items"]))
        h = f'<div class="three">{rows}</div>'
        for k in range(len(d["items"])):
            js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,x:160,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.45,ease:"expo.out"}},{st + 0.15 + k * 0.25:.3f});')
        js(f'tl.to("#{sid} .tn",{{color:"{GOLD}",duration:0.2,stagger:0.12}},{s["hero_t"]:.3f});')
        return h

    def card_num(s, sid):
        d = s["data"]; st = s["start"]
        h = f'<div class="numc"><div class="big" id="{sid}-n">{esc(d["n"])}</div><div class="nm" id="{sid}-t">{esc(d["name"])}</div><div class="nsub mono" id="{sid}-u">{esc(d.get("sub", ""))}</div></div>'
        js(f'tl.fromTo("#{sid}-n",{{opacity:0,y:120,scale:0.8}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"expo.out"}},{st + 0.12:.3f});')
        js(f'tl.fromTo("#{sid}-t",{{clipPath:"inset(0 100% 0 0)"}},{{clipPath:"inset(0 0% 0 0)",duration:0.4,ease:"power3.out"}},{st + 0.3:.3f});')
        inn(f"#{sid}-u", st + 0.5, 20)
        place(kick(), st + 0.12, 0.5)
        return h

    def card_ficha(s, sid):
        d = s["data"]; st = s["start"]
        rows = "".join(f'''<div class="frow" id="{sid}-f{k}"><span class="fl mono">{esc(r[0])}</span><span class="fv">{chars(r[1], f"{sid}-v{k}-")}</span></div>''' for k, r in enumerate(d["rows"]))
        h = f'''<div class="fwrap"><div class="mph" id="{sid}-ph"><div class="mscr">{screen(sid, d)}</div><div class="scan" id="{sid}-sc"></div><span class="vtag mono">VIRAL</span></div>
          <div class="ccard ficha" id="{sid}-fc"><div class="fh mono"><span>ficha.md</span><span class="ok" id="{sid}-ok">✓ analizado</span></div>{rows}</div></div>'''
        inn(f"#{sid}-ph", st + 0.05, 60)
        js(f'tl.fromTo("#{sid}-ph .shot",{{scale:1.15}},{{scale:1,duration:2.2,ease:"power2.out"}},{st:.3f});')
        js(f'tl.fromTo("#{sid}-ui .rail b",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.3,stagger:0.08,ease:"back.out(2.4)"}},{st + 0.4:.3f});')
        js(f'tl.fromTo("#{sid}-ui .tbar",{{scaleX:0}},{{scaleX:1,duration:{max(1.0, s["dur"]):.2f},ease:"none"}},{st:.3f});')
        js(f'tl.fromTo("#{sid}-sc",{{y:0,opacity:1}},{{y:330,duration:0.9,ease:"sine.inOut",yoyo:true,repeat:1}},{st + 0.3:.3f});')
        js(f'tl.to("#{sid}-sc",{{opacity:0,duration:0.2}},{st + 2.1:.3f});')
        inn(f"#{sid}-fc", st + 0.25, 50)
        t = st + 0.6
        for k, r in enumerate(d["rows"]):
            inn(f"#{sid}-f{k}", t, 16, 0.25)
            typed(f"{sid}-v{k}-", len(r[1]), t + 0.12, 0.022)
            t += 0.25 + len(r[1]) * 0.022 + 0.08
        popin(f"#{sid}-ok", max(t, s["hero_end"]))
        return h

    def card_diff(s, sid):
        d = s["data"]; st = s["start"]
        rows = ""
        for k, (a, b) in enumerate(d["pairs"]):
            rows += f'<div class="dl del" id="{sid}-a{k}"><b>−</b><span>{esc(a)}</span><i id="{sid}-s{k}"></i></div>'
            rows += f'<div class="dl add" id="{sid}-b{k}"><b>+</b><span>{chars(b, f"{sid}-c{k}-")}</span></div>'
        h = f'''<div class="ccard diff" id="{sid}-dc"><div class="fh mono"><span>guion.json</span><span class="tag">{esc(d.get("tag", "misma estructura"))}</span></div>{rows}
          <div class="beats" id="{sid}-bt">{"".join(f'<span>{esc(x)}</span>' for x in d["beats"])}</div></div>'''
        inn(f"#{sid}-dc", st + 0.05, 50)
        t = st + 0.35
        for k, (a, b) in enumerate(d["pairs"]):
            inn(f"#{sid}-a{k}", t, 10, 0.2)
            js(f'tl.fromTo("#{sid}-s{k}",{{scaleX:0}},{{scaleX:1,duration:0.3,ease:"power2.inOut"}},{t + 0.35:.3f});')
            inn(f"#{sid}-b{k}", t + 0.55, 10, 0.2)
            typed(f"{sid}-c{k}-", len(b), t + 0.6, 0.02)
            t += 0.75 + len(b) * 0.02
        js(f'tl.fromTo("#{sid}-bt span",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.25,stagger:0.1,ease:"back.out(2)"}},{max(t, s["hero_t"]):.3f});')
        return h

    def card_render(s, sid):
        d = s["data"]; st = s["start"]; cmd = d["cmd"]
        bars = "".join(f'<i style="height:{12 + int(abs(math.sin(k * 0.9) * 46 + math.sin(k * 0.37) * 20))}px"></i>' for k in range(46))
        blocks = "".join(f'<i style="left:{x}%;width:{w}%"></i>' for x, w in ((0, 14), (16, 18), (36, 12), (50, 20), (72, 12), (86, 14)))
        dots = "".join(f'<i style="left:{x}%"></i>' for x in (3, 15, 27, 35, 49, 61, 70, 84, 90))
        steps = "".join(f'<span id="{sid}-k{k}" class="stp"><b>✓</b>{esc(x)}</span>' for k, x in enumerate(d["steps"]))
        h = f'''<div class="ccard term" id="{sid}-tm"><div class="fh mono"><span>terminal</span></div><div class="mono cmd">$ {chars(cmd, sid + "-c")}</div>
          <div class="pgb"><i id="{sid}-pg"></i></div><div class="mono pgt"><span id="{sid}-pt">0</span>% · <span>1080×1920 · 30 fps</span></div></div>
          <div class="ccard tracks" id="{sid}-tr"><div class="lane"><span class="mono">VOZ</span><div class="wv">{bars}</div></div>
            <div class="lane"><span class="mono">TARJETAS</span><div class="bk">{blocks}</div></div><div class="lane"><span class="mono">SFX</span><div class="dt">{dots}</div></div>
            <i class="ph" id="{sid}-ph"></i></div>
          <div class="steps">{steps}</div><div class="okp" id="{sid}-ok">✓ {esc(d["ok"])}</div>'''
        inn(f"#{sid}-tm", st + 0.05, 40)
        typed(f"{sid}-c", len(cmd), st + 0.25, 0.03)
        t0 = st + 0.35 + len(cmd) * 0.03
        inn(f"#{sid}-tr", t0 - 0.1, 40)
        dur = max(1.6, s["hero_end"] + 0.6 - t0)
        js(f'tl.fromTo("#{sid}-pg",{{scaleX:0}},{{scaleX:1,duration:{dur:.2f},ease:"power1.inOut"}},{t0:.3f});')
        counter(f"#{sid}-pt", 0, 100, t0, dur)
        js(f'tl.fromTo("#{sid}-ph",{{x:103}},{{x:843,duration:{dur:.2f},ease:"none"}},{t0:.3f});')
        for k in range(len(d["steps"])): popin(f"#{sid}-k{k}", t0 + dur * (k + 1) / (len(d["steps"]) + 0.3))
        popin(f"#{sid}-ok", t0 + dur + 0.1)
        return h

    def card_human(s, sid):
        d = s["data"]; st = s["start"]
        rows = "".join(f'<div class="hrow" id="{sid}-r{k}"><span>{esc(t)}</span><b class="{"you" if who == "TÚ" else "ai"}" id="{sid}-hw{k}">{esc(who)}</b></div>' for k, (t, who) in enumerate(d["rows"]))
        h = f'<div class="ccard human"><div class="fh mono"><span>quién hace qué</span></div>{rows}</div>'
        for k in range(len(d["rows"])):
            inn(f"#{sid}-r{k}", st + 0.15 + k * 0.32, 20, 0.3)
            popin(f"#{sid}-hw{k}", st + 0.35 + k * 0.32)
        js(f'tl.to("#{sid} .you",{{scale:1.15,duration:0.15,yoyo:true,repeat:1,stagger:0.08}},{s["hero_t"]:.3f});')
        return h

    def card_cta(s, sid):
        """Follow-first CTA: SÍGUEME + y comenta PALABRA, profile 'Seguir' clicked before the keyword is typed."""
        d = s["data"]; st = s["start"]; ht = s["hero_t"]
        kw = d["keyword"]; fol = d.get("follow", "SÍGUEME")
        fs = 132 if len(kw) <= 7 else max(84, int(132 * 7 / len(kw)))
        ws = [w.lower().strip("¡!,.:") for w in s["words"]]
        k_sig = next((k for k, w in enumerate(ws) if w.startswith(("sígueme", "sigueme"))), None)
        k_com = next((k for k, w in enumerate(ws) if w.startswith("comenta")), None)
        t_sig = wt(s, k_sig) if k_sig is not None else st + 0.15
        t_com = wt(s, k_com) if k_com is not None else max(t_sig + 0.3, ht - 0.35)
        tc = max(st + 0.75, ht - 0.4); tk = max(ht, tc + 0.3)
        h = f'''<div class="ctah"><div id="{sid}-fh" class="fh1">{esc(fol)}</div>
            <div class="fh2"><span id="{sid}-fy">y comenta</span> <b id="{sid}-fk" style="font-size:{fs}px">{esc(kw)}</b></div></div>
          <div class="ccard prof" id="{sid}-pf"><span class="lg">brc</span><div class="grow"><b>{esc(cfg["handle"])}</b><small>{esc(d.get("tagline", ""))}</small></div>
            <span class="bw"><span id="{sid}-b1" class="btn">Seguir</span><span id="{sid}-b2" class="btn on">Siguiendo ✓</span></span></div>
          <div class="ccard cm" id="{sid}-cm"><span class="av"></span><div><b>{esc(d.get("commenter", "tu_negocio"))}</b><p>{chars(kw, sid + "-k")}<i class="caret"></i></p></div></div>
          <div class="ccard doc" id="{sid}-doc"><span class="dicon">PDF</span><div><b>{esc(d.get("doc", ""))}</b><small>{esc(d.get("doc_sub", ""))}</small></div><span class="send">Enviado ✓</span></div>
          <span id="{sid}-cu" class="cur">{CUR}</span>'''
        js(f'tl.fromTo("#{sid}-fh",{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:0.28,ease:"expo.in"}},{t_sig:.3f});')
        js(f'tl.fromTo("#{sid}-fy",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.25,ease:"power3.out"}},{t_com:.3f});')
        js(f'tl.fromTo("#{sid}-fk",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.28,ease:"expo.in"}},{ht:.3f});')
        inn(f"#{sid}-pf", st + 0.2, 40)
        js(f'tl.set("#{sid}-b2",{{opacity:0}},0);')
        js(f'tl.fromTo("#{sid}-cu",{{opacity:0,x:200,y:200}},{{opacity:1,x:0,y:0,duration:0.45,ease:"power3.out"}},{tc - 0.45:.3f});')
        js(f'tl.to("#{sid}-cu",{{scale:0.85,duration:0.08,yoyo:true,repeat:1}},{tc:.3f});')
        js(f'tl.to("#{sid}-b1",{{opacity:0,duration:0.1}},{tc + 0.05:.3f});')
        popin(f"#{sid}-b2", tc + 0.05)
        js(f'tl.to("#{sid}-cu",{{opacity:0,duration:0.25}},{tc + 0.5:.3f});')
        js(f'tl.fromTo("#{sid}-cm",{{opacity:0,y:30,scale:0.92}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(1.8)"}},{tc + 0.12:.3f});')
        typed(f"{sid}-k", len(kw), tk, 0.07)
        td = max(s["hero_end"], tk + len(kw) * 0.07) + 0.3
        js(f'tl.fromTo("#{sid}-doc",{{opacity:0,x:-220,rotation:-5}},{{opacity:1,x:0,rotation:-2,duration:0.5,ease:"expo.out"}},{td:.3f});')
        place(pop(), tc, 0.4); place(kick(), t_sig + 0.26, 0.4)
        return h

    def card_hook(s, sid):
        """Gancho del fotograma 1 (15-nov, hooks-brc.md): TEXTO GRANDE (>=140 px, distinto de la voz), una línea que se tacha
        antes de 0,6 s, móvil con un fotograma real y chips que entran uno tras otro (algo cambia cada ~0,3 s)."""
        d = s["data"]; st = s["start"]; ht = s["hero_t"]
        lines = d["big"]; strike = d.get("strike", -1)
        big = "".join(f'<div class="hb" id="{sid}-h{k}">{esc(t)}{f"<i id={chr(34)}{sid}-x{chr(34)}></i>" if k == strike else ""}</div>' for k, t in enumerate(lines))
        chips = "".join(f'<div class="hchip" id="{sid}-c{k}"><b>✓</b><span>{esc(c[0])}</span><small class="mono">{esc(c[1])}</small></div>' for k, c in enumerate(d.get("chips", [])))
        if d.get("flame"):  # prueba de luz (18-nov, Jose): llama luminosa CENTRADA sobre panel oscuro desde el fotograma 0
            return hook_flame(s, sid, d, big, lines, strike)
        h = f'''<div class="hbig">{big}</div><div class="hwrap"><div class="mph" id="{sid}-ph"><div class="mscr">{screen(sid, d)}</div></div><div class="hchips">{chips}</div></div>'''
        js(f'tl.set("#{sid}-ph",{{opacity:1}},0);')
        js(f'tl.fromTo("#{sid}-ph .shot",{{scale:1.18}},{{scale:1,duration:2.4,ease:"power2.out"}},{st:.3f});')
        js(f'tl.fromTo("#{sid}-ph",{{rotation:-6,y:30}},{{rotation:-2,y:0,duration:0.9,ease:"expo.out"}},{st:.3f});')
        js(f'tl.fromTo("#{sid}-ui .tbar",{{scaleX:0}},{{scaleX:1,duration:{max(1.0, s["dur"]):.2f},ease:"none"}},{st:.3f});')
        for k in range(len(lines)):  # texto completo en t=0, con un latido de escala
            js(f'tl.fromTo("#{sid}-h{k}",{{scale:1.08}},{{scale:1,duration:0.5,ease:"expo.out"}},{st + k * 0.08:.3f});')
        if strike >= 0:
            js(f'tl.fromTo("#{sid}-x",{{scaleX:0}},{{scaleX:1,duration:0.22,ease:"power3.in"}},{st + 0.35:.3f});')
            js(f'tl.to("#{sid}-h{strike}",{{x:-10,duration:0.05,yoyo:true,repeat:3}},{st + 0.57:.3f});')
            place(kick(), st + 0.55, 0.4)
        n = len(d.get("chips", []))
        for k in range(n):
            js(f'tl.fromTo("#{sid}-c{k}",{{opacity:0,x:120,scale:0.8}},{{opacity:1,x:0,scale:1,duration:0.32,ease:"back.out(2.2)"}},{st + 0.2 + k * 0.3:.3f});')
        js(f'tl.to("#{sid}-ph",{{boxShadow:"0 0 0 6px {GOLD}, 0 0 90px {GOLD}88",duration:0.3}},{ht:.3f});')
        return h

    CLIPV_D = []
    def hook_flame(s, sid, d, big, lines, strike):
        """Variante de luz del gancho: TEXTO GRANDE arriba, panel #0d0d0f centrado con un MP4 luminoso (fire-loop.mp4)
        visible y en marcha desde t=0, chips a izquierda y derecha. El <video> va fuera de #layer (regla de HyperFrames)."""
        st = s["start"]; en = st + s["dur"]; ht = s["hero_t"]
        top, ph, pw = d.get("top", 690), d.get("h", 480), d.get("w", 340)
        left = (W - pw) // 2
        side = [(110, 0), (W - 110 - 250, 1), (110, 2)]
        chips = "".join(f'<div class="fchip" id="{sid}-c{k}" style="left:{side[k % 3][0]}px;top:{top + 40 + k * 130}px"><b>✓</b><span>{esc(c[0])}</span><small class="mono">{esc(c[1])}</small></div>'
                        for k, c in enumerate(d.get("chips", [])[:3]))
        cred = f'<div class="fcred" style="top:{top + ph + 8}px">{esc(d.get("credit", ""))}</div>' if d.get("credit") else ""
        h = (f'<div class="hbig">{big}</div><div class="fpanel" id="{sid}-fp" style="left:{left}px;top:{top}px;width:{pw}px;height:{ph}px;background:{d.get("bg", "#0d0d0f")}"></div>'
             f'{chips}{cred}')
        CLIPV_D.append(f'<video id="{sid}-v" class="fvid" src="assets/clips/{esc(d["flame"])}" muted playsinline data-media-start="0" '
                       f'data-start="{st:.3f}" data-duration="{en - st:.3f}" data-track-index="{2 + len(CLIPV_D)}" data-layout-allow-overlap '
                       f'style="left:{left + 4}px;top:{top + 4}px;width:{pw - 8}px;height:{ph - 8}px"></video>')
        js(f'tl.fromTo("#{sid}-fp",{{boxShadow:"0 0 0 3px {GOLD}55, 0 0 160px {GOLD}aa"}},{{boxShadow:"0 0 0 3px {GOLD}33, 0 0 90px {GOLD}55",duration:0.9,ease:"power2.out"}},{st:.3f});')
        js(f'tl.to("#{sid}-fp",{{boxShadow:"0 0 0 5px {GOLD}, 0 0 140px {GOLD}aa",duration:0.25}},{ht:.3f});')
        js(f'tl.to("#{sid}-v",{{opacity:0,duration:0.24,ease:"power2.in"}},{en - 0.24:.3f});')
        for k in range(len(lines)):
            js(f'tl.fromTo("#{sid}-h{k}",{{scale:1.08}},{{scale:1,duration:0.5,ease:"expo.out"}},{st + k * 0.08:.3f});')
        if strike >= 0:
            js(f'tl.fromTo("#{sid}-x",{{scaleX:0}},{{scaleX:1,duration:0.22,ease:"power3.in"}},{st + 0.35:.3f});')
            js(f'tl.to("#{sid}-h{strike}",{{x:-10,duration:0.05,yoyo:true,repeat:3}},{st + 0.57:.3f});')
            place(kick(), st + 0.55, 0.4)
        for k in range(min(3, len(d.get("chips", [])))):
            dx = -120 if side[k % 3][1] != 1 else 120
            js(f'tl.fromTo("#{sid}-c{k}",{{opacity:0,x:{dx},scale:0.8}},{{opacity:1,x:0,scale:1,duration:0.32,ease:"back.out(2.2)"}},{st + 0.2 + k * 0.3:.3f});')
        return h

    CARDS_D = {"hook": card_hook, "machine": card_machine, "three": card_three, "num": card_num, "ficha": card_ficha, "diff": card_diff,
               "render": card_render, "human": card_human, "cta": card_cta}

    # ------------------------------------------------------------ captions: pages of <=6 words, gold box on the spoken word
    def pages(words):
        out, cur, ln = [], [], 0
        for k, w in enumerate(words):
            cur.append(k); ln += len(w) + 1
            if len(cur) >= 6 or ln > 26 or w[-1] in ".:,?!":
                if len(cur) >= 2 or w[-1] in ".:?!": out.append(cur); cur, ln = [], 0
        if cur: out.append(cur)
        return out

    caps, blocks = [], []
    pills = cfg.get("pills", [])
    for i, s in enumerate(scenes):
        sid = f"s{i}"; st = s["start"]; en = st + s["dur"]
        pg = pages(s["words"])
        for p_i, ks in enumerate(pg):
            pid = f"{sid}-cp{p_i}"
            caps.append(f'<div class="cap" id="{pid}">' + " ".join(f'<span id="{sid}-w{k}" class="w {"kw" if k in s["hero_idx"] else ""}">{esc(s["words"][k])}</span>' for k in ks) + '</div>')
            hook0 = i == 0 and p_i == 0 and cfg.get("hook_instant", True)
            t_on = 0 if hook0 else max(0.02, wt(s, ks[0]) - 0.04)
            t_off = wt(s, pg[p_i + 1][0]) - 0.04 if p_i + 1 < len(pg) else en - 0.05
            js(f'tl.set("#{pid}",{{opacity:0}},0);tl.set("#{pid}",{{opacity:1}},{t_on:.3f});tl.set("#{pid}",{{opacity:0}},{t_off:.3f});')
            for j, k in enumerate(ks):
                a = wt(s, k)
                b = wt(s, ks[j + 1]) if j + 1 < len(ks) else min(t_off, a + 0.45)
                hero = k in s["hero_idx"]
                if hook0: js(f'tl.set("#{sid}-w{k}",{{opacity:1}},0);')
                else: js(f'tl.fromTo("#{sid}-w{k}",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.14,ease:"power3.out"}},{a - 0.02:.3f});')
                js(f'tl.fromTo("#{sid}-w{k}",{{backgroundColor:"rgba(245,184,65,0)",color:"#ffffff"}},{{backgroundColor:"{GOLD}",color:"{NAVY}",duration:0.06}},{a:.3f});')
                js(f'tl.to("#{sid}-w{k}",{{backgroundColor:"rgba(245,184,65,0)",color:"{GOLD if hero else "#ffffff"}",duration:0.08}},{max(a + 0.1, b - 0.02):.3f});')
        # block with push in / push out (num blocks use the razor wipe instead)
        body = CARDS_D[s["card"]](s, sid)
        blocks.append(f'<div class="blk" id="{sid}">{body}</div>')
        js(f'tl.set("#{sid}",{{opacity:0}},0);')
        if i == 0 and cfg.get("hook_instant", True):
            js(f'tl.set("#{sid}",{{opacity:1}},0);')
        elif s["card"] == "num" or (i > 0 and scenes[i - 1]["card"] == "num"):
            js(f'tl.set("#{sid}",{{opacity:1,x:0}},{st:.3f});')
        else:
            js(f'tl.fromTo("#{sid}",{{opacity:0,x:200,filter:"blur(14px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.42,ease:"expo.out"}},{st:.3f});')
        nxt = scenes[i + 1]["card"] if i + 1 < len(scenes) else None
        if nxt is None: pass
        elif nxt == "num" or s["card"] == "num":
            js(f'tl.set("#{sid}",{{opacity:0}},{en:.3f});')
        else:
            js(f'tl.to("#{sid}",{{opacity:0,x:-200,filter:"blur(14px)",duration:0.26,ease:"power2.in"}},{en - 0.24:.3f});')
            place(whoosh(0.45), en - 0.28, 0.2)
            if SFX_PUNCH: place(bong(), en, 0.28)  # ritmo (12-nov): the push lands on a hit
        if s["card"] == "num":  # gold razor wipe ending exactly at the block start
            js(f'tl.fromTo("#wipe",{{scaleX:0,transformOrigin:"0% 50%"}},{{scaleX:1,duration:0.2,ease:"power3.in"}},{st - 0.2:.3f});')
            js(f'tl.set("#wipe",{{transformOrigin:"100% 50%"}},{st:.3f});tl.to("#wipe",{{scaleX:0,duration:0.24,ease:"power3.out"}},{st + 0.02:.3f});')
            place(whoosh(0.35), st - 0.25, 0.3)
            if SFX_PUNCH: place(crash(), st, 0.3)
        # progress pills
        if "pill" in s:
            k = s["pill"]
            js(f'tl.to("#pl{k}",{{backgroundColor:"{GOLD}",color:"{NAVY}",borderColor:"{GOLD}",duration:0.25}},{st + 0.2:.3f});')
            if k > 0: js(f'tl.to("#pl{k - 1}",{{backgroundColor:"rgba(255,255,255,.06)",color:"{GOLD}",borderColor:"{GOLD}",duration:0.25}},{st + 0.2:.3f});tl.set("#plc{k - 1}",{{opacity:1}},{st + 0.2:.3f});')
            if k == len(pills) - 1:
                after = next((x for x in scenes[i + 1:] if x["card"] != "num" and x is not scenes[i + 1]), None)
        if s.get("pills_done"):
            k = len(pills) - 1
            js(f'tl.to("#pl{k}",{{backgroundColor:"rgba(255,255,255,.06)",color:"{GOLD}",borderColor:"{GOLD}",duration:0.25}},{st + 0.2:.3f});tl.set("#plc{k}",{{opacity:1}},{st + 0.2:.3f});')
        if s.get("pills_in"):
            js(f'tl.fromTo("#pills span",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.35,stagger:0.12,ease:"back.out(2)"}},{s["hero_t"] - 0.1:.3f});')
    ft = cfg.get("follow_toast"); ft_html = ""
    if ft:
        at = float(ft.get("at", 6)); hold = float(ft.get("hold", 2.2))
        ft_html = f'<div id="ftoast">{esc(ft.get("text", "Sígueme para más 🤖"))}</div>'
        js(f'tl.fromTo("#ftoast",{{opacity:0,y:30,scale:0.8}},{{opacity:1,y:0,scale:1,duration:0.35,ease:"back.out(2.2)"}},{at:.3f});')
        js(f'tl.to("#ftoast",{{opacity:0,y:-20,duration:0.25}},{at + hold:.3f});')
        place(pop(), at, 0.3)
    pills_html = "".join(f'<span id="pl{k}" class="pl"><i id="plc{k}">✓ </i>{esc(p)}</span>' for k, p in enumerate(pills))
    js('tl.set(".pl",{opacity:0},0);tl.set(".pl i",{opacity:0},0);tl.set("#wipe",{scaleX:0},0);')

    write_wav(os.path.join(ROOT, "assets/audio/fx.wav"), mix)
    page = f'''<!doctype html>
<html lang="es" data-resolution="portrait"><head><meta charset="UTF-8" /><meta name="viewport" content="width={W}, height={H}" />
<script src="assets/js/gsap.min.js"></script>
<style>
@font-face{{font-family:"Cal Sans";src:url("assets/fonts/calsans.woff2") format("woff2");}}
@font-face{{font-family:"BRC Mono";src:url("assets/fonts/jbmono.woff2") format("woff2");}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter500.woff2") format("woff2");font-weight:500;}}
@font-face{{font-family:"BRC Inter";src:url("assets/fonts/inter700.woff2") format("woff2");font-weight:700;}}
@font-face{{font-family:"BRC Display";src:url("assets/fonts/anton.woff2") format("woff2");}}
@font-face{{font-family:"BRC Display";src:url("assets/fonts/anton-ext.woff2") format("woff2");unicode-range:U+0100-02AF;}}
:root{{--gold:{GOLD};--navy:{NAVY};--good:{GOOD};--bad:{BAD}}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--navy)}}
#root{{position:relative;width:100%;height:100%;font-family:"BRC Inter";color:#fff}}
#bg{{position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 0%,{NAVY2} 0%,{NAVY} 60%)}}
#dots{{position:absolute;inset:0;background-image:radial-gradient(#ffffff14 2px,transparent 2.5px);background-size:44px 44px;opacity:.6}}
.mono{{font-family:"BRC Mono"}}
#pills{{position:absolute;left:110px;right:110px;top:262px;display:flex;gap:14px;justify-content:center;z-index:5}}
.pl{{font:700 28px "BRC Inter";padding:12px 20px;border-radius:99px;border:2px solid #ffffff30;color:#ffffffaa;background:#ffffff08;white-space:nowrap}}
.blk{{position:absolute;inset:0;opacity:0}}
.ccard{{background:#111830;border:2px solid #ffffff1f;border-radius:30px;box-shadow:0 30px 80px #0009}}
.fh{{display:flex;justify-content:space-between;align-items:center;font-size:28px;color:#ffffff99;padding:20px 28px;border-bottom:2px solid #ffffff12}}
.ch{{opacity:0;white-space:pre-wrap}}
.prompt{{position:absolute;left:110px;right:110px;top:380px;display:flex;align-items:center;gap:20px;padding:26px 30px;font-size:34px}}
.clogo{{color:#E8875B;font-size:52px;line-height:1}} .pt{{flex:1}} .go{{width:64px;height:64px;border-radius:18px;background:var(--gold);color:var(--navy);display:grid;place-items:center;font:700 34px "BRC Inter";opacity:0}}
.phone{{position:absolute;left:377px;top:520px;width:326px;height:620px;border-radius:52px;background:#060912;border:6px solid #2A3557;padding:22px;opacity:0}}
.scr{{position:relative;width:100%;height:480px;border-radius:30px;background:#000;overflow:hidden}}
.shot{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:50% 40%}}
.veil{{position:absolute;inset:0;background:#000000a6;backdrop-filter:blur(5px)}} .veil i{{position:absolute;left:0;right:0;top:-3px;height:6px;background:var(--gold);box-shadow:0 0 24px 6px {GOLD}aa}}
.ui{{position:absolute;inset:0;pointer-events:none}}
.rail{{position:absolute;right:8px;bottom:70px;display:flex;flex-direction:column;gap:14px}} .rail b{{display:block;width:30px;height:30px;filter:drop-shadow(0 2px 4px #0008)}} .rail svg{{width:100%;height:100%}}
.pcap{{position:absolute;left:12px;right:52px;bottom:16px;font:600 15px/1.25 "BRC Inter";color:#fff;text-shadow:0 1px 4px #000c}} .pcap b{{display:block;font-weight:700;font-size:16px}} .pcap span{{font-weight:500;opacity:.9}}
.tbar{{position:absolute;left:0;right:0;bottom:0;height:4px;background:#ffffffee;transform-origin:left}}
.mscr .ui .pcap{{font-size:13px}} .mscr .rail b{{width:26px;height:26px}}
.mini{{position:absolute;border-radius:12px;opacity:0;border:3px solid #141518}}
.m0{{left:20px;top:22px;width:230px;height:26px;background:#141518;border:none}} .m1{{left:20px;top:60px;width:150px;height:26px;background:#7C5CFF;border:none}}
.m2{{left:20px;top:110px;width:280px;height:150px;background:#fff}} .m3{{left:20px;top:280px;width:150px;height:160px;border-radius:40px;background:#fff}}
.m4{{left:186px;top:290px;width:114px;height:120px;background:#fff}} .m5{{left:40px;top:300px;width:110px;height:70px;border-radius:24px;background:#1C1D21;border:none}}
.phone .bar{{margin-top:22px;height:14px;border-radius:9px;background:#ffffff1a;overflow:hidden}} .phone .bar i{{display:block;height:100%;background:var(--gold);transform-origin:left;transform:scaleX(0)}}
.pct{{text-align:center;margin-top:12px;font-size:30px;color:var(--gold)}}
.three{{position:absolute;left:110px;right:110px;top:400px;display:flex;flex-direction:column;gap:26px}}
.trow{{display:flex;align-items:center;gap:26px;background:#111830;border:2px solid #ffffff1f;border-radius:30px;padding:30px;opacity:0}}
.tn{{font:400 84px/1 "BRC Display";color:#ffffff55;width:110px}} .ti{{font-size:64px}} .trow h3{{font:400 52px "Cal Sans"}} .trow p{{font:500 30px "BRC Inter";color:#ffffffaa;margin-top:4px}}
.numc{{position:absolute;left:110px;right:110px;top:420px;text-align:center}}
.numc .big{{font:400 420px/0.9 "BRC Display";color:var(--gold)}} .numc .nm{{font:400 110px/1 "Cal Sans";letter-spacing:-.02em;margin-top:24px}} .numc .nsub{{font-size:32px;color:#ffffffaa;margin-top:26px}}
.fwrap{{position:absolute;left:110px;right:110px;top:380px;display:flex;gap:26px;align-items:flex-start}}
.mph{{position:relative;flex:0 0 230px;height:410px;border-radius:38px;background:#060912;border:5px solid #2A3557;padding:14px;overflow:hidden;opacity:0}}
.mscr{{position:relative;height:100%;border-radius:26px;background:#000;overflow:hidden}}
.mscr i{{display:block;height:20px;border-radius:8px;background:#ffffffcc;width:80%}} .mscr i.w{{height:150px;width:100%;background:#ffffff55;margin-top:20px}}
.scan{{position:absolute;left:0;right:0;top:20px;height:6px;background:var(--gold);box-shadow:0 0 30px 10px {GOLD}99}}
.vtag{{position:absolute;right:18px;bottom:22px;font-size:24px;background:var(--bad);padding:6px 12px;border-radius:10px}}
.ficha{{flex:1;opacity:0;padding-bottom:12px}} .ficha .ok{{color:var(--good);opacity:0}}
.frow{{padding:16px 26px;border-bottom:2px solid #ffffff0c;opacity:0}} .fl{{display:block;font-size:24px;color:var(--gold);letter-spacing:.08em}} .fv{{display:block;font:700 32px/1.25 "BRC Inter";margin-top:6px}}
.diff{{position:absolute;left:110px;right:110px;top:380px;opacity:0;padding-bottom:26px}} .diff .tag{{color:var(--gold)}}
.dl{{position:relative;display:flex;gap:18px;padding:14px 28px;font:500 31px/1.3 "BRC Mono";opacity:0}} .dl b{{flex:0 0 26px}}
.del{{background:#E5484D1c;color:#FF9A9D}} .add{{background:#2FBF711c;color:#8BF0B6}}
.del i{{position:absolute;left:70px;right:28px;top:50%;height:4px;background:#FF6B70;transform-origin:left;transform:scaleX(0)}}
.beats{{display:flex;flex-wrap:wrap;gap:12px;padding:22px 28px 0}} .beats span{{font:700 26px "BRC Inter";padding:10px 18px;border-radius:99px;border:2px solid var(--gold);color:var(--gold);opacity:0}}
.term{{position:absolute;left:110px;right:110px;top:380px;padding-bottom:26px;opacity:0}} .cmd{{padding:24px 28px 18px;font-size:34px}}
.pgb{{margin:0 28px;height:18px;border-radius:10px;background:#ffffff14;overflow:hidden}} .pgb i{{display:block;height:100%;background:var(--gold);transform-origin:left;transform:scaleX(0)}}
.pgt{{padding:14px 28px 0;font-size:28px;color:#ffffffaa}} .pgt span:first-child{{color:var(--gold)}}
.tracks{{position:absolute;left:110px;right:110px;top:690px;padding:20px 0;opacity:0;overflow:hidden}}
.lane{{display:flex;align-items:center;height:78px;padding:0 24px;gap:16px}} .lane>span{{flex:0 0 140px;font-size:24px;color:#ffffff88}}
.wv{{flex:1;display:flex;align-items:center;gap:4px;height:70px}} .wv i{{flex:1;border-radius:4px;background:#7C5CFF}}
.bk,.dt{{position:relative;flex:1;height:54px}} .bk i{{position:absolute;top:0;height:54px;border-radius:12px;background:#2FBF71aa;border:2px solid #2FBF71}}
.dt i{{position:absolute;top:16px;width:22px;height:22px;border-radius:50%;background:var(--gold)}}
.ph{{position:absolute;left:0;top:10px;bottom:10px;width:4px;background:#fff;box-shadow:0 0 14px #fff}}
.steps{{position:absolute;left:110px;right:110px;top:990px;display:flex;gap:14px;justify-content:center}} .stp{{font:700 28px "BRC Inter";padding:12px 20px;border-radius:99px;background:#ffffff10;opacity:0}} .stp b{{color:var(--good);margin-right:8px}}
.okp{{position:absolute;left:0;right:0;margin:auto;top:1080px;width:max-content;font:700 32px "BRC Inter";background:var(--good);color:#06240f;padding:16px 28px;border-radius:99px;opacity:0}}
.human{{position:absolute;left:110px;right:110px;top:400px;padding-bottom:10px}}
.hrow{{display:flex;justify-content:space-between;align-items:center;padding:26px 30px;border-bottom:2px solid #ffffff0c;font:700 38px "BRC Inter";opacity:0}}
.hrow b{{font:700 30px "BRC Mono";padding:10px 20px;border-radius:14px;opacity:0}} .hrow .you{{background:var(--gold);color:var(--navy)}} .hrow .ai{{background:#ffffff14;color:#E8875B}}
.ctah{{position:absolute;left:110px;right:110px;top:370px}}
.fh1{{font:400 132px/0.98 "BRC Display";color:var(--gold);letter-spacing:.01em;opacity:0;transform-origin:left center}}
.fh2{{display:flex;align-items:center;gap:22px;margin-top:6px;white-space:nowrap}}
.fh2 span{{font:700 54px "BRC Inter";letter-spacing:-.02em;opacity:0}}
.fh2 b{{font-family:"BRC Display";font-weight:400;line-height:1;color:var(--navy);background:var(--gold);border-radius:22px;padding:6px 22px 10px;box-shadow:0 0 60px {GOLD}55;opacity:0}}
.prof{{position:absolute;left:110px;right:110px;top:665px;display:flex;align-items:center;gap:20px;padding:16px 20px;opacity:0}}
.lg{{width:78px;height:78px;border-radius:50%;display:grid;place-items:center;background:#7C5CFF;font:400 30px "Cal Sans"}} .prof b{{font:700 32px "BRC Inter"}} .prof small{{display:block;font:500 28px "BRC Inter";color:#ffffffaa}} .grow{{flex:1}}
.bw{{display:inline-grid}} .bw>*{{grid-area:1/1}} .btn{{font:700 30px "BRC Inter";padding:16px 30px;border-radius:16px;background:var(--gold);color:var(--navy);text-align:center;white-space:nowrap}} .btn.on{{background:#ffffff1a;color:#fff}}
.cm{{position:absolute;left:110px;top:800px;width:640px;display:flex;gap:20px;align-items:center;padding:16px 24px;opacity:0}}
.cm .av{{width:70px;height:70px;border-radius:50%;background:linear-gradient(135deg,#ffb36b,#ff6a8a)}} .cm b{{font:700 28px "BRC Inter";color:#ffffff88}}
.cm p{{font:400 58px/1.05 "Cal Sans";color:var(--gold);display:flex;align-items:center}} .caret{{width:5px;height:54px;background:var(--gold);margin-left:6px}}
.doc{{position:absolute;left:170px;top:935px;width:780px;display:flex;gap:20px;align-items:center;padding:16px 24px;opacity:0}}
.dicon{{width:66px;height:80px;border-radius:12px;background:var(--bad);display:grid;place-items:center;font:700 26px "BRC Mono"}} .doc b{{font:700 32px "BRC Inter"}} .doc small{{display:block;font:500 28px "BRC Inter";color:#ffffffaa;margin-top:2px}} .send{{margin-left:auto;font:700 28px "BRC Inter";color:var(--good);white-space:nowrap}}
.cur{{position:absolute;left:830px;top:715px;opacity:0;z-index:9}}
.cap{{position:absolute;left:110px;right:110px;top:1225px;display:flex;flex-wrap:wrap;justify-content:center;gap:6px 14px;opacity:0;z-index:6}}
.cap .w{{font:700 66px/1.15 "BRC Inter";letter-spacing:-.02em;padding:2px 12px;border-radius:14px;opacity:0;text-shadow:0 4px 20px #0008}}
#ftoast{{position:absolute;left:0;right:0;margin:auto;width:max-content;top:1110px;z-index:7;font:700 34px "BRC Inter";color:var(--navy);background:var(--gold);border-radius:22px;padding:12px 26px;opacity:0;white-space:nowrap}}
.hbig{{position:absolute;left:110px;right:110px;top:330px;text-align:center}}
.hb{{position:relative;display:inline-block;font:400 164px/0.95 "BRC Display";letter-spacing:.01em;color:#fff;white-space:nowrap;transform-origin:50% 50%}} .hb:nth-child(2){{color:var(--gold)}}
.hbig .hb{{display:block;width:max-content;margin:0 auto}}
.hb i{{position:absolute;left:-14px;right:-14px;top:46%;height:16px;border-radius:8px;background:var(--bad);transform-origin:left;transform:scaleX(0);box-shadow:0 0 30px #E5484D88}}
.hwrap{{position:absolute;left:110px;right:110px;top:700px;display:flex;gap:30px;align-items:center}}
.hwrap .mph{{flex:0 0 250px;height:440px;opacity:0}}
.hchips{{flex:1;display:flex;flex-direction:column;gap:18px}}
.hchip{{display:flex;align-items:center;gap:16px;background:#111830;border:2px solid #ffffff1f;border-radius:24px;padding:18px 22px;opacity:0}}
.hchip b{{width:46px;height:46px;border-radius:50%;background:var(--good);color:#06240f;display:grid;place-items:center;font:700 28px "BRC Inter"}}
.hchip span{{font:700 34px "BRC Inter"}} .hchip small{{margin-left:auto;font-size:28px;color:var(--gold)}}
.fpanel{{position:absolute;border-radius:34px;border:2px solid #ffffff1f}}
.fvid{{position:absolute;z-index:15;object-fit:cover;border-radius:31px}}
.fchip{{position:absolute;width:250px;display:flex;align-items:center;gap:12px;background:#111830;border:2px solid #ffffff1f;border-radius:22px;padding:14px 16px;opacity:0}}
.fchip b{{flex:0 0 38px;height:38px;border-radius:50%;background:var(--good);color:#06240f;display:grid;place-items:center;font:700 24px "BRC Inter"}}
.fchip span{{font:700 28px "BRC Inter"}} .fchip small{{margin-left:auto;font-size:24px;color:var(--gold);white-space:nowrap}}
.fcred{{position:absolute;left:0;right:0;text-align:center;font:500 20px "BRC Inter";color:#ffffff66}}
#wipe{{position:absolute;inset:0;background:var(--gold);z-index:30}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="layer" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="1" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg"></div><div id="dots"></div>
  <div id="pills">{pills_html}</div>
  {"".join(blocks)}
  {"".join(caps)}
  {ft_html}
  <div id="wipe"></div>
</div>
{"".join(CLIPV_D)}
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
    if PAL:  # serie elegante: repaint navy/violet/white with the chosen black palette
        ga = PAL["gold"].lstrip("#"); gr = ",".join(str(int(ga[i:i + 2], 16)) for i in (0, 2, 4))
        for a, b in (("#0B1020", PAL["bg"]), ("#141C33", PAL["bg2"]), ("#111830", PAL["card"]), ("#2A3557", PAL["line"]),
                     ("#060912", "#000000"), ("#7C5CFF", PAL["accent2"]), ("#FF7A59", PAL["gold"]),
                     ("rgba(245,184,65", f"rgba({gr}"), ("#ffffff14", "#ffffff0a"), ('"#ffffff"', f'"{PAL["ink"]}"'),
                     ("color:#fff}", f'color:{PAL["ink"]}}}'), ("#ffffffaa", PAL["mute"])):
            page = page.replace(a, b).replace(a.lower(), b)
    elif cfg.get("bg") == "black":  # "Serie negra": pure black instead of navy, same gold accents, no navy tints
        for a, b in (("#0B1020", "#050505"), ("#141C33", "#161616"), ("#111830", "#121212"), ("#2A3557", "#2E2E2E"), ("#060912", "#000000")):
            page = page.replace(a, b).replace(a.lower(), b)
    open(os.path.join(ROOT, "index.html"), "w").write(page)
    json.dump({"total": TOTAL, "scenes": [{k: s[k] for k in ("start", "dur", "hero_t")} for s in scenes]}, open(os.path.join(ROOT, "timing.json"), "w"), indent=1)
    print("built (dark)", TOTAL, "s")
