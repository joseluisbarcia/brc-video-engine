# BRC Creative 01: decisiones

**Pieza:** espacial en blanco y negro, 15 s, 1080×1920 a 60 fps, todo por código.
**Sin:** robot, logo, color ni modelos de imagen, vídeo o audio.
**Música:** el dark techno de `showreel/music.py` (128 BPM, 8 compases).
**Hecho:** el 12-nov-2026 entre las 20:05 y las 20:40 aprox. (unos 45 min, 4 renders de prueba y 2 finales).

## Referencias analizadas, fotograma a fotograma

| Vídeo | Qué tiene | Qué tomo (la idea, no la escena) |
|---|---|---|
| **plyzitron** (62 s, ~140 BPM), el favorito | Miles de líneas finísimas de larga exposición que convergen en un núcleo. Geometría sagrada de alambre (círculos, triángulos, poliedro) girando en 3D. Anillo-túnel tipo ojo. Esquirlas blancas con números diminutos. Fogonazo en cada bombo. Cambios bruscos de cámara cada 2–4 s. Niebla y profundidad | Estelas finas como motion blur real, núcleo luminoso con espacio negro alrededor, alambre geométrico, golpe de luz con el bombo y cortes de cámara en cada compás |
| **stupe777** | Filamentos tipo rayo en vertical, iridiscentes; estroboscopio claro/oscuro en cada tiempo | La energía del estroboscopio, solo en los golpes clave (drop, compás 5 y final) |
| **Tercer vídeo** | Fondo blanco con un enjambre de tinta negra que fluye | Que el ruido ondulado deforme las partículas (`nz`). El negativo queda preparado (`inv`) para una pieza futura |

**Descartado por ser de la referencia:** la geometría sagrada (Metatrón), el ojo-anillo, las esquirlas con números, los filamentos de color y la iridiscencia.

## Qué decidí

- **Partículas:** 60.000. Cada una es una **línea entre su posición en t y en t − estela**, así que el motion blur es real y no un filtro. Se suman en modo aditivo: donde se cruzan, brilla.
- **Cuatro formas** que se mezclan con pesos: esfera con núcleo denso que respira con el bombo, rayos que salen del centro y se apagan al alejarse, galaxia en disco y túnel en el que avanza la cámara.
- **Alambre propio:** un **teseracto** (hipercubo 4D, 16 vértices y 32 aristas) que gira en los planos XW e YZ, proyectado a 3D, y **tres anillos de giroscopio**. Además, 2.600 puntos de polvo lejano para dar profundidad.
- **Posproceso:** bloom (desenfoque a 1/4 de resolución y suma), curva de contraste (los negros se quedan negros), viñeta y grano animado.
- **Guion por compases (corte seco en cada compás):**
  1. Núcleo que respira, con el fotograma 0 ya lleno.
  2. Drop: estallido de rayos con estelas largas y fogonazo.
  3. Teseracto girando dentro del enjambre.
  4. Contrapicado: el enjambre cae sobre la cámara.
  5. Galaxia de canto que se abre, con fogonazo.
  6. Vuelo por el túnel (efecto salto a la velocidad de la luz).
  7. Ruptura: todo colapsa a un punto.
  8. Estallido final y fundido a negro, con la firma «BRC CREATIVE» en mono espaciada.
- **Reacción a la música:** el bombo (`beats.json`) expande el núcleo, sube la exposición y el bloom y acerca la cámara un 5 %.

## Iteraciones

1. **v1:** todo gris lavado. Demasiadas partículas demasiado tenues que llenaban la pantalla; el túnel salía negro porque la protección contra saltos de estela borraba todas las líneas (eran más largas de 1,6).
2. **v2:** menos alfa por partícula, el 1,5 % de líneas «héroe» 9 veces más brillantes, curva de contraste ^1,35 y umbral de salto a 5,5. Ya había líneas finas, pero la cámara estaba dentro del campo: no quedaba espacio negro.
3. **v3:** rayos más cortos que se apagan al alejarse, núcleo denso y cámara más lejos (5–10 unidades). Ahora es un objeto luminoso flotando en negro, como en la referencia.
4. **v4:** túnel con más ganancia y estela de 0,2. Render a 60 fps: los compases 2 y 4 se quemaban a blanco.
5. **v5 (final):** ganancia 0,5–0,55 en los compases de rayos y 1,7 en la galaxia. Recomprimido a ~22 Mbps (41 MB; el grano animado hacía que el render bruto pesara 350 MB).

## Reutilizar

- `python3 creative/build.py` y luego el render con `-f 60 -q delivery`.
- `config.json`: `firma` (vacío = sin firma), `particles` y `dust`.
- Nuevas piezas: cambiar `SEG` en `build.py`. Cada compás tiene valores `a` (inicio) y `b` (fin) para forma, cámara, alambre y luz.
