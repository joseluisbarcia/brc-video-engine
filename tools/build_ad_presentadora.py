"""Monta el anuncio de Meta de María: P1 → tarjetas A → P2 → tarjetas B → P3.
Subtítulos grandes quemados en los clips de María (Inter Bold blanca, palabra clave en serif amarilla)."""
import subprocess, re, os, json

R = "https://raw.githubusercontent.com/joseluisbarcia/brc-renders"
SRC = {
    "p1": f"{R}/286bcffbc20e12d532b39d989641bf4361842ce4/v/mix/maria-p1-v2.mp4",
    "a": f"{R}/b8b9f50/v/2026-12-03-meta-maria-tarjetas-a.mp4",
    "p2": f"{R}/fcd005f80b92ad2f60bfc667a84dc48eabfc853a/v/mix/maria-p2-v3.mp4",
    "b": f"{R}/b8b9f50/v/2026-12-03-meta-maria-tarjetas-b.mp4",
    "p3": f"{R}/9fac524f885597d94dbfc987c0fa534405285f33/v/mix/maria-p3-meta-v6.mp4",
}
VOZ = {  # voz limpia (sin ambiente) para medir los tiempos; desfase = segundo del vídeo en que empieza el audio
    "p1": ("assets/maria/audio/maria-p1-v4.mp3", 0.0),
    "p2": ("assets/maria/audio/maria-p2-v5.mp3", 0.0),
    "p3": ("assets/maria/audio/maria-p3-meta-5s.mp3", 0.0),
}
CHUNKS = {
    "p1": ["Oye, una pregunta rápida.", "Si alguien busca tu negocio", "en *Google* *Maps*,", "¿sales tú, o tu *competencia*?"],
    "p2": ["Yo te hago un diagnóstico *gratis*", "de tu ficha.", "Y lo tienes en menos", "de *24* *horas* laborables."],
    "p3": ["Toca el botón de *aquí* *abajo*", "y pídelo.", "Es *gratis*."],
}
# palabras habladas por trozo (para repartir el tiempo; «24» se dice «veinticuatro»)
SPOKEN = {"24": "veinticuatro"}


def run(*a):
    subprocess.run(a, check=True)


def speech_spans(path, off):
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
    ss = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    se = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    spans, cur = [], 0.0
    for a, b in zip(ss, se + [dur]):
        if a > cur + 0.05: spans.append((cur, a))
        cur = b
    if cur < dur - 0.05: spans.append((cur, dur))
    return [(a + off, b + off) for a, b in spans]


def word_times(clip):
    words = [w for c in CHUNKS[clip] for w in c.split()]
    weights = [len(re.sub(r"[^\wáéíóúñü]", "", SPOKEN.get(w.strip("*.,¿?"), w.strip("*")))) + 1 for w in words]
    spans = speech_spans(*VOZ[clip])
    total = sum(b - a for a, b in spans); W = sum(weights)
    times, acc = [], 0.0
    for wt in weights:  # posición en «tiempo de habla» → tiempo real
        pos = acc / W * total; acc += wt
        for a, b in spans:
            if pos <= b - a: times.append(a + pos); break
            pos -= b - a
        else: times.append(spans[-1][1])
    return words, times, spans[-1][1]


def ass_time(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make_ass(clip, path):
    words, times, end = word_times(clip)
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,94,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,-1,0,0,0,100,100,-1,0,1,3.6,4,2,50,50,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines, k = [], 0
    for ci, chunk in enumerate(CHUNKS[clip]):
        n = len(chunk.split()); t0 = times[k] - 0.06
        t1 = times[k + n] - 0.08 if k + n < len(times) else end + 0.25
        parts = []
        for w in chunk.split():
            if "*" in w:  # palabra clave: serif cursiva amarilla, un poco más grande
                parts.append("{\\fnInstrument Serif\\i1\\b0\\fs110\\c&H7AE2FF&}" + w.replace("*", "") + "{\\fnInter\\i0\\b1\\fs94\\c&HFFFFFF&}")
            else:
                parts.append(w)
        lines.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Cap,,0,0,0,,{{\\fad(60,40)}}{' '.join(parts)}")
        k += n
    open(path, "w").write(head + "\n".join(lines) + "\n")


os.makedirs("w", exist_ok=True)
for k, u in SRC.items():
    if not os.path.exists(f"w/{k}.mp4"): run("curl", "-fsSL", "-o", f"w/{k}.mp4", u)
norm = []
for k in ["p1", "a", "p2", "b", "p3"]:
    vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p"
    if k in CHUNKS:
        make_ass(k, f"w/{k}.ass"); vf += f",subtitles=w/{k}.ass:fontsdir=fonts"
    o = f"w/n-{k}.mp4"
    run("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"w/{k}.mp4", "-vf", vf, "-af", "aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9,apad",
        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", o)
    # audio y vídeo del tramo con la misma duración: si el audio sobra, al concatenar se va retrasando
    # y el último plano de María queda desincronizado (4-dic, Jose: «el lipsync del último plano está totalmente desincronizado»)
    norm.append(o)
open("w/list.txt", "w").write("".join(f"file '{os.path.basename(n)}'\n" for n in norm))
run("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "w/list.txt",
    "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p",
    "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "anuncio-meta-maria-v2.mp4")
print("OK", subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "anuncio-meta-maria-v2.mp4"]).decode().strip())
