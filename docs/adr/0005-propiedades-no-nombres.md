# ADR-0005: Propiedades, no nombres

- Estado: aceptada (implementación: guion y `src/mundo/azotea.ts` hechos, sesión 2)
- Fecha: 2026-11-29
- Autor/a: Juan Manuel Tudo
- Sesión: 02

## Contexto

El juego tiene que encontrar dentro del GLB los puntos especiales (aparición,
chispa, turbo, muelle, ascensor y antena) y las superficies que chocan. La
solución «de libro» es buscarlos por nombre:
`escena.getObjectByName("Muelle01")`.

El problema es que los nombres no son fiables en Blender: al duplicar un
objeto, Blender lo renombra solo (`caja`, `caja.001`, `caja.002`), y el
exportador glTF puede limpiar o alterar los nombres. Un nombre se rompe al
mover, duplicar o reexportar; además, si alguien renombra un objeto en
Blender, el juego deja de encontrarlo **sin que salga ningún error**.

## Decisión

La comunicación entre el escenario y el juego se hace por **propiedades
personalizadas** (que el exportador convierte en *extras* y Three.js recibe en
`userData`), nunca por nombre:

- `colision = 1` → el objeto choca y entra en las físicas.
- `tipo` → en **vacíos** (empties) que marcan un punto especial:
  `aparicion`, `chispa`, `turbo`, `muelle`, `ascensor`, `antena`.
- `altura` u otros datos que el juego necesite, también como propiedad.

El guion de Blender es quien las escribe y `src/mundo/azotea.ts` quien las
lee. **Ningún código del juego busca objetos por nombre.**

## Alternativas consideradas

1. Buscar por nombre (`getObjectByName`).
   - A favor: sin maquinaria extra; el nombre se lee en el código.
   - En contra: Blender renombra al duplicar y el exportador limpia nombres;
     un cambio en Blender rompe el juego en silencio.
2. Marcarse en la jerarquía (carpetas/padres con significado).
   - A favor: ordena la escena y se ve en el panel de Blender.
   - En contra: mismo problema al mover o duplicar, y el exportador puede
     aplanar la jerarquía; sigue sin ser un dato, es una posición.
3. La elegida: propiedades → `userData`.

## Consecuencias

- Positivas: duplicar un objeto **conserva sus propiedades**, que es justo lo
  que hace frágil al nombre; el dato viaja con el objeto hasta el juego; el
  convenio queda escrito en dos sitios claros (el guion que escribe y
  `azotea.ts` que lee); un error de nombre pasa a ser imposible.
- Negativas: hay que acordarse de marcar cada objeto al crearlo — un objeto
  sin propiedad es **invisible para el juego** y no avisa; hay que mantener
  sincronizado el vocabulario de `tipo` entre el guion de Blender y el juego;
  los vacíos no dibujan, así que en pantalla no se ven dónde están.
- Qué haré si cambia: si la lista de `tipo` crece, se centraliza en
  `src/config.ts` (los valores de `tipo` son datos del juego, no del arte).

## Verificación

Hecha el 2026-11-30 (sesión 2):

- El GLB trae 75 de sus 76 nodos con `extras` (`colision`, `tipo`,
  `rotacion`, `altura`), leídos con un script que mira el JSON del binario.
- `src/mundo/azotea.ts` recorre la jerarquía **una sola vez** y clasifica las
  marcas por `userData.tipo`; en todo el juego no hay ni una llamada a
  `getObjectByName`.
- Robustez: un `tipo` nuevo que aparezca en el guion se ignora sin romper,
  y si falta una marca obligatoria (`aparicion`, `chispa`, `ascensor` o
  `antena`) la carga falla con un mensaje claro.
