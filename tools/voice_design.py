"""Diseña voces originales con ElevenLabs Voice Design a partir de una descripción.

Uso: python3 tools/voice_design.py voices/<nombre>.json
  {
    "designs": [{"name": "a", "description": "...", "seed": 1}],
    "text": "frase de prueba (100-1000 caracteres)",
    "filter": "robot"              # opcional: versión con filtro metálico además de la limpia
    "save": {"generated_voice_id": "...", "voice_name": "..."}   # opcional: guarda una muestra elegida como voz
  }
Salida: renders/voices/<nombre>-<design>-<n>.mp3 (+ -robot.mp3) y renders/voices/<nombre>.json con los ids.
No clona a nadie: solo crea voces nuevas a partir de una descripción.
"""
import base64, json, os, subprocess, sys, urllib.request, urllib.error

KEY = os.environ.get("ELEVENLABS_API_KEY")
API = "https://api.elevenlabs.io/v1"
ROBOT = ("highpass=f=170,equalizer=f=1600:t=q:w=1.2:g=5,"
         "aecho=0.8:0.6:6:0.28,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16")


def post(path, body):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode(),
                                 headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{path}: {e.code} {e.read()[:400]!r}")


def design(desc, text, seed=None):
    body = {"voice_description": desc, "text": text, "model_id": "eleven_multilingual_ttv_v2",
            "auto_generate_text": False, "guidance_scale": 5}
    if seed is not None:
        body["seed"] = seed
    try:
        return post("/text-to-voice/design", body)
    except RuntimeError as e:
        print("design falló, pruebo create-previews:", e)
        return post("/text-to-voice/create-previews", {"voice_description": desc, "text": text})


def main(path):
    if not KEY:
        sys.exit("Falta ELEVENLABS_API_KEY")
    cfg = json.load(open(path))
    name = os.path.splitext(os.path.basename(path))[0]
    out = "renders/voices"
    os.makedirs(out, exist_ok=True)
    result = {"previews": []}
    if cfg.get("save"):
        s = cfg["save"]
        r = post("/text-to-voice", {"voice_name": s["voice_name"],
                                    "voice_description": s.get("voice_description", s["voice_name"]),
                                    "generated_voice_id": s["generated_voice_id"]})
        result["saved_voice_id"] = r.get("voice_id")
        print("VOICE_ID", r.get("voice_id"))
    if cfg.get("tts"):   # plain TTS clips with a saved voice (pronunciation tests)
        t = cfg["tts"]
        for nm, txt in t["texts"].items():
            req = urllib.request.Request(f"{API}/text-to-speech/{t['voice_id']}?output_format=mp3_44100_128",
                data=json.dumps({"text": txt, "model_id": t.get("model", "eleven_multilingual_v2"),
                                 "voice_settings": t.get("settings", {"stability": 0.62, "similarity_boost": 0.8, "style": 0.12})}).encode(),
                headers={"xi-api-key": KEY, "Content-Type": "application/json"})
            open(f"{out}/{name}-{nm}.mp3", "wb").write(urllib.request.urlopen(req, timeout=120).read())
            result["previews"].append({"file": f"{name}-{nm}.mp3", "text": txt})
            print("TTS", nm)
    for d in cfg.get("designs", []):
        r = design(d["description"], cfg["text"], d.get("seed"))
        for i, p in enumerate(r.get("previews", []), 1):
            f = f"{out}/{name}-{d['name']}-{i}.mp3"
            open(f, "wb").write(base64.b64decode(p["audio_base_64"]))
            item = {"file": os.path.basename(f), "generated_voice_id": p["generated_voice_id"],
                    "design": d["name"]}
            if cfg.get("filter") == "robot":
                g = f.replace(".mp3", "-robot.mp3")
                subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f, "-af", ROBOT, g], check=True)
                item["robot"] = os.path.basename(g)
            result["previews"].append(item)
            print("PREVIEW", item)
    json.dump(result, open(f"{out}/{name}.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1])
