# Formato «Te reviso el negocio» (desde el 1-dic-2026, decisión de Jose)

Objetivo: promocionar **BRC Local v2** (diagnóstico de visibilidad local) con casos reales de negocios con
errores que les quitan visibilidad. TikTok: formato principal. IG: 1 al día con el mejor de TikTok.

## Guion de referencia
`scripts/2026-12-02-reviso-dentista-h1.json` (formato `explainer`, voz de **Salva** `hyKxCTlAqtnW188CgltM`,
`voice_settings` stability 0.5 / style 0.25 / speed 1.0, sin acelerar, **sin robots**).
Tarjetas: `search` (con `hook` = pregunta en pantalla desde el fotograma 0), `grid9` (cuadrícula 3×3 negocio
frente a competidor), `bignum` (nº de fallos), `weberr`, `reviews`, `window` (pregunta a una IA + sello),
`punch` (golpe en negro), `cta`. Se pueden añadir tarjetas nuevas en engine/explainer.py con el mismo estilo.

## Estructura (35–45 s)
1. **0–3 s gancho-pregunta** abierta y general, de dolor o polémica (lista abajo). Voz + tarjeta grande en el frame 0.
2. **Caso**: «Mira esta [clínica/reformista…]: [dato real más fuerte]».
3. **Bucle abierto**: «Son N fallos que se arreglan… y el último casi nadie lo mira».
4. **Fallos uno a uno**, un re-gancho cada 5–7 s con propuesta de valor («el dos se arregla gratis…»).
   Cada bucle abierto se cierra.
5. **Golpe**: «No es mal [negocio]. Es invisible.» (o similar)
6. **CTA único**: «Comenta tu sector y tu ciudad, y reviso el tuyo gratis: Maps, web, reseñas e IA.»

## Reglas
- **Casos reales y anonimizados**: datos de BRC Local v2 (Supabase `brc_local`, diagnósticos completos) o v1
  (informes y docs de casos). Nada de nombre, logo, dirección exacta ni capturas reales: sector + zona genérica
  («sur de Madrid»). Los números, exactos. Cero invenciones; si falta un dato, no se usa.
- No enseñar cómo se obtienen los datos ni prometer posiciones. Apps conocidas (Google Maps, ChatGPT, Gemini,
  IA de Google, WhatsApp).
- Elegir negocios con errores importantes y claros (web caída, 1/9 frente a 8/9, reseñas sin responder,
  ninguna IA lo recomienda, ficha incompleta, horario erróneo…). Variar sector y ciudad en cada vídeo.

## Ganchos en prueba (rotar en orden; apuntar el id en el guion `hook_id` y en publicaciones.md)
| id | Voz | Pantalla |
|---|---|---|
| H1 | ¿Y si tus clientes te están buscando en Google… y acaban llamando a tu competencia? | ¿Te buscan… y llaman a otro? |
| H2 | ¿Cuántos clientes pierdes cada mes porque en Google Maps no apareces? | ¿Cuántos clientes pierdes en Maps? |
| H3 | ¿Sabes si tu negocio sale en Google cuando te buscan a dos calles? | ¿Sales a dos calles? |
| H4 | ¿Tienes buenas reseñas y aun así no te llama nadie nuevo? | Buenas reseñas… ¿y cero llamadas? |
| H5 | ¿Y si tu competencia no es mejor que tú… y solo sale antes en Google? | ¿Mejor… o solo sale antes? |
| H6 | ¿Sigues pagando anuncios mientras Google regala tus clientes a otro? | ¿Pagas anuncios y Google regala tus clientes? |
| H7 | ¿Tu negocio existe… o solo existe para los que ya te conocen? | ¿Existes para quien no te conoce? |
| H8 | ¿Le has preguntado a ChatGPT por un negocio como el tuyo? Spoiler: no te recomienda. | ¿ChatGPT te recomienda? Spoiler: no |

El gancho se adapta al caso (el dato del caso tiene que responderlo). Cuando los 8 se hayan usado, avisar a Jose
para hacer una lista nueva; después se quedan los 2 con mejor tiempo medio y % que pasa de 3 s.
