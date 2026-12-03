"""Mezcla sonido ambiente suave por debajo de la voz de clips ya hechos (p. ej. lipsync de Higgsfield).

Uso: python3 tools/mix_ambience.py mixes/<nombre>.json
  {"clips": [{"name": "maria-p1", "video": "https://...mp4", "sfx": "https://...mp3",
              "sfx_db": -24, "sfx_start": 3.0, "max_dur": 6.0}]}
Opcional por clip: "voice_fx" (filtro de audio para la voz, p. ej. sonido de móvil en la calle), "voice_db",
"vf" (filtro de color de ffmpeg, p. ej. "eq=saturation=0.9") → recodifica el vídeo.
Salida: renders/mix/<name>.mp4 (vídeo intacto, audio = voz + ambiente con fundidos).
"""
import json, os, subprocess, sys, urllib.request

def get(url, path):
    print("GET", url.split("?")[0][-60:], flush=True)
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "120", "-A", "Mozilla/5.0", "-o", path, url], check=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).decode())

cfg = json.load(open(sys.argv[1]))
os.makedirs("renders/mix", exist_ok=True); os.makedirs("tmpmix", exist_ok=True)
for c in cfg["clips"]:
    v, s, o = f"tmpmix/{c['name']}.mp4", f"tmpmix/{c['name']}-sfx.mp3", f"renders/mix/{c['name']}" + ("" if "." in c["name"] else ".mp4")
    get(c["video"], v)
    if not c.get("sfx"):  # sin ambiente: solo copia (p. ej. para revisar un borrador)
        subprocess.run(["cp", v, o], check=True); print("COPY", o); continue
    get(c["sfx"], s)
    d = min(dur(v), c.get("max_dur", 999))
    st, db = c.get("sfx_start", 3.0), c.get("sfx_db", -24)
    fo = max(d - 0.35, 0)
    fc = (f"[1:a]atrim=start={st}:duration={d},asetpts=PTS-STARTPTS,volume={db}dB,afade=t=in:d=0.25,afade=t=out:st={fo}:d=0.35[amb];"
          f"[0:a]{c.get('voice_fx', 'anull')},volume={c.get('voice_db', 0)}dB,apad,atrim=duration={d}[voz];[voz][amb]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    vmap = "0:v"
    if c.get("vf"):
        fc += f";[0:v]{c['vf']}[v]"; vmap = "[v]"
    print("FFMPEG", c["name"], flush=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", v, "-i", s, "-filter_complex", fc,
                    "-map", vmap, "-map", "[a]", "-t", f"{d:.3f}",
                    *(["-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p"] if c.get("vf") else ["-c:v", "copy"]), "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", o], check=True)
    print("MIX", o, round(d, 2))
