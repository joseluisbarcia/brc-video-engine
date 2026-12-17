> **RENDER (28-nov noche): el repo es público y GitHub Actions vuelve a renderizar al hacer push de un guion.**
> Plan B si Actions vuelve a fallar: `tools/render_local.sh scripts/<guion>.json` (render en la sesión; necesita
> que api.elevenlabs.io sea accesible desde la sesión, todavía sin resolver).

# brc-video-engine — instrucciones para Claude

## Novedades 8/9-dic-2026 (chat con Jose) — LEER ANTES DE CADA GUION
- **Formato «autoridad» (ugc, opciones nuevas, opt-in)**: `"bg": "dark"`, `"header": [líneas]` (cajas blancas fijas arriba todo el vídeo), `"panel": {"scale", "top"}` (panel superior más pequeño), `"cap_words": 1` + `"cap_top"` (subtítulos de 1 palabra, blancos con borde negro, encima de la cabeza del robot), `"tts"` por línea (lo que dice la voz si difiere del texto: números con género, etc.). Tarjetas nuevas en `engine/ugc_cards.py`: `score` (85 fichas + nota + sellazo SUSPENSO a pantalla completa con golpe grave, flash, temblor y acercón), `grid27`, `gbp`, `vsrev`, `ai4`, `webphone`, `bigscreen`, `obras`, `offer`. Ejemplo completo: `scripts/2026-12-09-autoridad-85-negocios.json` (reel de autoridad, palabra OBRAS, ya en publicaciones.md).
- **Gancho con impacto en los 2-3 primeros segundos (Jose, 8-dic)**: golpe visual grande + sonido de impacto GRAVE (sin agudos) antes de 0,5 s. Barrido grave solo en la primera transición.
- **Arreglo de subtítulos (8-dic)**: los tiempos de bloque son siempre crecientes y el fundido termina antes de ocultarse; si no, se quedaban palabras «fantasma» al renderizar en Actions.
- **Plantilla 3D «mundo3d» (EN CONSTRUCCIÓN, no usar en tareas programadas)**: Three.js dentro de HyperFrames (`engine/world3d/`, `engine/assets/js/three/`). Jose quiere MUCHO detalle y realismo (referencia: reels 3D de @miriam_lao): robots BRC con brazos, piernas, visera, LEDs, cascos, plástico con reflejos, ciudad de fondo, hologramas, drones, neón. Render lento (~3-4 min por segundo en local). Hasta que Jose la dé por buena, los temas R1209-1/2/3 de `radar/hallazgos.md` (ECC, MarkItDown, Paperclip) NO se programan con otras plantillas.
- **Palabras clave**: EQUIPO la usa @miriam_lao → no usarla. Propuestas para la serie 3D: AGENTES, TOKENS, EMPRESA (comprobar antes que no estén usadas).
- **Si falta tema aprobado (Jose, 9-dic)**: no se deja el hueco vacío; se hace un vídeo de recursos gratis o de skills de Claude (primero ideas «pendiente» del radar que no dependan de la plantilla 3D), apuntado en el doc de temas como «recursos (auto, regla de Jose 9-dic)».
- **Temas DIARIOS y reparto nuevo (Jose, 9-dic noche; manda sobre «Temas aprobados por Jose (7-dic)» y el reparto de la tarea de los viernes, ya desactivada)**: la tarea «Tema diario (TikTok)» (12:10) propone cada día 3 opciones para el primer día sin tema entre hoy+3 y hoy+5 (`[T<MMDD>-21a/b/c] ⏳`, la «a» recomendada). Jose elige antes de las 2:00; si no contesta, la tarea de vídeos usa la «a». «Te reviso el negocio» sale del plan fijo (3,2 s de media en TikTok frente a 5,1 s del resto; 19–41 views en IG): solo si Jose lo pide. Base: herramientas conocidas «de peor a mejor», recursos gratis y skills de Claude (20–30 s); cada semana 1 noticia de IA y 1 reel de autoridad (como el de OBRAS, 25–35 s; retuvo al 73 % más de 3 s en IG). Análisis en resultados/analisis-2026-12-09.md del proyecto.
- **Ojo palabras clave**: AGENTES (15-nov) y EMPRESA (12-nov) ya están usadas según publicaciones.md; para la serie 3D, elegir otras.
- **Biblioteca de guiones de la competencia (Jose, 10-dic)**: solo se guarda el guion completo de los reels con más interacciones (me gusta + comentarios): base histórica de 40 (máx. 8 por cuenta, en tandas de 20) y cada lunes las altas (3-10 días, 20 % mejor de su cuenta, top 10 + 2 de cada cuenta foco). 🎣 = más comentarios que me gusta. `tools/guiones_pick.py` → cola `radar/queue/guiones-*.json` → workflow «Radar de reels» → `tools/guiones_store.py` → repo PRIVADO `joseluisbarcia/brc-radar` (secreto RADAR_TOKEN). Las transcripciones son de terceros: nunca en este repo público, nunca en el log, nunca se copian en nuestros vídeos. Análisis: tarea programada «Biblioteca de guiones».
- **Flujo de guiones (Jose, 10-dic; manda sobre «Tema diario» y la propuesta de 3 temas, ya desactivadas)**: la tarea «Guion del día» (13:23) escribe el guion COMPLETO para hoy+2..4 en `propuestas/<fecha>-<slug>.json` (fuera de scripts/: no se renderiza) imitando estructura y tipo de gancho del reel de la biblioteca con más interacciones sin usar (`radar/guiones_usados.txt`), o 1 vez por semana la noticia de IA más importante; línea `[T<MMDD>-21] ⏳` en el doc de temas y bloque «📝 GUION» en Avisos. El resumen de las 20:30 se lo enseña a Jose; si no contesta antes de las 2:00, «Vídeos BRC diarios» (2:47 y 7:47) lo mueve a scripts/ y lo fabrica tal cual. Nunca frases copiadas de las transcripciones. El «Radar de reels» de los lunes ahora lo hace la tarea «Biblioteca de guiones». IG: una sola tarea «IG del día» (7:41) programa el reel de las 21:00 y los 3 de prueba.
- **Variantes de gancho (Jose, 17-dic; manda sobre el punto siguiente)**: cada vídeo nuevo de TikTok se prueba en IG al día siguiente con 3 reels de prueba: mismo cuerpo, distinto gancho (primeras 1–2 frases, `header`, tarjeta y sello). Guiones `scripts/<fecha de la prueba>-<slug>-g1|g2|g3.json` con `"variante_de"`, `"variante"` y su `"hook_formula"`; misma palabra clave y PDF. 3 fórmulas distintas entre sí, tema claro en las 3 primeras palabras, sin datos nuevos sin comprobar. Los 3 en un solo commit (render.yml solo mira el último). La elegida a los 2 días va al reel de las 21:00. Motivo y datos: resultados/analisis-2026-12-17.md del proyecto.
- **Reels de prueba de IG (Jose, 9-dic noche, con 208 seguidores)**: 3 al día (10:30, 14:30 y 18:30) con la tarea «IG: 3 reels de prueba» (Metricool `instagramData.type: "TRIAL_REEL"`), reutilizando TikToks que no han salido en IG. Registro en claude/reels-prueba.md del proyecto; en publicaciones.md la columna IG queda «prueba <fecha>» para que el reel de las 21:00 no los repita. Los que funcionan se avisan para que Jose los comparta con sus seguidores desde la app.


Motor de reels de BRC Studio (IG + TikTok, 1080×1920). Un reel = un `scripts/*.json`.
Documento maestro de estrategia: Google Drive → carpeta "BRC Video" (Google Doc "BRC Studio — Estrategia y motor de vídeo con IA").

## Flujo
1. Guion → `scripts/AAAA-MM-DD-<slug>.json` (formato abajo).
2. Push a `main` → GitHub Actions `render.yml` renderiza los JSON nuevos o modificados → MP4 en la release `renders` y en el artifact del run.
3. Revisión humana del MP4 → programación en Metricool (marca BRC Studio, antes "PsyMorph").

Referencias: **radar automático de reels (decisión de Jose, 6-dic-2026)**: cada lunes una tarea programada elige los reels que destacan entre los competidores de Metricool (`tools/radar_pick.py`), sube `radar/queue/<fecha>.json` a `main` y el workflow «Radar de reels» los descarga sin sesión con yt-dlp, los transcribe y saca fotogramas, cortes y tramos quietos (`tools/reel_teardown.py`). El vídeo del tercero no se guarda, y el resultado se vuelca al log (la sesión no llega a los artifacts) y se reconstruye con `tools/radar_unpack.py`. Informe semanal en PDF en Drive → BRC Video → Radar de reels. Jose aceptó que descargar con yt-dlp va contra los términos de Instagram. Los reels que Instagram no da sin sesión se saltan: nunca usar cookies ni la cuenta de Jose. Además, dos vías manuales: las referencias de guion van al chat *Analizador de reels* (skill brc-reel-analyze → ficha en swipe/ del proyecto); las referencias visuales, a Drive → BRC Video → Referencias visuales, y se analizan aquí con ffmpeg + `hyperframes measure` para sacar paleta, tipografía y movimiento. Patrones y plantillas de guion: swipe/PATRONES.md del proyecto.

**Radar → motor (Jose, 7-dic-2026):** `radar/hallazgos.md` es el puente automático. La tarea del radar lo actualiza cada lunes (patrones vigentes de las últimas 4 semanas + cola de ideas adaptadas a BRC con id `R<MMDD>-n`). La tarea diaria de vídeos aplica los patrones a todos los guiones. Las ideas de la cola llegan a los vídeos SOLO a través de la propuesta de temas de los viernes (primero las «foco»), y cuando Jose aprueba una (✅, con su id R…) la tarea de vídeos la marca `usada <fecha> <slug>` en el mismo commit y pone `"radar": "<id>"` en el guion (pilar `recursos+radar` en publicaciones.md). Si la idea no se puede comprobar en fuente oficial, se marca `descartada: <motivo>`. **Cuentas foco** (`radar/foco.txt`, de momento @miriam_lao, Jose 7-dic): `radar_pick.py` coge siempre sus 2 mejores reels de la semana aunque no pasen el umbral, sus ideas entran en la cola marcadas «foco» y la propuesta de los viernes las pone primero. Sus anuncios de Meta (página «MKT Hackers», page_id 636494089550297) se leen cada lunes de la Biblioteca de anuncios con Apify (`curious_coder/facebook-ads-library-scraper`, < 0,05 $) y se resumen en hallazgos.md, sección «Anuncios de Meta de cuentas foco». Tienen que estar añadidas como competidor en Metricool (si no, el pick avisa). Se adaptan ideas y estructura, nunca se copian textos ni vídeos.

**Temas aprobados por Jose (7-dic-2026):** ningún vídeo de TikTok se hace sin tema aprobado. Los temas están en el Google Doc «BRC Video · Temas de TikTok» (16NrfiCVehrpPq_fhNZi3FgxZn5ipDupU6J6dBLyGiUM): la tarea de los viernes propone 14 (⏳), Jose los aprueba (✅) y la tarea de vídeos solo hace los ✅ y los marca 🎬. 1 noticia de IA fija a la semana (relevante de verdad, confirmada en la fuente oficial o en 2 medios serios); las urgentes, como vídeo extra a las 15:00 si Jose dice sí. Avisos: 🔴 ALTA al momento, 🟡 MEDIA en el doc «BRC · Avisos del día» (resumen a las 20:30), 🟢 BAJA sin aviso.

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
- Tarjeta `hook` (15-nov) para la escena 0: `{"big": ["LÍNEA 1", "LÍNEA 2"], "strike": 0, "screen", "screen_caption", "chips": [[texto, dato], …]}`. TEXTO GRANDE a 164 px (máx. ~12 caracteres por línea), la línea `strike` se tacha en rojo a los 0,35 s, móvil con fotograma real y chips cada 0,3 s. Primer uso: scripts/2026-11-17-publicar-solo-01.json.
- Variante de luz (18-nov, prueba de luz): `"flame": "fire-loop.mp4"` en la tarjeta `hook` sustituye el móvil por un panel oscuro centrado (`bg`, `top`, `h`, `w`, `credit`) con el MP4 en marcha desde t=0 (el `<video>` va fuera de `#layer`) y reparte hasta 3 chips a izquierda y derecha. Primer uso: scripts/2026-11-20-skill-propia-01.json.

## Gancho en el fotograma 0 (desde el 9 nov 2026, tras las primeras métricas)
La mayoría abandona en el primer segundo, así que la escena 0 ya está completa en el fotograma 0: la frase entera visible, la tarjeta en pantalla y animándose desde t=0. `"hook_instant": false` lo desactiva.
- Base: tarjeta nueva `versus` (SIN vs CON, las dos visibles desde t=0). El sello puede entrar en t=0.35 (`"stamp": {"at": 0.35}`).
- Base y dark: `"follow_toast": {"at": 6, "text": "Sígueme para más 🤖", "hold": 2.2}` pide el follow pronto (opcional).
- Reglas de guion: duración de 20–28 s, "gratis" o "viral" en los 3 primeros segundos y 4 ítems como máximo.

## Dos series (desde el 11-nov; 3 vídeos al día en TikTok desde el 12-nov)
- Franjas de TikTok: **15:00** pilar A, **21:00** pilar B y **18:00** alterna (día del mes par → A, impar → B).
- **Serie robot** (pilar A): recursos gratis (repos, herramientas y webs gratis para negocios). Plantilla `base` con el robot.
- **Serie negra** (pilar B hasta el 14-nov; desde el 15-nov ver "Serie elegante" al final): creación de vídeos con Claude (el motor, Claude Code, skills, trucos). Plantilla `dark` con `"bg": "black"`: fondo negro puro, dorado como acento, SIN robot. Mismas reglas de gancho y re-ganchos (sin bucle final). No usar el robot en esta serie.

## Serie C · "Reto 1.000" (desde el 12-nov, libertad creativa de Jose)
- Episodio diario a las 21:00 en TikTok + IG: "esta cuenta la lleva Claude", con los seguidores REALES del día en la tarjeta `profile` de la escena 0 (from = to = cifra real). Plantilla base, robot como narrador, palabra RETO, recurso brcstudio.es/r/reto. Detalle, episodios y presupuesto: doc del proyecto `claude/serie-reto-1000.md`.
- La escena 0 sale completa en el fotograma 0 con cualquier tarjeta (desde el 12-nov la entrada de la tarjeta del gancho se sustituye por un set en t=0).

## Anatomy (skill de figuras isométricas, MIT, github.com/wheresryan22/anatomy)
- Instalación: `npx skills add wheresryan22/anatomy -g -a claude-code`, o clonarla en `~/.claude/skills/anatomy`.
- Las figuras son páginas HTML vivas (requestAnimationFrame). Se graban de forma determinista (reloj falso de Playwright, 1/fps por paso) con:
  `node tools/anatomy_clip.mjs <pagina.html> <salida.mp4> [--dur 4] [--fps 30] [--sel .iso-plate] [--actions '[{"t":0.8,"click":".rp-stage"}]']`
- Después se recorta al objeto (sin cabecera ni pie de la tarjeta) y se sube el contraste, porque el tema claro es muy pálido en móvil:
  `ffmpeg -i src.mp4 -vf "crop=W:H:X:Y,eq=contrast=1.35:brightness=-0.04" -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart engine/assets/clips/<nombre>.mp4`
- Las páginas con WebGL (fuego del raptor, ripple-tank) van con swiftshader a ~25-30 s por frame: grabarlas a 15 fps y en segundo plano. Las SVG puras van rápidas.
- Tarjeta `clip` (plantilla base): `"card": "clip", "data": {"src": "x.mp4", "bg": "#fff", "top": 520, "h": 610, "tag": "texto opcional", "credit": "Ejemplo de Anatomy (MIT)"}`.
  El `<video>` y sus etiquetas van fuera de `#layer` (HyperFrames no permite un vídeo con tiempo dentro de un elemento con tiempo). Sin `title` en esas escenas: la caja ocupa de 520 a 1130 y no pisa al robot ni a la checklist. El clip debe durar al menos lo que la escena.
- Sincronizar un evento del clip con la voz: `"event": 4.0` (segundo del clip en que pasa, p. ej. el hover que lo desmonta), `"sync_word": "clic"`, `"cursor": true` (cursor que entra y hace clic). Se resuelve con `data-media-start` (recorte), nunca con seek.
- Los ejemplos de Anatomy tienen un "tour" automático que desmonta la figura al poco de cargar. Para grabar el momento exacto: `--notour 1` y la acción `{"t":4.0,"hover":".rp-stage"}`.
- Crédito obligatorio cuando se usan los ejemplos del repo: "Ejemplo de Anatomy (MIT)" en el clip y el repo citado en el copy.

## Doblar un vídeo ya hecho (engine/dub.py)
- Guion con `"type": "dub"`: `source` (MP4 en engine/assets/clips/src), `sentences` [{at, end, tts}] con los huecos de la voz original (silencedetect + subtítulos quemados), `hook`, `zooms`, `pops`, `whooshes`, `cover_subs` (tapa el último subtítulo y pone el nuevo) y `cta`.
- Cada frase se genera con ElevenLabs y se ajusta a su hueco con atempo (0,93–1,3). render.yml detecta el tipo y llama a dub.py.

## Recurso gratis de cada vídeo
- Plantilla HTML del PDF (1 página, fondo crema, tarjetas, logo brc): `tools/recurso_template.html`. Se imprime a PDF con Playwright (`page.pdf`, A4, printBackground).
- PDF en Drive, carpeta "Recursos Gratis", acceso "cualquiera con el enlace".
- **Nombre del PDF = PALABRA CLAVE primero (14-nov, Jose)**: `PALABRA - Título - BRC Studio.pdf` (p. ej. `MAQUINA - Prompt de la maquina de videos - BRC Studio.pdf`), y "PALABRA CLAVE: X" arriba en la primera página. Un PDF por palabra clave: si el CTA promete algo, el PDF tiene que existir antes de publicar.
- Enlace para compartir: `https://brcstudio.es/r/<slug>` (repo brcstudio-web). Muestra la miniatura de BRC Studio y lleva al PDF.
- Alta de un recurso: añadir `"<slug>": {"title", "url"}` a `recursos.json` de brcstudio-web y hacer commit con `[skip netlify]` (no gasta deploy).

## Publicar (Metricool)
- **Cambio de Jose (7-dic-2026), manda sobre lo de abajo:** TikTok 1 vídeo al día a las 21:00, de 20–30 s («Te reviso» 25–30 s con 2–3 fallos), con la etiqueta de IA ACTIVADA (`tiktokData.isAigc: true`: la voz de IA es realista y TikTok exige marcarla; según TikTok no reduce el alcance). Instagram: 1 al día a las 21:00 con el mejor recursos / tier list / noticia de TikTok; los «Te reviso» ya no van a IG. En IG la etiqueta (`isAiGenerated`) solo va en vídeos con personas generadas (María, avatar), no en las tarjetas. Motivo: desde el 17-nov todos los TikTok se quedaban en ~220 visualizaciones con 4–5 s de media, y en IG los «Te reviso» sacaban 19–47.
- Marca en Metricool: brandId 4643861 (etiqueta antigua "PsyMorph"; son las cuentas de BRC en IG y TikTok).
- El usuario deja el vídeo y la portada en Drive, carpeta "Listos para publicar" (1S7lj8Vej2PZGlD1_iuTUx09OQIp5HJ3S). Se programa con createScheduledPost: cada vídeo nuevo, SOLO TikTok (TikTok exige `tiktokData.title`), `videoThumbnailUrl` con la portada, `firstCommentText` con la palabra clave, SIN etiqueta de IA (`isAiGenerated`/`isAigc` en false o sin poner; decisión del usuario).
- Estrategia desde el 12-nov (decisión del usuario), hora de Madrid, nunca de madrugada:
  - **TikTok: 3 vídeos al día** a las 15:00, 18:00 y 21:00. Colchón de 2 días programado.
  - **Instagram: 1 al día a las 21:00** (pico de actividad de seguidores en IG): el TikTok que mejor ha funcionado de hace 2 días (más views TKPO07; empate → más tiempo medio TKPO15) y que aún no haya salido en IG. Mismo MP4 y portada (URL raw) y mismo copy, IG REEL. Lo programa la tarea diaria "IG: mejor TikTok".
  - Registro de cada vídeo (fecha, hora, pilar, slug, palabra, URLs raw, fecha en IG): doc del proyecto `claude/publicaciones.md`. Hay que añadir la fila al programar cada TikTok.
- Idioma: español de España. Si hay jerga, jerga de España. Nada de español neutro ni latino.
- Recurso gratis: PDF pequeño (<100 KB) subido a Drive, carpeta "Recursos Gratis" (1Qvw85d8CDTiRCai1p6FStshNHXeBLYTP), con create_file y base64Content por referencia `sha256:<hash>:<ruta>` (el archivo debe estar bajo el directorio de trabajo, p. ej. /home/claude), y share_file anyoneWithLink reader.
- Vídeos para Metricool: repo público joseluisbarcia/brc-renders, carpeta v/. Desde el 11-nov los sube render.yml (secreto RENDERS_TOKEN) con la portada v/<nombre>.jpg (fotograma 0,9 s); las URLs raw con SHA salen en el log y en el resumen del run (líneas PUBLIC_MP4 / PUBLIC_JPG). Las sesiones de la tarea no tienen ese repo autorizado: no hacer git push desde la sesión. URL raw con SHA: https://raw.githubusercontent.com/joseluisbarcia/brc-renders/<sha>/v/<archivo>. Metricool copia el vídeo a su servidor al programar. Ya no hace falta Drive "Listos para publicar".
- Copy: la palabra de búsqueda al principio de la descripción y en el texto del gancho; 5 hashtags revisados (nada pegado ni sin `#`).
- A los 7 días: métricas de Metricool a `resultados/metricas.md` del proyecto (IGRE28 % que pasa de 3 s, IGRE24 tiempo medio, IGRE12 guardados; TikTok TKPO15, TKPO13, TKPO16, TKPO21).

## Ganchos continuos (todos los vídeos) · SIN bucle final (13-nov)
- Re-gancho hablado como mucho cada ~5–6 s: pregunta ("¿Y el tres?", "¿Cuánto cuesta?"), bucle abierto ("Pero falta lo mejor", "el cuatro es el bueno"), cuenta atrás o "atento". `tools/hooklint.py` lo comprueba en cada render (aviso en el log de Actions).
- Cada pregunta o bucle abierto se cierra después: nada de suspense sin respuesta.
- **Final sin hueco (12-nov noche, feedback de Jose: "queda mucho espacio en blanco al final")**: la escena del CTA dura la voz + 0,35 s (`END_HOLD`, antes 1 s) y `loop_end.sh` funde en 0,25 s y mantiene el fotograma 0 solo 0,15 s (antes 0,35 + 0,5). Objetivo: menos de 0,8 s de silencio al final; compruébalo con silencedetect en cada vídeo.
- **Bucle final ELIMINADO (13-nov, Jose: "no funciona porque nunca enlaza con la frase inicial")**: no se usa en ningún vídeo nuevo. `loop_end` vale `false` por defecto (render.yml y hooklint); la última frase cierra con el CTA y no hay fundido al fotograma 0. Solo si Jose lo pide expresamente: `"loop_end": true`.
- **Checks por encima del número (13-nov)**: el check grande verde (`fx: check`, `.bigcheck`, z-index 47) siempre queda encima del chip numerado del capítulo (`.chip0`, z-index 45), nunca tapado por él.
- Frases largas: el titular se reduce solo (52/46 px; 42 px en la escena del CTA) para no pisar la tarjeta.

## Capa rica (plantilla base, nov 2026 — referencia @adilet.fndr, ~3 eventos visuales/s)
- Automático en todos los vídeos base: etiqueta de capítulo `// 01 · el gancho` (de `chapter`, `check` o `title`), palabra clave 0,3 s antes de la voz, zoom kick en la palabra clave, whip pan alternando con el halftone, grano de papel, sombras de puntos, robot con gesto nuevo cada ~1,2–1,7 s + lip sync con la voz + antena con muelle (desactivar con `"auto_acting": false`).
- Golpes por palabra en cada escena: `"beats": [{"at": "<palabra>|hero|<segundos>", "fx": ..., "x", "y", "color": "accent|good|bad|gold|ink", "hold": 1.6|"scene"}]`
  - `stamp` (text, sub, size, rot) sello con textura + salpicadura + sacudida · `sticker` (text, sub, rot) · `counter` (from, to, label, dur)
  - `circle` / `underline` / `strike` / `no` con `box: [x, y, w, h]` (trazo a mano) · `arrows` · `check` · `confetti` · `zoom` (k) · `shake` · `pose` (pose) · `look` (ex, ey)
  - Objetivo: 3–5 golpes por escena además de la tarjeta (12-nov). `tools/motionlint.py` mide eventos/s y momentos planos tras cada render (referencia ≈ 3/s).
- Poses del robot: idle, señalar, arriba, pensar, encoger, pulgar, sorpresa, saludo, explica, dos_manos, celebra, tapa_boca, guiño, mira, inclina.
- Tarjetas nuevas: `claude` {prompt, steps, steps_sub, ask} · `chart` {title, sub, here, end, end_sub, now} · `slots` {title, label, total, from, to, last} · `calendar` {from, from_head, to, to_head, to_sub, tag} · `profile` {handle, from, to, label, posts, following, name, bio} · `noentry` {items: [{icon, t, word}]}. Ejemplo con todo: `tests/test-rich.json`.

## Voz y sonido (10-nov, actualizado 12-nov)
- Voz Salva (ElevenLabs) con más entusiasmo por defecto: stability 0.30, similarity 0.80, style 0.60, speaker boost, y previous_text/next_text para que cada frase no arranque plana. Se puede sobrescribir con `"voice_settings": {...}` en el guion.
- **Formato Robot UGC (`engine/ugc.py`, `"type": "ugc"`)**: robot bueno = **voz "BRC Robot Bueno (locutor)"** `jO0J4JPBYECaqJV4pJud` (18-nov noche, Jose: la de la tier list GRATIS; "por el momento", en TODOS los vídeos, también en config.json para la plantilla base), stability 0.62, style 0.12, speed 1.0. Salva `hyKxCTlAqtnW188CgltM` queda en reserva. No poner `voice_bueno` en los guiones. Modelo `"lies"` (engine/liemach.py): detector de mentiras con panel de chat y polígrafo; escenas por frase con `"mach": {"scene": ...}`. "Vídeo" siempre con tilde en el texto (ugc.py lo corrige solo con fix_es) para que no diga "vidéo". Cámara acorazada: `"model": "vault"` (engine/vault.py), con portazo en el fotograma 0, billetes asomando y lluvia de billetes al abrir. Transiciones rápidas: huecos de 0,04–0,08 s entre frases y cola de respiración recortada. El malo es macarra e irreverente y hace de abogado del diablo: sus objeciones son las preguntas abiertas. Siempre algo capturable (prompt en pantalla + "haz captura") o una tier list. **Zona segura (15-nov, Jose):** nada importante en el tercio inferior (de y≈1550 hacia abajo lo tapan los botones y el copy de IG y TikTok): subtítulos, ejemplos y chips van arriba, justo debajo del texto grande. En modo máquina el robot bueno sale SIEMPRE abajo y centrado (estilo UGC, escala 0.8) desde el fotograma 0 y la máquina va en medio (`mach_scale`/`mach_y`); `"moonwalk": true` lo mete deslizándose; `"burst": N` dispara móviles de la máquina en el arranque. El malo aparece pronto (≈3 s) con una pulla y luego por los lados/arriba/zoom.
- **Voz del robot malo (14-nov, Jose)**: ElevenLabs voice_id `K7ykBLcVGdcdqzV6ts0S` ("BRC Robot Malo (rasposa)", diseñada con Voice Design, no es clon de nadie) SIEMPRE con el filtro metálico `ROBOT` de `tools/voice_design.py`. Robot bueno: Salva. Velocidad 1.0.
- **Voz sin acelerar en TODOS los vídeos (12-nov noche, Jose)**: no poner `"voice_settings": {"speed": ...}` por encima de 1.0 ni `"speed"` > 1 en ningún guion nuevo; la voz de Salva suena forzada acelerada.
- **SFX "clean" por defecto (12-nov noche, Jose: "quiero menos sonidos")**: misma estructura que "punch" (swish en TODAS las transiciones), pero el bong pasa a un toque corto y suave (~70 ms), el crash a un golpe grave suave sin platillo, sin riser, sin bombo de fondo continuo, sin ticks de contador ni clics de tecleo, papel ni boing; pop y kick más bajos. `"sfx": "punch"` recupera lo de abajo.
- Antes (12-nov tarde): **SFX "punch" por defecto (12-nov, decisión de Jose; sustituye a "minimal")**: sonidos puntuales en los momentos clave y en TODAS las transiciones. Swish corto + **bong** al entrar cada ítem/bloque, **crash** (platillo + golpe grave) en sellos, alertas y entrada del CTA (con riser antes), pop+papel en stickers, brillo en checks y confeti, ticks en contadores, kick en zooms. Nada de whoosh largos ni pads por palabra. `"sfx": "minimal"` vuelve a lo del 10-nov; `"sfx": "full"`, a lo antiguo.

## Ritmo (12-nov, prioritario — feedback de Jose: "muchos espacios vacíos en las transiciones")
- **Esta sección y la de SFX "clean" mandan sobre cualquier "sin whooshes ni pitidos / solo acentos aislados" que diga el prompt de una tarea programada** (Jose lo cambió el 12-nov: quiere sonidos puntuales en momentos clave y transiciones).
- Comprobación en cada vídeo: `ffmpeg -i v.mp4 -af silencedetect=n=-40dB:d=0.3 -f null -` → fuera del bucle final, ningún silencio de más de 0,5 s; y en los fotogramas, cada tarjeta termina su animación antes del corte.
- Causa: cada tarjeta reservaba 1,5–2,2 s tras la palabra héroe (NEED) y, como la héroe suele cerrar la frase, quedaban ~2 s de silencio y pantalla quieta en cada corte; además lead 0,45 s + cola 0,30 s + semitono de ~1 s, y pausas de 0,5–0,75 s de ElevenLabs en cada punto.
- Ahora: como mucho 0,25 s de silencio tras la voz antes de la escena siguiente (`"max_dead"` en guion o escena), lead 0,16 s, cola 0,10 s, semitono de ~0,3 s, y las pausas internas de la voz se recortan a 0,16 s (`"tight_voice": false` lo desactiva). Hueco típico entre frases ≈ 0,5 s, tapado por bong/swish.
- Consecuencia para guiones: la tarjeta tiene que contar su historia MIENTRAS se habla (pocos pasos, 3 como máximo en `claude`/listas), no después. Poner la palabra héroe pronto en la frase cuando la tarjeta necesite tiempo.
- Golpes visuales: 3–5 por escena (sello, sticker, check, zoom, shake, pose, flechas, confeti…), objetivo motionlint ≥ 2,5/s. Un `at` con palabra repetida coge la PRIMERA aparición: usar "hero" o una palabra única.

## Serie elegante (pilar B desde el 13-nov — decisión de Jose, 12-nov noche: "me identifico mucho más con este tipo de vídeos")
- Sustituye a la "serie negra" en TODOS los huecos del pilar B (21:00 y las 18:00 de días impares). Pilar A sigue con el robot (de momento).
- Paleta elegida: **Grafito y ámbar** (`"palette": "ambar"`: grafito #0D0D0D, ámbar #E8A33D, ámbar oscuro #C77F2A, blanco roto #FAFAF7). Burdeos (`"palette": "burdeos"`) queda en el motor pero no se usa.
- Guion: plantilla dark con `"palette": "ambar"` (sin `bg`, sin `brand`, sin `speed` ni `voice_settings`): el motor pone fondo, acentos, SFX "clean" y la voz.
- Voz: Salva de ElevenLabs SIN acelerar (Jose: "la voz está perfecta" así): speed 1.0, stability 0.50, style 0.25, pausas internas recortadas a 0,30 s.
- **Móviles con contenido real, nunca tarjetas vacías** (Jose): las tarjetas `machine` y `ficha` muestran en el móvil un fotograma real de uno de nuestros reels (engine/assets/img/screens: render, publicar, cta, analizador; anatomy/repos/plugins llevan el robot, no usarlas en esta serie) con la interfaz de la app (corazón, comentarios, compartir, @brcstudio.es, texto y barra de progreso). `data.screen` elige la imagen y `data.screen_caption` el texto del post; en `machine` el render "revela" la imagen de arriba abajo con la barra. Para añadir pantallas: fotograma 540×960 de un reel nuestro con ffmpeg a esa carpeta.
- Sin emojis de robot (follow_toast "Sígueme para más"). Mismo ritmo, re-ganchos y CTA "Sígueme y comenta PALABRA".
- En publicaciones.md, pilar "B-elegante".
- Evaluación: a la semana, comparar en TikTok la serie elegante con la del robot (% que pasa de 3 s, tiempo medio, seguidores). Lo que gane va a IG con la tarea de siempre y en ~2 semanas pasa a ser la identidad de BRC Studio.

## Ganchos y re-ganchos (15-nov, Jose: "la clave son los hooks")
- Antes de escribir un guion, leer en el proyecto `claude/hooks-brc.md` (20 fórmulas + checklist de los 2 primeros segundos) y `claude/reganchos-brc.md`.
- Cada vídeo usa una fórmula de gancho distinta, sin repetir ninguna en 7 días, y apunta en el guion `"hook_formula": "<nº y nombre>"`.
- Fotograma 1: TEXTO GRANDE de 3–6 palabras, distinto de la voz (≥140 px), con algo moviéndose y un golpe antes de 0,6 s. Las 3 primeras palabras dicen de qué va.
- Re-gancho hablado cada 5–7 s; algo cambia en pantalla cada 0,5–1 s; palabra grande en cada idea (`"big"` en ugc).
- Prohibido: saludos o "¿estás ahí?" sin contexto, "¿Pagas X? Hay 3 repos gratis", temas solo para creadores, vender el servicio.

## Temas (decisión de Jose, 15-nov — manda sobre el backlog)
- Funciona: Claude + recursos gratis (repos de GitHub, skills, agentes, prompts, plugins, MCP, IAs gratis en local, "la versión gratis de algo de pago").
- **18-nov noche (Jose): PROHIBIDO también "cómo hago los vídeos / vídeos con Claude / la máquina de vídeos"** (IG: REEL 139, MOTOR 151 views; TikTok: ~230). Sí: temas básicos de IA y comparativas "de peor a mejor".
- **Criterios por red (18-nov noche):** TikTok 2 vídeos al día (18:00 y 21:00), nunca republicar un vídeo, éxito = tiempo medio ≥ 5 s y likes (las views no distinguen); sin serie elegante. IG solo publica temas probados en IG (repos para negocio "¿pagas X?", workflows/prompts de Claude, Anatomy, tier list de IA básica) que además hayan funcionado en TikTok (≥ 48 h, ≥ 5 s de media o ≥ 5 likes); si no hay ninguno, ese día no se publica en IG.
- PROHIBIDO: consejos genéricos de creador sobre contenido viral (ganchos, primer segundo, bucle, re-ganchos, ritmo, métricas, portadas, publicar, reto de seguidores). Probado: no funciona ni en IG ni en TikTok.
- Palabras clave únicas: nunca repetir una ya usada (columna "palabra" de claude/publicaciones.md y nombres de los PDF de Recursos Gratis).
- Modo máquina (ugc): el texto grande es una pegatina Cal Sans (caja oscura con sombra de color; roja para el malo) y los subtítulos siguen en Anton con trazo, para que no se confundan. `"mach_start_scale"` arranca con la máquina grande y se aleja al despiezar; `"parts": N` suelta N piezas sueltas (engranajes, chips, tornillos…) alrededor que vuelven al montar.
- **Método PCD para ganchos (16-nov):** cada gancho se puntúa Promesa, Curiosidad y Disruptividad de 0 a 2 (ver claude/hooks-brc.md, sección 0). Solo se renderiza con ≥ 5/6 y ninguna a 0; se apunta en el guion como `"pcd": "P2 C2 D1"`. La D tiene que estar también en el ángulo (contrario, enemigo, comparación), no solo en la animación.

## Formatos de elegir en ugc (19-nov)
- Tier list: `top: "tier"` (cat, items [nombre, veredicto, icono opcional], colors). Ejemplo: scripts/2026-11-23-tierlist-resenas.json.
- A, B o C: `top: "tier"` con `labels` [["A","#9aa0ff"],["B",…],["C",…]], veredictos vacíos, `win` (0-2) y `win_word` (palabra dicha que dispara el sello GANA). Ejemplo: scripts/2026-11-22-abc-ia-tareas.json.
- Podio (22-nov, validado por Jose): `top: "podium"` con `cat`, `items` [[nombre, veredicto, icono] ×3, de peor a mejor] y `colors`. Sube el 3º (derecha), luego el 2º (izquierda) y el ganador en el centro, cada uno cuando la voz dice su nombre. Alterna con la tier list usando el mismo guion. Ejemplo: scripts/2026-11-22-muestra-podio-negocio.json (plantilla nueva: tema llano en el frame 0, sello GUARDA ESTO hacia el s. 4 con `stamp` en la línea 1 y `stamp_top`, malo nunca antes del s. 5).
- Lista 1-2-3 explicada en varias líneas: `top: "tier"` con labels 1/2/3 y las líneas siguientes en `keep`; las casillas se llenan cuando la voz dice el nombre aunque esté en una línea `keep` (ejemplo: scripts/2026-11-25-maps-desde-cero-01.json).
- **Visual (Jose, 19-nov noche): solo tarjetas y animaciones de siempre; nada de capturas de otras herramientas.** El `top: "diagram"` (capturas de Archify) existe pero NO se usa: con `data` {img (prefijo en engine/assets/img/diagrams/, archivos <img><step>.jpg), step, focus [x,y] 0–1, zoom (>1 acerca, <1 aleja), label, still}. Las imágenes salen de un diagrama de la skill Archify (`archify finalize architecture …`) fotografiado por pasos con Playwright, ocultando nodos y flechas. Ejemplo: scripts/2026-11-25-maps-desde-cero-01.json.
- Gancho "GUARDA ESTO": `"stamp": "GUARDA ESTO"` en la línea 0 = sello oblicuo rojo que pisa la tarjeta en el fotograma 0 (no usar `big` en la línea 0: se solapa con los subtítulos).
- Puntúa la tuya (0–10): `top: "lint"` con `mark: "+2"`, `score: {"step": 2, "max": 10}` (nota en la esquina) y `keys` (cada fila entra cuando la voz dice su palabra, también en líneas `keep`). Ejemplo: scripts/2026-11-24-puntua-tu-ficha.json.
- Mito o verdad: `top: "myth"` con `n`, `text`, `verdict` (MITO/VERDAD), `why`; la palabra MITO/VERDAD en la voz dispara el sello. Ejemplo: scripts/2026-11-22-mito-verdad-maps.json.
- Backlog y calendario: claude/backlog-formatos-seo-local.md (proyecto de claude.ai).

## Formato film: clip 3D a pantalla completa, sin robots (19-nov, Jose) — APARCADO: RADIAL no se publica, Teardown reservado
- `engine/film.py scripts/<guion>.json` (`"type": "film"`; el workflow lo detecta). Voz del locutor, fondo blanco roto #F7F6F3, texto carbón #1C1D21 (Inter 700), palabra `hero` en serif itálica roja #D7263D, latón #B8862B de apoyo. Sin morado.
- El vídeo 3D NO va dentro de la página (en Actions los frames de vídeo se pintan encima de los textos): la página se renderiza como MOV transparente y `tools/film_compose.py` la pone sobre los tramos con ffmpeg (el workflow lo hace solo).
- `clips`: tramos del vídeo 3D en `engine/assets/clips/` (vertical 1080x1920, sin audio, ~6–7 s cada uno). Cada línea dice su `seg`; líneas seguidas con el mismo tramo siguen el mismo vídeo, y al cambiar hay corte duro. Que ningún grupo dure más que su clip.
- Extras por línea: `order` (fichas que se encienden cuando la voz dice el número), `repo` {name, stars, lic}, `toy` (sello JUGUETE) + `photo` (polaroid con la foto de referencia), `chip`, `cta` (tarjeta roja "COMENTA PALABRA"). El gancho va en `hook.text`/`hook.sub` y se lee en el frame 0.
- Los clips 3D salen de la skill Teardown: `teardown/<sim>/main.js` → `node ~/.claude/skills/teardown/sims/build.mjs ./teardown/<sim>` → `CHROMIUM=/usr/bin/google-chrome CHROMIUM_EXTRA="--use-angle=swiftshader --enable-unsafe-swiftshader" node ~/.claude/skills/teardown/sims/capture.mjs <sim> --size 540x960 --dpr 2 --fps 30 --out x.mp4` (pásale el NOMBRE, no la ruta .html; en este contenedor es SwiftShader, ~1,2 s por fotograma). `CHROMIUM_EXTRA` es un parche local en `paths.mjs` de la skill. Luego se corta en tramos con ffmpeg (`-an`).
- Ejemplo: `scripts/2026-11-25-teardown-radial.json` (motor radial de 9 cilindros, `teardown/radial9`).

## Skills instaladas (19-nov)
- `tools/install-skills.sh` clona y enlaza en `~/.claude/skills`: teardown, blender-skills, text-to-cad, archify, impeccable (y hace npm install donde hace falta). Revisadas: MIT/Apache-2.0, sin llamadas de red salvo localhost. Las tareas programadas que hagan un vídeo de skill lo ejecutan primero.

## Estilo de referencia (Jose, 2-dic-2026)

El VSL de negocios v4 (`scripts/2026-12-01-vsl-landing-negocios.json`, 26,6 s) es la referencia de elementos visuales, ritmo y voz para los vídeos del motor (el fondo puede cambiar):
- Voz Salva: `voice_settings` stability 0.30, style 0.55, speed 1.1 (no subir más), `tight` 0.12.
- Un cambio de tarjeta cada 2-3 s; pantallas de texto grande a color (`big`) intercaladas; tarjetas realistas (`gbp`, `rev1`, `ai4`, `ring`, `gauge`, `phone`, `calls`, `endcard`) con capa `fx` (sellos y chips) encima; `drift` 0.04.
- **Pantallas de transición a color con letras grandes (tarjeta `big`) — obligatorias en todos los vídeos del motor (Jose, 3-dic: «me gustan mucho»):** al menos una cada 3–4 tarjetas, de 2–4 líneas cortas con la palabra clave en cursiva amarilla. Color con sentido: `"bg": "ink"` (negro) para la pregunta o el giro, `"red"` para el dolor o el fallo, `"green"` para la solución o el CTA. Ejemplos: `scripts/2026-12-01-vsl-landing-negocios.json`, `scripts/2026-12-04-ig-test-ficha-perfil.json`. No usar `big` en la línea 0 (choca con los subtítulos del gancho).
- Estructura: dolor → por qué (ráfaga de fallos reales) → solución → prueba (informe en el móvil) → CTA.
- Subtítulos grandes (Jose, 2-dic): 74 px por defecto (antes 56) y como mucho 5 palabras por bloque; se ajustan con `"cap_size"` y `"cap_words"`. Vale para los vídeos del motor y los de la campaña de Meta.
- Pronunciación: palabras inglesas o marcas que la voz diga mal se corrigen con `"say": {"palabra": "comoSuena"}`.

## Anuncios con presentadora de IA (María, 3-dic-2026)

Primer anuncio aprobado por Jose: `brc-renders/v/anuncios/anuncio-meta-maria-v2.mp4` (29 s). Estructura: clip de María (gancho) → tarjetas con su voz → clip de María (oferta) → tarjetas → clip de María (CTA del botón de Meta, acaba sonriendo).

- **Personaje:** Soul ID de Higgsfield «María» (`43369baa-d5d6-417e-b22f-052563397776`), rubia miel, mismo tono de pelo siempre. Ana (morena) pendiente. Detalle completo y créditos en el doc del proyecto `claude/BRC_Higgsfield_prompts.md`.
- **Clips:** foto de inicio en Soul 2 → Seedance 2.5 (borrador 480p 15 créditos → final 1080p 80) → lipsync Sync Lipsync 3 (18). El lipsync queda mucho mejor si el vídeo base tiene la **boca cerrada** (escucha, asiente, sonríe): si el modelo la anima hablando, el lipsync pelea con esos movimientos y queda mal.
- **Voz de María:** ElevenLabs Lydia `SDVJaMLoJa7wc3s2sn7d`, `eleven_multilingual_v2`, stability 0.8, similarity 0.8, style 0 (más expresiva suena «cantarina»). Mismos ajustes en todas las frases; medir el tono (Hz) si una toma suena distinta. Ana: Eva Dorado `RgXx32WYOGrd7gFNifSf`.
- **Tarjetas:** guiones normales del motor con `"voice"` de María, `"bed": false` (sin música) y `"tail"` corto (`scripts/2026-12-03-meta-maria-tarjetas-*.json`).
- **Sonido de calle:** `tools/mix_ambience.py` + workflow «Mix ambience» (`mixes/*.json`): ambiente de Epidemic Sound (buscar y descargar con el conector de Higgsfield; una descarga por vídeo) a -9…-14 dB, voz -3 dB con `voice_fx` de móvil en la calle (highpass 140, lowpass 7200, compresor, eco corto). Jose: la voz no puede sonar a estudio si está en la calle.
- **Color:** Seedance a veces satura de más; corregir con `"vf": "eq=saturation=0.96:contrast=0.98:brightness=0.01:gamma=1.02"` y comparar con los otros clips (no pasarse: Jose se quejó de las dos cosas).
- **Montaje final:** `tools/build_ad_presentadora.py` (ffmpeg, local): normaliza a 1080×1920 30 fps, subtítulos ASS grandes en los clips de María (Inter Bold 94 px blanca, clave en Instrument Serif amarilla, a la altura del pecho para no tapar la cara), volumen igualado por tramo (-15 LUFS) y concatena.
- La etiqueta de IA no va dentro del vídeo: se marca al publicar.

## Sonidos sin agudos (norma de Jose, 4-dic-2026)
«No saturamos con tantos sonidos agudos»: vale para TODOS los vídeos. En el explainer está por defecto (`SOFT`): tick, click, ding, tock y timbre más bajos, «ding» más grave y paso bajo suave (~4,5 kHz) sobre todos los efectos; `"sfx_soft": false` lo quita. En otras plantillas, aplicar el mismo criterio antes de usarlas.

**Transiciones (Jose, 5-dic):** el barrido grave potente («whoosh») va SOLO en la primera transición (gancho → escena 2), para que entre con fuerza; en el resto, transiciones suaves. En `ads/meta/ad.py` es lo que hace por defecto (`"whoosh": "first"`; `"all"` para todas). Llevarlo al explainer y al resto de plantillas cuando se toquen. Y que la primera transición sea rápida: si la voz del gancho trae cola muda, cola negativa (`"tails": {"hook": -0.5}`).

## Anuncios de Meta listos (4-dic-2026)

En `brc-renders/v/anuncios/`, todos de 28–31 s, con las mismas tarjetas A/B y la voz de María:
- Anuncio 1 de María: el bueno es `anuncio-meta-maria-v2.mp4` (`tools/build_ad_presentadora.py`). La v3 (voz de calle en P1 y P2) quedó con demasiado ambiente: Jose la descartó.
- Anuncio 2 de María: **`anuncio-meta-maria2-v3.mp4`** (25 s): María solo en el gancho; la oferta y el CTA van en voz en off sobre el tramo D2 (teléfono con el informe, pantalla «En menos de 24 horas laborables» y tarjeta final con botón), porque el lipsync de P2 y P3 «pierde toda la credibilidad» (Jose). Regla: si un lipsync no es perfecto, no se usa; voz en off sobre tarjetas. Antes, v1: (`tools/build_ad_maria2.py`): gancho «¿Te has buscado alguna vez en Google Maps? Tus clientes sí.» con ambiente a -16 dB (a -9 no se oía a María), P2/P3 de la v2 y tarjetas C/D con `"theme": "neon"` (lienzo negro con brillos, transición de zoom, tarjetas `rank`, `audit`, `growth`, `notif` en `engine/neon_cards.py`; referencia Drive Referencias visuales -6921031848306704087). Jose quiere que cada anuncio tenga lienzo y animaciones propios, no las mismas tarjetas.
- Anuncio b-roll: `anuncio-meta-broll-v3.mp4` (= v2 con sonidos suaves; Jose aprobó la v2) (`tools/build_ad_broll2.py`): b-roll + voz en off de María, tramos E/F con tema neón (`searchtype`, `ring`, `audit`, `growth` y pantallas `big`) y **subtítulos abajo, grandes, letra a letra** en todo el vídeo (motor: `"cap_style": "type_bottom"`; b-roll: ASS con un evento por letra). La v1 (`build_ad_broll.py`) usaba las tarjetas del anuncio 1: Jose pidió cambiarla.
- Montajes: cada tramo debe tener audio y vídeo de la misma duración (`apad` + `-shortest` o `atrim` al total); si no, al concatenar el audio se retrasa y el lipsync del último plano de María se desincroniza (pasó el 4-dic).
- `anuncio-meta-fotos-v1.mp4`: fotos de ChatGPT con zoom lento + voz en off, gancho «Si tu teléfono suena poco…». `tools/build_ad_fotos.py`; fotos en `brc-renders/assets/fotos-meta/` (prompts en el doc del proyecto `claude/BRC_Prompts_imagenes_ChatGPT.md`).
- Reescalado gratis de borradores 480p: ffmpeg `hqdn3d=1.5:1.5:3:3,scale=1080:1920:flags=lanczos,unsharp=5:5:0.8` (pareja, dentista y bar en `v/mix/broll-*-up.mp4`). Topaz en Higgsfield se quedó más de 1 h en cola y devolvió los créditos.
- Anuncios del generador `ads/meta/ad.py` (`"type": "ad"`): competencia reformas v7 e IA urgencias v4 en `v/anuncios/`. **Voz de Salva fija en el guion** (`"elevenlabs_voice_id": "hyKxCTlAqtnW188CgltM"`): config.json tiene la del locutor y Jose la rechazó en estos anuncios. Sonidos `"sfx": "punch"` con el filtro sin agudos (sin ticks). Cierre: «Diagnóstico GRATIS… en menos de 24 h laborables».
- Lipsync de 4 s = 14,4 créditos (el precio va por la duración del vídeo de entrada: recortarlo antes). Higgsfield importa los MP4 de brc-renders por jsDelivr (`cdn.jsdelivr.net/gh/joseluisbarcia/brc-renders@<sha>/...`); raw.githubusercontent da error de tipo.
