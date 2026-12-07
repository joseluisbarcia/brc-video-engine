# Hallazgos del radar de reels → motor de vídeos

Puente automático entre el **radar semanal de reels** (lunes) y la tarea **«Vídeos BRC diarios (TikTok)»**
(decisión de Jose, 7-dic-2026).

- **Lo escribe** la tarea «Radar de reels» cada lunes, después de hacer el PDF: rehace «Patrones vigentes»,
  añade las ideas nuevas a la cola y caduca las que tengan más de 4 semanas sin usar.
- **Lo lee** la tarea de vídeos en cada ejecución:
  - «Patrones vigentes» se aplican a TODOS los guiones (también «Te reviso el negocio») mientras no choquen
    con CLAUDE.md, docs/te-reviso-el-negocio.md o los temas prohibidos. En caso de duda, mandan esos documentos.
  - En el hueco de **recursos gratis / tier list** (1 de cada 3 vídeos) se usa la idea `pendiente` que encaje:
    primero las marcadas **foco** (salen de las cuentas de `radar/foco.txt`, como @miriam_lao) y si no, la más antigua. Al usarla se marca `usada AAAA-MM-DD <slug>` en el mismo commit del guion, y el guion lleva
    `"radar": "<id>"`. Si al comprobarla no se sostiene (dato sin fuente oficial, función que no existe en
    España, tema prohibido), se marca `descartada: <motivo>` y se pasa a la siguiente.
- Reglas: nunca copiar textos de terceros, solo adaptar la idea; las cifras que dicen los creadores no se usan
  hasta comprobarlas en fuente oficial; nada de capturas de otras herramientas (Jose, 19-nov): todo se cuenta
  con nuestras tarjetas; lo que pida grabar a Jose a cámara queda fuera del motor automático.

## Patrones vigentes (últimas 4 semanas; actualizado 2026-12-07)

1. **Un solo truco concreto, paso a paso** (una web, un prompt, un ajuste). Los pasos se repiten en el copy para
   que la gente guarde el vídeo. (6-dic y 7-dic)
2. **Gancho de esfuerzo mínimo + gratis**: «tarda 30 segundos», «es solo un interruptor», «copia este prompt».
   La promesa tiene que ser verdad para nuestro caso. (7-dic)
3. **Prueba visible con fuente**: el dato o el anuncio oficial en pantalla (en una tarjeta nuestra) y la fuente
   nombrada. Sin fuente comprobada, no se usa. (6-dic y 7-dic)
4. **Tema que mueve a la competencia: salir en las respuestas de la IA** (ChatGPT, Gemini, IA de Google) y en
   Google. Encaja con el fallo «ninguna IA lo recomienda» de «Te reviso el negocio». (6-dic y 7-dic)
5. **Frase directa al espectador en el segundo 0, escrita y dicha** (advertencia, ruego o «última hora»). El motor
   ya lo hace; mantenerlo. (6-dic)

## Cola de ideas

| id | semana | para | idea adaptada a BRC | comprobar antes | estado |
|---|---|---|---|---|---|
| R1206-1 | 2026-12-06 | recursos (prompt + PDF) | Prompt para que Claude o ChatGPT te entreviste (10 preguntas, una a una) y escriba un texto para tu web o tu ficha con tu experiencia real de negocio. | Que el prompt funcione en la versión gratis. | pendiente |
| R1206-2 | 2026-12-06 | recursos | Search Console ya enseña los clics que llegan desde la IA de Google: dónde mirarlo, paso a paso. | Que la opción exista en España (fuente oficial de Google). Si no, descartar. | pendiente |
| R1206-3 | 2026-12-06 | recursos | Logo animado gratis con Gemini como foto de perfil de Google para destacar en la bandeja de entrada. | Que Gemini gratis lo haga y que Google acepte GIF animado como foto de perfil (fuente oficial). | pendiente |
| R1206-4 | 2026-12-06 | tier list o recursos | Cuidado con publicar textos de IA sin revisar: lo que dice la guía oficial de Google sobre contenido hecho con IA. | Citar la guía de Google Search Central, sin cifras de terceros. | pendiente |
| R1207-1 | 2026-12-07 | recursos (prompt + PDF) | «La IA lee tu ficha de Google»: prompt de Claude con 4-5 reglas (sin emojis, sin palabras vacías, servicios y barrio) para reescribir la descripción de la ficha o responder reseñas. Prompt capturable en pantalla. | Límite de caracteres de la descripción en la ayuda oficial de Google Business Profile. | pendiente |
| R1207-2 | 2026-12-07 | recursos | «Tarda 30 segundos y es gratis»: un ajuste concreto de la ficha de Google que casi nadie toca, contado con tarjetas. | Elegir un ajuste real y comprobado en la ayuda oficial de Google Business Profile. | pendiente |
