# brc-video-engine

Reels de BRC Studio generados 100 % por código: `scripts/*.json` → [HyperFrames](https://hyperframes.heygen.com) (HTML + GSAP) → MP4 vertical.

| Qué | Cómo |
| --- | --- |
| Hacer un reel | Subir un `scripts/AAAA-MM-DD-slug.json` a `main`. El MP4 sale en **Releases → renders** en unos 3 min |
| Re-renderizar | Actions → *Render reels* → Run workflow (vacío = todos) |
| Referencias | Guion (hooks, storytelling, ideas): al chat *Analizador de reels*, que crea la ficha en swipe/. Visuales (diseño, tipografía, movimiento): Drive → BRC Video → Referencias visuales |
| Voz de producción | ElevenLabs: secret `ELEVENLABS_API_KEY` + `elevenlabs_voice_id` en `config.json`. Borrador gratis: Run workflow con la casilla *draft* (Kokoro) |

Las reglas de guion y la guía de desarrollo están en [CLAUDE.md](CLAUDE.md).
