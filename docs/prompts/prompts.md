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
7. **Mirar antes de escribir** (`robot.glb`), **Personaje**, **Entrada**, **Cámara** (sesión 3).
8. **Rapier**, **las reglas puras**, **los rivales**, **simular 60 s** (sesión 4).
