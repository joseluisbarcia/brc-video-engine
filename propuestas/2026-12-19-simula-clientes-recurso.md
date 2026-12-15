# SIMULA - Prueba tu idea con clientes inventados - BRC Studio

PALABRA CLAVE: SIMULA

## Opción 1 · La fácil: un prompt para ChatGPT o Claude (copia y pega)
«Haz de 5 clientes distintos de mi [tipo de negocio] en [barrio o ciudad]. Ponles edad, trabajo, presupuesto y carácter diferentes; al menos 2 tienen que ser difíciles de convencer.
Mi idea: [explícala en 2 o 3 frases, con precio y horario si los tienes].
1) Cada cliente dice en primera persona qué le gusta, cuál es su mayor pega y qué le convencería.
2) Después, que discutan entre ellos.
3) Termina con una tabla: pega, a cuántos les pasa y cómo podría comprobarla con clientes reales esta semana.
No inventes estadísticas ni datos de mi zona. No me des la razón por quedar bien. Español de España.»

Ideas para probar: abrir los domingos, subir un precio, un bono mensual, un servicio nuevo, cobrar señal al reservar.

## Opción 2 · La avanzada: MiroFish
Programa de código abierto (licencia AGPL-3.0, más de 88.000 estrellas en GitHub a 15-dic-2026). Crea agentes de IA con personalidad propia, los hace interactuar y entrega un informe. También puedes hablar con los agentes.

Qué necesitas:
- Node.js 18 o superior, Python 3.11 o 3.12 y uv (o Docker).
- Una clave de API de un modelo de IA compatible con el formato de OpenAI. Va aparte, y el propio proyecto avisa de que consume mucho: empieza con menos de 40 rondas.
- Una clave de Zep Cloud (según el proyecto, su cuota mensual gratuita basta para un uso sencillo).

Pasos:
1. Descarga el proyecto: github.com/666ghj/MiroFish
2. Copia el archivo .env.example como .env y pon tus dos claves.
3. Ejecuta: npm run setup:all
4. Ejecuta: npm run dev
5. Abre http://localhost:3000, sube un texto con tu idea y tu zona, y escribe qué quieres averiguar.

Si no te manejas con instalaciones, quédate con la opción 1.

## Léelo antes de fiarte
- Son personajes de IA, no clientes. El proyecto no publica pruebas de acierto.
- Sirve para encontrar pegas que no habías pensado, no para decidir.
- Antes de gastar dinero, pregunta a 5 clientes de verdad.
- No metas datos personales de tus clientes.

Fuente: github.com/666ghj/MiroFish

brcstudio.es
