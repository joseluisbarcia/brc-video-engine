# BRC Creative 03 · tormenta solar a cámara lenta: decisiones

**Pieza:** 10 s, 1080×1920 a 60 fps, blanco y negro, todo por código.
**Encargo (Jose):**
- Mucha más densidad de partículas, líneas y geometría, como en la referencia de plyzitron.
- Explosiones de líneas y partículas, en claroscuro.
- Cámara lenta que orbita, con planos suaves: nadir, cenital, lateral y travellings.
- Música ambiental tipo Boards of Canada, con algún golpe de bombo.

**Hecho:** el 12-nov-2026, 21:50–23:00 aprox. (2 borradores y el final).

## Qué cambia respecto a la 02 (mirando las capturas de la referencia)

| En la referencia | En la 03 |
|---|---|
| Geometría blanca y nítida dominante: abanicos de líneas desde cada vértice, círculos en vértices, grandes arcos que barren | Cubo-merkaba con **todas las uniones entre vértices** (28 aristas) y radios al centro, círculos en vértices, 4 círculos mayores, **5 grandes arcos** y 6 órbitas pequeñas. Dos pasadas desplazadas 1 px para un trazo más grueso. Vértices como puntos brillantes |
| Remolino de líneas finas alrededor del núcleo | **7.000 órbitas** (arcos de 16 segmentos) que giran más rápido cuanto más cerca del centro |
| Chispas blancas de todos los tamaños, algunas con estela | **26.000 chispas** que salen despacio en espiral (tormenta solar lenta), con estela y tamaño de cola larga (algunas muy grandes) |
| Fibras largas y curvas | **30.000 fibras curvas** (bézier de 6 segmentos) |
| Explosiones | **7.000 líneas** que estallan desde el núcleo en cada golpe (2,6 / 5,0 / 7,4 s) y se apagan |
| Ojo, cúpula, polvo, esquirlas numeradas, haz de luz | Nube de 130.000 puntos (toro + cúpula + halo que se abre con los golpes), 140 esquirlas con número, 3.200 de bokeh y la columna de luz en la primera explosión |
| Claroscuro | Bloom en 2 escalas, rayos volumétricos, contraste ^1,3, viñeta fuerte y grano. La luz respira con el audio |

**Cámara:** un recorrido continuo (Catmull-Rom por 7 claves), sin cortes secos:

| Tramo | Plano |
|---|---|
| 0–2,6 s | Lateral alto |
| 2,6–4,2 s | Travelling lateral hacia la explosión |
| 4,2–5,6 s | Subida a cenital: el ojo y la geometría |
| 5,6–6,9 s | Bajada por el lateral |
| 6,9–8,4 s | Nadir: la tormenta por encima |
| 8,4–10 s | Salida en diagonal y fundido |

## Música (`music_boc.py`)

- **Pads:** cálidos, de sierra + seno desafinados, con wow & flutter de cinta marcado. Rem9 → Sib maj9.
- **Fondo:** dron sub en re, cuatro campanas FM sueltas con eco de cinta y reverb, siseo y crujido.
- **Bombo:** tres golpes suaves y profundos con cola de reverb, cada uno precedido de una subida. Son los momentos de las explosiones.
- **Final:** limitador suave y fundido.

## Iteraciones

1. **Borrador 1:** densidad conseguida, pero las explosiones (sobre todo el haz) y la vista cenital quemaban a blanco. Además, las esquirlas pasaban muy cerca de la cámara y se veían como triángulos gigantes.
2. **Borrador 2:** explosiones ×0,35, fibras ×0,6, menos exposición, bloom y rayos en los golpes. Las esquirlas se apagan si están a menos de 3 unidades de la cámara.
3. **Final:** remolino más tenue en los golpes y anillo del toro ×0,7 (de canto se veía como una barra quemada).
