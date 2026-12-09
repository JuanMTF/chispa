# Sesión 03 · El protagonista: control, cámara y animación

> **Proyecto 3 · Chispa** — Juego 3D multijugador
> Fuente: https://aulaenlanube.com/programacion-ia/juego-3d/sesion-03/
> Tag al terminar: `git tag sesion-03`

**Resultado al acabar la sesión:** un robot que corre y salta por la azotea con la cámara detrás. Todavía atraviesa las paredes (las físicas llegan en la sesión 4).

**Tecnologías:** 🤖 Robot propio por guion de Blender (ADR-0006) · 🦴 Esqueleto de 11 huesos y 5 clips · 🎮 Teclado, ratón y mando · 🎥 Tercera persona

---

## Paso 1 · El modelo del robot

`public/modelos/robot.glb`: **nuestro robot Luciérnaga**, generado por `herramientas/blender/robot.py` (Blender 4.5 LTS, sin licencia externa): esqueleto de 11 huesos con peso rígido por pieza y 5 clips —Idle, Walking, Running, Jump y Punch—. Apuntado en `CREDITOS.md` y justificado en **ADR-0006**.

> **Repaso del 2026-12-05** (petición del usuario sobre la primera captura):
> pies de talón redondo con **tres dedos**, bola del codo visible
> (0,09) con los antebrazos semi-doblados en Idle/Walking, y **gran
> sonrisa** amarilla sobre la cara. Todo en el guion, reexportado y
> verificado con capturas de cerca (ver ADR-0006 § «Repaso del
> 2026-12-05»).

> **Repaso del 2026-12-07** (revisión de código + peticiones del usuario):
> manos **redondeadas en agarre suave** —palma y dedos elipsoidales, dedos
> girados 35°: sujetan la chispa (ADR-0006 § «Repaso del 2026-12-07»)—,
> **F para correr** (W anda siempre), **rueda del ratón para el zoom**
> (2,5–12 m) y dos arreglos de la revisión: `lookAt` en el primer fotograma
> de la cámara y la tecla que se perdía tras un alt-tab. Registrado en
> `prompts.md` (2026-12-07).

Concepto del esqueleto:

- [x] **La malla** — sin esqueleto es una estatua: una malla rígida *(el robot es una malla única con 3 grupos de material)*
- [x] **Los huesos** — por dentro lleva una jerarquía de huesos, como el grafo de escena *(cadera → torso → cabeza, brazos, piernas: 11 huesos)*
- [x] **Un hueso tira** — al girar el hombro se mueven los vértices pegados a él y sus hijos *(peso rígido por pieza: cada pieza va pegada a su hueso)*
- [x] **Un clip** — una animación guarda el giro de cada hueso en cada instante *(cada clip lleva 33 canales: 11 huesos × 3 ejes)*

---

## Paso 2 · El personaje

`src/jugador/personaje.ts` clona el modelo, le pone color y funde una animación con otra.

- [x] **Clon propio** — su propio esqueleto y sus propios materiales (usar `SkeletonUtils.clone`, no `clone()`)
- [x] **Le pone color** — cada robot, de su color (material `Main`)
- [x] **Funde animaciones** — pasa de una a otra con un fundido (`personajeFundido: 0.5` en `config.ts`)

Los clips:

- [x] **Idle** — parado, respirando; estado de reposo *(sonando al arrancar)*
- [x] **Walking** — andar: un ciclo corto que se repite
- [x] **Running** — correr: otro ciclo, otro ritmo
- [x] **Mezcla** — entre dos clips no se corta: se funde uno con otro medio segundo
- [x] **Jump** — una acción de una sola vez que vuelve al reposo *(como Punch: `LoopOnce` + vuelta a Idle)*

El personaje solo decide **cuál suena y cuánto pesa cada uno**.

---

## Paso 3 · La entrada

`src/nucleo/entrada.ts`: teclado, ratón y mando acaban en la misma estructura, `Entrada`. El resto del juego no sabe qué dispositivo hay.

- [x] ⌨️ Teclado — WASD/flechas para moverse, Espacio (salto), Mayúsculas (embestir) y Q/E (cámara); barra y flechas con `preventDefault` para que no muevan la página.
- [x] 🖱 Ratón — el clic captura el puntero (para girar moviéndolo) y embiste; mientras está capturado, `movementX/Y` gira la cámara. Sin capturar, Q/E sigue funcionando.
- [x] 🎮 Mando — stick izquierdo (mover), stick derecho (cámara), A (salto) y X (embestir), con zona muerta de `entradaZonaMuerta` y detección de botones **por borde**.
  > *El mando está cableado por el estándar (0 = A, 2 = X, sticks en 0-3);
  > aquí no hay mando físico con el que probarlo: se comprueba al vuelo con
  > uno conectado.*
- [x] Salto y embestida son **pulsaciones**: solo valen en el paso en que se pulsan — un Espacio = un salto; un Mayúsculas = una embestida de `embestidaDuracion` (0,8 s = el clip Punch).

---

## Paso 4 · El movimiento

`src/jugador/control.ts`: el robot se mueve sobre un suelo imaginario (las físicas llegan en la sesión 4) y se gira hacia donde va.

- [x] Aceleración — la velocidad no salta: avanza hacia el objetivo como mucho `controlAceleracion` (35 m/s²) por paso.
- [x] Inercia — al soltarlo todo manda `controlFreno` (55 m/s²): de 5,5 a 0 en 0,1 s, «en un instante, no en seco».
- [x] Salto — pulsación desde el suelo con `controlSalto` (7,5 m/s): el aire dura 0,68 s (el clip Jump, 1 s, no llega a terminar antes de aterrizar).
- [x] Gravedad — `controlGravedad` (−22 m/s²) contra el suelo imaginario `sueloY` (0); las paredes y las caídas llegan en la sesión 4.
  > *La diagonal se normaliza: el empuje vale √2 y se divide entre él, así
  > que en diagonal va igual de rápido que en recto. El giro va limitado a
  > `controlGiro` (12 rad/s) con la diferencia acortada a [-π, π]: no da la
  > vuelta larga.*

---

## Paso 5 · La cámara en tercera persona

`src/mundo/camara.ts`: gira con el ratón y sigue al jugador con retardo. El movimiento es **relativo a ella**: W siempre es «hacia donde miras».

Cuatro cámaras para un juego (Chispa usa la de detrás del personaje):

- [x] **Cámara fija** — nA · repaso en la web del curso (Chispa no la usa)
- [x] **Tercera persona** — nA · en el juego: `src/mundo/camara.ts`, detrás del personaje y siguiéndolo con retardo *(verificada con fotos: antes/después del salto la escena vuelve al mismo sitio, 0,04 / 255)*
- [x] **Primera persona** — nA · repaso en la web del curso
- [x] **Cenital** — nA · repaso en la web del curso

---

## Paso 6 · Los números, juntos

- [x] Velocidad, salto, gravedad y cámara, todo en **`src/config.ts`**: para ajustar cómo se siente el robot se cambia un número, sin buscarlo por el código — secciones «Entrada», «Control del robot» y «Cámara en tercera persona». (De paso, la vista de la sesión 2 —`camaraPosicion`/`camaraMirada`— ya no existe: la sustituye la cámara de juego.)

---

## Prompts de la sesión (copiar y pegar)

**Prompt · mirar antes de escribir:**

```text
Carga robot.glb y dime qué materiales y qué animaciones trae antes de escribir nada.
```

> Hecho el 2026-12-05: como el GLB aún no existía, primero se creó con
> `herramientas/blender/robot.py` y después se leyó su JSON (3 materiales:
> `Main`, `cara`, `ojo`; skin con 11 huesos; los 5 clips con nombre).

**Prompt · el personaje:**

```text
Haz una clase Personaje que clone el modelo con su esqueleto,
permita cambiar el color del material Main
y pase de una animación a otra con un fundido.
```

> Hecho el 2026-12-05 en `src/jugador/personaje.ts` (ver ADR-0006 y el
> registro en `docs/prompts/prompts.md`).

**Prompt · la entrada:**

```text
La entrada tiene que servir para teclado, ratón y mando, y devolver lo mismo.
Saltar y embestir son pulsaciones: solo valen en el paso en que se pulsan.
```

> Hecho el 2026-12-06 en `src/nucleo/entrada.ts` (ver el registro en
> `docs/prompts/prompts.md`).

**Prompt · la cámara:**

```text
Cámara en tercera persona con giro e inclinación; que WASD sea relativo a la cámara.
Todos los números, a src/config.ts.
```

> Hecho el 2026-12-06 en `src/mundo/camara.ts` + números en `config.ts`
> (mismo registro).

---

## Decisiones de la sesión

Cada una queda apuntada en el registro de decisiones del juego, con su porqué.

- [x] **Decisión 006 · Robot propio por guion en vez de Mixamo o RobotExpressive** — Mixamo pide cuenta de Adobe y su licencia no deja repartir los modelos sueltos; RobotExpressive (CC0) es el que trae el curso pero no se aprende a modelar y no encaja con el diseño de Luciérnaga. Nuestro guion genera un robot con estilo propio, regenerable con una orden (ADR-0006; plan B: si las animaciones no dan la talla, RobotExpressive es un archivo de 5 minutos y `personaje.ts` no cambia).
- [x] **Decisión 007 · La animación la decide el estado** — no las teclas: así sirve igual para el jugador, los robots remotos y los del ordenador. (Detallada en **ADR-0007**.)

---

## Conceptos del laboratorio

Cada uno lleva a su escena del Laboratorio 3D (enlazados en la web del curso):

- [x] 🧊 El esqueleto que mueve la malla — nA · repaso en la web del curso (en el juego: esqueleto de 11 huesos en `robot.glb`)
- [x] 🧊 Clips y mezcla de animaciones — nA · repaso en la web del curso (en el juego: `personaje.ts`, fundido de `personajeFundido: 0,5`)
- [x] 🧊 Cámaras de juego — nA · repaso en la web del curso (en el juego: tercera persona en `src/mundo/camara.ts`)

---

## Para comprobarlo

Con `npm run dev` en marcha:

- [x] WASD o flechas para moverse, **Espacio** para saltar, ratón (clic para capturarlo) o Q y E para girar la cámara. **F** para correr (sin F se anda) y **rueda** para el zoom. Con mando: sticks, A y X.
  *(Probado con Chromium sin ventana (fotos en temp): mover, saltar, girar
  con Q y embestir, todo en cámara de tercera persona. El mando, por
  código: aquí no hay mando físico. F y rueda, el 2026-12-07: fotos tras
  15 s manteniendo W (anda) y F+W (corre ~3× más lejos), y acercar/alejar
  con la rueda hasta sus límites; la página ve `KeyW` y `KeyF`.)*
- [x] En diagonal corre igual de rápido que en recto.
  *(La dirección se normaliza en `control.ts`: en diagonal el empuje vale
  √2 y se divide entre él → siempre 1.)*
- [x] Al soltar las teclas frena en un instante, no en seco: es la aceleración.
  *(Freno de 55 m/s² → 0 en 0,1 s. Comparando fotos: el robot para donde
  estaba; lo que tarda un poco más en asentarse es la cámara, que es su
  retardo, y ese es el diseño.)*
- [ ] Se ha etiquetado el final: `git tag sesion-03`
  > *Lo pone el responsable al cerrar la sesión —como el `sesion-02`—:
  > el agente no hace commits ni tags. El código y la documentación de la
  > sesión están listos para etiquetar.*

---

## Tropiezos conocidos

Ninguno se ve en el resultado final, pero conviene recordarlos.

- [x] **El robot salía diminuto** → la caja de un modelo con huesos, medida en crudo, sale 100 veces mayor de lo que se ve. Hay que medirla con el esqueleto aplicado (`SkinnedMesh.computeBoundingBox`). *(vivido: `medirAlto()` en `personaje.ts`)*
- [x] **Clonar con esqueleto no es `clone()`** → los clones compartían huesos y se movían todos a la vez. Se usa `SkeletonUtils.clone`. *(vivido: `clonarConEsqueleto()` en `personaje.ts`)*
- [x] **El robot desaparecía en el borde** → Three.js descarta lo que queda fuera de la cámara con la caja de la malla en reposo, que no sigue a la animación. `frustumCulled = false` en el robot. *(vivido: `pintarMateriales()` lo pone en todos los meshes)*
- [x] **Un pilar tapaba la cámara** → estaban justo detrás de los puntos de aparición. Se movieron en el guion de Blender y se regeneró el GLB: tres líneas, sin abrir Blender. — **nA** aquí.
  > *Tropiezo del curso (texto literal de la guía), no vivido: confirmado
  > el 2026-12-06 con la cámara de tercera persona puesta y probada en
  > movimiento (fotos de avanzar, girar y saltar): ningún pilar tapa la
  > vista. En nuestra azotea los 8 pilares están en las esquinas (~21,75 m
  > del centro) y los puntos de aparición a ~12 m, así que ninguno queda
  > justo detrás.*
- [ ] **El clip Jump puede acabar en el aire** → el aire dura `2 · controlSalto /
  controlGravedad` (hoy: 0,68 s) y el clip dura 1 s: si el salto sube de
  ~11 m/s, el robot aterriza con la animación ya vuelta a Idle. No pasa con
  los números actuales; vigilarlo si se toca `controlSalto` en la sesión 4.
  *(apunte de la revisión del 2026-12-07, pendiente)*
- [ ] **El robot aparece en `config.personajePosicion`, no en `azotea.apariciones`** →
  las marcas de aparición que trae el GLB se ignoran de momento. Al montar la
  partida (sesión 4) hay que spawnear en `azotea.apariciones`, no en el
  número fijo de `config`.
  *(apunte de la revisión del 2026-12-07, pendiente)*
