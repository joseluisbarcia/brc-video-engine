"""Anuncio de Meta SIN presentadora (variante B del A/B): b-roll + voz en off de María + tarjetas del motor.
Misma estructura y frases que el de María: gancho → tarjetas A → oferta → tarjetas B → CTA.
Reutiliza las funciones de subtítulos de build_ad_presentadora.py (mismo estilo).
Uso: python3 tools/build_ad_broll.py  (en una carpeta con assets/ → brc-renders/assets y fonts/ con Inter e Instrument Serif)"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "build_ad_presentadora.py"), encoding="utf-8").read().split('\nos.makedirs("w"')[0]
exec(_src)  # define R, SRC, VOZ, CHUNKS, run, make_ass…

OUT = "anuncio-meta-broll-v1.mp4"
M = f"{R}/2881806576606df8382fba2aeceed15c54d8f320/v/mix"
BROLL = {  # tramo → (audio de María, [(clip, segundos), …]); los segundos se reparten hasta cubrir el audio
    "p1": ("assets/maria/audio/maria-p1-v4.mp3", [("broll-clienta-1080", 2.5), ("broll-fontanero-1080", 0)]),
    "p2": ("assets/maria/audio/maria-p2-v5.mp3", [("broll-fisio-final", 2.6), ("broll-dentista-up", 0)]),
    "p3": ("assets/maria/audio/maria-p3-meta-5s.mp3", [("broll-electricista-final", 2.4), ("broll-reformista-1080", 0)]),
}
VF = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p"


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


os.makedirs("wb", exist_ok=True)
for k in ["a", "b"]:
    if not os.path.exists(f"wb/{k}.mp4"): run("curl", "-fsSL", "-o", f"wb/{k}.mp4", SRC[k])
for _, (_, clips) in BROLL.items():
    for c, _s in clips:
        if not os.path.exists(f"wb/{c}.mp4"): run("curl", "-fsSL", "-o", f"wb/{c}.mp4", f"{M}/{c}.mp4")

norm = []
for k in ["p1", "a", "p2", "b", "p3"]:
    o = f"wb/n-{k}.mp4"
    if k in BROLL:
        audio, clips = BROLL[k]
        total = dur(audio) + 0.25
        first = clips[0][1]; parts = [(clips[0][0], first), (clips[1][0], total - first)]
        ins, fl = [], []
        for i, (c, s) in enumerate(parts):
            ins += ["-t", f"{s:.3f}", "-i", f"wb/{c}.mp4"]
            fl.append(f"[{i}:v]{VF},trim=0:{s:.3f},setpts=PTS-STARTPTS[v{i}]")
        make_ass(k, f"wb/{k}.ass")
        fl.append(f"[v0][v1]concat=n=2:v=1:a=0,subtitles=wb/{k}.ass:fontsdir=fonts[v]")
        fl.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{total:.3f},loudnorm=I=-15:TP=-1.5:LRA=9[a]")
        run("ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-i", audio, "-filter_complex", ";".join(fl),
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", o)
    else:
        run("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"wb/{k}.mp4", "-vf", VF,
            "-af", "aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", o)
    norm.append(o)
open("wb/list.txt", "w").write("".join(f"file '{os.path.basename(n)}'\n" for n in norm))
run("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "wb/list.txt",
    "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-profile:v", "high",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT)
print("OK", dur(OUT))
