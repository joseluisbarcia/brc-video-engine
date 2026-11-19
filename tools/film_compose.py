#!/usr/bin/env python3
"""Formato film: pone el MOV transparente de HyperFrames (textos y tarjetas) encima de los clips 3D.
Uso: python3 tools/film_compose.py overlay.mov salida.mp4   (lee engine/film_groups.json y engine/assets/audio/*.wav)"""
import json, os, subprocess, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine")
ov, out = sys.argv[1], sys.argv[2]
g = json.load(open(os.path.join(ROOT, "film_groups.json")))
args, fl = [], []
for k, x in enumerate(g["groups"]):
    d = x["end"] - x["start"]
    args += ["-i", os.path.join(ROOT, "assets/clips", x["src"])]
    # hold the last frame if a line runs longer than its clip
    fl.append(f"[{k}:v]tpad=stop_mode=clone:stop_duration=10,trim=duration={d:.3f},setpts=PTS-STARTPTS,fps=30,format=yuv420p[c{k}]")
n = len(g["groups"])
fl.append("".join(f"[c{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[bg]")
args += ["-i", ov, "-i", os.path.join(ROOT, "assets/audio/voice.wav"), "-i", os.path.join(ROOT, "assets/audio/fx.wav")]
fl.append(f"[{n}:v]format=yuva420p[ov];[bg][ov]overlay=0:0:format=auto:shortest=1,format=yuv420p[v]")
fl.append(f"[{n + 1}:a]volume=1[a1];[{n + 2}:a]volume=0.9[a2];[a1][a2]amix=inputs=2:normalize=0[a]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                "-t", f"{g['total']:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", out], check=True)
print("film compuesto", out)
