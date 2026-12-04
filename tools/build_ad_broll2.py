"""Anuncio de Meta b-roll v2 (4-dic, Jose): b-roll + voz en off de María + tramos E/F con el tema neón.
Subtítulos ABAJO, grandes y LETRA A LETRA en todo el vídeo (en los b-roll, ASS con una línea por letra;
en las tarjetas, cap_style "type_bottom" del motor).
Uso: python3 tools/build_ad_broll2.py  (en una carpeta con assets/ → brc-renders/assets y fonts/)."""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "build_ad_presentadora.py"), encoding="utf-8").read().split('\nos.makedirs("w"')[0]
exec(_src)  # R, VOZ, CHUNKS, word_times, ass_time, run…

OUT = "anuncio-meta-broll-v2.mp4"
M = f"{R}/2881806576606df8382fba2aeceed15c54d8f320/v/mix"
RS = os.environ.get("RSHA", "e162171c34fd2343c22a8d96254e49aedbed6bb3")
TRAMOS = {"e": f"{R}/{RS}/v/2026-12-04-meta-broll2-tarjetas-e.mp4", "f": f"{R}/{RS}/v/2026-12-04-meta-broll2-tarjetas-f.mp4"}
BROLL = {
    "p1": ("assets/maria/audio/maria-p1-v4.mp3", [("broll-clienta-1080", 2.5), ("broll-fontanero-1080", 0)]),
    "p2": ("assets/maria/audio/maria-p2-v5.mp3", [("broll-fisio-final", 2.6), ("broll-dentista-up", 0)]),
    "p3": ("assets/maria/audio/maria-p3-meta-5s.mp3", [("broll-electricista-final", 2.4), ("broll-reformista-1080", 0)]),
}
ORDEN = ["p1", "e", "p2", "f", "p3"]
VF = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p"
SIZE, KSIZE, MARGIN = 88, 100, 400


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def ass_typed(clip, path):
    """como make_ass, pero cada letra aparece en su momento: un evento por letra con el resto transparente."""
    words, times, end = word_times(clip)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,{SIZE},&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,-1,0,0,0,100,100,-1,0,1,4,5,2,60,60,{MARGIN},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines, k = [], 0
    for chunk in CHUNKS[clip]:
        ws = chunk.split(); n = len(ws)
        t_end = times[k + n] - 0.08 if k + n < len(times) else end + 0.25
        # instantes de cada letra: repartidas en lo que dura cada palabra
        letters = []   # (palabra_idx, letra_idx, t)
        for wi, w in enumerate(ws):
            txt = w.replace("*", ""); t0 = times[k + wi]
            t1 = times[k + wi + 1] if k + wi + 1 < len(times) else t0 + 0.35
            step = min(0.045, max(0.012, (t1 - t0 - 0.04) / max(1, len(txt))))
            letters += [(wi, q, t0 - 0.04 + q * step) for q in range(len(txt))]
        for li, (wi_, q_, t_) in enumerate(letters):
            t_next = letters[li + 1][2] if li + 1 < len(letters) else t_end
            parts = []
            for wi, w in enumerate(ws):
                txt = w.replace("*", ""); kw = "*" in w
                pre = "{\\fnInstrument Serif\\i1\\b0\\fs%d\\c&H7AE2FF&}" % KSIZE if kw else ""
                post = "{\\fnInter\\i0\\b1\\fs%d\\c&HFFFFFF&}" % SIZE if kw else ""
                shown = len(txt) if wi < wi_ else (q_ + 1 if wi == wi_ else 0)
                parts.append(pre + txt[:shown] + ("{\\alpha&HFF&}" + txt[shown:] + "{\\alpha&H00&}" if shown < len(txt) else "") + post)
            lines.append(f"Dialogue: 0,{ass_time(t_)},{ass_time(max(t_next, t_ + 0.02))},Cap,,0,0,0,,{' '.join(parts)}")
        k += n
    open(path, "w").write(head + "\n".join(lines) + "\n")


os.makedirs("wb2", exist_ok=True)
for k, u in TRAMOS.items():
    if not os.path.exists(f"wb2/{k}.mp4"): run("curl", "-fsSL", "-o", f"wb2/{k}.mp4", u)
for _, (_, clips) in BROLL.items():
    for c, _s in clips:
        if not os.path.exists(f"wb2/{c}.mp4"): run("curl", "-fsSL", "-o", f"wb2/{c}.mp4", f"{M}/{c}.mp4")

norm = []
for k in ORDEN:
    o = f"wb2/n-{k}.mp4"
    if k in BROLL:
        audio, clips = BROLL[k]
        total = min(dur(audio) + 0.25, word_times(k)[2] + 0.45)   # sin silencio largo al final (P3 trae 2 s de cola)
        first = clips[0][1]; parts = [(clips[0][0], first), (clips[1][0], total - first)]
        ins, fl = [], []
        for i, (c, s) in enumerate(parts):
            ins += ["-t", f"{s:.3f}", "-i", f"wb2/{c}.mp4"]
            fl.append(f"[{i}:v]{VF},trim=0:{s:.3f},setpts=PTS-STARTPTS[v{i}]")
        ass_typed(k, f"wb2/{k}.ass")
        fl.append(f"[v0][v1]concat=n=2:v=1:a=0,subtitles=wb2/{k}.ass:fontsdir=fonts[v]")
        fl.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{total:.3f},loudnorm=I=-15:TP=-1.5:LRA=9,apad,atrim=0:{total:.3f}[a]")
        run("ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-i", audio, "-filter_complex", ";".join(fl),
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", o)
    else:
        run("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"wb2/{k}.mp4", "-vf", VF,
            "-af", "aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9,apad",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", o)
    norm.append(o)
open("wb2/list.txt", "w").write("".join(f"file '{os.path.basename(n)}'\n" for n in norm))
run("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "wb2/list.txt",
    "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-profile:v", "high",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT)
print("OK", dur(OUT))
