# Sesión 02 · El mundo: geometría, materiales, texturas y luz

> **Proyecto 3 · Chispa** — Juego 3D multijugador
> Fuente: https://aulaenlanube.com/programacion-ia/juego-3d/sesion-02/
> Tag al terminar: `git tag sesion-02`

**Resultado al acabar la sesión:** la azotea flotante completa, con su cielo y sus nubes; la cámara da vueltas alrededor.

**Tecnologías:** 🧊 Blender por guion · 📦 `azotea.glb` · 350 kB · 🎨 Texturas en canvas · ☁️ 48 nubes, 1 llamada

---

## Paso 1 · El escenario, en Blender y por guion

`herramientas/blender/azotea.py` construye la azotea y la exporta a `public/modelos/azotea.glb`: 350 kB, unos 4 200 triángulos.
*(Estado actual (2026-12-04), tras la ampliación ×1,5, los ajustes, el lote 3 y el repaso de cruces: 93 mallas, 9 074 triángulos, 534 kB.)*

- [x] Crear el guion `herramientas/blender/azotea.py` (bpy + bmesh)
- [x] Las medidas como constantes arriba
- [x] Exportar a `public/modelos/azotea.glb`
- [x] Comprobar que incluye: la cubierta octogonal, la tarima central, dos terrazas con rampa, la torre con su ascensor, una isla con puente, pilares, cajas, muretes, los muelles y el decorado

Regla: el agente **escribe y corrige el guion, pero no mueve vértices con el ratón**. Las medidas quedan a la vista y en git se ve qué cambió.

---

## Paso 2 · Un convenio para hablar con el juego

Cada objeto lleva en sus propiedades lo que el juego necesita saber. Al exportar con «extras», llegan a Three.js en `userData`.

- [x] **`colision`** — el objeto choca: entra en las físicas
- [x] **`tipo`** — un punto especial: aparición, chispa, turbo, muelle…
- [x] **`altura`** — y cualquier otro dato que el juego necesite

---

## Paso 3 · La carga del GLB

`src/mundo/azotea.ts` lee el GLB, activa sombras, reparte las texturas y devuelve las marcas:

- [x] apariciones
- [x] chispa
- [x] turbos
- [x] muelles (objeto)
- [x] ascensor
- [x] No buscar objetos por nombre: usar `userData`

---

## Paso 4 · Texturas sin descargar nada

`src/mundo/texturas.ts` pinta losas de hormigón en un `<canvas>`: color, normales y rugosidad, los tres del mismo dibujo.

Capas de una textura:

- [x] **Sin textura** — un solo color para toda la malla
- [x] **Mapa de color** — imagen pegada a la malla; las coordenadas UV dicen dónde
- [x] **Mapa de normales** — relieve falso: la luz reacciona como si las juntas estuvieran hundidas
- [x] **Mapa de rugosidad** — qué zonas brillan y cuáles no: la baldosa sí, la junta no

---

## Paso 5 · Cielo y ambiente

`src/mundo/cielo.ts`:

- [x] Cúpula con degradado
- [x] Niebla del color del horizonte
- [x] 48 nubes en **una sola llamada de dibujo** (instancias)

Concepto: cientos de copias en una llamada — si son copias de la misma malla, van todas en una llamada (900 árboles sueltos = la CPU no da abasto; 1 malla instanciada = una sola llamada).

---

## Paso 6 · La luz

- [x] **Un sol con sombras** que cubra toda la azotea (direccional)
- [x] **Luz de relleno** (ambiente) — sin exagerar, tapaba las sombras
- [x] **Mapa de entorno** para que lo metálico refleje algo

Los cuatro tipos de luz:

- [x] **Luz ambiente** — ilumina todo por igual: sin sombras, sin volumen ✅ 2026-12-05 en el juego (relleno: `AmbientLight` en `escena.ts`)
- [x] **Luz direccional** — rayos paralelos, como el sol; da sombras a toda la escena ✅ 2026-12-05 en el juego (`DirectionalLight` con sombras en `escena.ts`)
- [x] **Luz puntual** — una bombilla: ilumina alrededor y se apaga con la distancia — **nA**: no aplica (la sesión solo pide sol + relleno); repaso en la demo de la web del curso
- [x] **Foco** — un cono de luz, como una linterna o un escenario — **nA**: no aplica (la sesión solo pide sol + relleno); repaso en la demo de la web del curso

---

## Paso 7 · Créditos

- [x] Empezar `CREDITOS.md`: el registro de qué es de quién

---

## Prompts de la sesión (copiar y pegar)

**Prompt · el guion de Blender:**

```text
Escribe un guion de Blender (bpy + bmesh) que genere la azotea de docs/diseno.md y la exporte a GLB.
Las medidas, en constantes arriba.
Cada objeto que choque lleva la propiedad colision = 1; los puntos especiales son vacíos con tipo.
```

**Prompt · la carga:**

```text
Carga el GLB. No busques los objetos por nombre: usa userData.
```

**Prompt · la textura:**

```text
El suelo se ve plano.
Genera con canvas una textura de losas de 2 m con su mapa de normales y de rugosidad,
y aplícala a los materiales suelo y losa.
```

**Prompt · el cielo:**

```text
Añade cielo, niebla y nubes instanciadas.
Enséñame las llamadas de dibujo y los triángulos en el panel.
```

---

## Decisiones de la sesión

Cada una queda apuntada en el registro de decisiones del juego, con su porqué.

- [x] **Decisión 004 · El escenario, con un guion de Blender** — descartados: modelarlo a mano, montarlo con primitivas en el código o comprar uno hecho.
- [x] **Decisión 005 · Propiedades, no nombres** — Blender renombra solo (`caja.001`) y el exportador limpia los nombres. Una propiedad no se rompe al duplicar.

---

## Conceptos del laboratorio

Cada uno lleva a su escena del Laboratorio 3D (enlazados en la web del curso):

- [x] 🧊 Una malla son triángulos — **nA** · repaso en la web del curso (el panel de datos cuenta los triángulos)
- [x] 🧊 Más triángulos, más coste — **nA** · repaso en la web del curso (presupuesto en «Para comprobarlo»)
- [x] 🧊 Materiales: cómo responde a la luz — **nA** · repaso en la web del curso (en el juego: `MeshStandardMaterial`)
- [x] 🧊 Texturas: imágenes sobre la malla — **nA** · repaso en la web del curso (en el juego: `src/mundo/texturas.ts`)
- [x] 🧊 Cuatro tipos de luz — **nA** · repaso en la web del curso (en el juego: 2 de 4, los que pide la sesión)
- [x] 🧊 Muchos objetos, una sola llamada — **nA** · repaso en la web del curso (en el juego: 48 nubes con `InstancedMesh`)

---

## Para comprobarlo

- [x] Panel de datos: unas **185 llamadas de dibujo** y **12 000 triángulos**.
  El presupuesto es 200 y 300 000: de triángulos sobra, de llamadas vamos justos (se arregla en la sesión 7 fundiendo mallas).
  *(Hecho: 168 llamadas y 18 396 triángulos en la captura del 2026-12-03; al cerrar la sesión 2 eran 134 y 10 056; con el lote 3 y los arreglos de cruces, 188 y 26 020 el 2026-12-04.)*
- [x] Cambiar `ALTO_TORRE` en el guion, volver a exportar y recargar → la torre crece y el ascensor y el muelle se ajustan solos.
  *(Probado: 8 → 10 → 8 m; `ascensor.altura`, el techo y el muelle se recolocan solos.)*
- [x] Se ha etiquetado el final: `git tag sesion-02`

Terminal (en la carpeta del juego):

```bash
blender --background --python herramientas/blender/azotea.py   # regenera el GLB
npm run dev
```

---

## Tropiezos conocidos

Ninguno se ve en el resultado final, pero conviene recordarlos.

- [x] **Blender tiene Z hacia arriba; Three.js, Y** → el exportador lo convierte, pero un ángulo guardado como propiedad no: hay que convertirlo a mano (ver `aparicion` en `azotea.ts`).
- [x] **Los colores de Blender son lineales** → un `#8a93a3` escrito tal cual sale lavado: el guion lo convierte con `hex_a_rgb`.
- [x] **Las coordenadas UV hay que crearlas** → una malla hecha por guion no tiene UV, y sin UV la textura no sabe dónde ir. El guion las calcula por proyección de cubo (1 unidad de UV = 4 m).
- [x] **Las sombras no se veían** → la luz de relleno era tan fuerte que las tapaba. Menos relleno y más sol.
  *(Además: si el sol queda casi en la dirección de la cámara, las sombras caen escondidas detrás de los objetos — el sol va ahora de lado.)*
