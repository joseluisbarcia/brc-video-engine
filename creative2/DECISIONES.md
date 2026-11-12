# BRC Creative 02 · base de 7 s: decisiones

**Pieza:** 1080×1920 a 60 fps, 7,0 s, blanco y negro, todo por código.
**Encargo (Jose):** la 01 quedó floja y «seca». Esta vez hay que copiar lo máximo posible de la referencia de **plyzitron**: densidad, haces de luz, movimiento natural, claroscuro y geometría que orbita.
**Hecho:** el 12-nov-2026, 21:05–21:50 aprox. (unos 45 min, 4 renders de prueba y el final).

## Lo que copio de la referencia (análisis fotograma a fotograma)

| Referencia | Cómo lo hago |
|---|---|
| Núcleo en forma de anillo-toro (de lado parece una cúpula; desde arriba, un ojo) | Nube de 110.000 puntos: el 58 % en un toro fino (R 1,3) que gira, el 26 % en la cúpula y el 16 % de polvo interior más tenue para que el centro quede oscuro |
| Miles de fibras finísimas que suben desde el núcleo | 36.000 fibras largas (1,2–9 u), sesgadas hacia arriba y con ondulación, más **pulsos de luz** que recorren el 35 % de ellas |
| Geometría sagrada en alambre girando en 3D: triángulos, cuadrado, círculos en los vértices, órbitas | Cubo con la diagonal en vertical (desde arriba se ve un hexágono) + **merkaba** (dos tetraedros) + círculo en cada vértice + gran círculo, meridiano, órbita exterior y 4 órbitas pequeñas. Vértices como puntos brillantes |
| Columna de luz vertical (haz volumétrico) | Compás 2: el 30 % de las fibras se alinea en vertical y se activan los **rayos volumétricos**: desenfoque radial de 48 muestras desde el núcleo proyectado |
| Esquirlas blancas con números diminutos (115059…) | 70 tetraedros blancos que suben despacio; casi la mitad lleva un número que avanza con el tiempo |
| Polvo y bokeh | 3.000 partículas lejanas y cercanas; las cercanas se ven grandes y desenfocadas |
| Fogonazos al ritmo y claroscuro | La exposición sube y baja con cada bombo y con la envolvente real del audio, a 60 fps. Destello en los golpes. Bloom en 2 escalas, curva de contraste ^1,25, viñeta fuerte y grano |
| Cambios bruscos de ángulo | Corte seco en el golpe del compás 3: de la vista lateral de la cúpula y el haz a la vista cenital del ojo con la geometría |

## Música (`music_amb.py`)

Techno minimal ambiental a medio camino entre Óscar Mulero y Boards of Canada. 137,14 BPM: 4 compases = 7,000 s.

- **Lado Mulero:**
  - Bombo profundo (de 132 a 40 Hz), con un golpe a 170 Hz para el móvil y rumble por debajo de 95 Hz.
  - Charles oscuro a contratiempo y bombeo de sidechain. Hipnótico, sin palmadas.
- **Lado BoC:**
  - Pad Rem9 (re-fa-la-do-mi) hecho con 3 sierras desafinadas por nota, con «wow & flutter» de cinta (0,42 Hz ±0,35 % y 6,1 Hz).
  - Filtro que se abre de 380 a 1500 Hz y campanas FM con eco a corchea con puntillo. Siseo de cinta.
- **Estructura:**
  1. Pad y bombos ahogados.
  2. Entra el ritmo y las campanas.
  3. Impacto con subida invertida.
  4. El último tiempo respira y la pieza se funde.

## Iteraciones

1. **v1:** quemado a blanco. Las fibras sumaban demasiado y la nube apenas se veía, así que quedaba una «bola negra» en el centro.
2. **v2:** fibras ×0,3, menos bloom y menos rayos. Seguía la bola negra. Diagnóstico: los puntos se dibujaban, pero a 1 px y muy tenues (comprobado con un render solo de la nube).
3. **v3:** nube ×4, toro más fino y más grande, puntos de hasta 3,5 px. Ya aparecen el anillo, la cúpula y el ojo. Problema: el haz del compás 2 seguía quemado.
4. **v4:** haz más contenido, polvo interior y cúpula más tenues (centro oscuro), geometría más visible (alfa 0,9) y cámara más lejos en la vista cenital.
5. **Final:** 60 fps.

## Reutilizar

- `python3 creative2/build.py` y luego el render a 60 fps.
- **`config.json`:** `cloud`, `fibers`, `shards`, `bokeh`.
- **`SEG` (un dict por compás):** cámara (`dist`, `yaw`, `pitch`, `ty`, `fov`), `beam`, `fgain`, `geo`, `gsize`, `gspin`, `shard`, `bloom`, `rays`, `expo`.
- Para alargar la pieza, añade compases a `SEG` y alarga `music_amb.py` (a 137,14 BPM, 4 compases = 7 s).
