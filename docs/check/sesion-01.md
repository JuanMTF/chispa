# Sesión 01 · La idea, la escena y el bucle

> **Proyecto 3 · Chispa** — Juego 3D multijugador
> Fuente: https://aulaenlanube.com/programacion-ia/juego-3d/sesion-01/
> Tag al terminar: `git tag sesion-01`

**Resultado al acabar la sesión:** un cubo que gira sobre una rejilla, con sombra, cámara que se mueve con el ratón y un contador de fps.

**Stack:** 🧱 Vite · TypeScript · Three.js
**Artefactos:** 📄 `docs/diseno.md` · 🤖 `AGENTS.md` · 📸 Capturas sin pantalla

---

## Estado de la sesión (revisado 2026-12-05)

- ✅ **Paso 1 · Diseño** — `docs/diseno.md` creado (v0.1) con idea, bucle, reglas con números, controles y filtro de alcance.
- ✅ **Paso 2 · Vite + TS + Three** — proyecto montado 2026-11-28: `npm run build` en verde.
- ✅ **Paso 3 · Instrucciones para el agente** — `AGENTS.md` reescrito para Chispa (stack, estructura, órdenes, no se toca, normas, código limpio) + `CLAUDE.md` que lo importa.
- ✅ **Paso 4 · La escena** — `src/mundo/escena.ts` con las 4 piezas + rejilla, cubo y OrbitControls (2026-11-28).
- ✅ **Paso 5 · El bucle** — `src/nucleo/bucle.ts` con paso fijo 1/60 s, tope anti-tormenta, dibujo aparte y comentario del porqué (2026-11-28).
- ✅ **Decisiones 001-003** — en `docs/adr/adr.md` + ficheros `0001/0002/0003-*.md`.
- ✅ **Paso 6 · Los ojos del agente** — `herramientas/captura.mjs` (puppeteer, Chromium sin ventana) + `capturas/captura.png` mirada por el agente (2026-11-28).
- 🟡 **Paso 7 · Publicado** — script `npm run desplegar` hecho 2026-11-29
  (`herramientas/desplegar.mjs` + `package.json`); **falta la subida real**:
  rellenar `RUTA_REMOTA` y ejecutarlo en el instituto, con cable.
- ⬜ **Pendiente: paso 7** — comprobar `https://titan/juegos/chispa/` (solo
  se puede desde la red del centro).
- ✅ **Conceptos del laboratorio** — cerrados como **nA** (repaso en la web del curso; no es código del juego) (2026-12-05).
- 🟡 **Para comprobarlo** — comprobaciones verificadas 2026-12-05 (servidor, resize, paso fijo); **falta el tag `sesion-01`**.
- ✅ **Los 3 prompts** de la sesión registrados en `docs/prompts/prompts.md`.

---

## Paso 1 · Diseño en una página

- [x] Crear `docs/diseno.md` ✅ 2026-11-28
- [x] Escribir la **idea** del juego ✅ (historia: terremoto, tsunami, Luciérnaga, Relámpago, antena)
- [x] Escribir el **bucle de juego** ✅ (explorar → chispa → antena/pelear → subir → final)
- [x] Escribir las **reglas con números** ✅ (tablas con 🎯 curso y ⚡ propios; todos a `config.ts`)
- [x] Escribir los **controles** ✅ (WASD, Espacio, Mayús/clic, ratón, mando)
- [x] Escribir el **filtro de alcance** ✅ (hito 1 / v1.0 / Navidad / fuera)

**Filtro de alcance:**

- [x] **Mínimo jugable (Hito 1 · sesión 4):** un robot que corre, salta y embiste por la azotea; la chispa se coge y da batería; se puede ganar. Rivales del ordenador para probarlo solo. ✅ (+antena como meta, decisión nuestra)
- [x] **Versión 1.0 (sesión 8):** salas en red, anfitrión con autoridad, interpolación, reconexión, ranking guardado, menú, marcador, sonido, móvil y mando. ✅ (+duelo y 2 niveles hundibles, meta 8-10 en red)
- [x] **Fuera (no se hace):** varios escenarios, chat, personalizar el robot más allá del color, espectadores, servidor propio que arbitre. ✅ (ampliaciones abiertas: Navidad)

---

## Paso 2 · Vite, TypeScript y Three.js

Sin motor de juego ni framework.

- [x] Instalar/crear el proyecto con **Vite** ✅ 2026-11-28 (`package.json`, `vite.config.ts` con `base: "./"`)
- [x] Configurar **TypeScript estricto** ✅ (`tsconfig.json`: `strict`, `noUnusedLocals`, `noUnusedParameters`)
- [x] Instalar **Three.js** ✅ (`three` + `@types/three`)
- [x] Comprobar que `npm run dev` arranca y se puede mirar en el navegador ✅ (`npm run build` en verde: tsc + vite)

Motivos:

- *El motor (Three.js):* es lo más documentado que hay, así que el agente acierta más.
- *Vite:* el resultado son ficheros estáticos que caben en cualquier servidor.
- *TypeScript estricto:* avisa cuando el agente se inventa una función que no existe.

---

## Paso 3 · Instrucciones para el agente

Crear `AGENTS.md` (`CLAUDE.md` solo lo importa): lo que el agente lee al empezar cada conversación. ✅ 2026-11-28

- [x] Documentar **el stack**: Vite, TypeScript y Three.js ✅ (+Rapier, Vitest, Blender, sin frameworks)
- [x] Documentar **cómo se organiza**: qué va en cada carpeta del código ✅ (todas las carpetas del curso)
- [x] Documentar **las órdenes**: `npm run dev`, la captura, desplegar ✅ (las 5 del curso)
- [x] Documentar **lo que no se toca**: lo que el agente no debe cambiar ✅ (docs/, GLB, .env, herramientas/)
- [x] Crear `CLAUDE.md` que solo importa `AGENTS.md` ✅

---

## Paso 4 · La escena

En `src/mundo/escena.ts`, las cuatro piezas que necesita cualquier escena de Three.js:

- [x] **Renderer** — quien dibuja; convierte la escena en la imagen del lienzo ✅ 2026-11-28
- [x] **Cámara en perspectiva** — desde dónde; lo lejano se ve más pequeño ✅ (con resize: no deforma)
- [x] **Luz de relleno** — que nada quede negro; ilumina todo por igual ✅ (débil: no tapa sombras)
- [x] **Un sol con sombras** — la luz principal; da volumen y sombras al cubo ✅ (con área que cubre la rejilla)

Recuerdos de la cámara (concepto):

- [x] Campo de visión estrecho → efecto teleobjetivo, todo parece cerca — **nA** · repaso en la web del curso (en el juego: `config.fov = 70`)
- [x] Campo de visión amplio → entra más escena, las cosas se alejan — **nA** · repaso en la web del curso (en el juego: `config.fov = 70`)
- [x] Planos cercano y lejano → solo se dibuja lo que queda entre ellos — **nA** · repaso en la web del curso (en el juego: `config.cerca` / `config.lejos`)
- [x] Cámara ortográfica → sin perspectiva; estrategia, puzles, 2,5D — **nA**: no aplica (el juego usa cámara en perspectiva)

---

## Paso 5 · El bucle: lógica a paso fijo

En `src/nucleo/bucle.ts`: la lógica avanza a **paso fijo de 1/60 s** y el dibujo va aparte.

- [x] Implementar la **lógica** a paso fijo de 1/60 s ✅ 2026-11-28 (`src/nucleo/bucle.ts`)
  - [x] Avanza siempre en pasos de 1/60 s ✅
  - [x] Igual en un equipo lento que en uno rápido ✅
  - [x] Las físicas no se vuelven locas cuando un fotograma tarda ✅ (tope de 5 pasos + descarte)
  - [x] En red, todos simulan con el mismo paso ✅ (preparado para sesiones 5-6)
- [x] Implementar el **dibujo** aparte, cuando toca ✅
  - [x] Pinta lo que hay en ese momento ✅ (una vez por frame)
  - [x] El contador de fps cuenta frames, no pasos de lógica ✅ (HUD en `#fps`)
- [x] NO multiplicarlo todo por el dt de cada fotograma (descartado) ✅
- [x] Dejar un comentario explicando por qué ✅ (cabecera de `bucle.ts`)

---

## Paso 6 · Los ojos del agente

`herramientas/captura.mjs` abre el juego **sin pantalla** y guarda una imagen.

- [x] Crear `herramientas/captura.mjs` ✅ 2026-11-28 (puppeteer + Chromium 158; atajo `npm run captura`)
- [x] Abre el juego en Chromium, sin ventana ✅ (headless + `--use-angle=swiftshader`)
- [x] Guarda la imagen en `capturas/captura.png` ✅ (crea la carpeta si no existe; acepta segundos: `npm run captura -- 6`)
- [x] El agente mira la captura: de «creo que funciona» a «mira» ✅ (y la primera foto en blanco destapó un fallo real)

---

## Paso 7 · Publicado desde el primer día

- [x] Crear el script `npm run desplegar` ✅ 2026-11-29 (`herramientas/desplegar.mjs`
  + entrada en `package.json`; probado con `--lista` y por su camino de error)
- [ ] El juego está en el servidor del centro desde la sesión 1 (aunque solo sea un cubo)
  - ⚠️ **Solo verificable con cable, dentro del instituto.** Falta rellenar
    `RUTA_REMOTA` en `herramientas/desplegar.mjs` y ejecutar `npm run desplegar`
    desde la red del centro. **No se puede comprobar desde casa.**

---

## Prompts de la sesión (copiar y pegar)

**Prompt · la escena:**

```text
Lee docs/diseno.md.
Monta un proyecto Vite + TypeScript + Three.js con una escena mínima:
suelo con rejilla, un cubo que gira con sombra y OrbitControls.
Separa la escena (src/mundo/escena.ts) del bucle (src/nucleo/bucle.ts).
```

**Prompt · el bucle:**

```text
El bucle tiene que tener un paso fijo de 1/60 s para la lógica y otro para pintar.
Explícame en un comentario por qué.
```

**Prompt · los ojos del agente:**

```text
Hazme una herramienta que abra el juego en Chromium sin pantalla y guarde una captura,
para que puedas ver lo que has hecho.
```

---

## Decisiones de la sesión

Cada una queda apuntada en el registro de decisiones del juego, con su porqué.

- [x] **Decisión 001 · Three.js + Vite + TypeScript** — sin motor ni framework. Descartados: Babylon.js, React Three Fiber y exportar un motor como Godot. ✅ en `docs/adr/adr.md`
- [x] **Decisión 002 · Bucle con paso fijo de 1/60 s** — el juego se comporta igual en un equipo lento y en uno rápido. ✅ en `docs/adr/adr.md`
- [x] **Decisión 003 · Servidor del centro** — en el mismo origen que el Supabase del curso: sin CORS ni permisos raros. GitHub Pages, descartado. ✅ en `docs/adr/adr.md`

---

## Conceptos del laboratorio

Cada uno lleva a su escena del Laboratorio 3D (enlazados en la web del curso):

- [x] 🧊 Un mundo con tres ejes (X rojo, Y verde = altura, Z azul; una posición es siempre `(x, y, z)` desde el origen) — **nA** · repaso en la web del curso
- [x] 🧊 Posición, rotación y escala — **nA** · repaso en la web del curso
- [x] 🧊 El grafo de escena: padres e hijos — **nA** · repaso en la web del curso
- [x] 🧊 La cámara por dentro — **nA** · repaso en la web del curso

---

## Para comprobarlo

- [x] El cubo gira a la misma velocidad aunque el contador de fps baje (paso fijo) ✅ 2026-12-05 por código: `src/nucleo/bucle.ts` (paso fijo 1/60 + tope anti-tormenta) y ADR-0002. *El cubo ya no existe: la azotea lo sustituyó en la sesión 2.*
- [x] Al cambiar el tamaño de la ventana, la imagen no se deforma ✅ 2026-12-05 por código: `alRedimensionar` en `src/mundo/escena.ts` recalcula el aspecto.
- [x] `npm run dev` arranca sin errores ✅ 2026-12-05: `npm run captura` arrancó el servidor y cargó la escena sin errores de consola (188 llamadas · 26 776 triángulos).
- [x] `node herramientas/captura.mjs` deja `capturas/captura.png` ✅ 2026-11-28 (verificado mirando la imagen; otra vez el 2026-12-05)
- [ ] Se ha etiquetado el final: `git tag sesion-01` — ⚠️ **falta**: solo existe la etiqueta `sesion-02`. Al terminar la sesión, el responsable etiqueta la última commit de la sesión 1: `git tag sesion-01 9b283d1`

Terminal (en la carpeta del juego):

```bash
npm run dev
node herramientas/captura.mjs    # deja capturas/captura.png
```

---

## Tropiezos conocidos

Ninguno se ve en el resultado final, pero conviene recordarlos.

- [x] **Sin tarjeta gráfica, WebGL no arranca** → en un servidor o contenedor hay que lanzar Chromium con `--use-angle=swiftshader` para que dibuje por software. ✅ ya aplicado en `herramientas/captura.mjs` (2026-11-28)
- [x] **Publicado en una subcarpeta, sale en blanco** → sin `base: "./"` en `vite.config.ts`, el navegador busca los ficheros en la raíz del servidor. ✅ ya aplicado en `vite.config.ts` (2026-12-05)
