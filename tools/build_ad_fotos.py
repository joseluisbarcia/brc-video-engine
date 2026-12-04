"""Anuncio de Meta con FOTOS de ChatGPT (variante C): fotos con zoom lento + voz en off de María + tarjetas del motor.
Ángulo: «tu teléfono suena poco» → alguien busca ahora mismo → tarjetas A → oferta → tarjetas B → CTA.
Uso: python3 tools/build_ad_fotos.py  (en una carpeta con assets/ y v/ → brc-renders, y fonts/)"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, "build_ad_presentadora.py"), encoding="utf-8").read().split('\nos.makedirs("w"')[0]
exec(_src)  # R, SRC, VOZ, CHUNKS, run, make_ass…

OUT = "anuncio-meta-fotos-v1.mp4"
F = "assets/fotos-meta"
VOZ.update({"f1": ("v/voices/maria-audio-v7-fotos-1a.mp3", 0.0), "f2": ("v/voices/maria-audio-v7-fotos-2b.mp3", 0.0)})
CHUNKS.update({
    "f1": ["Si tu teléfono", "suena *poco*,", "no es mala *suerte*."],
    "f2": ["Ahora mismo, alguien está", "buscando lo que tú haces", "en *Google* *Maps*."],
})
TRAMOS = {  # tramo → (audio, fotos en orden)
    "f1": (VOZ["f1"][0], ["img-07-reformista-sin-obra", "a02c-taller", "img-18-telefono-fijo-tienda-vacia"]),
    "f2": (VOZ["f2"][0], ["img-09-urgencia-en-casa", "img-10-de-noche-en-el-portal", "img-12-busqueda-en-la-calle"]),
    "p2": (VOZ["p2"][0], ["a06a-cuentas", "a03b-pelu", "img-19-agenda-vacia-boligrafo"]),
    "p3": (VOZ["p3"][0], ["img-13-llamada-en-la-obra", "img-14-peluquera-agenda-llena", "img-20-mano-apuntando-cita"]),
}
ORDEN = ["f1", "f2", "a", "p2", "b", "p3"]
VF = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,format=yuv420p"


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def kb(i, d):
    """Zoom lento (alterna acercar / alejar) sobre la foto a 2x para que no tiemble."""
    n = max(int(round(d * 30)), 1)
    z = f"1.0+0.07*on/{n}" if i % 2 == 0 else f"1.07-0.07*on/{n}"
    return (f"scale=-2:3840,crop=2160:3840,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
            f"setsar=1,format=yuv420p,trim=0:{d:.3f},setpts=PTS-STARTPTS")


os.makedirs("wf", exist_ok=True)
for k in ["a", "b"]:
    if not os.path.exists(f"wf/{k}.mp4"): run("curl", "-fsSL", "-o", f"wf/{k}.mp4", SRC[k])

norm = []
for k in ORDEN:
    o = f"wf/n-{k}.mp4"
    if k in TRAMOS:
        audio, fotos = TRAMOS[k]
        total = dur(audio) + 0.25
        each = total / len(fotos)
        ins, fl = [], []
        for i, f in enumerate(fotos):
            ins += ["-loop", "1", "-framerate", "30", "-t", f"{each:.3f}", "-i", f"{F}/{f}.jpg"]
            fl.append(f"[{i}:v]{kb(i, each)}[v{i}]")
        make_ass(k, f"wf/{k}.ass")
        fl.append("".join(f"[v{i}]" for i in range(len(fotos))) + f"concat=n={len(fotos)}:v=1:a=0,subtitles=wf/{k}.ass:fontsdir=fonts[v]")
        fl.append(f"[{len(fotos)}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{total:.3f},loudnorm=I=-15:TP=-1.5:LRA=9[a]")
        run("ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-i", audio, "-filter_complex", ";".join(fl),
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", o)
    else:
        run("ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"wf/{k}.mp4", "-vf", VF,
            "-af", "aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9",
            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", o)
    norm.append(o)
open("wf/list.txt", "w").write("".join(f"file '{os.path.basename(n)}'\n" for n in norm))
run("ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "wf/list.txt",
    "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-profile:v", "high",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT)
print("OK", dur(OUT))
