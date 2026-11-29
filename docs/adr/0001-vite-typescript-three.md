# ADR-0001: Three.js + Vite + TypeScript, sin motor ni framework

- Estado: aceptada
- Fecha: 2026-11-28
- Autor/a: Juan Manuel Tudo
- Sesión: 01

## Contexto

El Proyecto 3 (Chispa) es un juego 3D multijugador para el navegador que se
desarrolla con ayuda de IA. Hay que elegir con qué se construye y mantener esa
decisión 8 sesiones: si se cambia a mitad de curso, se reescribe todo. Además,
el agente de IA trabaja directamente sobre el código, así que cuanto más
documentado y común sea el stack, más acierta.

## Decisión

Vite sirve y compila, TypeScript en modo estricto pone los tipos y Three.js
dibuja. Sin motor de juego (Godot, Unity web) ni framework (React, Babylon.js
como capa superior). El resultado son ficheros estáticos que caben en
cualquier servidor (`vite.config.ts` con `base: "./"` desde el principio).

## Alternativas consideradas

1. Babylon.js.
   - A favor: motor completo con físicas, GUI y controles incluidos.
   - En contra: menos documentación y comunidad que Three.js; el curso va con
     Three.js, así que el agente acertaría menos.
2. React Three Fiber.
   - A favor: integra el 3D con interfaz declarativa de React.
   - En contra: añade un framework que el curso descarta; más capas que
     explicar al agente y más que mantener.
3. Exportar un motor como Godot.
   - A favor: editor visual, físicas y exportación listos.
   - En contra: el código no sería web/TypeScript; complicaría el
     multijugador con Supabase y las pruebas con Vitest.
4. La elegida: Vite + TypeScript estricto + Three.js.

## Consecuencias

- Positivas: lo más documentado que hay (el agente acierta más); TS estricto
  avisa si el agente se inventa una función que no existe; build estático para
  el servidor del centro; Vitest encaja de serie con Vite.
- Negativas: todo se monta a mano (renderer, cámara, luces, bucle); no hay
  editor visual; las físicas habrá que añadirlas aparte (Rapier, sesión 4).
- Qué haré si cambia: si Three.js se queda corto, se valoraría Babylon.js en un
  ADR nuevo; Vite y TypeScript no se tocan.
