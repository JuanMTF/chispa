# Sesión 03 · El protagonista: control, cámara y animación

> **Proyecto 3 · Chispa** — Juego 3D multijugador
> Fuente: https://aulaenlanube.com/programacion-ia/juego-3d/sesion-03/
> Tag al terminar: `git tag sesion-03`

**Resultado al acabar la sesión:** un robot que corre y salta por la azotea con la cámara detrás. Todavía atraviesa las paredes (las físicas llegan en la sesión 4).

**Tecnologías:** 🤖 RobotExpressive · CC0 · 🦴 Esqueleto y 14 animaciones · 🎮 Teclado, ratón y mando · 🎥 Tercera persona

---

## Paso 1 · El modelo del robot

`public/modelos/robot.glb`: **RobotExpressive**, con licencia CC0, esqueleto y 14 animaciones. Apuntado en `CREDITOS.md`.

Concepto del esqueleto:

- [ ] **La malla** — sin esqueleto es una estatua: una malla rígida
- [ ] **Los huesos** — por dentro lleva una jerarquía de huesos, como el grafo de escena
- [ ] **Un hueso tira** — al girar el hombro se mueven los vértices pegados a él y sus hijos
- [ ] **Un clip** — una animación guarda el giro de cada hueso en cada instante

---

## Paso 2 · El personaje

`src/jugador/personaje.ts` clona el modelo, le pone color y funde una animación con otra.

- [ ] **Clon propio** — su propio esqueleto y sus propios materiales (usar `SkeletonUtils.clone`, no `clone()`)
- [ ] **Le pone color** — cada robot, de su color (material `Main`)
- [ ] **Funde animaciones** — pasa de una a otra con un fundido

Los clips:

- [ ] **Idle** — parado, respirando; estado de reposo
- [ ] **Walking** — andar: un ciclo corto que se repite
- [ ] **Running** — correr: otro ciclo, otro ritmo
- [ ] **Mezcla** — entre dos clips no se corta: se funde uno con otro medio segundo
- [ ] **Jump** — una acción de una sola vez que vuelve al reposo

El personaje solo decide **cuál suena y cuánto pesa cada uno**.

---

## Paso 3 · La entrada

`src/nucleo/entrada.ts`: teclado, ratón y mando acaban en la misma estructura, `Entrada`. El resto del juego no sabe qué dispositivo hay.

- [ ] ⌨️ Teclado
- [ ] 🖱 Ratón
- [ ] 🎮 Mando
- [ ] Salto y embestida son **pulsaciones**: solo valen en el paso en que se pulsan

---

## Paso 4 · El movimiento

`src/jugador/control.ts`: el robot se mueve sobre un suelo imaginario (las físicas llegan en la sesión 4) y se gira hacia donde va.

- [ ] Aceleración
- [ ] Inercia
- [ ] Salto
- [ ] Gravedad

---

## Paso 5 · La cámara en tercera persona

`src/mundo/camara.ts`: gira con el ratón y sigue al jugador con retardo. El movimiento es **relativo a ella**: W siempre es «hacia donde miras».

Cuatro cámaras para un juego (Chispa usa la de detrás del personaje):

- [ ] **Cámara fija** — no se mueve; aventuras gráficas, salas, puzles
- [ ] **Tercera persona** — detrás del personaje, siguiéndolo con un pequeño retardo
- [ ] **Primera persona** — la cámara va en los ojos
- [ ] **Cenital** — desde arriba; carreras, estrategia, arenas

---

## Paso 6 · Los números, juntos

- [ ] Velocidad, salto, gravedad y cámara, todo en **`src/config.ts`**: para ajustar cómo se siente el robot se cambia un número, sin buscarlo por el código.

---

## Prompts de la sesión (copiar y pegar)

**Prompt · mirar antes de escribir:**

```text
Carga robot.glb y dime qué materiales y qué animaciones trae antes de escribir nada.
```

**Prompt · el personaje:**

```text
Haz una clase Personaje que clone el modelo con su esqueleto,
permita cambiar el color del material Main
y pase de una animación a otra con un fundido.
```

**Prompt · la entrada:**

```text
La entrada tiene que servir para teclado, ratón y mando, y devolver lo mismo.
Saltar y embestir son pulsaciones: solo valen en el paso en que se pulsan.
```

**Prompt · la cámara:**

```text
Cámara en tercera persona con giro e inclinación; que WASD sea relativo a la cámara.
Todos los números, a src/config.ts.
```

---

## Decisiones de la sesión

Cada una queda apuntada en el registro de decisiones del juego, con su porqué.

- [ ] **Decisión 006 · Robot CC0 en vez de Mixamo** — Mixamo pide cuenta de Adobe y su licencia no deja repartir los modelos sueltos. Un CC0 se sube, se modifica y se redistribuye.
- [ ] **Decisión 007 · La animación la decide el estado** — no las teclas: así sirve igual para el jugador, los robots remotos y los del ordenador.

---

## Conceptos del laboratorio

Cada uno lleva a su escena del Laboratorio 3D (enlazados en la web del curso):

- [ ] 🧊 El esqueleto que mueve la malla
- [ ] 🧊 Clips y mezcla de animaciones
- [ ] 🧊 Cámaras de juego

---

## Para comprobarlo

Con `npm run dev` en marcha:

- [ ] WASD o flechas para moverse, **Espacio** para saltar, ratón (clic para capturarlo) o Q y E para girar la cámara. Con mando: sticks, A y X.
- [ ] En diagonal corre igual de rápido que en recto.
- [ ] Al soltar las teclas frena en un instante, no en seco: es la aceleración.
- [ ] Se ha etiquetado el final: `git tag sesion-03`

---

## Tropiezos conocidos

Ninguno se ve en el resultado final, pero conviene recordarlos.

- [ ] **El robot salía diminuto** → la caja de un modelo con huesos, medida en crudo, sale 100 veces mayor de lo que se ve. Hay que medirla con el esqueleto aplicado (`SkinnedMesh.computeBoundingBox`).
- [ ] **Clonar con esqueleto no es `clone()`** → los clones compartían huesos y se movían todos a la vez. Se usa `SkeletonUtils.clone`.
- [ ] **El robot desaparecía en el borde** → Three.js descarta lo que queda fuera de la cámara con la caja de la malla en reposo, que no sigue a la animación. `frustumCulled = false` en el robot.
- [ ] **Un pilar tapaba la cámara** → estaban justo detrás de los puntos de aparición. Se movieron en el guion de Blender y se regeneró el GLB: tres líneas, sin abrir Blender.
