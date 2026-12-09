# Créditos

Registro de qué es de quién en Chispa. Si añades algo externo, apúntalo aquí.

## Del proyecto (nuestro)

| Qué | Cómo se hizo | Dónde está |
| --- | --- | --- |
| El escenario de la azotea (geometría, materiales, marcas) | Generado por guion con Blender 4.5 LTS, sin modelar a mano (ADR-0004) | `herramientas/blender/azotea.py` → `public/modelos/azotea.glb` |
| Las texturas de losas (color, normales, rugosidad) | Pintadas en un `<canvas>` durante el arranque; no se descarga ningún PNG | `src/mundo/texturas.ts` |
| El cielo con degradado, la niebla y las nubes | Degradado en canvas; las 48 nubes son instancias de la misma malla | `src/mundo/cielo.ts` |
| El robot Luciérnaga (malla, esqueleto y 5 clips de animación) | Generado por guion con Blender 4.5 LTS, sin modelar a mano (ADR-0006) | `herramientas/blender/robot.py` → `public/modelos/robot.glb` |
| Resto del código (motor, reglas, interfaz…) | Escrito para el curso | `src/` |

## Herramientas y librerías (de terceros)

| Qué | Licencia | Quién |
| --- | --- | --- |
| Three.js (dibujo 3D) | MIT | three.js authors — https://threejs.org |
| Blender 4.5 LTS (solo para generar el GLB; no se distribuye con el juego) | GPL | Blender Foundation — https://www.blender.org |
| Vite (compilador y servidor) | MIT | Evan You y colaboradores |
| TypeScript | Apache-2.0 | Microsoft |
| Puppeteer (solo para las capturas de prueba; no se distribuye con el juego) | Apache-2.0 | Google |
| RobotExpressive (modelo del robot: esqueleto y 14 animaciones) | CC0 | Ejemplos de three.js — https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/RobotExpressive |

## Curso

- Los enunciados, prompts y decisiones de las sesiones son del curso
  «Programación con IA» (aulaenlanube.com) y del trabajo del alumno.
