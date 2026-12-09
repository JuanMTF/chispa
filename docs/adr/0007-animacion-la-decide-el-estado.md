# ADR-0007: La animación la decide el estado, no las teclas

- Estado: aceptada
- Fecha: 2026-12-06
- Autor/a: Juan Manuel Tudo
- Sesión: sesión 3

## Contexto

La sesión 3 trae la entrada (teclado, ratón y mando) y un personaje con 5
clips (Idle, Walking, Running, Jump, Punch). Si cada animación se eligiera
mirando «¿está pulsada la W?», la lógica de presentación quedaría pegada a
los dispositivos: cuando entren los bots del ordenador (sesión 4) y los
robots remotos (sesión 5), tendrían que fingir teclas para animarse.

## Decisión

El movimiento se reduce a un **estado** —`reposo`, `andando`, `corriendo`,
`saltando`, `embestida`— que calcula `src/jugador/control.ts`, y de ese
estado sale el clip que suena (`clipDeEstado`, que devuelve `Idle`,
`Walking`, `Running`, `Jump` o `Punch`). Las piezas quedan separadas:

- `src/nucleo/entrada.ts` solo dice **qué se pulsa** (no anima nada).
- `src/jugador/control.ts` dice **en qué estado está** (lógica pura: sin
  three de dibujo, sin DOM, sin red).
- `src/jugador/personaje.ts` solo **mezcla** lo que le piden.

Nadie mira teclas para elegir animación.

## Alternativas consideradas

1. Que `main.ts` lea la `Entrada` y escoja el clip (W → Walking, Espacio → Jump).
   - A favor: un fichero menos.
   - En contra: cada dispositivo o fuente nueva obliga a repetir la tabla;
     la animación queda acoplada al dispositivo.
2. Que el personaje decida por su cuenta (velocidad, aire…).
   - A favor: el personaje ya sabe cómo va.
   - En contra: mezcla «cómo se mueve» con «cómo se pinta»; la información
     la tiene el control, que es lógica pura y se puede probar sin dibujar.
3. La elegida: el control publica el estado y su clip; el personaje funde.

## Consecuencias

- Positivas: bots y robots remotos se animan con solo decir su estado; las
  reglas de la sesión 4 podrán leer el estado sin saber qué teclas hay.
- Negativas: un estado más que mantener al añadir comportamientos (p. ej.
  el turbo de la sesión 4 → `corriendo` con el clip Running).
- Si cambia: con más clips (turbo, caída), se añade el estado y su caso en
  `clipDeEstado`; la entrada y el personaje no se tocan.

## Verificación (2026-12-06)

`npx tsc --noEmit` y `npm run build` en verde. Fotos con Chromium sin
ventana (guion temporal de puppeteer): el estado cambia solo —Idle al
arrancar, Running al mantener W, Jump con Espacio, Punch con Mayúsculas y
vuelta a Idle— y la escena vuelve al mismo sitio al terminar (diferencia
media 0,01-0,04 / 255 entre la foto antes y la de después).
