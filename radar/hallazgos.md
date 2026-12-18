# Hallazgos del radar de reels → motor de vídeos

Puente automático entre el **radar semanal de reels** (lunes) y la tarea **«Vídeos BRC diarios (TikTok)»**
(decisión de Jose, 7-dic-2026).

- **Lo escribe** la tarea «Radar de reels» cada lunes, después de hacer el PDF: rehace «Patrones vigentes»,
  añade las ideas nuevas a la cola y caduca las que tengan más de 4 semanas sin usar.
- **Lo leen** la tarea «Temas de la semana» (viernes) y la tarea de vídeos:
  - «Patrones vigentes» se aplican a TODOS los guiones (también «Te reviso el negocio») mientras no choquen
    con CLAUDE.md, docs/te-reviso-el-negocio.md o los temas prohibidos. En caso de duda, mandan esos documentos.
  - La «Cola de ideas» solo llega a los vídeos a través de la propuesta de temas de los viernes (primero las
    **foco**, de las cuentas de `radar/foco.txt`, como @miriam_lao). Jose aprueba (✅) y la tarea de vídeos hace ese
    tema: marca la idea `usada AAAA-MM-DD <slug>` en el mismo commit del guion y pone `"radar": "<id>"`. Si al
    comprobarla no se sostiene, se marca `descartada: <motivo>`.
- Reglas: nunca copiar textos de terceros, solo adaptar la idea; las cifras que dicen los creadores no se usan
  hasta comprobarlas en fuente oficial; nada de capturas de otras herramientas (Jose, 19-nov): todo se cuenta
  con nuestras tarjetas; lo que pida grabar a Jose a cámara queda fuera del motor automático.

## Patrones vigentes (últimas 4 semanas; actualizado 2026-12-14)

Fuente: brc-radar `guiones/PATRONES.md` (51 reels, 47 analizados con voz) y los análisis del 7 al 14-dic.

1. **La marca o la herramienta en la primera frase, con «ya puede…» o «existe una IA que…»** (Claude, Google, Meta):
   31 de 47 reels lo hacen y las 11 altas de esta semana, todas. En nuestro gancho: herramienta + lo que hace por un
   negocio, en el fotograma 0.
2. **Herramienta en 2-4 pasos con re-gancho a mitad** («pero lo bueno es…», «el tercero es el más bestia») y lo mejor
   al final. Recortar autoridad, instalación y extras para quedarse en 20–30 s.
3. **Lo copiable, en pantalla**: el prompt, los encargos o el filtro (regex) en una tarjeta `claude`/`code` para hacer
   captura; y, si se puede, el remate «pídele que lo repita cada lunes» (convierte el truco en sistema).
4. **Prueba o dinero visible desde el segundo 0**: una factura, un dato o una respuesta de IA en una tarjeta nuestra
   con cifras ilustrativas o comprobadas. Nunca cifras de autoridad («X horas», «me pagaban X») que no podamos probar.
5. **Salir en las respuestas de la IA y en Google** sigue moviendo a la competencia (la IA de Google ya responde como
   un chat y cita reseñas, prensa y redes). Encaja con los reels de autoridad.
6. **CTA «comenta PALABRA» con una guía paso a paso** como premio: es lo que hacen todos los 🎣 (sus interacciones
   salen infladas por los comentarios; para comparar, mirar los me gusta).

## Cola de ideas

| id | semana | para | idea adaptada a BRC | comprobar antes | estado |
|---|---|---|---|---|---|
| R1206-1 | 2026-12-06 | recursos (prompt + PDF) | Prompt para que Claude o ChatGPT te entreviste (10 preguntas, una a una) y escriba un texto para tu web o tu ficha con tu experiencia real de negocio. | Que el prompt funcione en la versión gratis. | pendiente |
| R1206-2 | 2026-12-06 | recursos | Search Console ya enseña los clics que llegan desde la IA de Google: dónde mirarlo, paso a paso. | Que la opción exista en España (fuente oficial de Google). Si no, descartar. | pendiente |
| R1206-3 | 2026-12-06 | recursos | Logo animado gratis con Gemini como foto de perfil de Google para destacar en la bandeja de entrada. | Que Gemini gratis lo haga y que Google acepte GIF animado como foto de perfil (fuente oficial). | pendiente |
| R1206-4 | 2026-12-06 | tier list o recursos | Cuidado con publicar textos de IA sin revisar: lo que dice la guía oficial de Google sobre contenido hecho con IA. | Citar la guía de Google Search Central, sin cifras de terceros. | pendiente |
| R1207-1 | 2026-12-07 | recursos (prompt + PDF) | «La IA lee tu ficha de Google»: prompt de Claude con 4-5 reglas (sin emojis, sin palabras vacías, servicios y barrio) para reescribir la descripción de la ficha o responder reseñas. Prompt capturable en pantalla. | Límite de caracteres de la descripción en la ayuda oficial de Google Business Profile. | usada 2026-12-09 prompt-descripcion-ficha |
| R1207-2 | 2026-12-07 | recursos | «Tarda 30 segundos y es gratis»: un ajuste concreto de la ficha de Google que casi nadie toca, contado con tarjetas. | Elegir un ajuste real y comprobado en la ayuda oficial de Google Business Profile. | pendiente |
| R1209-1 | 2026-12-09 | foco @miriam_lao · recursos (plantilla 3D «mundo3d») | ECC: un repo gratis con 72 agentes, 328 skills y 99 comandos para Claude Code; tier list de los 4 agentes más útiles para un negocio. Palabra propuesta AGENTES. | Estrellas y cifras en github.com/affaan-m/ECC el día del guion (a 7-dic: 318,4k, MIT). Instalación: `/plugin marketplace add https://github.com/affaan-m/ECC` y `/plugin install ecc@ecc`. No decir «lo instalé» sin haberlo probado. | pendiente · espera plantilla 3D y ✅ de Jose |
| R1209-2 | 2026-12-09 | foco @miriam_lao · recursos (plantilla 3D «mundo3d») | MarkItDown (Microsoft): pasa PDF, Word, Excel, PowerPoint, YouTube… a texto limpio para que Claude gaste muchos menos tokens. Palabra propuesta TOKENS. | Tokens por página en la doc oficial de Claude (PDF: 1.500–3.000 de texto + hasta 1.568 de imagen por página). Estrellas el día del guion (25-nov: 198,4k, MIT). El conector de Claude Desktop (markitdown-mcp) NO se promete hasta probarlo. | pendiente · espera plantilla 3D y ✅ de Jose |
| R1209-3 | 2026-12-09 | foco @miriam_lao · recursos (plantilla 3D «mundo3d») | Paperclip: app gratis y de código abierto para montar una «empresa» de agentes de IA con jefe, presupuesto por agente, aprobaciones y pausa automática. Palabra propuesta EMPRESA (Miriam usó EQUIPO). | github.com/paperclipai/paperclip el día del guion (12-nov: 113,3k, MIT; `npx paperclipai@latest onboard --yes`, Node 24.11+). «24 h sin parar» no lo dice el repo: no usarlo. | pendiente · espera plantilla 3D y ✅ de Jose |
| R1210-1 | 2026-12-10 | recursos | «Mira gratis los anuncios de tu competencia»: la Biblioteca de anuncios de Meta enseña los anuncios de cualquier negocio, y el que lleva meses activo es el que le funciona. 3 pasos con nuestras tarjetas (buscador, lista con «activo desde…», sello). Formato de dos robots: el malo no se lo cree. | Que la Biblioteca sea pública y muestre la fecha de inicio para anuncios en España (fuente oficial de Meta). Nada de capturas de anuncios reales. | usada 2026-12-17 espia-anuncios |
| R1210-2 | 2026-12-10 | autoridad | «Tu web puede costarte una multa sin que vendas nada»: contador que sube con 3 fallos típicos de webs de negocios en España (fuentes de Google cargadas desde sus servidores, banner de cookies, aviso legal) y cierre «se arregla en una tarde». | Cada fallo y su riesgo con fuente oficial (AEPD, RGPD, LSSI; la sentencia de Múnich de 2022 sobre Google Fonts). Sin cifras de multas que no estén en la fuente. | usada 2026-12-20 multa-web |
| R1210-3 | 2026-12-10 | recursos (prompt + PDF) | «Mira qué pregunta la gente que te encuentra en Google»: filtro de Search Console (regex) para ver las búsquedas con cuánto, precio, cerca o cómo; regex en español en pantalla y en el PDF. | Que el filtro por expresión regular siga en Search Console (ayuda oficial de Google) y probar el regex en español. | usada 2026-12-18 filtro-buscan |
| R1211-1 | 2026-12-11 | recursos | «Claude trae un plugin oficial para pequeños negocios»: 3 cosas que te hace (facturas pendientes, respuestas a reseñas, resumen del mes), contadas como «empleados gratis» con tarjetas `claude` y prompt capturable. | En la fuente oficial de Anthropic: que el plugin exista, qué incluye, en qué plan va y si funciona en España; no prometer «gratis» si exige plan de pago. | usada 2026-12-15 plugin-claude-pymes |
| R1211-2 | 2026-12-11 | recursos | «Aprende IA en 10 minutos al día y gratis»: microcursos de Google con credencial, elegidos los 3 más útiles para el dueño de un negocio (prompts, NotebookLM, Gems). | Que la plataforma de Google siga activa, gratis y en español o accesible desde España; nombres exactos de las lecciones en la web oficial. | pendiente |
| R1211-3 | 2026-12-11 | recursos (formato «un truco, una toma») | Truco de SEO local de un paso: buscar en Google tu web + el servicio entre comillas para ver qué páginas lo mencionan y enlazarlas a la página de ese servicio. Robot malo pregunta, bueno lo cuenta, 15-20 s. | Que el operador de búsqueda funcione así (documentación de Google Search Central) y que el consejo de enlazado interno esté en la guía oficial de SEO de Google. | pendiente |
| R1214-1 | 2026-12-14 | foco @miriam_lao · recursos | «Pon una IA gratis a vigilar a tus 3 competidores cada lunes»: según @miriam_lao, Muse (el agente de Meta) investiga perfiles por encargo, también por WhatsApp. Para un negocio local: 3 encargos (qué publican, qué preguntan sus clientes, qué ofertas sacan) en tarjeta `chat` capturable y remate «que lo repita cada lunes». | En fuente oficial de Meta: que Muse exista, sea gratis, funcione en España y qué puede mirar de verdad. Si no se sostiene, descartar. | pendiente |
| R1214-2 | 2026-12-14 | foco @miriam_lao · recursos (lista de temporada) | «3 cosas que tu negocio puede dejar hechas con Claude antes de Reyes»: respuestas a reseñas, un «segundo cerebro» con tarifas y documentos al que preguntar, y el resumen de la semana. Lista con «la 3 es la mejor» y prompt capturable. | Qué se puede hacer con Proyectos de Claude en el plan gratis (ayuda oficial de Anthropic). Publicar antes del 6-ene. | pendiente |
| R1214-3 | 2026-12-14 | recursos | «Claude se olvida de tu negocio en cada chat»: el robot malo repite lo mismo cada día; el bueno enseña cómo dejar fijas las instrucciones y los datos del negocio (Proyectos de Claude) para no explicarlo nunca más. | En la ayuda oficial de Anthropic: qué hacen Proyectos y memoria y qué entra en el plan gratis. | pendiente |

## Anuncios de Meta de cuentas foco (actualizado 2026-12-14)

- **@miriam_lao · página «MKT Hackers»** (Biblioteca de anuncios, España): 30 anuncios leídos; **ninguno activo** hoy y
  **ninguno nuevo** en los últimos 30 días (los últimos se pararon entre el 26-nov y el 2-dic).
- Todo va al mismo sitio: inscripción a un **directo gratis** (página «optin») para vender su formación de IA. Los que
  más le han durado: plantillas dinámicas con muchas versiones activas de abril a 1-dic (hasta 19 versiones) y una
  tanda de sep-2025 a ene-2026.
- Ganchos de los que tienen texto: resultado con cifras de alumnos y facturación «sin programar» (sin comprobar),
  miedo a quedarse atrás («los sueldos en IA suben, los tuyos no»), «lo monto en directo, sin cortes» y «esperar años
  ya no es el único plan». Formato vídeo o plantilla dinámica; botón «Registrarte».
- Para BRC (sin copiar anuncios): el ángulo «lo hago en directo delante de ti» se puede llevar a un reel de autoridad
  (arreglar una ficha de Google ilustrativa de principio a fin con tarjetas) y el de «quedarse atrás» a la noticia
  semanal de IA, siempre con dato comprobado.
