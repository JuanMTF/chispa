# Chispa · Documento de diseño

> **Proyecto 3 · Chispa** — Juego 3D multijugador
> Documento pedido en la **sesión 1, paso 1**: la idea, el bucle, las reglas con
> números, los controles y el filtro de alcance.
> Versión 0.1 · 2026-11-28 · Juan Manuel Tudo
> Se lee con: `docs/check/sesion-01.md` (guía de la sesión) · `docs/adr/adr.md` (decisiones)

---

## 1. La idea

### Historia

Un terremoto ha arrasado la ciudad y el tsunami la ha dejado **inundada hasta
el tejado**. Los robots domésticos, abandonados cuando llegó la evacuación,
siguen solos en las azoteas.

**Luciérnaga** es uno de ellos: un robot doméstico con un dueño pequeño que
dormía cuando tuvieron que evacuar y al que no pudo rescatar. Los humanos
creen que ya es tarde para él, pero no lo es: en la azotea hay una **antena
vieja sin batería**. Si Luciérnaga la carga y se comunica, la ciudad sabrá que
sigue vivo y vendrán a por él en un **dron gigante**. Final feliz.

El problema: la chispa que da vida también es la única esperanza, y hay otros
robots que la quieren para **vengarse de los humanos**.

### Personajes

| Robot | Quién es | Papel |
|-------|----------|-------|
| **Luciérnaga** | El bueno, el del niño | Lo que maneja el jugador |
| **Relámpago** | El malo, quiere vengarse de los humanos | Principal rival |
| **Rivales 2 y 3** | Otros robots desesperados por la chispa | Rivales de IA |

### Premisa (mezcla de «recuperar la energía» + «sobrevivir con la chispa»)

- Hay que **conseguir la chispa** (batería) que mantiene vivo al robot.
- El edificio está **en ruinas**: escaleras rotas, chispas de cables sueltos,
  muelles y un ascensor que empujan (las trampas del escenario del curso).
- **No se puede bajar a la calle**: está inundada. La única salida es la azotea.
- **Rivales robots** que quieren la chispa para ellos: embisten, roban y pelean.

### Por qué se gana o se pierde (final del juego)

> La meta es la **antena**. Si llega **Luciérnaga**, se salvan todos. Si llega
> **Relámpago**, la ciudad queda inundada para siempre.

---

## 2. El bucle de juego

Un bucle corto que se repite durante la partida:

1. **Explorar** la azotea: correr, saltar, buscar chispas, esquivar trampas.
2. **Conseguir la chispa**: recogerla o **robársela** a quien la lleve embistiéndolo.
3. **Llevarla a la antena / estación de carga**: cada entrega da batería (vida).
4. **Pelear** si te atrapa un rival: la embestida decide quién se queda con la chispa.
5. **Subir** de nivel mientras el edificio se hunde → vuelve al paso 1.

Y al final de la partida, la **pantalla final**: ¿llegó Luciérnaga a la antena?

---

## 3. Las reglas con números

> Todos los números viven en **`src/config.ts`** (decisión de la sesión 3): para
> cambiar cómo se siente el juego se cambia un número, no se busca en el código.
> Los marcados con 🎯 son los que ya trae el curso; los demás son mi propuesta
> inicial y se ajustan probando.

### El robot (Luciérnaga)

| Número | Valor inicial | Nota |
|--------|---------------|------|
| Velocidad máxima | 8 m/s | 🎯 `config.ts` |
| Salto | impulso fijo, ~1,5 m de alto | 🎯 `config.ts` |
| Gravedad | la de Rapier por defecto | 🎯 `config.ts` |
| Aceleración / frenada | arranca suave, frena en ~0,2 s | 🎯 sesiones 3-4 |
| Vidas | **3** | ⚡ Mío: perder todas = fuera de la partida |
| Batería (vida) | barra 0-100 | ⚡ Mío: **la batería ES la vida** |

### La chispa

| Número | Valor inicial | Nota |
|---------|---------------|------|
| Recogida | tocarla (radio ~1,5 m) | 🎯 |
| Qué hace | da batería (recarga la barra de vida) | 🎯 «la chispa se coge y da batería» |
| Entrega | llevarla a la antena = punto y batería llena | ⚡ Mío (antena en hito 1) |
| Robo | embestir al portador → la chispa es tuya | 🎯 sesión 4 |
| Inmunidad tras robo | **1,4 s** | 🎯 sesión 4 (estaba en `config.ts`) |
| Trampa de caída | caer de la azotea = perder la chispa y reaparecer | ⚡ Mío (tu opción 4) |

### Combate y vidas

| Número | Valor inicial | Nota |
|--------|---------------|------|
| Embestida | Mayúsculas (o clic) | 🎯 sesión 4 |
| Golpe de embestida | empuja al rival y le resta batería | ⚡ Mío |
| Pierdes toda la batería | pierdes **1 vida** y reapareces con batería media | ⚡ Mío |
| Vidas = 0 | eliminado, espectador hasta el final | ⚡ Mío |
| **Duelo** (futuro) | agarrarte con un rival → pelea breve; el perdedor pierde una vida | ⚡ Tu opción 3, **después del hito 1** |

### La partida

| Número | Valor inicial | Nota |
|--------|---------------|------|
| Rivales de IA | **3** (novato, medio, agresivo) | 🎯 sesión 4 + tu opción 1 |
| Duración | **sin reloj**: la partida acaba cuando alguien llega a la antena o el edificio se hunde | ⚡ Mío (tu decisión) |
| Antena | meta final, en la azotea | ⚡ Mío (ya en el hito 1) |
| Niveles (futuro) | 3-5 min por nivel; **se empieza por los 2 últimos** (junto a la azotea) | ⚡ Tu opción: ampliable en Navidad |
| Multijugador (v1.0) | **meta de 8-10 jugadores en red** | ⚡ Tu decisión, a confirmar en las sesiones 5-6 |

---

## 4. Controles

Tal cual los trae el curso (sesiones 3 y 4), ya unificados en `src/nucleo/entrada.ts`:

| Acción | Teclado | Ratón | Mando |
|--------|---------|-------|-------|
| Moverse | WASD o flechas | — | Stick izquierdo |
| Saltar | Espacio | — | A |
| Embestir | Mayúsculas | Clic | X |
| Cámara | Q / E | Girar (clic para capturarlo) | Stick derecho |

- El movimiento es **relativo a la cámara**: W siempre es «hacia donde miras».
- Saltar y embestir son **pulsaciones**: solo valen en el paso en que se pulsan.
- El resto del juego no sabe qué dispositivo hay (misma `Entrada` para los tres).

---

## 5. Filtro de alcance

Lo que se decide que **SÍ** se hace y cuándo, y lo que queda **FUERA** (heredado
de la sesión 1, con los ajustes que hemos ido tomando):

### Hito 1 · sesión 4 (mínimo jugable)

- [ ] Un robot que corre, salta y embiste por la azotea.
- [ ] La chispa se coge y da **batería** (= vida, 3 vidas).
- [ ] **La antena como meta**: se puede ganar llegando con la chispa.
- [ ] Rivales del ordenador (3) para probarlo solo.
- [ ] Cuenta atrás inicial, embestidas, caídas, turbos, marcador y pantalla final.
- [ ] Escenario y personaje de las sesiones 2 y 3 (azotea de Blender, RobotExpressive).

### Versión 1.0 · sesiones 5-8

- [ ] Salas en red (meta: 8-10 jugadores), anfitrión con autoridad, interpolación,
      reconexión.
- [ ] **Duelo** al agarrarte con un rival (pelea breve; el perdedor pierde una vida).
- [ ] Niveles por plantas con el **edificio hundiéndose**: se empieza por los
      **2 últimos niveles** (junto a la azotea); más niveles en Navidad si el
      resultado gusta.
- [ ] Agua que cubre la ciudad al final (pantalla final con Luciérnaga / Relámpago).
- [ ] Ranking guardado, menú, marcador, sonido, móvil y mando.

### Ampliaciones abiertas (Navidad o después)

- [ ] Trampas de historia: escaleras que se rompen, chispas de cables sueltos.
- [ ] Resto de niveles (de la calle inundada a la azotea).
- [ ] Personalizar robots (aquí **solo color**, lo puso el profesor en «fuera»).

### Fuera (no se hace)

- [ ] Varios escenarios con distinto aspecto (los niveles son el **mismo** edificio
      partido por plantas, no escenarios nuevos).
- [ ] Chat, espectadores, servidor propio que arbitre.

---

## 6. Resumen para una frase de venta

> Un robot abandonado en una azotea inundada corre con la última chispa de la
> ciudad hacia una antena sin batería, embistiendo a los robots que se la
> quieren robar. Si llega, alguien viene a buscarlo. Si no, el agua se queda
> para siempre.

---

## 7. Historial de cambios

| Fecha | Quién | Qué cambió |
|-------|-------|------------|
| 2026-11-28 | Juan Manuel Tudo | Versión 0.1: historia (terremoto, tsunami, Luciérnaga, Relámpago, antena), batería = vida con 3 vidas, antena ya en el hito 1, sin reloj, 3 rivales diferenciados, duelo y niveles aplazados, meta 8-10 en red. Decisiones tomadas por preguntas en OpenCode. |
