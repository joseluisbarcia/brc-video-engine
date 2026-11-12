# Showreel BRC Studio × Claude — decisiones

**Entrega:** MP4 vertical de 1080×1920 a 60 fps, de 15,0 s, con audio AAC.
**Todo por código:** sin modelos de imagen, vídeo ni audio, y sin muestras de sonido.
v1 hecha el 12-nov-2026 entre las 19:02 y las 19:17 (unos 15 min, 4 renders). v2 entre las 19:22 y las 19:42 (unos 20 min, 3 renders). En total, unos 35 min.

## Qué decidí

- **Formato vertical (1080×1920 a 60 fps)** en lugar del 16:9 del prompt original. Va para Reels y TikTok. El código admite otros tamaños.
- **Paleta:** negro #0B0A12, morado BRC #765DF6 y blanco lila #F4F2FF. Para dar volumen al fluido y al mapa uso dos tonos del mismo morado: #B8A9FF (claro) y #2E2370 (profundo). Ningún color fuera de la familia.
- **La música manda.** Techno a 128 BPM: un compás dura 1,875 s, así que 8 compases dan exactamente 15,0 s. Cada escena dura uno o dos compases, cada corte cae en un tiempo y la cámara da un golpe con cada bombo. Los tiempos de los bombos salen del propio sintetizador (`beats.json`) y el vídeo los lee. Así nunca se desincroniza.
- **Escenas propias, no las del vídeo de referencia:**
  1. **Gancho (0–1,9 s).** Frase entera desde el fotograma 0: «BRC Studio × Claude». Debajo, una interfaz de editor: curva de aceleración, una bola que la recorre y el cursor de la línea de tiempo. Cierra con una cortinilla circular morada.
  2. **Golpes (1,9–3,8 s).** Uno por tiempo: «CLAUDE» sobre morado, «BRC STUDIO» en contorno que se rellena, «CÓDIGO» sobre lila y un «×» que gira.
  3. **Glifos (3,8–5,6 s).** Una cuadrícula de 12×22 que pasa de cuadrados a cruces y a triángulos, con una onda radial, y acaba formando **BRC** en píxeles.
  4. **Fluido (5,6–9,4 s, dos compases; la escena estrella).** Gotas metálicas (metaballs) con un shader WebGL: brillo, borde iluminado y halo. Una esfera late con el bombo, se divide en 7 gotas que orbitan y se tocan, y se vuelve a juntar. Detrás va «FLUIDO» en contorno, más un contador de gotas.
  5. **Mapa isométrico (9,4–11,3 s).** Cae una chincheta (guiño a Maps y a BRC Local) y levanta una onda en una rejilla de 13×13 cubos.
  6. **Cierre de ideas (11,3–13,1 s).** «CADA PÍXEL / ES CÓDIGO.» con desenfoque. Después, un contador de 00 a 60 fps y «TIMING» con los colores desdoblados y anillos.
  7. **Final (13,1–15 s).** La mascota de BRC con el pulgar arriba y un guiño, «BRC Studio.», el texto «hecho con Claude · 100 % código» y el CTA «Sígueme y comenta CÓDIGO».
- **Zonas seguras del móvil:** nada importante en el 12 % superior ni en el 22 % inferior. El CTA va en la franja 1340–1460 px.
- **Reloj determinista:** el timeline de GSAP y los canvas (glifos, fluido y mapa) se dibujan solo a partir del tiempo del render (`hf-seek`). No hay `requestAnimationFrame`, así que cada render sale idéntico.

## Música (`music.py`, numpy, 48 kHz estéreo)

- **Bombo:** seno con caída de tono de 166 a 46 Hz y un golpe de ruido, saturado.
- **Palmada:** tres ráfagas de ruido filtrado en el 2 y el 4.
- **Charles:** ruido de paso alto; cerrados en semicorcheas y abiertos a contratiempo.
- **Bajo:** diente de sierra más subgrave en contratiempo, en mi menor.
- **Línea ácida:** diente de sierra con filtro resonante y envolvente de corte (estilo 303), del compás 3 al 6.
- **Estructura:** compás 1 de intro (redoble que se acelera y subida de ruido), drop con platillo en el compás 2, ruptura de 2 tiempos en el 7 con subida y charles acelerando, y golpe final en el 8 con un acorde de mi menor que se apaga.
- **Mezcla:** bombeo tipo sidechain en cada bombo, saturación suave y pico a −1 dB.

## Qué descarté

- **Copiar las escenas del original** («MOTION», «KEYFRAME», el «06», la gota de cristal): habría quedado como una copia. Me quedé con la idea (un showreel por golpes) y cambié el contenido.
- **El amarillo de la mascota** como tercer color: descartado por Jose. Todo queda en la familia del morado.
- **El fondo claro del tramo del fluido** del original: con negro y morado, el halo del fluido luce más.
- **Three.js:** para gotas en 2D basta con un shader de 30 líneas, sin dependencias.
- **Hacer las gotas con SVG y filtros:** se ve borroso y no da brillos reales.
- **Que las gotas formen «BRC»:** con metaballs las letras salen blandas e ilegibles. Las letras van en la escena de los glifos.

## Iteraciones

1. **Primer render de prueba (10 fps, toda la pieza):** la estructura y los cortes funcionaban. El fluido parecía una patata con bultos: las gotas nunca llegaban a separarse.
2. **Fluido v2:** gotas más alejadas y más pequeñas. Seguían juntas en racimo por las gotas interiores.
3. **Fluido v3:** pasé de 9 a 7 gotas, todas en la órbita exterior. Normales más marcadas (`g·165/f²`) y doble brillo especular. Ahora se separan y se unen con puentes, como un líquido. Quedaban puntitos brillantes dentro de la esfera al juntarse.
4. **Final (60 fps):** las gotas satélite desaparecen del todo cuando están dentro de la esfera, así que ya no hay puntitos. «FLUIDO» con más contraste, cierre reordenado para respetar las zonas seguras (mascota más pequeña y CTA más arriba) y un poco más de vida en la ruptura musical.

## Cómo reutilizarlo

```
python3 showreel/build.py
HYPERFRAMES_BROWSER_PATH=/usr/bin/google-chrome npx --yes hyperframes@0.9.10 render showreel -f 60 -q delivery -o showreel.mp4
```

- **`config.json`** (opcional): `brand`, `partner`, `cta_word`, los colores, `fluid_word`, `pixel_line` y `sub`.
- **Escenas:** cada una es un bloque de `build.py` con su duración en compases.
- **Canvas:** el dibujo está en `draw.js`. Es fácil sacar una escena suelta (por ejemplo, el fluido) para usarla en otro reel.
- **Tiempo de render:** unos 3,5 min en una máquina de 2 núcleos con WebGL por software.

## v2: fuera todo lo que recordaba al original (petición de Jose: «nada de imitaciones»)

| v1 (demasiado parecido) | v2 (propio) |
|---|---|
| Gancho: curva de aceleración y una bola | **El código real de este vídeo** subiendo a toda velocidad bajo «BRC Studio × Claude», con «// este vídeo es este código». El cursor morado se hincha y abre la escena |
| Golpe «CLAUDE» a pantalla completa | Golpes «BRC» · «× CLAUDE» · «CÓDIGO» · «{ }» |
| Cuadrados, cruces y triángulos | Símbolos de código: `{}` → `</>` → `;` → BRC en píxeles |
| «FLUIDO» en contorno detrás de las gotas | Lecturas técnicas de cada gota (coordenadas, radio y órbita discontinua), como un depurador |
| Suelo de cubos con onda de altura | **Ciudad isométrica**: calles y edificios. Cae una chincheta y la ciudad se ilumina en morado al paso del pulso |
| «TIMING» con colores desdoblados y anillos | **«SIN PLANTILLAS»** con subrayado y barridos de líneas |

**Música v2 (`music.py`):** dark techno minimal. La versión ácida de la v1 queda en `music_acid.py`.
- Bombo grueso (de 140 a 42 Hz, cola de 0,24 s), con un golpe a 180 Hz para que se oiga en el altavoz del móvil.
- *Rumble*: cola de sub filtrada por debajo de 110 Hz detrás de cada bombo.
- Bajo sub en contratiempo, con armónicos suaves hasta 380 Hz.
- Charles muy oscuro (3–7 kHz) y un rimshot seco en el 4.
- Dron grave de dos dientes de sierra desafinados que se abre poco a poco.
- Ruptura de 2 tiempos y golpe final con sub largo.
- Sin palmadas, sin línea ácida y sin platillos. Techo de agudos a 11 kHz.
- Energía: el 87 % por debajo de 100 Hz y casi nada por encima de 2 kHz.

## v3: la ciudad se sustituye por «la música hecha visible» (petición de Jose)

- **Problema de la ciudad isométrica:** no encajaba en el discurso del vídeo (código → marca).
- **Escena nueva (9,4–11,3 s):** un osciloscopio circular que lee el `music.wav` real, fotograma a fotograma.
  - El anillo dibuja la forma de onda y lleva 3 ecos.
  - Alrededor, 64 barras de espectro simétricas; en la base, un medidor de nivel.
  - El anillo se hincha con cada bombo.
  - En el centro, `kick(140 → 42 Hz)` y «sub · 41 Hz · sin muestras». Debajo, «HASTA EL SONIDO».
- **Cálculo:** los datos se sacan en `build.py` con numpy (FFT de 2048 muestras a 60 fps) y van incrustados en el HTML. El dibujo no depende del audio del navegador: es determinista.
- **Arreglo:** la forma de onda se atenúa en los extremos para que el anillo cierre sin salto.
- **Tiempo de la v3:** unos 10 minutos.
