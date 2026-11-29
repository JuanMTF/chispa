# ADR-0002: Bucle con paso fijo de 1/60 s para la lógica

- Estado: aceptada
- Fecha: 2026-11-28
- Autor/a: Juan Manuel Tudo
- Sesión: 01

## Contexto

La pantalla no pinta siempre igual: 30, 60 o 144 fps, y un frame puede tardar
16 ms o 80 ms si el equipo va justo. Si el juego avanzara multiplicando por el
tiempo de cada fotograma (dt), en un equipo lento iría distinto que en uno
rápido, las físicas se descontrolarían con los frames largos y, en red
(sesiones 5-6), cada jugador simularía a su ritmo y no podrían sincronizarse.

## Decisión

La lógica avanza a **paso fijo de 1/60 s** (`config.paso`) y el dibujo va
aparte: el bucle acumula el tiempo del frame y ejecuta pasos de lógica mientras
quepa, con un tope de `config.maxPasosPorFrame = 5` por frame (el tiempo
sobrante se descarta). El dibujo se ejecuta una vez por frame con el estado
resultante, y los fps cuentan los frames dibujados, no los pasos de lógica.
Nunca se multiplica la lógica por el dt del frame. Todo explicado en un
comentario en `src/nucleo/bucle.ts`.

## Alternativas consideradas

1. Multiplicar todo por el dt de cada fotograma (lo «obvio»).
   - A favor: código de una línea, sin acumuladores.
   - En contra: el juego va distinto en cada equipo; las físicas se vuelven
     locas con frames largos; imposible simular igual en red. Descartado por el
     curso.
2. Paso fijo sin tope de pasos por frame.
   - A favor: más simple.
   - En contra: un bache de 2 s dispararía 120 pasos de golpe («tormenta de
     pasos») y el juego se quedaría congelado remontando tiempo.
3. La elegida: paso fijo de 1/60 s con tope de 5 pasos por frame y descarte
   del tiempo colgado.

## Consecuencias

- Positivas: idéntico en todos los equipos; en red todos simulan el mismo paso
  (base del anfitrión con autoridad de las sesiones 5-6); las físicas de
  Rapier reciben pasos constantes; los fps cuentan frames, no pasos de lógica.
- Negativas: con el tope, en un frame muy largo se pierde algo de lógica (se
  descarta en vez de ejecutarla); hay que llevar el acumulador y explicarlo.
- Qué haré si cambia: si hace falta precisar el tiempo perdido, se añadiría
  interpolación entre estados (ADR propio); el paso se queda en 1/60.
