# brc-video-engine

Reels de BRC Studio generados 100 % por código: `scripts/*.json` → [HyperFrames](https://hyperframes.heygen.com) (HTML + GSAP) → MP4 vertical.

| Qué | Cómo |
| --- | --- |
| Hacer un reel | Subir un `scripts/AAAA-MM-DD-slug.json` a `main`. El MP4 sale en **Releases → renders** en unos 3 min |
| Re-renderizar | Actions → *Render reels* → Run workflow (vacío = todos) |
| Analizar un reel ajeno | Subir el vídeo desde el iPhone a Drive → BRC Video → Referencias (o al chat). Claude lo analiza con la skill brc-reel-analyze; las fichas viven en el proyecto (swipe/) |
| Voz de producción | Secret `ELEVENLABS_API_KEY` + variable `ELEVENLABS_VOICE_ID` (Settings → Secrets and variables → Actions). Sin ellos se usa Kokoro (gratis) |

Las reglas de guion y la guía de desarrollo están en [CLAUDE.md](CLAUDE.md).
