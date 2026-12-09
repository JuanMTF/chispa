# AGENTS.md

Proyecto **Chispa**: juego 3D multijugador en el navegador (Proyecto 3 del curso
«Programación con IA»). Repo pequeño, sin servidor propio. Esto es lo que no se
deduce solo de leer los nombres de ficheros.

# Chispa · juego 3D multijugador (Vite + TypeScript + Three.js)

## El stack

- **Vite** sirve y compila. **TypeScript** estricto: avisa cuando el agente se
  inventa una función que no existe. **Three.js** dibuja (lo más documentado
  que hay). **Rapier** da las físicas (sesión 4). **Vitest** corre las pruebas
  sin navegador. **Blender por guion** genera el escenario.
- Sin motor de juego ni framework (React, Babylon...): no introducir ninguno.
- El motor del juego corre a **paso fijo de 1/60 s** para la lógica y dibujo
  aparte (`src/nucleo/bucle.ts`): no multiplicarlo todo por el `dt` del frame.

## Cómo se organiza

Qué va en cada carpeta del código:

- `docs/` — documentación, **no es código**: `diseno.md` (el diseño), `adr/`
  (decisiones), `prompts/` (registro de prompts), `check/` (guías de sesión).
- `public/modelos/` — ficheros `.glb` (azotea, robot). Son binarios generados.
- `herramientas/blender/azotea.py` — guion que construye y exporta la azotea.
- `herramientas/captura.mjs` — abre el juego sin pantalla y guarda una captura.
- `src/main.ts` — punto de entrada: monta la escena, define lógica y dibujo,
  arranca el bucle y publica los fps.
- `src/estilos/` — CSS de la página (lienzo a pantalla completa, HUD de fps).
- `src/mundo/` — escena: `escena.ts`, `azotea.ts`, `texturas.ts`, `cielo.ts`,
  `camara.ts`, `objetos.ts` (chispa, turbos).
- `src/nucleo/` — `bucle.ts` (paso fijo) y `entrada.ts` (teclado/ratón/mando →
  la misma estructura `Entrada`).
- `src/reglas/partida.ts` — las reglas como **lógica pura**: sin three, sin DOM,
  sin red. Recibe estado + dt, devuelve las jugadas ocurridas.
- `src/jugador/` — `control.ts` (motor del robot) y `personaje.ts` (clon, color,
  fundido de animaciones).
- `src/bots/cerebro.ts` — rivales: miran la partida y devuelven una **intención**
  (la misma que el teclado) y usan el mismo motor que el jugador.
- `src/fisica/mundo.ts` — mundo Rapier: escenario trimesh, ascensor cinemático,
  robot como cápsula.
- `src/ui/hud.ts` — marcador (HTML encima del lienzo).
- `src/partida.ts` — junta todo en un paso fijo con un orden claro.
- `src/config.ts` — **todos los números** del juego (velocidad, salto, vidas,
  inmunidad...): para ajustar el juego se cambia un número aquí, no se busca
  por el código.
- `pruebas/` — pruebas con Vitest (reglas de `src/reglas/`), sin navegador.
- `capturas/` — imágenes que genera `herramientas/captura.mjs`.

## Las órdenes

En la carpeta del juego (esta):

- `npm run dev` — arrancar el juego en local.
- `npm run pruebas` — correr las pruebas de las reglas con Vitest.
- `npm run captura` (o `node herramientas/captura.mjs`) — deja
  `capturas/captura.png` sin pantalla; acepta segundos: `npm run captura -- 6`.
- `npm run desplegar` — publicar en el servidor del centro.
- `blender --background --python herramientas/blender/azotea.py` — regenera
  `public/modelos/azotea.glb` (solo si tocas el guion).

> ⚠️ **Sí existen ya**: `npm run dev`, `npm run build`, `npm run preview`,
> `npm run captura` (= `node herramientas/captura.mjs`), `npm run desplegar`
> (= `node herramientas/desplegar.mjs`) y la orden de Blender
> (`blender --background --python herramientas/blender/azotea.py`, que está
> fuera de `package.json`).
> **Aún NO**: `npm run pruebas` (llega en la sesión 4, con las reglas).
> No inventes órdenes que no estén en `package.json`.

## Lo que no se toca

Prohibido modificar sin que el usuario lo pida expresamente:

- **`docs/diseno.md`, `docs/adr/`, `docs/prompts/`, `docs/check/`** — son la
  documentación y las decisiones del alumno; solo se tocan si lo pide.
- **`public/modelos/*.glb`** — binarios: `robot.glb` jamás se edita a mano;
  `azotea.glb` solo se regenera ejecutando el guion de Blender.
- **`.env`, claves, tokens** — nunca se escriben en ningún fichero ni se pegan
  en el chat.
- **Los scripts de sesión del curso** (`herramientas/`) — solo se cambian si lo
  pide el usuario.

## Normas

- Mensajes, comentarios y docs **en español**; código claro antes que listo.
- **Antes de cambiar un fichero**, explica en 2-3 líneas qué vas a hacer.
- **No hagas `git push` ni commits** (salvo que el responsable lo pida
  expresamente en el momento): por defecto los hace él después de verificar el
  código. El repo **ya está inicializado** (2026-11-29); los tags de sesión
  también los pone él.
- **No toques `docs/diseno.md` ni `docs/adr/` sin pedírselo**: el diseño es del
  usuario; si algo choca con él, pregúntalo antes de escribir.

## Código limpio (obligatorio)

1. **Primero el algoritmo, después el código**: antes de escribir, enumera en
   2-5 pasos qué vas a hacer (ficheros, funciones, orden). Si es un cambio
   grande, espera el visto bueno.
2. **Cero duplicados**: si una función o bloque se repite en **más de 2
   sitios**, sácalo a una librería/módulo propio e impórtalo. Revisa el código
   que acaban de escribir antes de darlo por bueno.
3. **Profesional y limpio**: nombres claros, sin `any` de TypeScript, sin
   funciones gigantes, un responsabilidad por fichero según la estructura de
   arriba.
4. **Comentarios**: cada función no trivial lleva un comentario que diga **qué
   hace y por qué** (en español). Los números mágicos van a `src/config.ts`.

## Estado real del código (verificado)

1. **Proyecto montado el 2026-11-28** (paso 2): `package.json` (scripts `dev`,
   `build`, `preview`), `tsconfig.json` estricto, `vite.config.ts` con
   `base: "./"`, `index.html`, `.gitignore`. Dependencias: `three` +
   `@types/three`, `vite`, `typescript`.
2. **Pasos 4 y 5 hechos el 2026-11-28**: `src/config.ts` (todos los números),
   `src/mundo/escena.ts` (renderer, cámara, relleno, sol con sombras, rejilla,
   cubo, OrbitControls), `src/nucleo/bucle.ts` (paso fijo 1/60 s con tope y
   dibujo aparte), `src/main.ts` (orquestador), `src/estilos/pagina.css` y
   `src/vite-env.d.ts`.
3. **Paso 6 hecho el 2026-11-28**: `herramientas/captura.mjs` — puppeteer con
   Chromium headless (`--use-angle=swiftshader`), espera al lienzo `#app canvas`,
   diagnostica errores de JS/consola/recursos y arranca o mata el servidor si
   hace falta. Verificado mirando `capturas/captura.png` (cubo + rejilla + sombra
   + HUD). Atajo: `npm run captura [segundos]`. Dependencia nueva: `puppeteer`.
4. **Verificado:** `npm run build` en verde (tsc estricto + vite; aviso de
   chunk >500 kB: es three.js, se acepta) y `npx tsc --noEmit` sin errores.
5. **Paso 7 hecho el 2026-11-29**: `herramientas/desplegar.mjs` + la entrada
   `desplegar` en `package.json` — compila, sube `dist/` por `scp` y comprueba
   la URL pública. **Credenciales fuera del repo**: solo invoca `ssh`/`scp`,
   que usan la clave ya puesta. Modo de prueba: `npm run desplegar -- --lista`
   (compila y lista sin tocar el servidor).
   ⚠️ **Pendiente:** la constante `RUTA_REMOTA` está vacía (marcada
   «▼▼ RELLENAR ▼▼») y **la subida solo funciona con cable, dentro del
   instituto**: TITAN no resuelve fuera de la red del centro, y el script lo
   detecta antes de subir nada.
6. **Sesión 2 hecha el 2026-11-30** (commit `098f1b7`, tag `sesion-02`):
   `herramientas/blender/azotea.py` construye el escenario y exporta
   `public/modelos/azotea.glb` (**93 mallas, 9 074 triángulos, 534 044
   bytes** a 2026-12-04:
   la ampliación del 2026-12-02, a petición del usuario —`ESCALA = 1.5` en
   todas las medidas, las **2 plantas del edificio** con muros, forjados y
   48 ventanas, y el **plano de agua** de la inundación en `NIVEL_AGUA`— y
   los ajustes del 2026-12-03 —agua a ras de la base del edificio, isla más
   separada con su puente, zócalo y 4 pilares, obstáculos en puente e isla,
   antena a bandas blancas y rojas, y los 8 pilares de la base grande
   **empotrados en las esquinas** del edificio—);
   `src/mundo/azotea.ts` carga el GLB leyendo `userData` (ADR-0005) y devuelve
   las marcas; `src/mundo/texturas.ts` (losas en canvas: color, normales,
   rugosidad); `src/mundo/cielo.ts` (cúpula, niebla, 48 nubes instanciadas,
   entorno PMREM); luz, cámara y sombra ajustados en `src/config.ts`; HUD con
   panel de datos; `CREDITOS.md`; ADR-0004 y ADR-0005.
   Verificado el 2026-12-02: `npm run build` (tsc incluido) en verde y
   captura sin errores. Arreglados en esa misma revisión los tres pendientes
   que había: el nodo de material se busca por `node.type` (antes reventaba
   con Blender en español), el puente mide por apotema (hueco de 16 cm
   cerrado) y `camaraPosicion`, `normalBias` y `sombraLejos` viven ahora en
   `config.ts` en vez de sueltos en `escena.ts`.
   Verificado el 2026-12-03: `npm run build` (tsc incluido) en verde y
   captura de **168 llamadas y 18 396 triángulos** (presupuesto 200 / 300
   000). En esa revisión se bajó la cámara (Y 21 → 14), se giró al norte la
   mirada para que se vean isla y puente, y se subió `lejos` de 200 a 300:
   con 200 la cara de enfrente de la cúpula (radio 150 + 54 m de cámara) se
   recortaba y salía **un agujero negro en el cielo**.
   Verificado el 2026-12-04: **lote 3** (petición del 2026-12-03) —puerta de
   servicio y rejillas en la cara oeste con el ascensor, X amarillas
   delante de los muelles y depósito acanalado con escalera, tapa levantada
   y placa— más el **repaso de cruces** pedido con «arreglalo todo» (5
   piezas mudadas en el guion: 2 cajas, 1 ventilador, la caja que estorbaba
   al depósito y `X_DEPOSITO` −7 → −4,8). `npm run build` en verde, captura
   sin errores con **188 llamadas y 26 020 triángulos** (presupuesto 200 /
   300 000) y `limpio.py` sin ningún cruce real (solo quedan 20 flags de
   diseño: rejillas empotradas en el muro, hoja en el marco, letras en la
   placa, bandas de la antena y la puerta sobre la plataforma del ascensor).
7. **Sesión 3 hecha el 2026-12-06** (falta el tag `sesion-03`, que pone el
   responsable): robot propio (`public/modelos/robot.glb` por
   `herramientas/blender/robot.py`, esqueleto de 11 huesos y 5 clips,
   ADR-0006), `src/jugador/personaje.ts` (clon con `SkeletonUtils`, color
   por jugador y fundido de clips), `src/nucleo/entrada.ts` (teclado, ratón
   y mando → la misma `Entrada`; salto y embestida por pulsación),
   `src/jugador/control.ts` (aceleración, inercia, salto y gravedad sobre
   el suelo imaginario `sueloY`, giro hacia donde va y **estado → clip**,
   ADR-0007) y `src/mundo/camara.ts` (tercera persona con retardo; el WASD
   es relativo a su rumbo). OrbitControls y `camaraPosicion`/`camaraMirada`
   ya no existen: los sustituye la cámara de juego. Verificado el
   2026-12-06: `npx tsc --noEmit` y `npm run build` en verde, `npm run
   captura` sin errores (185 llamadas, 35 152 triángulos) y pruebas con
   Chromium sin ventana (mover, frenar, saltar, girar con Q, embestir).
   **2.ª tanda del robot hecha el 2026-12-06** (todas en `robot.py`, sin
   tocar el juego): manos con **4 dedos y pulgar**, boca de **dos labios**
   (`_puntos_boca`), **logo Windows** azul en el pecho (4.º material),
   **verde ecológico `#3ddc84`** en acentos (`COLOR_ACENTO`) y tronco por
   **revolución** (`_revolucion_bm`, sin aspecto de bidón); se quitó
   `_caja_bm`. Regenerado el GLB: 4 primitivas, 2 994 vértices, 5 800
   triángulos, 11 grupos, 5 clips, 257 kB → en el juego **187 llamadas y
   38 072 triángulos** (200 / 300 000). Verificado con renders de Cycles
   (guion temporal del agente) y captura. **Pendiente:** solo el tag
   `sesion-03`, que pone el responsable. **Todavía NO existe** `npm run
   pruebas` (llega en la sesión 4, con las reglas).
8. **Git**: `init` y primer commit el 2026-11-29; tag local `sesion-02` puesto
   el 2026-11-30 (**no existe `sesion-01`**, y el remoto aún no tiene ningún
   tag ni el commit de la sesión 2: no se ha hecho push). Los tags
   `sesion-03` ... `sesion-08` los pone el responsable al terminar cada
   sesión.

## Convenciones

- La ruta del repo tiene **espacios**: usa comillas en rutas de shell.
- Idioma del repo: **español** (comentarios, mensajes y docs).
- `.env` y derivados: **prohibidos**. Nunca commitear secretos.
- TypeScript **estricto**; sin dependencias nuevas sin avisar (Rapier, Vitest y
  Three.js son las del curso).
- Git: el responsable hace `init`, commits y los tags `sesion-01` ... `sesion-08`
  al terminar cada sesión (así lo pide el curso). El agente no hace commits.
