#!/usr/bin/env python3
"""Desmontaje automático de reels (radar de referencias, 6-dic-2026).

Uso: python3 tools/reel_teardown.py radar/queue/<fecha>.json [salida]

La cola es una lista de {"url", "account", "likes", "comments", "median_likes", "published"}
que prepara la tarea semanal a partir de los competidores de Metricool.
Por cada reel: descarga sin sesión con yt-dlp, transcribe con faster-whisper,
saca hojas de fotogramas, cortes de plano y tramos quietos, y lo deja en
<salida>/<id>/ para que Claude escriba la ficha (skill brc-reel-analyze).
Si un reel no se puede descargar, se apunta en el resumen y se sigue.
"""
import json, os, re, subprocess, sys

import numpy as np


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def reel_id(url):
    m = re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", url)
    return m.group(1) if m else re.sub(r"\W+", "_", url)[-20:]


def duration(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def download(url, d):
    out = os.path.join(d, "video.%(ext)s")
    r = sh(["yt-dlp", "--no-playlist", "--no-warnings", "-f", "mp4/best",
            "--write-info-json", "--socket-timeout", "30", "--retries", "2",
            "-o", out, url], timeout=240)
    vids = [f for f in os.listdir(d) if f.startswith("video.") and not f.endswith(".json")]
    if r.returncode != 0 or not vids:
        err = (r.stderr or r.stdout).strip().splitlines()
        return None, err[-1][:300] if err else "yt-dlp sin salida"
    return os.path.join(d, vids[0]), None


def info(d):
    p = os.path.join(d, "video.info.json")
    if not os.path.exists(p):
        return {}
    j = json.load(open(p))
    os.remove(p)  # no guardar el JSON completo (lleva datos del autor que no hacen falta)
    keep = ["title", "description", "uploader", "channel", "duration", "view_count",
            "like_count", "comment_count", "timestamp", "upload_date"]
    return {k: j.get(k) for k in keep if j.get(k) is not None}


def transcribe(video, d):
    # Audio a 16 kHz en memoria (evita PyAV, que da errores de versión con faster-whisper)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    from faster_whisper import WhisperModel
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    segs, inf = model.transcribe(audio, word_timestamps=True, vad_filter=True)
    words, lines = [], []
    for s in segs:
        lines.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"t": round(w.start, 2), "end": round(w.end, 2), "w": w.word.strip()})
    json.dump({"language": inf.language, "lines": lines, "words": words},
              open(os.path.join(d, "transcript.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(d, "transcript.txt"), "w").write(
        "\n".join(f"[{l['start']:5.1f}] {l['text']}" for l in lines))
    first = words[0]["t"] if words else None
    w03 = sum(1 for w in words if w["t"] < 3.0)
    return {"language": inf.language, "first_word_s": first, "words_per_s_0_3": round(w03 / 3, 2),
            "words": len(words)}


def frames(video, d):
    sh(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", "fps=2,scale=200:-2,tile=6x4",
        "-q:v", "5", os.path.join(d, "sheet_%02d.jpg")])
    sh(["ffmpeg", "-y", "-v", "error", "-i", video, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", os.path.join(d, "frame0.jpg")])
    sh(["ffmpeg", "-y", "-v", "error", "-t", "3", "-i", video, "-vf", "fps=10,scale=240:-2,tile=10x3",
        "-frames:v", "1", "-q:v", "5", os.path.join(d, "hook3s.jpg")])
    r = sh(["tesseract", os.path.join(d, "frame0.jpg"), "-", "-l", "spa+eng"])
    return r.stdout.strip()[:400]


def cuts(video):
    r = sh(["ffmpeg", "-v", "info", "-i", video, "-vf", "select='gt(scene,0.3)',showinfo",
            "-f", "null", "-"])
    ts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    return ts


def still_spans(video, fps=10, w=64, h=114, thr=1.2, min_len=0.3):
    """Tramos quietos: fotogramas casi iguales durante >= min_len s.

    thr = diferencia media absoluta (0-255) por debajo de la cual dos fotogramas
    seguidos cuentan como "quietos". Medido con vídeo reducido a 64x114 en gris.
    """
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf",
                        f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    buf = np.frombuffer(r.stdout, dtype=np.uint8)
    n = len(buf) // (w * h)
    if n < 2:
        return []
    f = buf[: n * w * h].reshape(n, h, w).astype(np.int16)
    diff = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    spans, start = [], None
    for i, dv in enumerate(diff):
        if dv < thr:
            start = i if start is None else start
        else:
            if start is not None and (i - start) / fps >= min_len:
                spans.append([round(start / fps, 2), round(i / fps, 2)])
            start = None
    if start is not None and (len(diff) - start) / fps >= min_len:
        spans.append([round(start / fps, 2), round(len(diff) / fps, 2)])
    return spans


def main():
    queue = json.load(open(sys.argv[1]))
    out = sys.argv[2] if len(sys.argv) > 2 else "radar/out"
    os.makedirs(out, exist_ok=True)
    summary = []
    for item in queue:
        rid = reel_id(item["url"])
        d = os.path.join(out, rid)
        os.makedirs(d, exist_ok=True)
        rec = {"id": rid, **item}
        try:
            video, err = download(item["url"], d)
            if not video:
                rec["status"] = "no_descargado"
                rec["error"] = err
                summary.append(rec)
                print(f"NO {rid}: {err}")
                continue
            dur = duration(video)
            rec["status"] = "ok"
            rec["duration_s"] = round(dur, 2)
            rec["meta"] = info(d)
            rec["ocr_frame0"] = frames(video, d)
            c = cuts(video)
            rec["cuts"] = len(c)
            rec["s_per_cut"] = round(dur / (len(c) + 1), 2) if dur else None
            st = still_spans(video)
            rec["still_spans"] = st
            rec["still_count"] = len(st)
            rec["still_total_s"] = round(sum(b - a for a, b in st), 2)
            rec["transcript"] = transcribe(video, d)
            os.remove(video)  # no se guarda el vídeo del tercero, solo el desmontaje
            print(f"OK {rid}: {dur:.1f}s, {len(c)} cortes, {len(st)} tramos quietos")
        except Exception as e:  # un reel roto no para la cola
            rec["status"] = "error"
            rec["error"] = str(e)[:300]
            print(f"ERR {rid}: {e}")
        json.dump(rec, open(os.path.join(d, "metrics.json"), "w"), ensure_ascii=False, indent=1)
        summary.append(rec)
    json.dump(summary, open(os.path.join(out, "summary.json"), "w"), ensure_ascii=False, indent=1)
    ok = sum(1 for s in summary if s.get("status") == "ok")
    print(f"RESUMEN {ok}/{len(summary)} desmontados")


if __name__ == "__main__":
    main()
