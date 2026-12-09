# Prompts clave del proyecto

Registro de los prompts de IA usados en el juego **Proyecto 3 · Chispa**.
Formato tomado del proyecto `cli-tareas` (`src/tareas/docs/prompts.md`).

## Cómo se rellena

Un bloque por prompt, en orden cronológico, copiando esta estructura:

```markdown
## AAAA-MM-DD Título breve de lo que se pedía

**Herramienta:** OpenCode · modelo (ej.: MiMo-V2.6-Flash Free · GLM-5.3-Flash)

**Prompt del plan (agente Build):**
[El texto tal cual se le pegó al agente, o una descripción si era largo]

**Qué corregí del plan:**
[Qué cambió tras ver la respuesta / qué preguntas hizo la IA y qué se le contestó]

**Diffs que rechacé o deshice (/undo) y por qué:**
[Ninguno | qué se deshizo y el motivo]

**Funcionaba a la primera:** sí / no
[Si no: qué fallo le expliqué]

**Qué aprendí:**
[La lección para la próxima vez]
```

**Reglas de la casa:**

- Si el prompt viene del profesor, indicarlo: *«prompt referido de Edu»*.
- Si hubo errores de terminal, pegarlos enteros: son los que hacen avanzar.
- Un prompt que no funciona también se registra: sirve para no repetirlo.

## Registro

### 2026-11-28 Entrevista de diseño: preguntas y respuestas para el documento de diseño

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Me gusta tu idea pero creo que debemos ver primero las otras sesiones abiertas…
hazme preguntas de cada idea que has tenido con una breve descripción y te
respondo y con eso lo rellenas en diseño.md. (Pedí 6+3 preguntas en tres tandas
con opciones; el usuario contestó en el chat.)

**Qué corregí del plan:**
- P1 (premisa): pidió una mezcla de «recuperar energía» + «sobrevivir con la
  chispa» y montó la historia: terremoto + tsunami, Luciérnaga (bueno), Relámpago
  (malo), antena sin batería, el niño, el dron gigante.
- P1 (segunda tanda): pidió explicarle las 4 opciones antes de elegir → eligió
  **B: la antena ya en el hito 1**.
- P2: victoria = primero en llegar a la antena; gana Luciérnaga → salvan todos,
  gana Relámpago → ciudad inundada para siempre.
- P3: le gustó la embestida pero con **pelea al agarrarse** y **3-4 vidas**.
- P4: eligió **batería = vida** (se cuadra con la sesión 4).
- P5: sin reloj; el edificio se hunde; **niveles empezando por los 2 últimos**,
  ampliable en Navidad.
- P6: 3 rivales diferenciados + **meta 8-10 en red**.
- P7: controles tal cual el curso.

**Diffs que rechacé o deshice (/undo) y por qué:**
Ninguno. Sí marqué tres choques con el filtro de alcance del profesor (varios
escenarios, personalizar robots, número de jugadores) y quedaron anotados en
`diseno.md` §5.

**Funcionaba a la primera:** sí
No hubo código: solo preguntas y redacción del diseño.

**Qué aprendí:**
Desglosar las respuestas del usuario en el formato del curso (hito 1 / v1.0 /
fuera) ayuda a no prometer alcance de más; las decisiones nuevas se apuntan en
`adr.md` con su número y fecha.

### 2026-11-28 Guías de sesión 01-04 desde el aula del profesor

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Repásame esta sesión y mira los pasos y realiza solo la guía, no programes nada
+ enlaces a sesion-01/02/03/04 de aulaenlanube.com → crear
`docs/check/sesion-0N.md` con checklist, prompts, decisiones y tropiezos.

**Qué corregí del plan:**
Nada: 4 guías creadas a partir de las páginas del curso.

**Diffs que rechacé o deshice (/undo) y por qué:**
Ninguno (solo documentación).

**Funcionaba a la primera:** sí

**Qué aprendí:**
El formato de guía (resultado al acabar · N pasos · prompts · decisiones ·
laboratorio · comprobarlo · tropiezos) es el mismo en las 4 sesiones y sirve de
esqueleto para las 5-8 cuando se publiquen.

### 2026-11-28 Sesión 1 · Proyecto, escena y bucle (pasos 2, 4 y 5)

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Los dos prompts del curso (sesión 1), pegados tal cual:
1. «Lee docs/diseno.md. Monta un proyecto Vite + TypeScript + Three.js con una
   escena mínima: suelo con rejilla, un cubo que gira con sombra y OrbitControls.
   Separa la escena (src/mundo/escena.ts) del bucle (src/nucleo/bucle.ts).»
2. «El bucle tiene que tener un paso fijo de 1/60 s para la lógica y otro para
   pintar. Explícame en un comentario por qué.»
(Y mis órdenes: «realiza el paso 2/4/5… documenta… ordena carpetas».)

**Qué corregí del plan:**
- Paso 2: NO usé `npm create vite` (borraría o chocaría con `docs/`, `AGENTS.md`
  y `CLAUDE.md`); monté los ficheros a mano con el mismo resultado.
- `vite.config.ts` lleva `base: "./"` desde el principio (tropiezo de la sesión
  1 sobre publicar en subcarpeta).
- Añadí un tope de pasos por frame (`maxPasosPorFrame`) que el curso no
  menciona, para evitar la tormenta de pasos.

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno.

**Funcionaba a la primera:** sí — `npm run build` en verde: tsc estricto +
vite (11 módulos, 512 ms). Aviso de chunk >500 kB por three.js: se acepta
(normal en juegos 3D; si preocupa, se mira en la sesión 7).

**Qué aprendí:** separar escena y bucle desde el día uno hace que el bucle no
se entere de qué dibuja (el multijugador de las sesiones 5-6 lo agradecerá);
todos los números a `config.ts` desde el principio; comprobar `node -v` antes
de montar nada.

### 2026-11-28 Paso 3 · Instrucciones para el agente (`AGENTS.md` y `CLAUDE.md`)

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Orden mía: crear las instrucciones que leerá el agente al empezar cada
conversación — `AGENTS.md` con stack, estructura, órdenes, «lo que no se toca»,
normas y código limpio, y `CLAUDE.md` que solo lo importa—. **No conservo el
texto literal** de esa conversación, así que va la descripción. El curso no da
prompt para este paso (solo para los 4, 5 y 6). Fechas de los ficheros:
`CLAUDE.md` 18:02, `AGENTS.md` 22:32.

**Qué corregí del plan:**
- Sin incidencias documentadas. Lo que sí se puede verificar hoy: `CLAUDE.md`
  son 215 bytes que solo dicen «lee `AGENTS.md` y sigue sus reglas», así que no
  hay dos versiones que se puedan desincronizar.
- `AGENTS.md` lleva un bloque **«Estado real del código (verificado)»** con las
  órdenes que existen y las que **no** aún. Aprovechado el 2026-11-29: antes de
  prometer nada con el despliegue miré `package.json` en vez de dar por buena
  la lista del documento.

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno (no consta).

**Funcionaba a la primera:** sí, sin incidencias anotadas. Señal de que
funciona: el 2026-11-29, al revisar el código, ninguna de las órdenes que usé
estaba inventada.

**Qué aprendí:** las instrucciones para el agente se escriben **después** de
que el código exista, no al principio: el bloque «estado real» solo sirve si
alguien lo ha verificado fichero por fichero.

### 2026-11-28 Sesión 1 · Los ojos del agente (paso 6)

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Prompt referido de Edu (sesión 1): «Hazme una herramienta que abra el juego en
Chromium sin pantalla y guarde una captura, para que puedas ver lo que has
hecho.» (Más mi orden: «paso 6».)

**Qué corregí del plan:**
- Primero el algoritmo (4 pasos: instalar `puppeteer` → crear
  `herramientas/captura.mjs` → probarlo mirando la foto → documentar).
- El script arranca él solo `npm run dev` si no hay servidor y lo mata al
  terminar (`taskkill /T` en Windows), para que la orden suelta funcione.
- **La primera foto salió en blanco**: el HTML cargaba pero el JS no había
  llegado a correr. Le añadí diagnóstico (errores de JS, consola, respuestas
  ≥400 y espera explícita del lienzo `#app canvas`) y desde entonces la foto
  sale bien y el fallo se ve de un vistazo.
- El único 404 era el `/favicon.ico` → `<link rel="icon" href="data:,">`.
- Error mío corregido: el evento de Puppeteer es `response`, no `respuesta`
  (en `.mjs` no hay tipos que lo delaten).

**Diffs que rechacé o deshice (/undo) y por qué:**
Ninguno. Sí silencié la salida de `taskkill`: se quejaba de procesos ya muertos
y ensuciaba la terminal.

**Funcionaba a la primera:** no — la primera captura salió en blanco
(2026-11-28). Probable causa: se fotografió antes de que Vite terminara de
pre-empaquetar `three` en la primera carga; la solución fue esperar al lienzo
en vez de dormir un rato. Verificado después: capturas seguidas a 3 s y a 6 s
con el cubo, la rejilla, la sombra y el HUD de fps (12-15 fps por SwiftShader).

**Qué aprendí:** dormir N segundos no garantiza que la página haya terminado:
hay que esperar a un **elemento concreto** (`#app canvas`); una herramienta de
captura vale si además dice **por qué** falló (consola, JS, recursos caídos);
y en `.mjs` no hay TypeScript, así que conviene comprobar los nombres de la API.

### 2026-11-29 Revisión de código de la sesión 1

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):** Prompt del revisor («You are a code
reviewer…») más mi orden: revisar el código del proyecto entero. Como el repo
**no está inicializado en git**, no hubo diff: se revisó todo el árbol. El
usuario pidió solo revisar —no corregir—, así que se entregó un informe y **no
se tocó ningún fichero de código**.

**Qué corregí del plan:** Nada que corregir, porque no se cambió nada. Los 5
hallazgos entregados, por severidad:

1. **Media —** `pararServidor()` (`herramientas/captura.mjs:107`): en POSIX
   `process.kill(pid)` lanza `ESRCH` si el proceso ya ha muerto solo; en
   Windows no. El aviso depende del sistema operativo.
2. **Media —** `servidorListo()` acepta **cualquier** servidor que escuche en el
   5173: si ya había algo arrancado, la captura fotografía eso y no el juego.
3. **Media —** el frustum de la sombra no cubre el suelo entero: mira ±20 y el
   escenario llega a ±28 en X y ±22,8 en Z (`src/mundo/escena.ts:52-58`), así
   que las esquinas quedan sin sombra.
4. **Baja —** `@types/three` está en `dependencies` y no en `devDependencies`.
5. **Baja —** cámara y sol con números sueltos en `escena.ts` en vez de vivir
   en `src/config.ts` (norma de `AGENTS.md`: los números van a config).

También quedaron anotados como «no es un bug» el aviso de chunk >500 kB (es
three.js) y el hecho de que no hay git todavía.

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno: la entrega fue un
informe.

**Funcionaba a la primera:** sí. `npm run build` y `npx tsc --noEmit` en verde
antes de revisar, así que los hallazgos son de lectura, no de compilación.

**Qué aprendí:** revisar sin git obliga a mirar **fechas y contenidos** para
reconstruir el orden de trabajo; y un informe de revisión solo vale si distingue
lo que **hay que arreglar** de lo que es **estilo**, o se acaba tocando código
que no tocaba.

### 2026-11-29 Paso 7 · Publicar en el servidor del centro

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Prompt referido de Edu (paso 7 de la sesión 1, que en `docs/check/sesion-01.md`
no tiene prompt propio, solo los pasos 4, 5 y 6): «Con `npm run desplegar`, el
juego está en el servidor del centro desde la sesión 1, aunque solo sea un
cubo.» (Más mi orden: «paso 7».) El texto salió de la portada del proyecto en
aulaenlanube.com, no de la guía de la sesión.

**Qué corregí del plan:**
- Antes de escribir nada, buscar **dónde** se publica: en la portada del curso
  está la URL `https://titan/juegos/chispa/`. TITAN es el servidor interno del
  centro y solo se ve con cable y dentro del instituto. Sin eso, el script
  habría sido una suposición.
- Tres preguntas antes de tocar nada (método de subida / ruta real / alcance):
  SSH con clave ya puesta, ruta desconocida y «solo se sube con cable en el
  instituto». Eso quedó escrito en la cabecera del script y en los mensajes de
  error, no solo en la conversación.
- Tres defectos visibles en la primera prueba del modo lista:
  1. aviso `DEP0190` de Node por pasar `args` junto a `shell: true` → la orden
     fija `npm run build` ahora se pasa como texto;
  2. `formatearBytes` dividía dos veces: el JS de 558 kB salía «0,5 kB»;
  3. el destino se enseñaba como `titan:/` cuando la ruta aún no estaba →
     ahora `titan:<ruta pendiente>`.
- Correcciones al releer el fichero: se me quedó una función a medio hacer
  (`entradasDeSalida`, que devolvía `null`) y la borré antes de darlo por bueno;
  a `ssh` le había puesto un `timeout` de proceso que habría matado la
  ejecución si la clave pidiera passphrase, y pasó a `ConnectTimeout` (espera a
  la red, no a mí); la detección del certificado del centro mira el código Y el
  texto, porque los códigos reales de Node (`UNABLE_TO_VERIFY_LEAF_SIGNATURE`)
  no siempre contienen «certificate».
- Dejé `RUTA_REMOTA` vacía y marcada con «▼▼ RELLENAR ▼▼» en la línea 39: es lo
  único que no puedo saber yo. El script se para con código de salida 1 y dice
  qué poner y cómo descubrirla (`ssh titan 'ls /var/www'`).

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno.

**Funcionaba a la primera:** a medias. `npm run desplegar -- --lista` compila y
lista los 3 ficheros (546,7 kB) sin tocar el servidor, pero con los tres
defectos de arriba, visibles en la salida. La subida real NO se ha probado:
`titan` no resuelve fuera de la red del centro. Verificado: `node --check`
limpio, `npm run build` en verde y código de salida 1 con mensaje claro cuando
falta la ruta.

**Qué aprendí:** buscar primero en la web del curso dónde acaba el juego (la
URL estaba en la portada del proyecto, no en la sesión); las credenciales nunca
van al script — `ssh`/`scp` con la clave que ya haya puesta —; un script de
despliegue se prueba también por su **camino de error**, porque el camino bueno
solo funciona en el instituto; y antes de dar por bueno un fichero, releerlo
entero: las tres primeras lecturas no vieron ni la función a medio hacer ni el
timeout.

### 2026-11-30 Sesión 2 · El mundo: azotea, texturas, cielo y luz

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Los cuatro prompts del curso (sesión 2), tal como quedan en
`docs/check/sesion-02.md` § «Prompts de la sesión (copiar y pegar)»:

1. «Escribe un guion de Blender (bpy + bmesh) que genere la azotea de
   docs/diseno.md y la exporte a GLB. Las medidas, en constantes arriba.
   Cada objeto que choque lleva la propiedad colision = 1; los puntos
   especiales son vacíos con tipo.»
2. «Carga el GLB. No busques los objetos por nombre: usa userData.»
3. «El suelo se ve plano. Genera con canvas una textura de losas de 2 m con su
   mapa de normales y de rugosidad, y aplícala a los materiales suelo y losa.»
4. «Añade cielo, niebla y nubes instanciadas. Enséñame las llamadas de dibujo
   y los triángulos en el panel.»

Más mis órdenes de sesión (no conservadas literalmente): ejecutar los pasos 1-7
de la guía, documentar tropiezos y decisiones, y etiquetar al final.
*Nota: la conversación de la sesión 2 no se conservó; esta entrada se
reconstruyó el 2026-12-02 a partir de `docs/check/sesion-02.md`, los
ADR-0004/0005 y el commit `098f1b7`.*

**Qué corregí del plan:**
- Tropiezo (documentado en la guía): los colores de Blender son **lineales** →
  un `#8a93a3` escrito tal cual salía lavado; el guion lo convierte con
  `hex_a_rgb` (sRGB → lineal).
- Tropiezo: una malla hecha por guion **no tiene UVs** y sin ellas la textura
  no sabe dónde ir → el guion las calcula por proyección de cubo (1 UV = 4 m).
- Tropiezo: Blender es **Z arriba** y el exportador convierte coordenadas, pero
  no los ángulos guardados como propiedad → `azotea.ts` pasa grados Z a
  radianes Y a mano (apariciones).
- Tropiezo: **las sombras no se veían** → la luz de relleno (0.6) las tapaba
  (ahora 0.3, sol 2.3); además, el sol casi alineado con la cámara escondía
  las sombras detrás de los objetos → sol de lado (`config.solPosicion`).
- Presupuesto del curso (185 llamadas / 12 000 triángulos): salió **134
  llamadas y 10 056 triángulos**, dentro de presupuesto.
- Prueba de reproducibilidad pedida en la guía: `ALTO_TORRE` 8 → 10 → 8 m; el
  techo, el muelle y `ascensor.altura` se recolocan solos.

**Diffs que rechacé o deshice (/undo) y por qué:** No consta (la conversación
de la sesión 2 no se conservó).

**Funcionaba a la primera:** no — los tropiezos de arriba, todos anotados en
`docs/check/sesion-02.md` § «Tropiezos conocidos».

**Qué aprendí:** las medidas y los tropiezos del exportador (color lineal,
UVs, ejes) viven en el guion de Blender, no en el código del juego; un convenio
por propiedades (`userData`) sobrevive a duplicar y renombrar objetos mientras
que un nombre no (ADR-0005); y el sol se pone de lado, nunca alineado con la
cámara.

### 2026-12-02 Revisión de código de la sesión 2 y actualización de la documentación

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Prompt del revisor («You are a code reviewer…») sobre los cambios sin
confirmar: el árbol estaba limpio, así que se revisó el único commit local sin
publicar, `098f1b7` (sesión 2). Después, orden: «ACTUALIZA el agents.md,
prompts y adr si se justifica, porque no sé si en la otra sesión se actualizó».

**Qué corregí del plan:**
El informe no tocó código; 4 hallazgos, por severidad:

1. **Media —** `herramientas/blender/azotea.py` (`material()`):
   `nodes["Principled BSDF"]` lanza `KeyError` en Blender con interfaz en
   español (los nodos por defecto se traducen): hay que buscarlo por
   `node.type == "BSDF_PRINCIPLED"`. Solo funciona en Blender en inglés.
2. **Baja —** `_isla()`: `borde_isla = Y_ISLA - RADIO_ISLA` usa el circunradio
   en vez del apotema → hueco real de 0,163 m entre el puente y la isla.
   Verificado midiendo el binario (`POSITION` del GLB: puente hasta −18,141,
   isla desde −18,304), no solo calculando sobre el guion.
3. **Baja —** `src/mundo/escena.ts`: números mágicos nuevos (`normalBias`
   0.02, cámara en `20,14,26`) fuera de `config.ts`, aunque el mismo commit sí
   movió `solPosicion` y `sombraLado`.
4. **Baja —** `AGENTS.md`, `docs/prompts/prompts.md` y `docs/adr/adr.md` no se
   habían tocado desde la sesión 1: «estado real» desactualizado, prompts de la
   sesión 2 sin registrar y la nota de ADRs pendientes sin incluir 0004/0005.

Tras el informe, la orden de actualizar la documentación → esta entrada, el
bloque «estado real» de `AGENTS.md`, la nota al pie de `adr.md`, los pendientes
de este fichero y el vocabulario de `tipo` en el ADR-0005 (y el Contexto del
0004): se añade `antena`, que el guion ya escribía y el propio ADR exigía en su
verificación.

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno.

**Funcionaba a la primera:** sí — `npx tsc --noEmit` y `npm run build` en
verde antes de revisar; los hallazgos son de lectura y de medición, no de
compilación.

**Qué aprendí:** un hallazgo sobre un GLB se confirma leyendo el binario
(accesores `POSITION`), no solo el guion que lo genera; la localización de
Blender rompe lookups por nombre de nodo que funcionan en inglés; y «revisar
que la documentación esté al día» es un hallazgo como cualquier otro: checks y
commits pueden estar al día mientras el registro de prompts y el «estado real»
se quedan atrás.

### 2026-12-02 Ampliación del escenario: escala ×1,5, dos plantas y agua

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Orden mía a petición propia, para que la azotea no quedara pequeña:
«sube todo el escenario a ×1,5», «que el edificio tenga sus **dos plantas**
con muros, forjados y ventanas» y «añade el **agua de la inundación**». Los
ficheros de esa ampliación son `herramientas/blender/azotea.py`,
`src/config.ts`, `src/mundo/escena.ts` y `capturas/captura.png`.
*Nota: no se conserva el texto literal; esta entrada se reconstruyó el
2026-12-03 a partir de los cambios sin confirmar y de la nota de
`AGENTS.md` sobre el commit `b190d72`.*

**Qué corregí del plan:**
- `ESCALA = 1.5` se aplica a **todas** las medidas lineales (los ángulos y
  contadores no), así que cambiar una sola cifra recoloca el escenario entero.
- El edificio pasó a 2 plantas: muros, forjados y **48 ventanas** (24 por
  planta) en `herramientas/blender/azotea.py`.
- El agua es un plano azul transparente en `NIVEL_AGUA`; al principio cubría
  la planta baja entera (−4×ESCALA), que es lo que se arregla el 2026-12-03.
- Con la ampliación crecieron las sombras: `solPosicion`, `sombraLado`,
  `normalBias` y `camaraPosicion` pasan a `src/config.ts` (hallazgo 3 de la
  revisión del 2026-12-02: había números sueltos en `escena.ts`).
- Resultado: 73 mallas, 4 618 triángulos y 300 kB (antes 66 / 1 092 / 110).

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno.

**Funcionaba a la primera:** sí — `npm run build` en verde y captura sin
errores con el edificio de dos plantas y el agua.

**Qué aprendí:** si una medida puede cambiar otra vez, se escribe como
`n × ESCALA` y no como un número suelto; y toda la ampliación entró por el
guion de Blender, sin tocar el `.glb` a mano (ADR-0004).

### 2026-12-03 Ajustes del escenario a petición (agua, isla, obstáculos, antena y cámara)

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Varias órdenes mías seguidas, con el chat de por medio: repasar la web de la
sesión 02 contra `docs/check/sesion-02.md` y actualizar ADR, prompts y README
si se justificaba; y luego, sobre la captura, «**el agua debería ser más
baja**» (primero lo entendí mal y pregunté; era el *nivel* del agua, no otra
cosa), «**separa más la isla**», «**obstáculos en el puente y en la isla**»,
«**sube la antena y píntala de otro color**: las antenas suelen ser de metal
y a cierta altura se pintan de blanco y rojo para que se vea mejor» y
«**la cámara empieza muy alta**».

**Qué corregí del plan:**
- **Dos errores míos, encontrados volcando las cotas con Blender en vez de
  fiarme de la captura:**
  1. El pilar del puente lo anclé en el borde de la losa, pero `_cilindro_bm`
     construye hacia arriba → salía una barra de 13 m para el cielo. Ahora se
     ancla en `NIVEL_AGUA` y sube hasta el fondo de la losa.
  2. Al reescribir `_isla` me salté el `translate` de la losa: la isla quedaba
     2,25 m **más alta** que el puente y los obstáculos salían enterrados
     dentro.
- **Un fallo real del juego, no mío:** `lejos: 200` recortaba la cara de
  enfrente de la cúpula (radio 150 + 54 m de cámara = 204) y salía un
  **agujero negro en el cielo**. Detectado porque la mancha negra *no
  desaparecía con las sombras apagadas*, y confirmado con un rayo por el píxel
  en Blender: no tocaba nada → era cielo recortado. Subido a 300.
- Escenario (todo en `herramientas/blender/azotea.py`, medidas como constantes):
  - `NIVEL_AGUA` pasa a la base del edificio (`-(GRUESO_CUBIERTA + NUM_PLANTAS × ALTO_PLANTA)` = −14,25 m): se ven las dos plantas.
  - `Y_ISLA` 22 → 27; el puente ya no lleva cifra a mano, mide el hueco real
    por **apotema** (12,78 m) y se recalcula solo; nuevo pilar de soporte.
  - Obstáculos: valla de 1,2 m de borde a borde en el puente (por debajo del
    salto de ~1,5 m de `docs/diseno.md`) y, en la isla, un murete que deja
    ~2,1 m a cada lado más 3 cajas (una apilada).
  - Antena: mástil de 13,5 m a **bandas blancas y rojas** (`NUM_BANDAS = 8`,
    dos mallas, una por color) — es lo más alto del escenario (16,2 m frente a
    13,5 de la torre).
- Cámara (`src/config.ts` + `src/mundo/escena.ts`): Y de 21 a 14 (la vista era
  tan cenital que se perdían las plantas de abajo), mirada girada al norte
  para que la isla y el puente no se salieran por el borde, y sombra ampliada
  (`sombraLado` 45 → 52, `sombraLejos` 120 → 140) hasta la isla.
- Documentación: README reescrito, estas entradas de prompts, verificación del
  ADR-0004 con las cifras nuevas y `__pycache__/` al `.gitignore`.

**Diffs que rechacé o deshice (/undo) y por qué:**
Deshecha la prueba de capturar con las sombras apagadas
(`shadowMap.enabled = true` otra vez): era un experimento para localizar la
mancha negra, no un cambio del juego.

**Funcionaba a la primera:** no. Tres fallos seguidos (pilar hacia arriba,
isla alta, agujero en el cielo), los tres corregidos el mismo día.

**Qué aprendí:** una captura sola no basta para juzgar geometría: el volcado
de bounding boxes desde Blender dice de verdad dónde está cada pieza, y un rayo
por el píxel dudoso dice qué hay en esa posición; si una mancha **no se va con
las sombras apagadas**, el siguiente sospechoso es el plano lejano de la
cámara; y cuando un cambio obliga a mover la vista inicial, conviene mirar
**hacia dónde mira** la cámara, no solo a qué altura está.

### 2026-12-03 Revisión: pilares de la base grande y base de la isla

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
El usuario, mientras revisaba la captura: «ESTOY REVISANDO y a la isla le
faltan pilares o alguna base sino parece que este volando puede ser un
helipuerto. y los pilares de la base grande hay que integrarlos mas en la
estructura tiene huecos».

**Qué corregí del plan:**
- Primero el algoritmo (3 pasos: medir → cambiar el guion → verificar con el
  volcado de cajas), y medir antes de tocar nada: los 8 pilares estaban en el
  **centro de cada cara** del octógono, a 1,4 m de los muros → rendija de aire
  entre pilar y fachada, y encima tapaban la ventana del medio.
- Cambios, todos en `herramientas/blender/azotea.py`:
  - `FASE_PILARES = π/8` → los pilares pasan a las **esquinas** (22,5° + k·45°)
    y `RADIO_PILARES = RADIO_EDIFICIO + 0,5×ESCALA` los empotra 0,45 m dentro
    del vértice del muro: ya no hay hueco ni ventana tapada.
  - `HUNDIMIENTO_PILAR = 0,6×ESCALA`: se hunden por debajo del agua; acabando
    a ras de la cota su cara inferior quedaba coplana con el plano del agua.
  - Base de la isla: `GRUESO_ZOCALO_ISLA` + `RADIO_ZOCALO_ISLA` (un octógono
    estrecho bajo la losa, que le da cuerpo) y 4 pilares que bajan de él hasta
    el agua, **en una sola malla** (+2 llamadas de dibujo, no 4).
- **Error mío, detectado antes de exportar**: los pilares de la isla salían en
  el origen del escenario (olvidé `pilares.location = (0, Y_ISLA, 0)`); lo
  enseñó el volcado de cajas, no la captura.
- Verificado con una cámara baja (prueba deshecha después) que la isla apoya y
  que los pilares se empotran en las esquinas; luego captura final.

**Diffs que rechacé o deshice (/undo) y por qué:** la posición de cámara de
prueba `[-36, 1, -50]` (marcada `PRUEBA-BAJA`): solo servía para mirar el
zócalo; `camaraPosicion` volvió a `[-44, 14, -30]`.

**Funcionaba a la primera:** a medias — la geometría, sí; el olvido de colocar
la malla de los pilares, no.

**Qué aprendí:** «parece que vuela» casi siempre es un problema de **ángulo de
vista**: conviene hacer una captura baja además de la de costumbre; y el
volcado de bounding boxes detecta un objeto mal colocado (en el origen) antes
de gastar una exportación y una captura.

### 2026-12-03 Lote 3: puerta y rejillas de la torre, X de los muelles y depósito detallado

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Varias órdenes seguidas del usuario sobre la captura (no se conserva el texto
literal; esta entrada se reconstruyó el 2026-12-04 de los comentarios
«petición 2026-12-03» del guion): una **puerta de servicio** y **rejillas de
ventilación** en la torre («la cara este quedaba oculta detrás del edificio»,
así que la pieza se mudó a la **oeste**, con el ascensor), **X amarillas
delante de cada muelle** para que se distingan del suelo desde la cámara, y
el **depósito de agua** convertido en pieza de decorado: cuerpo acanalado,
escalera lateral, tapa levantada y placa con el nombre del centro.

**Qué corregí del plan:**
- Primero el algoritmo (constantes → funciones nuevas → materiales →
  reexportar y verificar), y todas las medidas como constantes nuevas
  (`ANCHO_PUERTA`, `NUM_LAMAS`, `TEXTO_DEPOSITO`…).
- Las **letras de la placa**: el exportador de GLB no saca curvas, así que
  `_texto_malla()` crea el objeto FONT y lo convierte en malla; con
  `resolution_u = 3` las letras pesan un tercio (con el tesselado por
  defecto el GLB se iba a 800 kB).
- Las tres **X de los muelles van en UNA sola malla** (`marcas_muelle`):
  suman una llamada de dibujo, no tres, y sin colisión el robot las pisa.
- El ventilador de la esquina suroeste se mudó dos veces: de `(-6,-10)` a
  `(-6,-4)` (se metía en el ascensor) y luego a `(-6,-5)` (montaba la
  esquina de la terraza oeste).
- El depósito pasó de 2 mallas a 5 (`base`, `cuerpo`, `agua`, `tapa`,
  `escalera`, `placa`, `letras`): cada pieza aparte, para que el panel de
  datos la cuente; todo sale de `X_DEPOSITO`/`Y_DEPOSITO`, así que mover
  una constante mueve la pieza entera.
- Resultado: **93 mallas, 9 074 triángulos, 534 kB** (antes 83 / 5 262 /
  342).

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno.

**Funcionaba a la primera:** sí — `npm run build` en verde y captura sin
errores. Sí hubo cruces de geometría heredados de esta tanda, que es lo que
se arregla el 2026-12-04.

**Qué aprendí:** cada material nuevo necesita su entrada en `_materiales()`
y el GLB binario no se toca a mano: hasta el texto pasa por el guion
(ADR-0004); y al añadir muebles conviene mirar **dónde quedan los que ya
estaban**, porque un ventilador o una caja pueden acabar dentro de una pieza
nueva sin que se vea en la primera captura.

### 2026-12-04 Arreglo de todos los cruces del escenario y documentación al día

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
«**SI AREGLALO TODO Y PASAMOS AL SIGUIENTE PASO**», respondiendo a mi
pregunta sobre si actualizar también `AGENTS.md` y `docs/prompts/prompts.md`
además del guion de Blender: repasar **todos** los cruces del escenario (los
nuevos del lote 3 y los previos), dejar build y captura en verde, actualizar
la documentación desfasada y arrancar la sesión 3.

**Qué corregí del plan:**
- Primero el algoritmo (4 pasos: medir cruces con Blender → clasificarlos →
  cambiar el guion → reexportar y re-verificar), y **clasificar antes de
  tocar**: de 20 flags, 8 eran cruces reales y 12 de diseño o falsos
  positivos de bbox (rejillas empotradas en el muro, hoja dentro del marco,
  letras sobre la placa, bandas de la antena, puerta sobre la plataforma).
- Cambios en `herramientas/blender/azotea.py`, todos medidos con volcado de
  bounding boxes:
  1. `caja_12` de la casilla `(-5,-7)` a `(-4,-6)`: salía del ascensor.
  2. Pila de `caja_05/06` de `(-4,-14)` a `(-3,-14)`: se clavaba en el
     `murete_3` (cruce previo).
  3. `ventilador_1` de `(-6,-4)` a `(-6,-5)`: montaba la esquina de
     `terraza_oeste` (cruce previo).
  4. `X_DEPOSITO` de `-7` a `-4,8` (×ESCALA): el depósito completo (base,
     cuerpo, escalón y placa) se comía la `rampa_oeste` (cruce previo); al
     avanzar chocó con `caja_10`, que se mudó de `(-6,9)` a `(-2,6)`.
- La **puerta sobre la plataforma del ascensor NO se tocó**: un barrido de
  rayos por la captura mostró la hoja encima y el ascensor justo debajo — se
  lee como puerta sobre la plataforma, que es el diseño; cualquier «arreglo»
  (hueco al ras o puerta flotando) lo dejaría peor.
- Verificación: `limpio.py` (volcado de intersecciones entre mallas) →
  **0 cruces reales**; `npm run build` en verde; captura sin errores con
  **188 llamadas y 26 020 triángulos** (presupuesto 200 / 300 000).
- Documentación: entrada nueva en este fichero (faltaba la del lote 3),
  bloque «estado real» de `AGENTS.md`, cifras de `README.md` y
  `docs/check/sesion-02.md`.

**Diffs que rechacé o deshice (/undo) y por qué:** Ninguno.

**Funcionaba a la primera:** a medias — los 4 arreglos funcionaron a la
primera, pero al mover el depósito apareció un cruce nuevo (`caja_10`) que
hubo que mover también.

**Qué aprendí:** un cruce se juzga **mirándolo**, no solo con la bbox: la
puerta sobre el ascensor era de diseño y las cajas de la franja marrón
también; para juzgarlo sirvió un barrido de rayos por zonas de la captura
(dice qué pieza ocupa cada píxel) cuando las lecturas de imagen me
devolvían recortes equivocados; mover una pieza grande exige **revisar a
quién estorbaba antes**, porque el cruce viejo se puede pagar con uno nuevo;
y la documentación desfasada se detecta con un `grep` de las cifras viejas
por todo el repo, no a ojo.

### 2026-12-05 Sesión 3 · El robot propio: guion de Blender y personaje

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Los dos primeros prompts de la sesión 3 (tal como quedan en
`docs/check/sesion-03.md` § «Prompts de la sesión»):
1. «Carga robot.glb y dime qué materiales y qué animaciones trae antes de
   escribir nada.» — aquí sustituido: el GLB aún no existía, así que primero
   se creó.
2. «Haz una clase Personaje que clone el modelo con su esqueleto, permita
   cambiar el color del material Main y pase de una animación a otra con un
   fundido.»
Además, un cuestionario mío ANTES de programar (6 preguntas con opciones)
sobre el modelo: eligió **diseñar nosotros el robot** («se diseña como me
gusta al menos el principal»), estilo **blanco Funko con ojos amarillos en
modo relax y guerrero rojo en combate**, color **por jugador con elección en
el multijugador**, **todos los clips**, y «solo el robot primero».

**Qué corregí del plan:**
- La guía usa RobotExpressive (CC0, 14 animaciones): lo descartamos y queda
  justificado en **ADR-0006** (aprendizaje + estilo propio; plan B: si las
  animaciones no dan la talla, RobotExpressive es un archivo de 5 minutos y
  `personaje.ts` no cambiaría).
- Antes de escribir los clips, verifiqué con un guion de prueba desechable
  **cómo rotan los huesos en Blender 4.5** (ejes de un hueso hacia abajo y
  otro hacia arriba): sin eso, los ciclos de andar y correr salían al revés.
- Leí el exportador de glTF de Blender (`io_scene_gltf2`) para confirmar que
  con `export_animation_mode="ACTIONS"` salen **todas** las acciones con
  nombre, incluso las que ya no están asignadas a la armadura.
- Peso rígido por pieza en vez de «peso por calor»: las piezas del robot se
  tocan entre sí y ese peso puede fallar.
- El aviso `Armature must be the parent of skinned mesh` del exportador es
  inofensivo aquí: el GLB se verificó leyendo su JSON (skin con 11
  articulaciones y los 5 clips con sus nombres y 33 canales cada uno).
- `SkeletonUtils.clone` tipa `Object3D`: cast a `Group` con comentario.
- Cámara de prueba acercada en `config.ts` para mirar la cara del robot, con
  las dos posiciones devueltas después.

**Diffs que rechacé o deshice (/undo) y por qué:**
Las dos posiciones de cámara de prueba en `config.ts` (para fotografiar al
robot de cerca): se devolvieron a `[-44, 14, -30]` / `[0, 1, -12]` tras las
capturas; el diff final no lleva pruebas.

**Funcionaba a la primera:** sí — `blender --background --python
herramientas/blender/robot.py` exportó a la primera (1 812 vértices,
3 520 triángulos, 11 grupos de hueso, 5 clips, 161 kB); `npx tsc --noEmit`
y `npm run build` en verde; y la captura salió con el robot de frente
—cara negra, ojos amarillos, pose Idle, sin T-pose y con los pies en el
suelo— sin un solo error de JS.

**Qué aprendí:** los ejes de rotación de un hueso se **verifican con un
guion de prueba** antes de escribir animaciones (un signo mal y el andar
sale patas arriba); un GLB se comprueba leyendo su JSON (nodos, skin,
animaciones), no solo mirando la captura; y para juzgar un modelo pequeño,
acerca la cámara en `config.ts`, captura y **devuélvela**.

### 2026-12-05 Sesión 3 · Repaso del robot: dedos, codos y sonrisa

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
«hay qu mejorar el robot , le altan dedos los pies son muy cuadrados ,
no tine codos y le falta una boca con una gran sonrisa ( para que se
confien los rivales) vamos que tu puedes»

**Qué corregí del plan:**
- Pies: eran una caja (`_caja_bm`) → helper nuevo `_contorno_estadio` +
  `_prisma_bm`: talón redondo y **tres dedos** con hueco entre ellos (el
  hueco se ve solo, sin materiales ni llamadas extra).
- Codos: sí existía la bola, pero con radio 0,075 = el mismo que el brazo
  → quedaba embebida y el brazo era un tubo. Ahora **0,09** (más ancha
  que los dos cilindros) y los antebrazos a **14°** en Idle/Walking
  (`_CODO_REPOSO`, fusionado con `**` para no repetir claves).
- Boca: helper nuevo `_tubo_bm` — un tubo que recorre una parábola
  **sobre la superficie de la cara** (si no, en las esquinas flota): la
  gran sonrisa amarilla, con el material emisivo de los ojos → siguen
  siendo 3 materiales y 3 llamadas de dibujo.

**Diffs que rechacé o deshice (/undo) y por qué:**
Tres posiciones de cámara de prueba en `config.ts` (cara, pies y lateral
del brazo): se devolvieron a `[-44, 14, -30]` / `[0, 1, -12]` tras las
capturas; el diff final no lleva pruebas.

**Funcionaba a la primera:** sí — el guion exportó sin errores a la
primera (2 236 vértices, 4 340 triángulos, 196 kB), `npm run build` en
verde y las tres capturas de cerca confirmaron sonrisa, dedos y codos.

**Qué aprendí:** cuando «no se ve» una pieza, el primer sospechoso es que
**sus medidas coinciden con las de al lado** (la bola del codo medía lo
mismo que el brazo); y un modelo se arregla entero desde el guion de
Blender —medidas, esqueleto y clips— reexportando, sin abrir el programa
ni tocar una línea de TypeScript.

### 2026-12-06 Sesión 3 · Entrada, movimiento y cámara en tercera persona

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Los dos prompts de la guía (tal cual están en `docs/check/sesion-03.md`):
«La entrada tiene que servir para teclado, ratón y mando, y devolver lo
mismo. Saltar y embestir son pulsaciones: solo valen en el paso en que se
pulsan.» y «Cámara en tercera persona con giro e inclinación; que WASD sea
relativo a la cámara. Todos los números, a src/config.ts.» Para el paso 4
se trabajó sobre lo que pide el check: aceleración, inercia, salto y
gravedad sobre un suelo imaginario.

**Qué corregí del plan:**
- El plan traía los OrbitControls de la sesión 2: se quitan (la cámara de
  tercera persona los sustituye) y con ellos `camaraPosicion` y
  `camaraMirada` de `config.ts`, que ya no los usaba nadie.
- Orden dentro de `logica`: entrada → cámara → control → clip → animación.
  La cámara gira PRIMERO porque el WASD se rige por su rumbo.
- El suelo imaginario no es «donde sale el robot»: es su propio número
  (`sueloY`), para que si alguien sube el punto de aparición el robot caiga
  hasta el suelo en vez de quedar flotando.
- `config.ts` es `as const`: en `camara.ts`, `yaw` y `pitch` necesitan
  `number` explícito o su tipo queda en el literal de partida y no acepta
  girar (error TS2322, el único del tanda).

**Diffs que rechacé o deshice (/undo) y por qué:**
Ninguno.

**Funcionaba a la primera:** sí, con una corrección de tipos (el TS2322
de arriba). `npx tsc --noEmit` y `npm run build` en verde; la primera
captura ya salió con la cámara detrás del robot (185 llamadas, 35 152
triángulos).

**Qué aprendí:** para probar controles sin pantalla no basta una foto:
hice un guion temporal de puppeteer que mantiene W, salta, frena y gira con
Q guardando fotos, y otro que compara dos PNG por diferencia media de
píxeles. Así se ve de verdad que el salto dura lo que dura y que antes y
después la escena vuelve al mismo sitio (0,04 / 255); a ojo, comparando
fotos de ejecuciones distintas, me lié pensando que la cámara había
cambiado de sitio.

### 2026-12-05 (ejecutado el 2026-12-06) Sesión 3 · 2.ª tanda del robot

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
«las manos siguen sin tener dedos se necesita para coger la chispa sino sera
antinautural luego la sonrisa esta como muy obligda ponle como una boca con
2 lavios o he visto algunos que la boca es un lcd o led que simulan la boca
deser mas natural, Ponle algun logo de Ya que informatica te puesto la imagen
en capturas , y puedes cambiar el color a un verde ecologico . y suaviza las
formas del robot sobre todo el cuerpo parece un bidon puesto ahi.»
*(Dos preguntas antes de tocar nada: el usuario eligió **logo Windows** —la
referencia `robot_c.jpg`— y **verde solo en acentos** —ojos y labios—.)*

**Qué corregí del plan:**
- Dedos: la mano era una caja lisa → palma + **4 dedos** + **pulgar** girado
  40°, prismas con `_contorno_estadio` (el mismo truco que los pies): el
  hueco dibuja los dedos sin materiales ni llamadas extra.
- Boca: eligió los **dos labios** (el LCD/LED cambiaría de expresión y eso
  pediría lógica por fotograma fuera del guion; con clips no se puede) →
  `_puntos_boca` devuelve la trayectoria de cada labio sobre la elipse de la
  cara (las constantes `CARA_CENTRO`/`CARA_SEMIEJES` pasan a ser de los dos);
  labio superior fino e inferior más grueso, con 0,008 de hueco. Tras el
  primer render el ancho pasó de 0,13 a **0,115**: más ancho, se salía de la
  cara negra y rozaba el ojo.
- Logo: el disco de pecho → **las cuatro ventanas de Windows** en azul
  `#0078d4` (4.º material; el presupuesto aguanta: 187 de 200 llamadas).
- Verde: `COLOR_OJO` amarillo → **`COLOR_ACENTO` verde ecológico `#3ddc84`**
  en ojos y labios; el cuerpo sigue blanco (lo tiñe el juego por jugador).
- Bidón: `_cilindro_bm` → helper nuevo **`_revolucion_bm`** con perfil de
  radio variable: caderas, cintura, pecho y cantos redondeados. De paso se
  quitó `_caja_bm`, que quedó sin uso tras el cambio de manos.

**Diffs que rechacé o deshice (/undo) y por qué:**
Ninguno. Sí un ajuste tras mirar el render (el ancho de la boca).

**Funcionaba a la primera:** sí, con el ajuste del ancho de boca.

**Qué aprendí:** para juzgar detalles de un centímetro (labios, dedos) la
captura del juego no basta —el robot ocupa 60 px—: hice un guion temporal de
Blender que ejecuta `robot.py` y luego renderiza tres tomas de cerca (cara,
cuerpo y mano) con Cycles: misma fuente de verdad que el GLB, sin montar el
juego.

### 2026-12-07 Sesión 3 · Revisión de código: arreglos, andar/correr, zoom y manos redondeadas

**Herramienta:** OpenCode · MiMo-V2.6-Flash Free

**Prompt del plan (agente Build):**
Revisión de código de la sesión 3 (5 hallazgos) y, tras elegir el usuario,
arreglar ya los tres primeros —la cámara sin `lookAt` en el primer
fotograma, la tecla perdida tras un alt-tab y `desktop.ini`/imágenes
sueltas sin ignorar— más tres peticiones nuevas: **F para correr** (W anda
siempre; Mayúsculas sigue siendo embestida), **zoom con la rueda del
ratón** y **manos «más redondeadas y funcionales: debe llevar la
chispa»**. Los dos hallazgos latentes (acople aire-clip Jump y spawn por
`azotea.apariciones`) quedan anotados en el check para la sesión 4.

**Qué corregí del plan:**
- Cámara: `camara.lookAt(mirada)` al crearla — sin él, el primer frame se
  pintaba con la rotación por defecto de three (hacia −Z), torcido.
- Entrada: `teclas.add` se movió ANTES del chequeo de `repeat` — si se
  cambia de ventana con una tecla pulsada, al volver el navegador la
  entrega como `repeat` y la tecla quedaba muerta hasta soltarla.
- `.gitignore`: `desktop.ini` e imágenes sueltas en `capturas/` (el
  `captura.png` que se sube sigue subido).
- Andar/correr: campo nuevo `correr` en `Entrada` —tecla **F** mantenida;
  en mando, stick a tope con `controlUmbralCorrer`—; `control.ts` ya no
  decide por el empuje: anda siempre y corre solo cuando se pide.
  Mayúsculas no cambia (ADR-017 y la tabla de `diseno.md` intactas); se
  descartó Ctrl porque Ctrl+W cerraría la pestaña.
- Zoom: campo `zoom` en `Entrada` (rueda acumulada por paso, tope de ±3
  muescas) y `distancia` variable en `camara.ts` con los números nuevos
  `camaraZoomPaso/Mín/Máx` (0,8 / 2,5 / 12 m) en `config.ts`.
- Manos: en `robot.py`, palma y dedos de canto → **elipsoides**
  (`_esfera_bm`) con `MANO_AGARRE_GRADOS = 35`: dedos y pulgar girados
  hacia la palma en agarre suave que sujeta la chispa (a 25° no la
  envolvían). Mismas 6 piezas por mano → mismas llamadas de dibujo.

**Diffs que rechacé o deshice (/undo) y por qué:**
Ninguno. Sí un ajuste tras mirar el render: el ángulo de agarre, de 25° a
35°.

**Funcionaba a la primera:** sí — `npx tsc --noEmit` y `npm run build`
en verde, `npm run captura` sin errores (187 llamadas, 40 696
triángulos) y el GLB regenerado a la primera (3 650 vértices, 7 112
triángulos, 274 kB). Los controles nuevos, con fotos sin pantalla: W
anda, F+W corre ~3× más lejos y la rueda acerca/aleja hasta el límite.

**Qué aprendí:** a 1 fps (SwiftShader) el bucle con tope simula ~0,08 s
por segundo real, así que una prueba de teclas de 1 s no se ve en las
fotos —hay que sostenerlas ~15 s—; y para juzgar si una mano «sujeta»
algo hay que renderizar con el objeto de prueba dentro del agarre, la
mano sola no dice nada.

**Segunda petición del mismo día — «los dedos no se han quedado
naturales y están muy cuadrados» (rediseño de dedos):**

- Diagnóstico con renders nuevos (mejor encuadre): los dedos eran
  elipsoides idénticos —todos igual de largos, rectos, sin adelgazar,
  puntas romas y con solo 4 mm de hueco—, así que de piezas separadas
  se leían como una fila de paletas; además curvaban hacia +Y, el
  DORSO, y de espaldas se veían de canto.
- Arreglo en `robot.py`: helper nuevo `_dedo_bm(largo, radio)` —una
  revolución con `_revolucion_bm` cuyo perfil se **adelgaza** desde el
  nudillo hasta la punta redonda—. Cada dedo con su longitud y grosor
  (índice 0,125 · medio 0,135 · anular 0,130 · meñique 0,110; radios
  0,014–0,016), abanico leve (−2° / 0° / +4° / +7° con el signo del
  lado: el índice va SIEMPRE junto al pulgar) y rotación sobre su BASE
  (X = 180 − `MANO_AGARRE_GRADOS` = −145°) para que cuelga del nudillo
  y no quede flotando. El pulgar es `_dedo_bm(0,105, 0,019)` con
  `PULGAR_AGARRE_GRADOS` y 18° de abanico. Sigue siendo 1 pieza por
  dedo y el mismo material: 6 por mano, mismas llamadas de dibujo.
- Orientación de la mano (2.ª corrección del mismo día, más abajo): la
  palma mira a **+Y**, hacia donde camina el robot.
- Verificado: renders de palma, dorso, lateral y 3/4 con la chispa de
  prueba en el agarre, más el robot entero; GLB regenerado (4 090
  vértices, 7 992 triángulos, 316 kB) y `npm run captura` en verde
  (**187 llamadas y 42 456 triángulos**; presupuesto 200 / 300 000).
  No se tocó TypeScript.

**Tercera petición del mismo día — «las manos al revés, los dedos
gordos van hacia dentro no hacia fuera» (orientación de la mano):**

- Diagnóstico **por datos, no por renders**: malla deformada con el clip
  Idle en el fotograma 0 → la cara va de Y +0,140 a +0,340 y el logo de
  +0,137 a +0,151, o sea que **la cara mira a +Y**, mientras que la
  cámara del juego va en −Y (detrás). Con la palma en −Y los pulgares
  apuntaban hacia el cuerpo y, de espaldas, se veían las palmas.
- Arreglo en `robot.py` (mismo material, mismas 6 piezas por mano →
  mismas llamadas):
  1. Dedos: rotación sobre la base con `MANO_AGARRE_GRADOS − 180`
     (−145°) → se curvan hacia **+Y**, la palma y la dirección de la
     marcha.
  2. Pulgar: el giro en Y pasa de `signo * 18` a **`-signo * 18`** —con
     el signo directo la punta entraba hacia el cuerpo (−X en la mano
     derecha); con el negado sale hacia **fuera** (+X), en el borde
     exterior de la palma.
  3. Comentarios de `robot.py` actualizados con el porqué («las manos
     al revés» cita la petición del 2026-12-07).
- Verificado con **renders de referencia** —lateral de la mano derecha
  (los dedos curvan hacia delante), frontal (se ve la palma) y detrás
  (se ve el dorso)—, más cenital sobre la mano; `npx tsc --noEmit` y
  `npm run build` en verde; GLB regenerado (4 090 vértices, 7 992
  triángulos, 316 kB) y `npm run captura` en verde (**187 llamadas y
  42 456 triángulos**; presupuesto 200 / 300 000). No se tocó
  TypeScript.

<!-- Los prompts se van añadiendo a partir de aquí, en orden cronológico. -->

## Pendientes de registrar

Primeros prompts previstos (los de la sesión 1, listos para copiar desde
`docs/check/sesion-01.md`):

1. ~~**La escena** — montar Vite + TS + Three.js con suelo, cubo y OrbitControls.~~ ✅ registrado (2026-11-28)
2. ~~**El bucle** — paso fijo de 1/60 s y dibujo aparte.~~ ✅ registrado (2026-11-28)
3. ~~**Los ojos del agente** — `herramientas/captura.mjs` sin pantalla.~~ ✅ registrado (2026-11-28)

Y los de las guías de sesión:

4. ~~**El guion de Blender** — `azotea.py` → `azotea.glb` (sesión 2).~~ ✅ registrado (2026-12-02)
5. ~~**La carga del GLB** por `userData` (sesión 2).~~ ✅ registrado (2026-12-02)
6. ~~**La textura en canvas** y **el cielo** (sesión 2).~~ ✅ registrado (2026-12-02)
7. ~~**Mirar antes de escribir** (`robot.glb`) y **Personaje** (sesión 3).~~ ✅ registrado (2026-12-05)
8. ~~**Entrada** y **Cámara** (sesión 3).~~ ✅ registrado (2026-12-06)
9. **Rapier**, **las reglas puras**, **los rivales**, **simular 60 s** (sesión 4).
