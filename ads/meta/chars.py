# Personajes SVG (misma geometría que el obrero aprobado; viewBox 600x820).
# char_svg(pre, outfit, mood, items) -> <div id="{pre}w"><svg id="{pre}">…</svg></div>
# ids que usan las animaciones: {pre}w, {pre}, {pre}head, {pre}bl, {pre}br, {pre}ang2, {pre}st1, {pre}st2, {pre}ph, {pre}glow, {pre}wr, {pre}key
SK, SKD = "#E9B48E", "#C98A63"
OUT = {
 "obrero":    {"shirt": "#2E3542", "sleeve": "#2E3542"},
 "fontanero": {"shirt": "#D9DEE5", "sleeve": "#2F6FD6", "cap": "#1F5FBF", "capd": "#174A96", "suit": "#2F6FD6", "suitd": "#2259B5"},
 "cerrajero": {"shirt": "#2C6E73", "sleeve": "#2C6E73", "cap": "#22262E", "capd": "#111317", "apron": "#8B5A2B", "aprond": "#6E4420"},
}

def _head(pre, mood):
    eyes_angry = (f'<ellipse cx="252" cy="366" rx="21" ry="13" fill="#fff"/><ellipse cx="348" cy="366" rx="21" ry="13" fill="#fff"/>'
                  f'<circle cx="258" cy="372" r="9" fill="#1B1B1B"/><circle cx="352" cy="372" r="9" fill="#1B1B1B"/>'
                  f'<path d="M228 354 L276 364 L276 352 L228 340Z" fill="{SK}"/><path d="M372 354 L324 364 L324 352 L372 340Z" fill="{SK}"/>')
    if mood == "smug":
        brows = (f'<path id="{pre}bl" d="M214 318 Q248 296 284 314" stroke="#2A221E" stroke-width="16" fill="none" stroke-linecap="round"/>'
                 f'<path id="{pre}br" d="M386 318 Q352 296 316 314" stroke="#2A221E" stroke-width="16" fill="none" stroke-linecap="round"/>')
        eyes = ('<path d="M232 370 Q252 352 272 370" stroke="#1B1B1B" stroke-width="7" fill="none" stroke-linecap="round"/>'
                '<path d="M328 370 Q348 352 368 370" stroke="#1B1B1B" stroke-width="7" fill="none" stroke-linecap="round"/>')
        mouth = ('<path d="M250 414 Q300 470 350 414 Z" fill="#7A2E2A"/><path d="M262 416 Q300 426 338 416 L334 428 Q300 436 266 428Z" fill="#fff"/>'
                 '<path d="M276 444 Q300 456 324 444" stroke="#E46B6B" stroke-width="8" fill="none" stroke-linecap="round"/>')
    else:
        brows = (f'<path id="{pre}bl" d="M214 322 L284 350" stroke="#2A221E" stroke-width="18" stroke-linecap="round"/>'
                 f'<path id="{pre}br" d="M386 322 L316 350" stroke="#2A221E" stroke-width="18" stroke-linecap="round"/>'
                 '<path d="M286 338 L292 352 M314 338 L308 352" stroke="#B47752" stroke-width="4" stroke-linecap="round"/>')
        eyes = eyes_angry
        mouth = ('<rect x="258" y="420" width="84" height="30" rx="9" fill="#fff" stroke="#6B3B2A" stroke-width="5"/>'
                 '<path d="M279 421 V449 M300 421 V449 M321 421 V449 M259 435 H341" stroke="#C9C2BC" stroke-width="3"/>'
                 '<path d="M246 452 L258 440 M354 452 L342 440" stroke="#6B3B2A" stroke-width="5" stroke-linecap="round"/>')
    return (f'<ellipse cx="193" cy="345" rx="19" ry="30" fill="{SKD}"/><ellipse cx="407" cy="345" rx="19" ry="30" fill="{SKD}"/>'
            f'<ellipse cx="300" cy="335" rx="108" ry="122" fill="{SK}"/>'
            '<path d="M196 352 Q200 452 300 458 Q400 452 404 352 Q386 418 300 422 Q214 418 196 352Z" fill="#B47752" opacity=".55"/>'
            '<path d="M300 362 Q286 398 304 408" fill="none" stroke="#B47752" stroke-width="6" stroke-linecap="round"/>'
            + eyes + brows + mouth)

def _hat(pre, outfit):
    o = OUT[outfit]
    if outfit == "obrero":
        return (f'<path d="M182 300 Q186 168 300 162 Q414 168 418 300 Z" fill="url(#{pre}hel)"/>'
                '<rect x="289" y="164" width="22" height="134" rx="8" fill="#F2B000"/>'
                '<path d="M160 300 Q300 268 440 300 L446 322 Q300 290 154 322 Z" fill="#E9A400"/>'
                '<path d="M218 262 Q228 205 272 188" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".45"/>')
    logo = ('<circle cx="300" cy="238" r="26" fill="#fff" opacity=".92"/><path d="M286 246 l10-22 6 12 6-6 6 16z" fill="' + o["cap"] + '"/>') if outfit == "fontanero" else \
           ('<circle cx="300" cy="236" r="24" fill="#F5B400"/><rect x="296" y="236" width="8" height="26" rx="3" fill="#F5B400"/><circle cx="300" cy="236" r="9" fill="' + o["cap"] + '"/>')
    return (f'<path d="M186 300 Q188 178 300 172 Q412 178 414 300 Z" fill="{o["cap"]}"/>'
            f'<path d="M300 172 L300 300" stroke="{o["capd"]}" stroke-width="5"/><circle cx="300" cy="176" r="10" fill="{o["capd"]}"/>'
            f'<path d="M178 300 Q300 282 470 298 Q500 304 488 322 Q300 302 176 318 Z" fill="{o["capd"]}"/>' + logo +
            '<path d="M222 262 Q232 212 272 196" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" opacity=".25"/>')

def _body(pre, outfit):
    o = OUT[outfit]
    torso = f'<path d="M70 820 L95 575 Q115 472 215 450 L385 450 Q485 472 505 575 L530 820 Z" fill="{o["shirt"]}"/>'
    if outfit == "obrero":
        return torso + (f'<path d="M130 820 L142 575 Q160 492 228 463 L266 463 L266 820 Z" fill="url(#{pre}ves)"/>'
                        f'<path d="M470 820 L458 575 Q440 492 372 463 L334 463 L334 820 Z" fill="url(#{pre}ves)"/>'
                        '<rect x="134" y="650" width="132" height="30" fill="#E4E7EB"/><rect x="334" y="650" width="132" height="30" fill="#E4E7EB"/>'
                        '<rect x="131" y="735" width="135" height="30" fill="#E4E7EB"/><rect x="334" y="735" width="137" height="30" fill="#E4E7EB"/>'
                        '<path d="M262 463 L300 540 L338 463" fill="none" stroke="#1F2530" stroke-width="10"/>')
    if outfit == "fontanero":
        return torso + (f'<path d="M150 820 L160 590 L440 590 L450 820 Z" fill="{o["suit"]}"/>'
                        f'<rect x="200" y="560" width="200" height="120" rx="14" fill="{o["suit"]}"/>'
                        f'<path d="M205 565 L170 470 M395 565 L430 470" stroke="{o["suitd"]}" stroke-width="30" stroke-linecap="round"/>'
                        '<circle cx="212" cy="575" r="9" fill="#E4E7EB"/><circle cx="388" cy="575" r="9" fill="#E4E7EB"/>'
                        f'<rect x="250" y="600" width="100" height="60" rx="10" fill="{o["suitd"]}"/>'
                        '<path d="M268 618 h64 M268 636 h40" stroke="#9EC1F5" stroke-width="6" stroke-linecap="round"/>'
                        '<path d="M262 463 L300 520 L338 463" fill="none" stroke="#B8C0CB" stroke-width="10"/>')
    return torso + (f'<path d="M160 820 L172 560 Q300 540 428 560 L440 820 Z" fill="{o["apron"]}"/>'
                    f'<path d="M172 560 L215 455 M428 560 L385 455" stroke="{o["aprond"]}" stroke-width="16"/>'
                    f'<rect x="240" y="630" width="120" height="80" rx="12" fill="{o["aprond"]}"/>'
                    '<circle cx="282" cy="668" r="14" fill="none" stroke="#F5B400" stroke-width="6"/><path d="M296 668 h34 M318 668 v10 M326 668 v8" stroke="#F5B400" stroke-width="6" stroke-linecap="round"/>'
                    '<path d="M262 463 L300 520 L338 463" fill="none" stroke="#1F4C50" stroke-width="10"/>')

def _phone(pre, o, text="0", sub="llamadas"):
    return (f'<path d="M460 500 Q520 610 430 640" stroke="{o["sleeve"]}" stroke-width="86" fill="none" stroke-linecap="round"/>'
            f'<g id="{pre}ph" transform="rotate(-14 395 560)">'
            '<rect x="352" y="470" width="96" height="176" rx="16" fill="#15171C"/><rect x="359" y="478" width="82" height="160" rx="11" fill="#262B34"/>'
            f'<circle id="{pre}glow" cx="400" cy="548" r="60" fill="url(#{pre}scrg)" opacity=".6"/>'
            f'<text x="400" y="555" text-anchor="middle" font-family="Cal Sans" font-size="46" fill="#FF6B6B">{text}</text>'
            f'<text x="400" y="585" text-anchor="middle" font-family="Inter" font-weight="700" font-size="13" fill="#C9CDD3">{sub}</text></g>'
            f'<path d="M372 600 Q350 640 392 662 L448 650 Q470 620 452 592 Z" fill="{SK}"/>'
            f'<path d="M372 604 Q356 586 368 570" stroke="{SK}" stroke-width="22" stroke-linecap="round" fill="none"/>')

def _wrench(pre, o):
    return (f'<path d="M140 520 Q70 430 120 330" stroke="{o["sleeve"]}" stroke-width="82" fill="none" stroke-linecap="round"/>'
            f'<g id="{pre}wr" transform="rotate(-20 120 320)">'
            '<rect x="104" y="150" width="34" height="200" rx="14" fill="#9AA3AE"/><rect x="108" y="150" width="10" height="200" rx="5" fill="#C9D0D8"/>'
            '<path d="M84 118 h74 v40 h-20 v-18 h-34 v18 h-20 z" fill="#9AA3AE"/><rect x="104" y="196" width="34" height="14" fill="#7D8692"/></g>'
            f'<ellipse cx="122" cy="318" rx="40" ry="34" fill="{SK}"/>')

def _key(pre, o):
    return (f'<path d="M140 520 Q90 460 150 400" stroke="{o["sleeve"]}" stroke-width="82" fill="none" stroke-linecap="round"/>'
            f'<g id="{pre}key" transform="rotate(-35 150 390)">'
            '<circle cx="150" cy="260" r="62" fill="none" stroke="#F5B400" stroke-width="26"/><circle cx="150" cy="260" r="62" fill="none" stroke="#FFD84A" stroke-width="8"/>'
            '<rect x="138" y="320" width="26" height="250" rx="10" fill="#F5B400"/>'
            '<path d="M164 470 h40 v22 h-40 z M164 520 h30 v22 h-30 z" fill="#F5B400"/></g>'
            f'<ellipse cx="152" cy="398" rx="40" ry="34" fill="{SK}"/>')

def _hammer(pre, o):
    return (f'<path d="M140 520 Q90 460 150 400" stroke="{o["sleeve"]}" stroke-width="82" fill="none" stroke-linecap="round"/>'
            f'<g id="{pre}key" transform="rotate(-25 150 390)">'
            '<rect x="138" y="170" width="28" height="240" rx="12" fill="#B07A45"/><rect x="142" y="170" width="8" height="240" rx="4" fill="#CC9A63"/>'
            '<path d="M84 140 h120 q16 0 16 16 v34 q0 16 -16 16 h-120 q-22 -8 -30 -33 q8 -25 30 -33z" fill="#8D96A2"/>'
            '<rect x="90" y="146" width="110" height="12" rx="6" fill="#B9C1CB"/></g>'
            f'<ellipse cx="152" cy="398" rx="40" ry="34" fill="{SK}"/>')

def char_svg(pre, outfit="obrero", mood="angry", items=("phone",), x=190, y=760, w=700, phone_text="0", phone_sub="llamadas", z=6):
    o = OUT[outfit]; h = int(w * 820 / 600)
    extra = ""
    if "wrench" in items: extra += _wrench(pre, o)
    if "key" in items: extra += _key(pre, o)
    if "hammer" in items: extra += _hammer(pre, o)
    ang = (f'<g transform="translate(468 168)"><g id="{pre}ang2">'
           '<path d="M-34 -10 Q-12 -12 -10 -34 M10 -34 Q12 -12 34 -10 M34 10 Q12 12 10 34 M-10 34 Q-12 12 -34 10" stroke="#E5484D" stroke-width="10" fill="none" stroke-linecap="round"/></g></g>') if mood == "angry" else ""
    steam = (f'<g id="{pre}st1"><circle cx="150" cy="300" r="20" fill="#fff" stroke="#D7D9DD" stroke-width="3"/><circle cx="128" cy="270" r="15" fill="#fff" stroke="#D7D9DD" stroke-width="3"/></g>'
             f'<g id="{pre}st2"><circle cx="452" cy="300" r="20" fill="#fff" stroke="#D7D9DD" stroke-width="3"/><circle cx="474" cy="270" r="15" fill="#fff" stroke="#D7D9DD" stroke-width="3"/></g>') if mood == "angry" else \
            (f'<g id="{pre}st1"><path d="M150 230 l8 18 18 8 -18 8 -8 18 -8 -18 -18 -8 18 -8z" fill="#F5B400"/></g><g id="{pre}st2"><path d="M470 250 l6 14 14 6 -14 6 -6 14 -6 -14 -14 -6 14 -6z" fill="#F5B400"/></g>')
    return (f'<div id="{pre}w" class="abs" style="left:0;top:0;width:1080px;height:1920px;z-index:{z};pointer-events:none">'
            f'<svg id="{pre}" class="abs" style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 600 820">'
            f'<defs><linearGradient id="{pre}hel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD84A"/><stop offset="1" stop-color="#F5B400"/></linearGradient>'
            f'<linearGradient id="{pre}ves" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF8A2A"/><stop offset="1" stop-color="#F05F0A"/></linearGradient>'
            f'<radialGradient id="{pre}scrg"><stop offset="0" stop-color="#FF6B6B" stop-opacity=".9"/><stop offset="1" stop-color="#FF6B6B" stop-opacity="0"/></radialGradient></defs>'
            '<ellipse cx="300" cy="815" rx="260" ry="26" fill="#000" opacity=".08"/>'
            + _body(pre, outfit) + f'<rect x="255" y="395" width="90" height="72" rx="10" fill="{SKD}"/>'
            f'<g id="{pre}head">' + _head(pre, mood) + _hat(pre, outfit) + '</g>' + ang + steam + extra
            + (_phone(pre, o, phone_text, phone_sub) if "phone" in items else "") + '</svg></div>')

def char_anims(pre, t0, t_hit, t_out, mood="angry", js=None):
    """Animación de personaje: respira, humo/destellos, cejas, sacudida en t_hit, sale en t_out."""
    js(f'tl.fromTo("#{pre}",{{y:0}},{{y:-10,duration:0.5,yoyo:true,repeat:{max(1, int((t_out - t0) / 0.5) - 1)},ease:"sine.inOut"}},{t0:.3f});')
    if mood == "angry":
        js(f'tl.fromTo("#{pre}ang2",{{scale:.7}},{{scale:1.25,duration:0.22,yoyo:true,repeat:{max(1, int((t_out - t0) / 0.22))},ease:"sine.inOut",transformOrigin:"0px 0px"}},{t0:.3f});')
        js(f'tl.fromTo("#{pre}bl,#{pre}br",{{y:-6}},{{y:4,duration:0.16,yoyo:true,repeat:{max(1, int((t_out - t0) / 0.16))},ease:"sine.inOut"}},{t0 + 0.1:.3f});')
    for k, g in enumerate((f"#{pre}st1", f"#{pre}st2")):
        js(f'tl.fromTo("{g}",{{opacity:0,y:20,scale:.6}},{{opacity:1,y:-50,scale:1.3,duration:0.55,repeat:{max(1, int((t_out - t0) / 0.55))},ease:"power1.out",transformOrigin:"50% 50%"}},{t0 + 0.05 + k * 0.25:.3f});')
    js(f'tl.to("#{pre}",{{rotation:2.5,x:8,duration:0.05,yoyo:true,repeat:9,transformOrigin:"50% 100%",ease:"none"}},{t_hit + 0.05:.3f});')
