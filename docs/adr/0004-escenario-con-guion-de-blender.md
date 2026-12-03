# ADR-0004: El escenario, con un guion de Blender

- Estado: aceptada (implementación: guion `herramientas/blender/azotea.py` y GLB hechos, sesión 2)
- Fecha: 2026-11-29
- Autor/a: Juan Manuel Tudo
- Sesión: 02

## Contexto

La sesión 2 necesita el escenario: la azotea flotante de `docs/diseno.md`, con
la cubierta octogonal, la tarima central, dos terrazas con rampa, la torre con
su ascensor, una isla con puente, pilares, cajas, muretes, los muelles y el
decorado. Son unos 4 200 triángulos y 350 kB, y dentro tiene que haber puntos
que el juego distingue (apariciones, chispa, turbo, muelle, ascensor y antena)
y superficies que choquen.

Quien escribe es el agente de IA: no mueve vértices con el ratón. Hace falta
una forma de construir el escenario que él pueda **leer, corregir y rehacer**,
y que deje constancia en git de qué cambió.

## Decisión

El escenario se construye con un **guion de Python para Blender**
(`herramientas/blender/azotea.py`, con `bpy` + `bmesh`) que se ejecuta en
segundo plano y exporta `public/modelos/azotea.glb`.

- **Todas las medidas van como constantes arriba** del guion. Cambiar una
  cifra y reexportar es la única forma de ajustar el escenario.
- El agente **escribe y corrige el guion; no se modela a mano con el ratón**.
- El guion es el que resuelve los tres tropiezos de fábrica: conversión de
  color lineal a sRGB, creación de UVs (proyección de cubo) y eje Z de
  Blender frente al eje Y de Three.js.

Lo que **no** se hace: modelar a mano ni meter geometría en el código del
juego.

## Alternativas consideradas

1. Modelarlo a mano en Blender.
   - A favor: control visual directo, feedback inmediato.
   - En contra: en git solo cambia un binario, no se revisa qué cambió ni por
     qué; el agente no puede hacerlo (no hay interfaz para él); no es
     reproducible: otro equipo no obtiene el mismo resultado.
2. Montarlo con primitivas en el código del juego (`BoxGeometry`, etc.).
   - A favor: no necesita Blender ni paso extra de exportación.
   - En contra: mezcla arte y lógica; miles de líneas de geometría en
     `src/`; sin UVs ni normales bien generadas; no se puede reutilizar fuera
     del juego.
3. Descargar o comprar un GLB hecho.
   - A favor: cero trabajo inicial.
   - En contra: no corresponde a `docs/diseno.md` (octógono, torre, ascensor);
     licencia dudosa; las medidas no se pueden ajustar desde el diseño.
4. La elegida: guion de Blender.

## Consecuencias

- Positivas: las medidas están a la vista y en git se ve el diff; una cifra
  cambia el escenario entero y las piezas dependientes (sube `ALTO_TORRE` y
  la torre, el ascensor y el muelle se ajustan solos); se regenera con una
  orden (`blender --background --python ...`); el código del juego no lleva
  geometría.
- Negativas: **Blender pasa a ser un requisito del equipo** (~380 MB, no está
  en la lista mínima del curso) y sin él no se puede regenerar el GLB; no se
  ve el resultado sin ejecutar el guion; el agente juzga por los números y
  por la captura, no por mirar el modelo.
- Qué haré si cambia: si el escenario necesita trabajo artístico que un guion
  no da (esculpido, pintado a mano), esa parte se modelaría a mano y se
  importaría, dejando en el guion lo estructural.

## Verificación

Hecha el 2026-11-30 (sesión 2):

- `blender --background --python herramientas/blender/azotea.py` genera
  `public/modelos/azotea.glb`: 66 mallas, 1 092 triángulos, 110 kB.
- El guion trae todas las piezas que pide la decisión (cubierta, tarima,
  terrazas con rampa, torre con ascensor, isla con puente, pilares, cajas,
  muretes, muelles y decorado) y sus medidas están como constantes arriba.
- Comprobación de reproducibilidad: subiendo `ALTO_TORRE` de 8 a 10 y
  reexportando, la torre crece y el techo, el muelle y la propiedad
  `altura` del ascensor se recolocan solos (luego se volvió a 8).

Revisada de nuevo el 2026-12-03, tras tres cambios hechos **solo tocando el
guion** (la ampliación del 2026-12-02 y los ajustes del 2026-12-03: escala
×1,5, edificio de 2 plantas, agua más baja, isla más separada con su puente,
obstáculos, antena a bandas, base de la isla y pilares de la base reasignados):

- El mismo comando regenera `public/modelos/azotea.glb`: **83 mallas, 5 262
  triángulos, 342 kB** (10 marcas con `tipo`, ADR-0005).
- Sigue sin meterse geometría a mano en `src/` ni tocar el `.glb`: cada cambio
  fue una constante del guion y una reexportación.
- Reproducibilidad confirmada con dependencias que **no** son cifras fijas:
  `LARGO_PUENTE` se calcula del hueco real por apotema (mide solo el espacio
  entre cubierta e isla) y `NIVEL_AGUA` se deduce de `NUM_PLANTAS` y
  `ALTO_PLANTA`, así que mover `Y_ISLA` o añadir una planta no deja piezas
  sueltas ni rendijas.
- Ajustes de la revisión del 2026-12-03 medidos sobre las cajas del modelo,
  no a ojo: los 8 pilares de la base pasaron del centro de cada cara a las
  **esquinas** (`FASE_PILARES = π/8`, `RADIO_PILARES = RADIO_EDIFICIO + 0,5`),
  con lo que su cara interior queda 0,45 m **dentro** del vértice del muro
  (antes dejaban una rendija de 1,4 m y tapaban la ventana del medio); y la
  isla ganó zócalo + 4 pilares que bajan desde él hasta 0,9 m bajo el agua.
- Presupuesto del curso (200 llamadas / 300 000 triángulos): la última
  captura da **168 llamadas y 18 396 triángulos**.
