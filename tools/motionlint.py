#!/usr/bin/env python3
"""Find 'flat' moments in a rendered reel: stretches where almost nothing moves on screen.
usage: python3 tools/motionlint.py renders/x.mp4 [--max-flat 0.7] [--fps 15]
Prints visual events per second and every flat stretch longer than --max-flat seconds."""
import subprocess, sys, numpy as np

def main():
    f = sys.argv[1]
    mx = float(sys.argv[sys.argv.index("--max-flat") + 1]) if "--max-flat" in sys.argv else 0.7
    fps = int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 15
    w, h = 90, 160
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vf", f"fps={fps},scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    moving = d > 0.35
    ev = sum(1 for i in range(1, len(d) - 1) if d[i] > 1.2 and d[i] >= d[i - 1] and d[i] >= d[i + 1])
    dur = len(a) / fps
    print(f"motionlint: {ev} eventos visuales en {dur:.1f} s ({ev / dur:.2f}/s; referencia @adilet.fndr ≈ 3/s)")
    run = 0; bad = 0
    for i, m in enumerate(list(moving) + [True]):
        if not m: run += 1
        else:
            if run / fps > mx:
                bad += 1; print(f"  ⚠ {run / fps:.1f} s casi quieto en {(i - run) / fps:.1f}–{i / fps:.1f} s")
            run = 0
    if not bad: print("  sin momentos planos largos")

if __name__ == "__main__":
    main()
