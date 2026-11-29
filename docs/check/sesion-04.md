# Sesión 04 · Físicas y reglas (hito 1: ya es un juego)

> **Proyecto 3 · Chispa** — Juego 3D multijugador
> Fuente: https://aulaenlanube.com/programacion-ia/juego-3d/sesion-04/
> Tag al terminar: `git tag sesion-04`

**Resultado al acabar la sesión:** una partida completa contra tres rivales del ordenador: cuenta atrás, chispa, embestidas, caídas, turbos, marcador y pantalla final.

**Stack/tecnologías:** ⚙️ Rapier · 🧪 22 pruebas con Vitest · 🤖 Tres rivales del ordenador · 🏁 Hito 1: mínimo jugable

---

## Paso 1 · El mundo físico

`src/fisica/mundo.ts`, con **Rapier**. Tres clases de cosas, cada una con su cuerpo:

- [ ] **El escenario** — UN collider de malla de triángulos (`trimesh` estático) hecho con las mallas marcadas con `colision` en Blender
- [ ] **Ascensor cinemático** — cuerpo cinemático: lo mueve el código y empuja lo que tiene encima (nada lo empuja a él)
- [ ] **Cada robot** — una **cápsula**, movida por el controlador de personaje de Rapier

Conceptos de tipos de cuerpo:

- [ ] **Estático** — suelo y paredes: chocan, pero no se mueven nunca
- [ ] **Dinámico** — cajas: las mueven la gravedad y los golpes, no tu código
- [ ] **Cinemático** — la plataforma: la mueves tú y empuja, pero nada la empuja a ella

Las cuatro formas de chocar (el escenario usa la cuarta):

- [ ] **Collider de caja** — el más barato; las bolas rebotan en esquinas que no existen
- [ ] **Collider de esfera** — barato; vale para lo redondo
- [ ] **Envolvente convexa** — se ajusta por fuera, pero tapa el agujero: no admite huecos
- [ ] **Malla de triángulos** — exacta; cara; solo para escenarios

---

## Paso 2 · El motor del robot

En `src/jugador/control.ts`: el controlador de personaje de Rapier resuelve paredes, rampas y escalones. Encima, lo que hace que se sienta como un juego:

- [ ] Inercia
- [ ] Salto con margen (coyote y memoria)
- [ ] Embestida
- [ ] Empujón recibido
- [ ] Muelles
- [ ] Caída

El robot es una cápsula:

- [ ] Lo que ves: malla animada con miles de triángulos
- [ ] Lo que choca: una **cápsula** (la física no sabe nada de brazos ni piernas)
- [ ] Por qué cápsula: es redonda por abajo → sube escalones y no se engancha

---

## Paso 3 · Las reglas, como lógica pura

`src/reglas/partida.ts`: quién lleva la chispa, batería, robos, turbos y final. **Sin three, sin DOM, sin red.**

- [ ] Recibe: el estado, el `dt` y dónde está cada robot
- [ ] Son funciones puras
- [ ] Devuelve: las jugadas que han ocurrido
- [ ] Lo que se ve y lo que suena **reacciona a las jugadas**, no al revés

---

## Paso 4 · Las pruebas

- [ ] Crear `pruebas/partida.test.ts`
- [ ] **22 pruebas con Vitest** sobre las reglas
- [ ] Se ejecutan en milisegundos, sin navegador
- [ ] `npm run pruebas` pasa todas

---

## Paso 5 · Los rivales del ordenador

`src/bots/cerebro.ts`: miran la partida y devuelven una **intención**, la misma que da el teclado.

- [ ] El **jugador**: entrada (teclado, ratón o mando) → intención → el motor del robot la ejecuta
- [ ] El **rival**: cerebro → la misma intención → el mismo motor la ejecuta (no puede hacer nada que un jugador no pueda)
- [ ] Siguen las rutas marcadas en Blender para subir a las terrazas, a la torre y cruzar a la isla

---

## Paso 6 · La chispa, los turbos y el marcador

- [ ] La chispa y los turbos en `src/mundo/objetos.ts`
- [ ] El marcador en `src/ui/hud.ts`: HTML encima del lienzo

---

## Paso 7 · La partida

- [ ] `src/partida.ts` junta todo en un **paso fijo** con un orden claro

---

## Paso 8 · La cámara ya no atraviesa paredes

- [ ] Lanza un **rayo** y, si hay algo, se acerca

Conceptos (sensores y rayos: no todo es chocar):

- [ ] **Sensor** — zona que avisa cuando algo entra, sin chocar: metas, monedas, trampas
- [ ] **Rayo** — línea invisible que pregunta qué hay delante y a qué distancia

---

## Prompts de la sesión (copiar y pegar)

**Prompt · Rapier:**

```text
Añade Rapier.
Funde todas las mallas con colision en un solo collider trimesh estático.
El robot es una cápsula cinemática movida con KinematicCharacterController (autostep 0,35, snap-to-ground).
```

**Prompt · las reglas:**

```text
Escribe las reglas de docs/diseno.md en src/reglas/partida.ts como funciones puras:
reciben el estado, el dt y dónde está cada robot, y devuelven las jugadas que han ocurrido.
Nada de three ni de DOM. Y sus pruebas con Vitest.
```

**Prompt · los rivales:**

```text
Quiero poder jugar solo.
Haz rivales que devuelvan una intención como la del teclado y usen el mismo motor que el jugador.
```

**Prompt · simular una partida:**

```text
Simula 60 segundos de partida solo con rivales y dime batería, robos y caídas.
```

---

## Decisiones de la sesión

Cada una queda apuntada en el registro de decisiones del juego, con su porqué.

- [ ] **Decisión 008 · Las reglas son lógica pura** — se prueban en milisegundos sin navegador; en red las ejecutará solo el anfitrión.
- [ ] **Decisión 009 · Los robots no chocan entre sí** — en red cada uno ve a los demás con retraso. El contacto entre robots es una regla: la embestida.
- [ ] **Decisión 010 · Los rivales devuelven una intención** — misma velocidad, mismas físicas, mismo tiempo de recarga que un jugador.

---

## Conceptos del laboratorio

Cada uno lleva a su escena del Laboratorio 3D (enlazados en la web del curso):

- [ ] 🧊 Tres tipos de cuerpo rígido
- [ ] 🧊 El collider no es la malla
- [ ] 🧊 La cápsula del personaje
- [ ] 🧊 Sensores y rayos

---

## Para comprobarlo

- [ ] Mayúsculas (o clic) **embiste**. Si alcanzas a quien lleva la chispa, es tuya.
- [ ] Súbete al **ascensor amarillo** junto a la torre; píllate debajo: te aparta.
- [ ] **F3** enseña fps, llamadas de dibujo y triángulos.
- [ ] En la consola del navegador, `chispa.adelantar(60)` simula un minuto de golpe.
- [ ] `npm run pruebas` → 22 pruebas de las reglas en verde.
- [ ] Se ha etiquetado el final: `git tag sesion-04`

Terminal (en la carpeta del juego):

```bash
npm run pruebas    # 22 pruebas de las reglas
npm run dev
```

---

## Tropiezos conocidos

Ninguno se ve en el resultado final, pero conviene recordarlos.

- [ ] **El robot no subía escalones** → el `autostep` de Rapier deja de funcionar si en el mismo movimiento se le pide caer mucho. En el suelo basta con −0,02 por paso.
- [ ] **Los rivales empujaban contra la tarima** → su velocidad era la que *querían* llevar, no la real, así que nunca se daban por atascados. Ahora se calcula con lo que el robot se ha movido de verdad.
- [ ] **El ascensor hundía al robot** → al bajar sobre un robot, el controlador lo sacaba hacia abajo, a través de la cubierta. Si estás debajo, el ascensor no cuenta como obstáculo y te aparta hacia un lado.
- [ ] **Robos cada dos segundos** → con tres perseguidores no daba tiempo a nada. Inmunidad tras un robo de 1,4 s y rivales que reaccionan más tarde: dos números en `config.ts` y en `cerebro.ts`.

---

## Relación con las demás sesiones

Esta sesión es el **hito 1 · mínimo jugable** (el objetivo marcado en el filtro de alcance de la sesión 01). Para llegar aquí hacen falta las anteriores:

- [ ] **Sesión 01** · La idea y el bucle → `docs/diseno.md`, Vite/TS/Three, escena y bucle a paso fijo
- [ ] **Sesión 02** · El mundo → el escenario (azoteas, terrazas, torre, isla, rutas de Blender)
- [ ] **Sesión 03** · El protagonista → el robot, su malla y su control
- [ ] **Sesión 04** · Físicas y reglas → esta guía
- [ ] **Sesiones 05–08** · Multijugador I y II, juego completo, release y defensa → aún en preparación
