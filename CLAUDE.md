# brc-video-engine — instrucciones para Claude

Motor de reels de BRC Studio (IG + TikTok, 1080×1920). Un reel = un `scripts/*.json`.
Documento maestro de estrategia: Google Drive → carpeta "BRC Video" (Google Doc "BRC Studio — Estrategia y motor de vídeo con IA").

## Flujo
1. Guion → `scripts/AAAA-MM-DD-<slug>.json` (formato abajo).
2. Push a `main` → GitHub Actions `render.yml` renderiza los JSON nuevos o modificados → MP4 en la release `renders` y en el artifact del run.
3. Revisión humana del MP4 → programación en Metricool (marca BRC Studio, antes "PsyMorph").

Referencias: no se descargan reels de IG/TikTok automáticamente (términos de Instagram). Dos vías: las referencias de guion van al chat *Analizador de reels* (skill brc-reel-analyze → ficha en swipe/ del proyecto); las referencias visuales, a Drive → BRC Video → Referencias visuales, y se analizan aquí con ffmpeg + `hyperframes measure` para sacar paleta, tipografía y movimiento. Patrones y plantillas de guion: swipe/PATRONES.md del proyecto.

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
     "hero": "palabra(s) héroe tal cual aparecen en text", "card": "<tipo>", "data": {}}
  ]
}
```

## Reglas de guion (no negociables)
- Frame 0 = miniatura: el hook ya está en pantalla.
- Una idea por reel, frases de 5 a 9 palabras y una palabra héroe por frase.
- Escena nueva cada 2–3 s; reels de producto de 20 a 45 s, educativos con método con nombre hasta 60–90 s.
- **Una sola toma**: no hay cortes ni transiciones de píxeles. Todas las tarjetas viven en un mismo lienzo y la cámara viaja de una a otra siguiendo un hilo de color acento que se dibuja desde la tarjeta anterior. Cada momento sale del anterior.
- Cambiar `theme` entre claro y oscuro solo cuando cambia el "mundo" del guion: el fondo se funde de color durante el viaje de cámara.
- Subtítulos abajo (franja 1150–1320 px), palabra a palabra, con la palabra héroe en color acento.
- La última escena es siempre `follow`, con un CTA "Comenta PALABRA…".
- Nada de cifras inventadas: los datos de las tarjetas son ilustrativos o reales y comprobados.
- Texto dentro de la franja 168–1330 px y nada bajo el rail derecho de la app.

## Añadir un tipo de tarjeta
`engine/build.py`: escribir `card_<tipo>(s, sid)` (devuelve el HTML y añade tweens con `js(...)`), registrarla en `CARDS`, en `NEED` (segundos mínimos tras la palabra héroe) y en `CARD_H` (alto aproximado, para el hilo). La tarjeta ocupa la zona 230–1100 px de la pantalla; nunca la franja de subtítulos. Animación determinista, con `fromTo` y nada de `Math.random`.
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

## Tarjetas disponibles
- `maps-search`, `ranking`, `score`, `checklist`: BRC Local (datos ilustrativos; ver claude/brc-local-para-guiones.md en el proyecto).
- `list`: filas con chip que puede cambiar (`chip` → `chip_to`), `badge`, `highlight`.
- `repo`: tarjeta tipo GitHub con contador de estrellas y "en vez de" tachado. Estrellas verificadas en fuente pública el día del guion.
- `code`: editor o terminal (`kind`) que escribe solo; `ok` = línea final en verde.
- `chat`: conversación con un asistente; la IA escribe palabra a palabra.
- `review`: reseña con estrellas y respuesta opcional del propietario.
- `stat`: número grande con contador y etiquetas.
- `ai-answer`: respuesta de IA con un bloque "Patrocinado".
- `toggles`: interruptores que se encienden solos.
- `render`: barra de render de archivo a vídeo.
- `wave`: onda de voz.
- `funnel`: embudo de 5 niveles con barra NIVEL y dos personajes (`speaker` A/B).
- `follow`: cierre con logo, comentario con `keyword` y botón Seguir → Siguiendo.
Código de las tarjetas nuevas: `engine/cards_extra.py`.

## Plantilla "base" (desde el 6 nov 2026)
`"template": "base"` en el guion → `engine/tpl_base.py` + `engine/mascot.py`.
- Fondo papel crema, frase arriba con la palabra clave en serif itálica de acento, mascota BRC (robot SVG con 8 poses: idle, señalar, arriba, pensar, encoger, pulgar, sorpresa, saludo) abajo a la derecha, checklist persistente abajo a la izquierda.
- Bloques: `"block": "step"` (halftone + chip con número que se queda como badge), `"alert"` (halftone, título en rojo), `"end"`. `"theme": "dark"` cambia el fondo en el corte.
- Por escena: `title`, `label`, `check` (fila del checklist), `stamp` {text, at: "hero"|segundos, color, rot, hold}, `poses` [[start|hero|end|segundos, pose]].
- Tarjetas: subs, repo2, term, cta. Catálogo de efectos: doc del proyecto `claude/catalogo-visual.md`.
- **Zona segura TikTok** (TikTok recorta ~97 px por lado y tapa arriba, iconos a la derecha y el texto abajo): contenido importante dentro de x 110–970, y 250–1480; nada clave a la derecha de x 970 por debajo de y 1000.

## Plantilla "dark" (formato 2, desde el 7 nov 2026)
`"template": "dark"` → `engine/tpl_dark.py`. Navy + dorado, sin mascota. Subtítulos por páginas (≤6 palabras) con caja dorada sobre la palabra que se dice (timestamps reales de ElevenLabs), pills de progreso persistentes (`"pills"`, `"pill": k` en la escena número, `"pills_in"`, `"pills_done"`), transición push con desenfoque entre tarjetas y barrido dorado antes de cada número.
Tarjetas: machine, three, num, ficha, diff, render, human, cta. Para noticias de IA y contenido "cómo lo hago".

## Gancho en el fotograma 0 (desde el 9 nov 2026, tras las primeras métricas)
La mayoría abandona en el primer segundo, así que la escena 0 ya está completa en el fotograma 0: la frase entera visible, la tarjeta en pantalla y animándose desde t=0. `"hook_instant": false` lo desactiva.
- Base: tarjeta nueva `versus` (SIN vs CON, las dos visibles desde t=0). El sello puede entrar en t=0.35 (`"stamp": {"at": 0.35}`).
- Base y dark: `"follow_toast": {"at": 6, "text": "Sígueme para más 🤖", "hold": 2.2}` pide el follow pronto (opcional).
- Reglas de guion: duración de 20–28 s, "gratis" o "viral" en los 3 primeros segundos y 4 ítems como máximo.

## Anatomy (skill de figuras isométricas, MIT, github.com/wheresryan22/anatomy)
- Instalación: `npx skills add wheresryan22/anatomy -g -a claude-code`, o clonarla en `~/.claude/skills/anatomy`.
- Las figuras son páginas HTML vivas (requestAnimationFrame). Para meterlas en un reel se graban de forma determinista con `node tools/anatomy_clip.mjs <pagina.html> <carpeta_frames> <segundos> <fps> [clics_en_segundos]`: usa el reloj falso de Playwright, avanza 1/fps por paso y hace captura. Después, `ffmpeg -framerate 30 -i f%04d.png` genera el MP4.
- Pendiente: la tarjeta `clip` que reproduce ese MP4 dentro de las plantillas base y dark.
