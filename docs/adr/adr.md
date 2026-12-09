# ADRs del proyecto · Chispa

Registro de decisiones arquitectónicas (Architecture Decision Records) del juego
**Proyecto 3 · Chispa**. Formato tomado del proyecto `cli-tareas` (`src/tareas/docs/adr/`).

## Qué es un ADR

Una decisión que no es reversible de un plumazo, escrita en una página: por qué
se decidió, qué alternativas se descartaron y qué consecuencias tiene. Se escribe
**cuando se decide**, no después.

## Plantilla (para copiar)

```markdown
# ADR-NNNN: Título corto de la decisión

- Estado: aceptada | propuesta | rechazada | sustituida por ADR-MMMM
- Fecha: AAAA-MM-DD
- Autor/a: Juan Manuel Tudo
- Sesión: sesión NN

## Contexto

Qué situación hay, qué problema hay que resolver y por qué ahora.
[Añade TU situación: qué pasaba antes y quién decide.]

## Decisión

La decisión, en modo indicativo y concreto. Qué se hace y qué NO se hace.

## Alternativas consideradas

1. Alternativa descartada.
   - A favor: ...
   - En contra: ...
2. Otra alternativa.
   - A favor: ...
   - En contra: ...
3. La elegida.

## Consecuencias

- Positivas: ...
- Negativas: ...
- Qué haré si cambia: ...

## Verificación (AAAA-MM-DD)

Cómo se comprobó en la práctica que la decisión funciona (test, captura,
comando ejecutado). Opcional.
```

**Reglas de la casa:**

- Un fichero por ADR cuando haya que detallarlo: `0001-titulo-corto.md`
  (ejemplo real en `cli-tareas/src/tareas/docs/adr/`).
- Mientras tanto, este `adr.md` sirve de índice: se apunta la decisión aquí y
  se detalla en su fichero cuando toque.
- Cada sesión del curso trae sus "Decisiones de la sesión": ese es el material
  que rellena este registro.

## Índice de decisiones

| N.º | Decisión | Sesión | Estado |
|-----|----------|--------|--------|
| 001 | Three.js + Vite + TypeScript (sin motor ni framework) | 01 | aceptada |
| 002 | Bucle con paso fijo de 1/60 s para la lógica | 01 | aceptada |
| 003 | Servidor del centro (mismo origen que Supabase; sin CORS) | 01 | aceptada |
| 004 | El escenario, con un guion de Blender | 02 | aceptada |
| 005 | Propiedades, no nombres (userData, no `caja.001`) | 02 | aceptada |
| 006 | El robot es nuestro: guion propio en vez de Mixamo o RobotExpressive | 03 | aceptada |
| 007 | La animación la decide el estado, no las teclas | 03 | aceptada |
| 008 | Las reglas son lógica pura (sin three, DOM ni red) | 04 | aceptada |
| 009 | Los robots no chocan entre sí: el contacto es la embestida | 04 | aceptada |
| 010 | Los rivales devuelven una intención (mismo motor que el jugador) | 04 | aceptada |
| 011 | La historia va como marco narrativo en `diseno.md`; la mecánica entra por fases | D | aceptada |
| 012 | La batería ES la vida (barra 0-100) con 3 vidas de respaldo | D | aceptada |
| 013 | La antena es la meta final y ya entra en el hito 1; sin reloj | D | aceptada |
| 014 | Embestida primero; el duelo al agarrarse se implanta en la v1.0 | D | aceptada |
| 015 | Niveles por plantas: se empiezan por los 2 últimos; más en Navidad | D | aceptada |
| 016 | Multijugador: meta de 8-10 jugadores en red (a confirmar en sesiones 5-6) | D | propuesta |
| 017 | Controles tal cual el curso: WASD + Espacio + Mayús/clic | D | aceptada |

> Letra **D** = decisión de diseño tomada el 2026-11-28 en la entrevista de
> diseño (ver `docs/diseno.md` §7 Historial). Las 001-010 son del curso.

> ✅ Hecho: ADR-0001 a 0003 (sesión 1), ADR-0004, 0005 (sesión 2) y ADR-0006,
> 0007 (sesión 3) ya tienen fichero propio en esta carpeta (`0001-vite-typescript-three.md`,
> `0002-bucle-paso-fijo.md`, `0003-servidor-del-centro.md`,
> `0004-escenario-con-guion-de-blender.md`, `0005-propiedades-no-nombres.md`,
> `0006-robot-propio-por-guion.md`, `0007-animacion-la-decide-el-estado.md`).
> Pendiente: los ADR-0008 a 0017 (sesión 4 y decisiones de diseño), al
> iniciar esas partes del proyecto.

## Plantilla de fichero por ADR

Cuando un ADR crezca, se guarda como `NNNN-titulo.md` con el formato de arriba.
Ejemplo de nombres reales: `0001-configuracion-externa.md`, `0004-reintentos-ante-saturacion.md`.
