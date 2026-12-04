# Chispa

**Juego 3D multijugador en el navegador** — Proyecto 3 del curso
«Programación con IA» ([aulaenlanube.com/programacion-ia/juego-3d](https://aulaenlanube.com/programacion-ia/)).

La ciudad se ha inundado y solo queda una azotea flotante. Robots que corren
por ella, una chispa que recoger, una antena como meta y el agua que sube.
El escenario es una azotea octogonal con un edificio de dos plantas, dos
terrazas, una torre con ascensor y una isla unida por un puente.

Ahora mismo está la **escena** (sesión 2): azotea, cielo, luz, sombras y HUD.
El robot, las físicas y las reglas llegan en las sesiones 3 y 4.

## Cómo se hace

| Orden | Qué hace |
| --- | --- |
| `npm run dev` | Arrancar el juego en local (http://localhost:5173) |
| `npm run build` | Compilar: `tsc` estricto + `vite build` → `dist/` |
| `npm run preview` | Ver `dist/` servido en local |
| `npm run captura 6` | Abrir el juego sin pantalla y guardar `capturas/captura.png` (el número son segundos de espera) |
| `npm run desplegar` | Publicar en el servidor del centro (con `-- --lista` solo compila y lista, sin subir) |

Para regenerar el escenario (solo si se toca el guion):

```
blender --background --python herramientas/blender/azotea.py
```

Eso vuelve a crear `public/modelos/azotea.glb`. **El binario no se edita a
mano**: lo que cambia es el guion.

## Estructura

- `src/main.ts` — punto de entrada: monta la escena, arranca el bucle.
- `src/config.ts` — **todos los números** del juego. Para ajustar algo se
  cambia un número aquí, no se busca código por todo el proyecto.
- `src/mundo/` — la escena: `escena.ts` (renderizador, cámara, luz, sombras),
  `azotea.ts` (carga del GLB por `userData`), `texturas.ts` (losas en canvas),
  `cielo.ts` (cúpula, niebla, nubes y entorno).
- `src/nucleo/bucle.ts` — el paso fijo de 1/60 s: la lógica piensa siempre lo
  mismo, el dibujo va aparte.
- `herramientas/` — las herramientas del agente: `captura.mjs` (ver el juego
  sin pantalla), `desplegar.mjs` (publicar) y `blender/azotea.py` (construir
  el escenario).
- `public/modelos/` — los `.glb` (azotea; el robot llega en la sesión 3).
- `capturas/` — imágenes que genera `npm run captura`.
- `pruebas/` — las pruebas de las reglas con Vitest (sesión 4).

El detalle de qué va en cada carpeta está en [`AGENTS.md`](AGENTS.md).

## Documentación

- [`docs/diseno.md`](docs/diseno.md) — el diseño del juego (historia, hitos,
  reglas).
- [`docs/adr/adr.md`](docs/adr/adr.md) — las decisiones tomadas y por qué
  (ADR-0001 … ADR-0005).
- [`docs/check/`](docs/check/) — la guía de cada sesión: pasos, prompts,
  tropiezos y comprobaciones.
- [`docs/prompts/prompts.md`](docs/prompts/prompts.md) — registro cronológico
  de los prompts usados con la IA.
- [`CREDITOS.md`](CREDITOS.md) — de dónde sale cada recurso.

## Estado

- **Sesión 2 completada** (2026-12-03): escenario con guion de Blender
  (`azotea.glb`: 93 mallas, 9 074 triángulos, 534 kB tras el lote 3 y el
  repaso de cruces del 2026-12-04), texturas en canvas,
  cielo con nubes instanciadas y HUD de datos. Última captura:
  **188 llamadas de dibujo y 26 020 triángulos**, dentro del presupuesto del
  curso (200 llamadas / 300 000 triángulos).
- **Pendiente**: sesión 3 (robot y personaje) y sesión 4 (físicas con Rapier
  y reglas puras con Vitest).

## Requisitos

- **Node.js + npm** (probado con Node 26 y npm 11).
- **Blender 4.5** solo para regenerar el GLB; no hace falta para jugar.
- La subida al servidor del centro (`npm run desplegar`) funciona con cable,
  dentro del instituto.
