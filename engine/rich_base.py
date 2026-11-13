"""Rich motion layer for the base template: per-word beats, distressed stamps with ink splatter,
stickers, rolling counters, hand-drawn circles/underlines, whip pans, confetti, extra SFX and new cards.

Everything is deterministic (no Math.random / no wall clock): positions come from index-based hashes,
all tweens sit on the paused GSAP timeline at absolute times.

Used from tpl_base.build_base():  RB = rich_base.Rich(ctx)  then RB.beats(s, sid), RB.cards[...]
ctx is a SimpleNamespace with: js, place, pop, kick, whoosh, tick, wtime, esc, chars, typed, counter,
W, H, ACC, INK, GOOD, BAD, CREAM, SR, CURSOR.
"""
import math
import unicodedata
import numpy as np


def norm(w):
    w = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if unicodedata.category(c) != "Mn")
    return w.strip("¡!¿?,.:;…\"'()«»")


def h01(*k):
    """Deterministic pseudo-random in [0,1) from a key."""
    x = math.sin(sum((i + 1) * 12.9898 * (v if isinstance(v, (int, float)) else sum(map(ord, str(v)))) for i, v in enumerate(k))) * 43758.5453
    return x - math.floor(x)


# ------------------------------------------------------------------ extra SFX (numpy, deterministic)
def make_sfx(SR):
    rng = np.random.default_rng(11)

    def env(n, a=0.002, d=0.05):
        t = np.arange(n) / SR
        return np.minimum(t / a, 1) * np.exp(-t / d)

    def thud():  # rubber stamp hitting paper: low body + short paper noise
        n = int(0.32 * SR); t = np.arange(n) / SR
        body = np.sin(2 * np.pi * (70 + 120 * np.exp(-t * 40)) * t) * env(n, 0.001, 0.09)
        no = rng.standard_normal(n) * env(n, 0.0005, 0.025)
        return body * 0.9 + np.convolve(no, np.ones(6) / 6, mode="same") * 0.8

    def click():  # key press
        n = int(0.03 * SR); no = rng.standard_normal(n)
        return np.convolve(no, np.ones(3) / 3, mode="same") * env(n, 0.0003, 0.006)

    def swish(d=0.22):  # whip pan
        n = int(d * SR); no = rng.standard_normal(n); k = np.linspace(0, 1, n)
        lp = np.convolve(no, np.ones(10) / 10, mode="same")
        return (lp * 1.2 + no * 0.15) * (np.sin(np.pi * k ** 0.6) ** 3)

    def sparkle():
        n = int(0.35 * SR); t = np.arange(n) / SR
        return sum(np.sin(2 * np.pi * f * t) for f in (1760, 2217, 2637)) / 3 * env(n, 0.002, 0.12)

    def paper():
        n = int(0.16 * SR); no = rng.standard_normal(n)
        return (no - np.convolve(no, np.ones(20) / 20, mode="same")) * env(n, 0.01, 0.05) * 0.6

    def boing():
        n = int(0.3 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * (220 + 140 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 8)) * t) * env(n, 0.002, 0.1)

    return dict(thud=thud, click=click, swish=swish, sparkle=sparkle, paper=paper, boing=boing)


class Rich:
    def __init__(self, c):
        self.c = c
        self.fx_html = []          # overlay elements (above stage, inside #cam)
        self.pose_events = []      # (t, pose) requested by beats, consumed by the mascot scheduler
        self.look_events = []      # (t, ex, ey) robot eye targets
        self.sfx = make_sfx(c.SR)
        self.n = 0
        self.cards = {"claude": self.card_claude, "chart": self.card_chart, "slots": self.card_slots,
                      "calendar": self.card_calendar, "profile": self.card_profile, "noentry": self.card_noentry}
        self.need = {"claude": 2.2, "chart": 1.8, "slots": 1.8, "calendar": 1.6, "profile": 1.8, "noentry": 1.8}

    # -------------------------------------------------------------- timing
    def t_word(self, s, key, lead=0.3):
        """Time of a beat: number = seconds from scene start, 'hero', or a word (first match) minus lead."""
        c = self.c
        if isinstance(key, (int, float)): return s["start"] + float(key)
        if key == "hero": return max(s["start"] + 0.05, s["hero_t"] - lead)
        ws = [norm(w) for w in s["words"]]; k0 = norm(str(key))
        k = next((k for k, w in enumerate(ws) if w == k0), None)
        if k is None: k = next((k for k, w in enumerate(ws) if w.startswith(k0)), None)
        if k is None: return s["hero_t"]
        return max(s["start"] + 0.05, c.wtime(s, k) - lead)

    def uid(self, p):
        self.n += 1
        return f"fx{self.n}{p}"

    # -------------------------------------------------------------- generic motion
    def shake(self, at, amp=10):
        if getattr(self, "noc", False): return   # clip scenes: the video lives outside #cam
        a = amp
        self.c.js(f'tl.to("#cam",{{keyframes:[{{x:{-a},y:{a * 0.6:.1f},duration:0.035}},{{x:{a * 0.8:.1f},y:{-a * 0.5:.1f},duration:0.035}},{{x:{-a * 0.4:.1f},y:{a * 0.2:.1f},duration:0.035}},{{x:0,y:0,duration:0.05}}]}},{at:.3f});')

    def zoom(self, at, k=1.08):
        if getattr(self, "noc", False): return
        js = self.c.js
        js(f'tl.to("#cam",{{scale:{k},duration:0.11,ease:"power2.out"}},{at:.3f});')
        js(f'tl.to("#cam",{{scale:1,duration:0.55,ease:"elastic.out(1,0.55)"}},{at + 0.11:.3f});')

    def splatter(self, x, y, at, col, n=11, spread=170):
        """Ink drops flying out of an impact point."""
        js = self.c.js; out = ""
        for k in range(n):
            u = self.uid("i")
            ang = 2 * math.pi * (k / n + 0.13 * h01(x, y, k)); d = spread * (0.55 + 0.6 * h01(k, x, 3))
            r = 5 + 11 * h01(k, y, 7); sq = h01(k, 2) > 0.6
            out += f'<i id="{u}" class="ink" style="left:{x - r}px;top:{y - r}px;width:{2 * r:.0f}px;height:{2 * r:.0f}px;background:{col};border-radius:{"3px" if sq else "50%"}"></i>'
            js(f'tl.fromTo("#{u}",{{opacity:0,x:0,y:0,scale:0.3}},{{opacity:1,x:{d * math.cos(ang):.0f},y:{d * math.sin(ang):.0f},scale:1,duration:0.28,ease:"power3.out"}},{at:.3f});')
            js(f'tl.to("#{u}",{{opacity:0,y:"+=40",duration:0.4,ease:"power1.in"}},{at + 0.55 + 0.2 * h01(k, 9):.3f});')
        self.fx_html.append(out)

    def confetti(self, x, y, at, n=18):
        js = self.c.js; out = ""
        cols = [self.c.ACC, self.c.BAD, "#F5B841", self.c.GOOD, self.c.INK]
        for k in range(n):
            u = self.uid("c")
            ang = -math.pi / 2 + (h01(k, 1) - 0.5) * 2.4; v = 260 + 260 * h01(k, 4)
            dx, dy = v * math.cos(ang), v * math.sin(ang)
            w, hh = 10 + 10 * h01(k, 5), 16 + 12 * h01(k, 6)
            out += f'<i id="{u}" class="conf" style="left:{x}px;top:{y}px;width:{w:.0f}px;height:{hh:.0f}px;background:{cols[k % len(cols)]}"></i>'
            js(f'tl.fromTo("#{u}",{{opacity:1,x:0,y:0,rotation:0}},{{x:{dx:.0f},y:{dy:.0f},rotation:{int(360 * h01(k, 8)) - 180},duration:0.45,ease:"power3.out"}},{at:.3f});')
            js(f'tl.to("#{u}",{{y:"+={300 + 200 * h01(k, 9):.0f}",rotation:"+=240",opacity:0,duration:0.9,ease:"power1.in"}},{at + 0.45:.3f});')
            js(f'tl.set("#{u}",{{opacity:0}},0);')
        self.fx_html.append(out)
        self.c.place(self.sfx["sparkle"](), at, 0.25)

    # -------------------------------------------------------------- beats
    def beats(self, s, sid):
        """Per-word visual hits declared in the script ("beats": [...]) plus automatic ones."""
        c = self.c; js = c.js; en = s["end"]
        bl = list(s.get("beats", []))
        if not any(b.get("fx") == "zoom" for b in bl) and s.get("auto_zoom", True) and s.get("card") != "cta":
            bl.append({"at": "hero", "fx": "zoom", "auto": True})
        busy = [s["hero_t"], s["start"] + 0.3]
        for b in bl:
            fx = b.get("fx"); at = self.t_word(s, b.get("at", "hero"), b.get("lead", 0.3)); busy.append(at)
            hold = float(b.get("hold", 1.6)); t_out = min(en - 0.05, at + hold)
            x, y = b.get("x", 540), b.get("y", 900)
            col = {"accent": c.ACC, "good": c.GOOD, "bad": c.BAD, "ink": c.INK, "gold": "#F5B841"}.get(b.get("color"), b.get("color") or c.ACC)
            if fx == "zoom":
                if b.get("auto") and any(bb.get("fx") in ("stamp", "shake") and abs(self.t_word(s, bb.get("at", "hero"), bb.get("lead", 0.3)) - at) < 0.4 for bb in bl if bb is not b):
                    continue
                self.zoom(at, float(b.get("k", 1.07)))
                c.place(c.kick(), at, 0.18)
            elif fx == "shake":
                self.shake(at, b.get("amp", 10)); c.place(self.sfx["thud"](), at, 0.4)
            elif fx == "stamp":
                u = self.uid("s"); sz = b.get("size", 130); rot = b.get("rot", -8)
                self.fx_html.append(f'<div id="{u}" class="rstamp" style="left:{x}px;top:{y}px;--c:{col};font-size:{sz}px"><span style="transform:rotate({rot}deg)">{c.esc(b["text"])}</span>'
                                    + (f'<small style="transform:rotate({rot}deg)">{c.esc(b["sub"])}</small>' if b.get("sub") else "") + '</div>')
                js(f'tl.set("#{u}",{{opacity:0}},0);')
                js(f'tl.fromTo("#{u}",{{opacity:0,scale:2.6,rotation:12}},{{opacity:1,scale:1,rotation:0,duration:0.2,ease:"expo.in"}},{at:.3f});')
                js(f'tl.to("#{u}",{{scale:1.04,duration:0.08,yoyo:true,repeat:1}},{at + 0.2:.3f});')
                self.splatter(x, y, at + 0.19, col, n=b.get("ink", 11), spread=sz * 1.4)
                self.shake(at + 0.2, 9)
                c.place(self.sfx["thud"](), at + 0.18, 0.55); c.place(c.whoosh(0.2), at, 0.12)
                if b.get("hold") != "scene":
                    js(f'tl.to("#{u}",{{opacity:0,scale:0.92,duration:0.18}},{t_out:.3f});')
                self.pose_events.append((at + 0.15, b.get("pose", "sorpresa")))
            elif fx == "sticker":
                u = self.uid("k"); rot = b.get("rot", 6)
                self.fx_html.append(f'<div id="{u}" class="stick" style="left:{x}px;top:{y}px;--c:{col};--r:{rot}deg">'
                                    f'<b>{c.esc(b["text"])}</b>' + (f'<small>{c.esc(b["sub"])}</small>' if b.get("sub") else "") + '</div>')
                js(f'tl.set("#{u}",{{opacity:0}},0);')
                js(f'tl.fromTo("#{u}",{{opacity:0,scale:0,rotation:{rot - 25}}},{{opacity:1,scale:1,rotation:{rot},duration:0.42,ease:"back.out(2.6)"}},{at:.3f});')
                js(f'tl.to("#{u}",{{rotation:{rot - 3},duration:0.5,yoyo:true,repeat:{max(1, int(hold / 0.5))},ease:"sine.inOut"}},{at + 0.42:.3f});')
                if b.get("hold") != "scene":
                    js(f'tl.to("#{u}",{{opacity:0,scale:0.6,duration:0.16}},{t_out:.3f});')
                c.place(c.pop(), at, 0.4); c.place(self.sfx["paper"](), at, 0.3)
            elif fx == "counter":
                u = self.uid("n"); a0, a1 = b.get("from", 0), b["to"]; dur = float(b.get("dur", 1.0))
                self.fx_html.append(f'<div id="{u}w" class="bigcount" style="left:{x}px;top:{y}px;--c:{col}">'
                                    f'<b id="{u}">{a0}</b>' + (f'<small>{c.esc(b["label"])}</small>' if b.get("label") else "") + '</div>')
                js(f'tl.set("#{u}w",{{opacity:0}},0);')
                js(f'tl.fromTo("#{u}w",{{opacity:0,y:40,scale:0.7}},{{opacity:1,y:0,scale:1,duration:0.3,ease:"back.out(2.2)"}},{at:.3f});')
                c.counter(f"#{u}", a0, a1, at + 0.1, dur)
                js(f'tl.to("#{u}w",{{scale:1.18,duration:0.1,yoyo:true,repeat:1,ease:"power2.out"}},{at + 0.1 + dur:.3f});')
                k = 0
                while k * 0.06 < dur:
                    c.place(c.tick(), at + 0.1 + (k * 0.06) ** 1.15, 0.22); k += 1
                c.place(c.pop(), at + 0.1 + dur, 0.45)
                if b.get("hold") != "scene":
                    js(f'tl.to("#{u}w",{{opacity:0,y:-30,duration:0.2}},{max(t_out, at + dur + 0.6):.3f});')
            elif fx in ("circle", "underline", "strike", "no"):
                u = self.uid("d"); bx, by, bw, bh = b.get("box", [x - 160, y - 60, 320, 120])
                cx_, cy_ = bx + bw / 2, by + bh / 2
                if fx == "circle":
                    rx, ry = bw / 2 + 26, bh / 2 + 22
                    d = (f"M{cx_ + rx * 0.2:.0f} {cy_ - ry:.0f} C{cx_ + rx * 1.15:.0f} {cy_ - ry:.0f} {cx_ + rx * 1.08:.0f} {cy_ + ry * 1.05:.0f} {cx_:.0f} {cy_ + ry:.0f} "
                         f"C{cx_ - rx * 1.12:.0f} {cy_ + ry:.0f} {cx_ - rx * 1.1:.0f} {cy_ - ry * 0.9:.0f} {cx_ - rx * 0.1:.0f} {cy_ - ry * 1.08:.0f} "
                         f"C{cx_ + rx * 0.5:.0f} {cy_ - ry * 1.2:.0f} {cx_ + rx * 0.75:.0f} {cy_ - ry * 0.75:.0f} {cx_ + rx * 0.82:.0f} {cy_ - ry * 0.55:.0f}")
                    sw = 9
                elif fx == "underline":
                    yy = by + bh + 12; seg = bw / 6
                    d = f"M{bx:.0f} {yy:.0f} " + " ".join(f"Q{bx + seg * (2 * k + 1):.0f} {yy + (10 if k % 2 else -10):.0f} {bx + seg * (2 * k + 2):.0f} {yy:.0f}" for k in range(3))
                    sw = 10
                elif fx == "strike":
                    d = f"M{bx - 14:.0f} {cy_ + 8:.0f} L{bx + bw + 14:.0f} {cy_ - 10:.0f}"; sw = 12
                else:
                    r = max(bw, bh) / 2 + 20
                    d = (f"M{cx_ - r:.0f} {cy_:.0f} a{r:.0f} {r:.0f} 0 1 0 {2 * r:.0f} 0 a{r:.0f} {r:.0f} 0 1 0 {-2 * r:.0f} 0 "
                         f"M{cx_ - r * 0.7:.0f} {cy_ - r * 0.7:.0f} L{cx_ + r * 0.7:.0f} {cy_ + r * 0.7:.0f}")
                    sw = 16; col = c.BAD
                self.fx_html.append(f'<svg class="draw" width="{c.W}" height="{c.H}" viewBox="0 0 {c.W} {c.H}"><path id="{u}" d="{d}" pathLength="1" stroke="{col}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
                js(f'tl.set("#{u}",{{strokeDasharray:1,strokeDashoffset:1}},0);')
                js(f'tl.to("#{u}",{{strokeDashoffset:0,duration:{0.38 if fx in ("circle", "no") else 0.24},ease:"power2.inOut"}},{at:.3f});')
                if b.get("hold") != "scene":
                    js(f'tl.to("#{u}",{{opacity:0,duration:0.2}},{t_out:.3f});')
                c.place(self.sfx["paper"](), at, 0.45)
                self.look_events.append((at, 16, -12))
            elif fx == "arrows":
                u = self.uid("a"); side = b.get("side", "both")
                xs = [x - 300, x + 300] if side == "both" else [x]
                out = ""
                for j, xx in enumerate(xs):
                    for k in range(3):
                        out += f'<i id="{u}{j}{k}" class="chev" style="left:{xx - 24}px;top:{y + 40 - k * 46}px;border-color:{col}"></i>'
                        js(f'tl.fromTo("#{u}{j}{k}",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.25,ease:"power2.out",repeat:3,yoyo:true,repeatDelay:0.05}},{at + k * 0.07 + j * 0.04:.3f});')
                        js(f'tl.set("#{u}{j}{k}",{{opacity:0}},{t_out:.3f});')
                self.fx_html.append(out)
            elif fx == "check":
                u = self.uid("v")
                self.fx_html.append(f'<div id="{u}" class="bigcheck" style="left:{x - 70}px;top:{y - 70}px;background:{c.GOOD}"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" pathLength="1"/></svg></div>')
                js(f'tl.set("#{u}",{{opacity:0}},0);')
                js(f'tl.fromTo("#{u}",{{opacity:0,scale:0,rotation:-40}},{{opacity:1,scale:1,rotation:0,duration:0.36,ease:"back.out(2.8)"}},{at:.3f});')
                js(f'tl.fromTo("#{u} path",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.25}},{at + 0.12:.3f});')
                if b.get("hold") != "scene":
                    js(f'tl.to("#{u}",{{opacity:0,scale:0.5,duration:0.15}},{t_out:.3f});')
                c.place(self.sfx["sparkle"](), at, 0.3)
                self.pose_events.append((at, "pulgar"))
            elif fx == "confetti":
                self.confetti(x, y, at, b.get("n", 18)); self.pose_events.append((at, "celebra"))
            elif fx == "pose":
                self.pose_events.append((at, b["pose"]))
            elif fx == "look":
                self.look_events.append((at, b.get("ex", 16), b.get("ey", -12)))
        if s.get("keep_alive", True) and not getattr(self, "noc", False) and s.get("card") not in ("cta", "versus"):
            self.keep_alive(s, sid, busy)

    def keep_alive(self, s, sid, busy):
        """Fill quiet stretches: the stage card gets a small punch / tilt every ~1.1 s where nothing else hits."""
        js = self.c.js; st, en = s["start"], s["end"]
        t = st + 1.0; k = 0
        while t < en - 0.35:
            if all(abs(t - u) > 0.55 for u in busy):
                rot = 1.6 if k % 2 else -1.6
                js(f'tl.to("#{sid}-card",{{keyframes:[{{scale:1.035,rotation:{rot},y:-14,duration:0.12,ease:"power2.out"}},{{scale:1,rotation:0,y:0,duration:0.45,ease:"elastic.out(1,0.45)"}}]}},{t:.3f});')
                k += 1
            t += 1.05

    # -------------------------------------------------------------- whip pan between blocks
    def whip(self, prev_sid, sid, st):
        js = self.c.js
        if prev_sid:
            js(f'tl.to("#{prev_sid}-blk",{{x:-1150,filter:"blur(22px)",duration:0.2,ease:"power3.in"}},{st - 0.2:.3f});')
        js(f'tl.fromTo("#{sid}-blk",{{x:1150,filter:"blur(22px)"}},{{x:0,filter:"blur(0px)",duration:0.3,ease:"power4.out",immediateRender:false}},{st:.3f});')
        js(f'tl.fromTo("#streak",{{opacity:0,x:500}},{{opacity:1,x:-500,duration:0.32,ease:"power2.inOut"}},{st - 0.18:.3f});')
        js(f'tl.set("#streak",{{opacity:0}},{st + 0.16:.3f});')
        self.c.place(self.sfx["swish"](0.3), st - 0.22, 0.5)

    # -------------------------------------------------------------- cards
    def card_claude(self, s, sid):
        """Dark Claude Code window: prompt typed, then a checklist of steps ticking off."""
        c = self.c; js = c.js; d = s["data"]; st = s["start"]
        steps = d.get("steps", [])
        rows = "".join(f'<div id="{sid}-r{k}" class="cl-r"><i id="{sid}-ri{k}" class="spin"></i><b>{c.esc(t)}</b>'
                       f'<span>{c.esc(d.get("steps_sub", [""] * len(steps))[k] if k < len(d.get("steps_sub", [])) else "")}</span></div>' for k, t in enumerate(steps))
        prompt = d.get("prompt", "")
        h = f'''<div id="{sid}-card" class="stagecard cl"><div class="cl-bar"><i></i><i></i><i></i><span>Claude Code</span><em id="{sid}-ok">✓</em></div>
          <div class="cl-q">✳ {c.esc(d.get("ask", "¿Qué construimos hoy?"))}</div>
          <div class="cl-in"><span>›</span><p>{c.chars(prompt, sid + "-p")}<i class="cl-caret"></i></p></div>
          <div class="cl-steps">{rows}</div></div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:100,scale:0.94}},{{opacity:1,y:0,scale:1,duration:0.5,ease:"expo.out"}},{st + 0.15:.3f});')
        t0 = st + 0.4; step = min(0.04, 0.8 / max(1, len(prompt)))  # ritmo 12-nov: prompt in <=0.8 s
        c.typed(f"{sid}-p", len(prompt), t0, step)
        for k in range(0, len(prompt), 2): c.place(self.sfx["click"](), t0 + k * step, 0.25)
        t1 = t0 + len(prompt) * step + 0.15  # steps tick while the sentence is spoken, not after it
        for k in range(len(steps)):
            tk = t1 + k * float(d.get("step_gap", 0.32))
            js(f'tl.fromTo("#{sid}-r{k}",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.22,ease:"power2.out"}},{tk:.3f});')
            js(f'tl.to("#{sid}-ri{k}",{{rotation:360,duration:0.3,ease:"none",repeat:0}},{tk:.3f});')
            js(f'tl.to("#{sid}-ri{k}",{{backgroundColor:"{c.GOOD}",borderColor:"{c.GOOD}",scale:1.2,duration:0.1}},{tk + 0.3:.3f});')
            js(f'tl.to("#{sid}-ri{k}",{{scale:1,duration:0.15}},{tk + 0.4:.3f});')
            c.place(c.pop(), tk + 0.3, 0.25)
        js(f'tl.fromTo("#{sid}-ok",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(3)"}},{t1 + len(steps) * 0.38 + 0.1:.3f});')
        return h

    def card_chart(self, s, sid):
        """Growth chart: axes, dashed curve, 'ESTÁS AQUÍ' pin, then the curve shoots up."""
        c = self.c; js = c.js; d = s["data"]; st = s["start"]; ht = s["hero_t"]
        W0, H0 = 860, 470
        path = "M60 400 C 300 392 480 370 600 280 S 760 80 820 40"
        h = f'''<div id="{sid}-card" class="stagecard chartc"><div class="ch-h"><b>{c.esc(d.get("title", ""))}</b><span class="mono">{c.esc(d.get("sub", ""))}</span></div>
          <svg viewBox="0 0 {W0} {H0}" width="{W0}" height="{H0}">
            <line x1="60" y1="420" x2="830" y2="420" stroke="{c.INK}" stroke-width="5"/><line x1="60" y1="420" x2="60" y2="20" stroke="{c.INK}" stroke-width="5"/>
            <path d="{path}" fill="none" stroke="{c.INK}" stroke-opacity=".18" stroke-width="6" stroke-dasharray="14 14"/>
            <path id="{sid}-cv" d="{path}" pathLength="1" fill="none" stroke="{c.ACC}" stroke-width="11" stroke-linecap="round"/>
            <path id="{sid}-ar" d="{path} L820 420 L60 420Z" fill="{c.ACC}" opacity="0"/>
          </svg>
          <div id="{sid}-pin" class="pin" style="left:{d.get("here_x", 120)}px;top:{d.get("here_y", 300)}px"><i></i><span>{c.esc(d.get("here", "ESTÁS AQUÍ"))}</span></div>
          <div id="{sid}-end" class="ch-end"><b>{c.esc(d.get("end", ""))}</b><small>{c.esc(d.get("end_sub", ""))}</small></div>
          <div id="{sid}-now" class="nowpill">● {c.esc(d.get("now", "AHORA"))}</div></div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:90}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{st + 0.15:.3f});')
        js(f'tl.set("#{sid}-cv",{{strokeDasharray:1,strokeDashoffset:1}},0);')
        js(f'tl.to("#{sid}-cv",{{strokeDashoffset:0.82,duration:0.5,ease:"power2.out"}},{st + 0.45:.3f});')
        js(f'tl.fromTo("#{sid}-now",{{opacity:0,scale:0.4}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2.5)"}},{st + 0.55:.3f});')
        js(f'tl.fromTo("#{sid}-pin",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out"}},{st + 0.7:.3f});')
        js(f'tl.to("#{sid}-cv",{{strokeDashoffset:0,duration:0.55,ease:"power3.in"}},{ht:.3f});')
        js(f'tl.to("#{sid}-ar",{{opacity:0.12,duration:0.4}},{ht + 0.4:.3f});')
        js(f'tl.fromTo("#{sid}-end",{{opacity:0,scale:0.5,rotation:-8}},{{opacity:1,scale:1,rotation:-3,duration:0.4,ease:"back.out(2.6)"}},{ht + 0.5:.3f});')
        c.place(c.whoosh(0.5), ht, 0.25); c.place(self.sfx["boing"](), st + 0.75, 0.25); c.place(c.pop(), ht + 0.5, 0.4)
        return h

    def card_slots(self, s, sid):
        """'THIS MARKET 3/10': slots grid filling up with a progress bar; the last free slot blinks."""
        c = self.c; js = c.js; d = s["data"]; st = s["start"]; ht = s["hero_t"]
        n, a, b = int(d.get("total", 10)), int(d.get("from", 3)), int(d.get("to", 9))
        cells = "".join(f'<i id="{sid}-c{k}" class="slot"><span></span></i>' for k in range(n))
        h = f'''<div id="{sid}-card" class="stagecard slots"><div class="sl-h"><b>{c.esc(d.get("title", "ESTE MERCADO"))}</b>
            <span class="mono">{c.esc(d.get("label", "huecos ocupados"))} <em id="{sid}-n">{a}</em>/{n}</span></div>
          <div class="sl-bar"><i id="{sid}-bar"></i></div><div class="sl-grid">{cells}</div>
          <div id="{sid}-last" class="sl-last">{c.esc(d.get("last", "1 LIBRE"))}</div></div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:90}},{{opacity:1,y:0,duration:0.45,ease:"expo.out"}},{st + 0.15:.3f});')
        js(f'tl.set("#{sid}-bar",{{scaleX:{a / n:.3f}}},0);')
        for k in range(n):
            js(f'tl.set("#{sid}-c{k}",{{className:"slot{" on" if k < a else ""}"}},0);')
        for j, k in enumerate(range(a, b)):
            t = ht - 0.2 + j * 0.16
            js(f'tl.set("#{sid}-c{k}",{{className:"slot on"}},{t:.3f});')
            js(f'tl.fromTo("#{sid}-c{k}",{{scale:1.3}},{{scale:1,duration:0.25,ease:"back.out(3)"}},{t:.3f});')
            js(f'tl.set("#{sid}-n",{{textContent:"{k + 1}"}},{t:.3f});')
            js(f'tl.to("#{sid}-bar",{{scaleX:{(k + 1) / n:.3f},duration:0.15}},{t:.3f});')
            c.place(c.pop(), t, 0.22)
        tl_ = ht - 0.2 + (b - a) * 0.16 + 0.1
        if b < n:
            js(f'tl.to("#{sid}-c{b}",{{borderColor:"{c.BAD}",duration:0.12,repeat:7,yoyo:true}},{tl_:.3f});')
        js(f'tl.fromTo("#{sid}-last",{{opacity:0,scale:0.4,rotation:-14}},{{opacity:1,scale:1,rotation:-6,duration:0.35,ease:"back.out(2.6)"}},{tl_:.3f});')
        js(f'tl.to("#{sid}-bar",{{backgroundColor:"{c.BAD}",duration:0.2}},{tl_:.3f});')
        c.place(self.sfx["thud"](), tl_, 0.35)
        return h

    def card_calendar(self, s, sid):
        """Tear-off calendar: 'HOY' page rips away and reveals the future page."""
        c = self.c; js = c.js; d = s["data"]; st = s["start"]; ht = s["hero_t"]
        h = f'''<div id="{sid}-card" class="stagecard calw"><div class="cal back"><div class="cal-t">{c.esc(d.get("to_head", "+3 MESES"))}</div>
            <b id="{sid}-big">{c.esc(d.get("to", "3"))}</b><small>{c.esc(d.get("to_sub", "MESES DESPUÉS"))}</small></div>
          <div id="{sid}-front" class="cal front"><div class="cal-t">{c.esc(d.get("from_head", "HOY"))}</div><b>{c.esc(d.get("from", "AHORA"))}</b><small>{c.esc(d.get("from_sub", "día 1"))}</small></div>
          <div id="{sid}-tag" class="cal-tag">{c.esc(d.get("tag", ""))}</div></div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:100,rotation:-4}},{{opacity:1,y:0,rotation:0,duration:0.45,ease:"back.out(1.6)"}},{st + 0.15:.3f});')
        js(f'tl.to("#{sid}-front",{{rotation:-28,x:-80,y:-30,duration:0.18,ease:"power2.in"}},{ht - 0.15:.3f});')
        js(f'tl.to("#{sid}-front",{{rotation:-70,x:-900,y:420,opacity:0,duration:0.45,ease:"power2.in"}},{ht + 0.03:.3f});')
        js(f'tl.fromTo("#{sid}-big",{{scale:0.6}},{{scale:1,duration:0.4,ease:"elastic.out(1,0.5)"}},{ht + 0.1:.3f});')
        if d.get("tag"):
            js(f'tl.fromTo("#{sid}-tag",{{opacity:0,scale:0.3}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2.6)"}},{ht + 0.5:.3f});')
        c.place(self.sfx["paper"](), ht - 0.15, 0.7); c.place(c.whoosh(0.35), ht, 0.25)
        return h

    def card_profile(self, s, sid):
        """Instagram-like profile; followers counter rolls and gets a hand-drawn circle."""
        c = self.c; js = c.js; d = s["data"]; st = s["start"]; ht = s["hero_t"]
        a, b = d.get("from", 0), d["to"]
        grid = "".join(f'<i style="background:{["#2B2D33", "#3a3550", c.ACC, "#1C1D21", "#5b4b8a", "#2B2D33"][k]}"></i>' for k in range(6))
        h = f'''<div id="{sid}-card" class="stagecard igp"><div class="ig-top"><span>+</span><b>{c.esc(d.get("handle", "brcstudio.es"))}</b><span>≡</span></div>
          <div class="ig-row"><span class="logo ig-av">brc</span>
            <div><b>{c.esc(str(d.get("posts", 12)))}</b><small>posts</small></div>
            <div class="ig-f"><b id="{sid}-n">{a}</b><small>{c.esc(d.get("label", "seguidores"))}</small>
              <svg viewBox="0 0 240 140" class="ig-circ"><path id="{sid}-ci" pathLength="1" d="M200 30 C260 60 220 130 120 128 C20 126 -10 60 60 20 C110 -6 180 4 214 40" fill="none" stroke="{c.BAD}" stroke-width="8" stroke-linecap="round"/></svg></div>
            <div><b>{c.esc(str(d.get("following", 80)))}</b><small>seguidos</small></div></div>
          <div class="ig-bio"><b>{c.esc(d.get("name", "BRC Studio"))}</b><small>{c.esc(d.get("bio", "IA para negocios"))}</small></div>
          <div class="ig-grid">{grid}</div></div>'''
        js(f'tl.fromTo("#{sid}-card",{{opacity:0,y:100,scale:0.95}},{{opacity:1,y:0,scale:1,duration:0.45,ease:"expo.out"}},{st + 0.15:.3f});')
        c.counter(f"#{sid}-n", a, b, st + 0.4, max(0.6, ht - st - 0.3))
        k = 0
        while k * 0.07 < ht - st - 0.3:
            c.place(c.tick(), st + 0.4 + k * 0.07, 0.15); k += 1
        js(f'tl.set("#{sid}-ci",{{strokeDasharray:1,strokeDashoffset:1}},0);')
        js(f'tl.to("#{sid}-ci",{{strokeDashoffset:0,duration:0.4,ease:"power2.inOut"}},{ht:.3f});')
        js(f'tl.to("#{sid}-n",{{color:"{c.BAD}",scale:1.25,duration:0.15,yoyo:true,repeat:1}},{ht:.3f});')
        c.place(self.sfx["paper"](), ht, 0.45)
        return h

    def card_noentry(self, s, sid):
        """N cards that get a prohibition sign one by one (e.g. SIN CÁMARA · SIN CARA · SIN EDITAR)."""
        c = self.c; js = c.js; d = s["data"]; st = s["start"]
        items = d.get("items", [])
        cards = "".join(f'''<div id="{sid}-i{k}" class="ne"><span class="mono">0{k + 1}</span><div class="ne-ic">{c.esc(it.get("icon", "📷"))}
            <svg viewBox="0 0 100 100"><path id="{sid}-x{k}" pathLength="1" d="M50 6a44 44 0 1 0 0.1 0M19 19L81 81" fill="none" stroke="{c.BAD}" stroke-width="10" stroke-linecap="round"/></svg></div>
            <b>{c.esc(it["t"])}</b></div>''' for k, it in enumerate(items))
        h = f'<div id="{sid}-card" class="stagecard nes">{cards}</div>'
        words = [norm(w) for w in s["words"]]
        for k, it in enumerate(items):
            key = norm(it.get("word", it["t"].split()[-1]))
            j = next((j for j, w in enumerate(words) if w.startswith(key)), None)
            t = (c.wtime(s, j) - 0.3) if j is not None else st + 0.4 + k * 0.5
            if s.get("_i") == 0 and k == 0: t = 0.0   # hook scene: something on screen from frame 0
            js(f'tl.fromTo("#{sid}-i{k}",{{opacity:0,y:60,rotation:{(-1) ** k * 6}}},{{opacity:1,y:0,rotation:{(-1) ** k * 2},duration:0.35,ease:"back.out(2)"}},{t:.3f});')
            js(f'tl.set("#{sid}-x{k}",{{strokeDasharray:1,strokeDashoffset:1}},0);')
            js(f'tl.to("#{sid}-x{k}",{{strokeDashoffset:0,duration:0.3,ease:"power2.out"}},{t + 0.2:.3f});')
            js(f'tl.to("#{sid}-i{k} b",{{color:"{c.BAD}",duration:0.1}},{t + 0.4:.3f});')
            c.place(self.sfx["thud"](), t + 0.22, 0.35)
        return h


CSS = """
#cam{position:absolute;inset:0;transform-origin:50% 42%}
#fxl{position:absolute;inset:0;z-index:30;pointer-events:none}
#grain{position:absolute;inset:0;background:url("assets/img/grain.png");opacity:.55;mix-blend-mode:multiply;pointer-events:none;z-index:2}
#streak{position:absolute;inset:0;z-index:39;opacity:0;pointer-events:none;
  background:repeating-linear-gradient(0deg,transparent 0 60px,#14151818 60px 66px,transparent 66px 150px,#14151810 150px 153px)}
.ink{position:absolute;opacity:0}
.conf{position:absolute;opacity:0;border-radius:3px}
.rstamp{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;opacity:0;font-family:"BRC Display"}
.rstamp span{display:block;font-size:1em;line-height:1;color:var(--c);padding:.08em .26em .12em;border:.09em solid var(--c);border-radius:.18em;background:#ffffffd9;
  -webkit-mask-image:url("assets/img/grunge.png");mask-image:url("assets/img/grunge.png");-webkit-mask-size:520px;mask-size:520px;letter-spacing:.01em;white-space:nowrap}
.rstamp small{display:block;margin-top:.12em;font:700 .22em "BRC Mono";letter-spacing:.12em;color:var(--c)}
.stick{position:absolute;transform:translate(-50%,-50%) rotate(var(--r));display:flex;flex-direction:column;align-items:center;opacity:0;background:#fff;border:4px solid #141518;
  border-radius:18px;padding:10px 24px 12px;box-shadow:6px 7px 0 #141518;white-space:nowrap}
.stick b{font:400 64px/1 "BRC Display";color:var(--c)} .stick small{font:700 22px "BRC Mono";letter-spacing:.1em;opacity:.7;margin-top:4px}
.stick::after{content:"";position:absolute;left:-4px;right:-4px;top:50%;border-top:4px dashed #14151830;display:none}
.bigcount{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;opacity:0}
.bigcount b{font:400 170px/0.95 "BRC Display";color:var(--c);letter-spacing:.01em;-webkit-text-stroke:5px #141518;paint-order:stroke fill}
.bigcount small{font:700 28px "BRC Mono";letter-spacing:.1em;margin-top:6px;background:#141518;color:#fff;padding:6px 14px;border-radius:10px}
.draw{position:absolute;left:0;top:0;pointer-events:none}
.chev{position:absolute;width:48px;height:48px;border-left:9px solid;border-top:9px solid;transform:rotate(45deg);opacity:0;border-radius:4px}
.bigcheck{position:absolute;z-index:47;width:140px;height:140px;border-radius:50%;display:grid;place-items:center;border:5px solid #141518;box-shadow:6px 7px 0 #141518;opacity:0}
.bigcheck svg{width:96px;height:96px} .bigcheck path{fill:none;stroke:#fff;stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1}
.dsh{position:relative;background:transparent !important}
.dsh::before{content:"";position:absolute;inset:0;transform:translate(20px,24px);border-radius:inherit;z-index:-2;pointer-events:none;
  background-image:radial-gradient(circle,#141518 1.7px,transparent 2.3px);background-size:8px 8px;opacity:.55}
.dsh::after{content:"";position:absolute;inset:0;border-radius:inherit;z-index:-1;background:var(--cbg,#fff);pointer-events:none}
.cl{top:625px;background:#15161A;color:#E8E6E1;border:3px solid #141518;border-radius:28px;box-shadow:10px 12px 0 #141518;overflow:visible;font-family:"BRC Mono";--cbg:#15161A}
.cl-bar{display:flex;align-items:center;gap:10px;padding:18px 24px;border-bottom:2px solid #ffffff14} .cl-bar i{width:16px;height:16px;border-radius:50%;background:#ffffff30}
.cl-bar span{margin-left:10px;font:700 26px "BRC Inter";opacity:.85} .cl-bar em{margin-left:auto;font-style:normal;width:40px;height:40px;border-radius:50%;background:var(--good);color:#06240f;display:grid;place-items:center;font:700 24px "BRC Inter";opacity:0}
.cl-q{padding:22px 28px 10px;font:500 28px "BRC Inter";color:#D97757}
.cl-in{display:flex;gap:14px;margin:6px 24px 18px;padding:16px 20px;border:2px solid #ffffff26;border-radius:16px;font-size:30px} .cl-in span{color:#ffffff70}
.cl-in p{display:flex;flex-wrap:wrap;align-items:center} .cl-caret{width:4px;height:34px;background:#fff;margin-left:4px}
.cl-steps{padding:0 28px 24px} .cl-r{display:flex;align-items:center;gap:18px;font:700 32px "BRC Inter";height:54px;opacity:0}
.cl-r span{margin-left:auto;font:500 22px "BRC Mono";opacity:.45}
.spin{width:30px;height:30px;border-radius:50%;border:4px solid #ffffff55;border-top-color:#D97757}
.chartc{top:600px;background:#fff;border:3px solid #141518;border-radius:30px;box-shadow:10px 12px 0 #141518;padding:20px 0 10px}
.chartc svg{display:block;margin:0 auto}
.ch-h{display:flex;justify-content:space-between;align-items:baseline;padding:0 30px} .ch-h b{font:400 46px "BRC Display"} .ch-h span{opacity:.5}
.pin{position:absolute;display:flex;align-items:center;gap:10px;opacity:0}
.pin i{width:30px;height:30px;border-radius:50%;background:var(--bad);border:5px solid #141518}
.pin span{font:400 34px "BRC Display";background:#141518;color:#fff;padding:4px 14px 6px;border-radius:10px;transform:rotate(-3deg)}
.ch-end{position:absolute;right:40px;top:110px;display:flex;flex-direction:column;align-items:flex-end;opacity:0}
.ch-end b{font:italic 400 76px/1 "BRC Serif";color:var(--acc)} .ch-end small{font:700 22px "BRC Mono";opacity:.6}
.nowpill{position:absolute;left:60px;bottom:26px;font:700 24px "BRC Inter";color:#fff;background:var(--bad);padding:6px 16px;border-radius:99px;opacity:0}
.slots{top:600px;background:#fff;border:3px solid #141518;border-radius:30px;box-shadow:10px 12px 0 #141518;padding:24px 28px 30px}
.sl-h{display:flex;justify-content:space-between;align-items:baseline} .sl-h b{font:400 64px/1 "BRC Display"} .sl-h em{font-style:normal;color:var(--bad);font-weight:700}
.sl-bar{height:22px;border-radius:99px;border:3px solid #141518;margin:16px 0 22px;overflow:hidden} .sl-bar i{display:block;height:100%;background:var(--acc);transform-origin:left}
.sl-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.slot{height:120px;border-radius:16px;border:4px dashed #14151830;display:grid;place-items:center}
.slot.on{border:4px solid #141518;background:linear-gradient(160deg,#2B2D33,#5b4b8a)} .slot.on span{width:46px;height:46px;border-radius:50%;background:#ffffff40}
.sl-last{position:absolute;right:-20px;bottom:-40px;font:400 54px "BRC Display";color:#fff;background:var(--bad);padding:6px 22px 10px;border-radius:14px;border:4px solid #141518;opacity:0}
.calw{top:620px;height:560px}
.cal{position:absolute;left:150px;width:560px;height:500px;background:#fff;border:4px solid #141518;border-radius:30px;box-shadow:10px 12px 0 #141518;display:flex;flex-direction:column;align-items:center;overflow:hidden;transform-origin:20% 0%}
.cal-t{width:100%;background:var(--bad);color:#fff;font:400 54px "BRC Display";text-align:center;padding:16px 0 10px;border-bottom:4px solid #141518}
.cal b{font:400 260px/1 "BRC Display";margin-top:20px} .cal small{font:700 30px "BRC Mono";letter-spacing:.1em}
.cal.front .cal-t{background:#141518} .cal.front b{font-size:150px;margin-top:70px;transform:rotate(-8deg)}
.cal-tag{position:absolute;right:20px;top:-20px;font:400 40px "BRC Display";background:#F5B841;padding:6px 18px 8px;border:4px solid #141518;border-radius:12px;opacity:0;transform:rotate(-6deg)}
.igp{top:600px;background:#121316;color:#fff;border:3px solid #141518;border-radius:30px;box-shadow:10px 12px 0 #141518;padding:20px 28px 26px;--cbg:#121316}
.ig-top{display:flex;justify-content:space-between;font:700 30px "BRC Inter";opacity:.9}
.ig-row{display:flex;align-items:center;justify-content:space-between;margin:22px 0 10px;text-align:center}
.ig-row b{display:block;font:700 44px "BRC Inter"} .ig-row small{font:500 24px "BRC Inter";opacity:.7}
.ig-av{width:130px;height:130px;border-radius:50%;font-size:46px;background:var(--acc);border:4px solid #fff}
.ig-f{position:relative} .ig-circ{position:absolute;left:-60px;top:-30px;width:240px;height:140px;overflow:visible}
.ig-bio b{font:700 30px "BRC Inter"} .ig-bio small{display:block;font:500 26px "BRC Inter";opacity:.7}
.ig-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:16px} .ig-grid i{height:130px;border-radius:8px}
.nes{top:640px;display:flex;gap:22px;justify-content:center}
.ne{width:260px;height:400px;background:#fff;border:3px solid #141518;border-radius:26px;box-shadow:8px 10px 0 #141518;display:flex;flex-direction:column;align-items:center;padding:20px 10px;opacity:0}
.ne .mono{align-self:flex-start;opacity:.5;font-size:22px;margin-left:12px}
.ne-ic{position:relative;width:180px;height:180px;display:grid;place-items:center;font-size:96px;margin:18px 0}
.ne-ic svg{position:absolute;inset:0;width:180px;height:180px}
.ne b{font:400 56px "BRC Display";text-align:center;line-height:1}
.top .lbl.chap{display:block;position:absolute;top:-62px;left:0;font:500 26px "BRC Mono";letter-spacing:.04em;color:#141518;opacity:0;white-space:nowrap}
"""


def make_textures(img_dir):
    """Paper grain tile and the stamp grunge mask (generated once, deterministic)."""
    import os
    os.makedirs(img_dir, exist_ok=True)
    g = os.path.join(img_dir, "grain.png"); m = os.path.join(img_dir, "grunge.png")
    if os.path.exists(g) and os.path.exists(m): return   # committed in the repo; PIL only needed to regenerate
    from PIL import Image
    if not os.path.exists(g):
        rng = np.random.default_rng(3)
        a = (rng.random((256, 256)) ** 6 * 70).astype(np.uint8)  # sparse dark specks
        img = np.zeros((256, 256, 4), np.uint8); img[..., 3] = a
        Image.fromarray(img, "RGBA").save(g)
    if not os.path.exists(m):
        rng = np.random.default_rng(5)
        n = rng.random((130, 260))
        big = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((520, 260), Image.BILINEAR)) / 255.0
        fine = rng.random((260, 520))
        alpha = np.where((big < 0.16) | (fine < 0.07), 0, 255).astype(np.uint8)
        img = np.zeros((260, 520, 4), np.uint8); img[..., 3] = alpha
        Image.fromarray(img, "RGBA").save(m)
