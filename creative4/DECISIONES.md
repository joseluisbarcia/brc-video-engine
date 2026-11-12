# BRC Creative 04 · tormenta solar a cámara lenta (v4): decisiones

**Pieza:** 16 s, 1080×1920 a 60 fps, blanco y negro, todo por código.
**Encargo (Jose, sobre la 03, «mucho mejor»):**
- Cámara más lenta.
- Música más densa, lenta, profunda y oscura.
- Muchísima más densidad de partículas y líneas.
- Cambio de plano cada ~4 s.
- Pulsos de luz y proyecciones volcánicas a la vez que golpes de bombo amortiguados.
- Partículas de distintos tamaños.

**Hecho:** el 12-nov-2026, 22:45–00:30 aprox. (3 borradores y el final, de ~1 h de render).

## Cambios respecto a la 03

| Pedido | Cómo |
|---|---|
| Densidad | Nube de 200.000 puntos (antes 130.000), 52.000 fibras (30.000), 12.000 órbitas (7.000), 60.000 chispas (26.000), 9.000 líneas de explosión (7.000), 220 esquirlas (140). **Nuevo:** 40.000 puntos de polvo estelar y 22.000 partículas volcánicas por golpe. Total: ~1,3 M de vértices por fotograma |
| Tamaños distintos | Chispas de 1 a 13 px (cola larga: pocas muy grandes y muchas finas), polvo estelar de 1 a 6 px, proyecciones de 1 a 12 px y bokeh de hasta 60 px |
| Proyecciones volcánicas | En cada golpe, 22.000 partículas salen del núcleo en arcos con gravedad suave y estela, y se apagan en ~3 s. Se dibujan las del último golpe y las del anterior, para que se solapen |
| Pulsos al ritmo | Golpes amortiguados cada 2 s (0,5 / 2,5 / … / 14,5). En cada uno: proyección, explosión de líneas, más brillo en nube, fibras, remolino y chispas, rayos y un destello suave |
| Planos cada 4 s y cámara lenta | 4 planos con corte. Dentro de cada uno, un movimiento corto con easing coseno (≤0,45 rad de giro y ≤0,8 u de acercamiento en 4 s) |

**Planos:**
1. **0–4 s, picado frontal:** pirámide, fibras y esquirlas.
2. **4–8 s, lateral raso:** el plano geométrico y la columna de luz.
3. **8–12 s, cenital:** el ojo y el hexágono.
4. **12–16 s, oblicuo inclinado sobre el remolino:** fundido final.

## Música (`music_dark.py`)

Ambient oscuro y denso, el lado negro de Boards of Canada.
- **Dron:** sub en re (36,7 Hz) con quinta y respiración de 8 s.
- **Colchón grave:** sierras desafinadas a 4 voces por nota, Rem add9 → Sib, por debajo de 700 Hz, con wow de cinta.
- **Arriba:** aire filtrado casi inaudible.
- **Campanas:** cuatro, graves, con eco y reverb oscura de 4 s.
- **Golpes:** 8 golpes amortiguados (filtrados a 380 Hz) con reverb grave de 3,2 s, y una subida grave antes de cada cambio de plano.
- **Mezcla:** techo a 7 kHz, limitador suave.

## Iteraciones

1. **Borrador 1:** con tanta densidad, todo quemado y gris. El polvo estelar daba un velo y los golpes saturaban.
2. **Borrador 2:** ganancias por capa ajustadas a la nueva densidad (cada elemento más tenue para que la suma no lave la imagen). Los fotogramas de golpe seguían quemados.
3. **Borrador 3:** multiplicadores de golpe divididos por ~3 (exposición, bloom, rayos, destello, capas), proyecciones ×0,4 y polvo ×0,6. Ya hay claroscuro y el pulso se nota sin cegar.
4. **Final:** geometría ×1,45 para que domine, como en la referencia.
