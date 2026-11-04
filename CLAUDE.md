# brc-video-engine — instrucciones para Claude

Motor de reels de BRC Studio (IG + TikTok, 1080×1920). Un reel = un `scripts/*.json`.
Documento maestro de estrategia: Google Drive → carpeta "BRC Video" (Google Doc "BRC Studio — Estrategia y motor de vídeo con IA").

## Flujo
1. Guion → `scripts/AAAA-MM-DD-<slug>.json` (formato abajo).
2. Push a `main` → GitHub Actions `render.yml` renderiza los JSON nuevos o modificados → MP4 en la release `renders` y en el artifact del run.
3. Revisión humana del MP4 → programación en Metricool (marca BRC Studio, antes "PsyMorph").

Referencias: no se descargan reels de IG/TikTok automáticamente (términos de Instagram). Jose sube el vídeo desde el iPhone a Drive → BRC Video → Referencias o al chat; se analiza con ffmpeg + `hyperframes measure` + transcripción y se guarda la ficha con la skill brc-reel-analyze en el proyecto (swipe/). Patrones y plantillas de guion: swipe/PATRONES.md del proyecto.

El entorno de Claude en la nube no llega a ElevenLabs: la voz de producción se genera en Actions.

## Formato del guion
```json
{
  "id": "slug", "handle": "@brcstudio",
  "voice": "ef_dora", "speed": 1.08,            // Kokoro local (borrador gratis)
  "elevenlabs_voice_id": "",                       // opcional: por defecto el de config.json; con el secret ELEVENLABS_API_KEY → ElevenLabs
  "brand": {"accent": "#7C5CFF", "good": "#2FBF71", "bad": "#E5484D", "dark": "#1C1D21", "light": "#F2F3F3"},
  "scenes": [
    {"theme": "light|dark", "text": "Lo que se ve", "tts": "Lo que se dice (números en letra, siglas deletreadas)",
     "hero": "palabra(s) héroe tal cual aparecen en text", "card": "maps-search|ranking|score|checklist|follow", "data": {}}
  ]
}
```

## Reglas de guion (no negociables)
- Frame 0 = miniatura: el hook ya está en pantalla.
- Una idea por reel, frases de 5 a 9 palabras y una palabra héroe por frase.
- Escena nueva cada 2–3 s; reels de producto de 20 a 45 s, educativos con método con nombre hasta 60–90 s.
- Alternar claro/oscuro solo cuando cambia el "mundo" (la disolución de píxeles se dispara en ese cambio).
- La última escena es siempre `follow`, con un CTA "Comenta PALABRA…".
- Nada de cifras inventadas: los datos de las tarjetas son ilustrativos o reales y comprobados.
- Texto dentro de la franja 168–1330 px y nada bajo el rail derecho de la app.

## Añadir un tipo de tarjeta
`engine/build.py`: escribir `card_<tipo>(s, sid)` (devuelve el HTML y añade tweens con `js(...)`), registrarla en `CARDS` y en `NEED` (segundos mínimos tras la palabra héroe). Animación determinista, con `fromTo` y nada de `Math.random`.
Antes de construir algo a mano, mirar el registro: `npx hyperframes catalog --json`.

## Local
```
python3 engine/build.py scripts/X.json
cd engine
npx hyperframes check
npx hyperframes snapshot --at 0,2,5
npx hyperframes render -o ../renders/X.mp4
```
Requiere Node 22, ffmpeg, Chrome y `pip install numpy kokoro-onnx soundfile`.
