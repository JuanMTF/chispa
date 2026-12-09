# ADR-0006: El robot es nuestro (guion propio) en vez de Mixamo o RobotExpressive

- Estado: aceptada
- Fecha: 2026-12-05
- Autor/a: Juan Manuel Tudo
- Sesión: sesión 3

## Contexto

El paso 1 de la sesión 3 pide `public/modelos/robot.glb` y la guía del curso
propone **RobotExpressive** (CC0, esqueleto y 14 animaciones ya hechas). La
decisión 006 de la sesión ya descarta **Mixamo** (cuenta de Adobe y una
licencia que no deja repartir los modelos sueltos). Pero el usuario quiere
aprender a **modelar**, y el diseño (`docs/diseno.md` § «El robot
(Luciérnaga)») necesita un robot doméstico con estilo propio: las fotos de
referencia son un robot blanco tipo Funko con ojos amarillos en modo relax y
un guerrero rojo en combate.

## Decisión

El robot **se modela con un guion de Blender** (`herramientas/blender/
robot.py`): construye las piezas, el esqueleto de 11 huesos y 5 clips —Idle,
Walking, Running, Jump y Punch—, y exporta `public/modelos/robot.glb`. **NO**
se usa RobotExpressive **ni** Mixamo. El material `Main` es el único que el
juego tiñe por jugador (color por jugador; en el multijugador, elección). Los
robots rivales, más genéricos, podrán salir del mismo guion.

## Alternativas consideradas

1. RobotExpressive (lo que trae el curso).
   - A favor: CC0, 14 animaciones listas, ya probado por three.js.
   - En contra: no se aprende a modelar; estilo genérico ajeno a Luciérnaga;
     el usuario pidió diseñar el principal.
2. Modelo generado con IA desde las fotos (Tripo, Meshy…).
   - A favor: rápido y muy parecido a las fotos.
   - En contra: hay que reengancharle animaciones (retarget), revisar la
     licencia y ajustar los triángulos al presupuesto de dibujo.
3. Mixamo (Adobe).
   - Descartado ya en la decisión 006: cuenta de Adobe y licencia que no
     deja repartir los modelos sueltos.

## Consecuencias

- Positivas: `robot.glb` es NUESTRO y se regenera con una orden
  (`blender --background --python herramientas/blender/robot.py`): cambiar
  una medida o un clip es tocar el guion, no un binario (ADR-0004 aplicado
  al personaje), y el estilo es exactamente el del diseño.
- Negativas: las animaciones son más sencillas que las de RobotExpressive
  (5 clips frente a 14) y el guion lo mantenemos nosotros.
- Qué haré si cambia: **plan B** — si las animaciones propias no dan la
  talla, se baja RobotExpressive (CC0) a `public/modelos/robot.glb` y solo
  cambia el GLB: `src/jugador/personaje.ts` no se toca (carga lo que haya y
  valida los clips por nombre).

## Verificación (2026-12-05)

- `blender --background --python herramientas/blender/robot.py` → 2 236
  vértices, 4 340 triángulos, 11 grupos de hueso, 5 clips (Idle, Jump,
  Punch, Running, Walking), 196 kB.
- JSON del GLB leído a mano: 1 skin con 11 articulaciones y 5 animaciones
  (33 canales cada una: 11 huesos × 3 ejes).
- `npx tsc --noEmit` y `npm run build` en verde; captura sin errores con el
  robot de frente —cara negra, ojos y gran sonrisa amarillos emisivos, pose
  Idle con codos semi-doblados y pies de tres dedos en el suelo—.
- Presupuesto de dibujo en verde con la vista general (cámara en su sitio):
  194 llamadas y 35 456 triángulos (presupuesto 200 / 300 000).

### Repaso del 2026-12-05 (mejoras pedidas por el usuario)

Tras ver la primera captura, el usuario pidió tres arreglos —todos en el
guion, sin tocar el juego—:

1. **Pies cuadrados sin dedos** → `_contorno_estadio` + `_prisma_bm`
   construyen un pie de talón redondo con **tres dedos** y hueco entre
   ellos (el hueco se ve solo, sin materiales extra).
2. **Sin codos visibles** → la bola del codo medía lo mismo que el brazo
   (0,075) y quedaba embebida: ahora tiene **0,09** —más ancha que los
   dos cilindros— y en Idle/Walking los antebrazos van a **14°** en vez
   de rectos (`_CODO_REPOSO`).
3. **Sin boca** → `_tubo_bm` dibuja una **gran sonrisa** que recorre una
   parábola sobre la superficie de la cara (calculada sobre la elipse para
   no flotar), con el mismo material emisivo que los ojos: sigue habiendo
   3 materiales y 3 llamadas de dibujo.

Verificado con tres capturas de cerca (cara, pies y lateral de brazo) y el
GLB releído: mismos 3 materiales, 11 huesos y 5 clips.

### Repaso del 2026-12-06 (2.ª tanda pedida el 2026-12-05)

Cinco arreglos, todos en el guion y sin tocar el juego:

1. **Manos sin dedos** → palma + **4 dedos** + pulgar girado 40°, prismas
   con `_contorno_estadio` (el mismo truco que los pies: el hueco se ve
   solo, sin materiales extra).
2. **Sonrisa «obligada»** → **dos labios** con `_puntos_boca` (la
   trayectoria de cada labio se resuelve sobre la elipse de la cara, cuyas
   constantes ahora comparten la malla de la cara y la boca). El LCD/LED
   se descarta: cambiar de expresión exigiría lógica por fotograma fuera
   del guion, y con clips no se puede.
3. **Logo** → el disco de la luz de pecho pasa a ser las **cuatro ventanas
   de Windows** en azul `#0078d4` (4.º material: 4 llamadas para el robot
   entero).
4. **Verde ecológico** → `COLOR_ACENTO #3ddc84` (antes amarillo `#ffd21e`)
   en ojos y labios; el cuerpo sigue blanco, que lo tiñe el juego.
5. **Cuerpo de bidón** → helper nuevo `_revolucion_bm`: perfil de radio
   variable con caderas, cintura, pecho y cantos redondeados, en vez del
   cilindro liso. De paso se quitó `_caja_bm`, que quedó sin uso.

Verificado con tres renders de Cycles (cara, cuerpo y mano, guion temporal
en la carpeta temporal del agente) y con captura del juego: 4 primitivas,
2 994 vértices, 5 800 triángulos, 11 grupos de hueso, 5 clips, 257 kB; en
el juego, **187 llamadas y 38 072 triángulos** (presupuesto 200 / 300 000).

### Repaso del 2026-12-07 (manos redondeadas en agarre suave)

Petición del usuario: «las manos no son naturales, deben ser más
redondeados y funcionales: debe llevar la chispa».

1. **Manos de canto** → palma y dedos dejan de ser prismas: ahora son
   **elipsoides** hechos con `_esfera_bm` (palma, 4 dedos y pulgar), con
   la constante nueva `MANO_AGARRE_GRADOS = 35` —dedos y pulgar girados
   hacia la palma, que mira a **+Y**, hacia donde camina el robot
   (orientación corregida el mismo día, ver el repaso «manos al
   revés»)—: eso deja el hueco del **agarre suave**
   que sujetaría la chispa sin cerrarse del todo. El pulgar sigue opuesto
   a los dedos. Mismas 6 piezas por mano y mismo
   material: siguen siendo 4 primitivas y no suben las llamadas.

Verificado con renders de Cycles de cerca (frontal, lateral y 3/4, con
una esfera verde del tamaño de la chispa anidada en el agarre —a 25° los
dedos no llegaban, se subió a 35°—) y regenerando el GLB: 3 650 vértices,
7 112 triángulos, 11 grupos de hueso, 5 clips, 274 kB; en el juego,
**187 llamadas y 40 696 triángulos** (presupuesto 200 / 300 000).

2. **Dedos «muy cuadrados»** (segunda petición del mismo día: «no se
   han quedado naturales y están muy cuadrados») → los elipsoides
   idénticos pasan a ser **`_dedo_bm(largo, radio)`**: una revolución
   (reutiliza `_revolucion_bm`) cuyo perfil se **adelgaza** desde el
   nudillo hasta la punta, que remata en bole redondo. Cambios:

   - Longitudes y grosores distintos: índice 0,125 · medio 0,135 ·
     anular 0,130 · meñique 0,110 (radios 0,014–0,016). El índice va
     SIEMPRE junto al pulgar (`dx` con el signo del lado).
   - Abanico leve: −2° / 0° / +4° / +7° con el signo del lado.
   - Rotación sobre la **base** del dedo (X = `MANO_AGARRE_GRADOS` −
     180 = −145°), no sobre el centro: la base hace de nudillo y el
     dedo cuelga de la palma; rotado desde el centro quedaba flotando.
   - El pulgar usa `_dedo_bm(0,105, 0,019)` con `PULGAR_AGARRE_GRADOS`
     (agarre + 10°) y 18° de abanico hacia los dedos.
   - Orientación de la palma: aquí se fijó en −Y y el mismo día se
     revirtió a **+Y** —la cara mira a +Y, comprobado por datos de la
     malla—; ver el repaso «manos al revés» más abajo.

   Mismo material y mismas 6 piezas por mano → mismas llamadas.
   Verificado con renders de palma, dorso, lateral y 3/4 (con la chispa
   de prueba en el agarre) y el robot entero; GLB regenerado: 4 090
   vértices, 7 992 triángulos, 316 kB; en el juego, **187 llamadas y
   42 456 triángulos** (presupuesto 200 / 300 000).

### Repaso del 2026-12-07 (manos al revés: la palma va a +Y)

Tercera petición del usuario: «las manos al revés, los dedos gordos van
hacia dentro no hacia fuera».

1. **Diagnóstico por datos, no por renders**: malla deformada con el
   clip Idle en el fotograma 0 —la cara va de Y +0,140 a +0,340 y el
   logo de +0,137 a +0,151—: **la cara mira a +Y** y la cámara del
   juego va en −Y (detrás). Con la palma en −Y los pulgares apuntaban
   hacia el cuerpo y, de espaldas, se veían las palmas.
2. **Dedos hacia la palma en +Y** → rotación sobre la base con
   `MANO_AGARRE_GRADOS − 180` (−145°): se curvan hacia delante, en la
   dirección de la marcha.
3. **Pulgar hacia fuera** → el giro en Y pasa de `signo * 18` a
   **`-signo * 18`**: con el signo directo la punta entraba hacia el
   cuerpo (−X en la mano derecha); con el negado sale hacia +X, en el
   borde exterior de la palma.

Mismo material y mismas 6 piezas por mano → mismas llamadas. GLB
regenerado (4 090 vértices, 7 992 triángulos, 316 kB) y verificado con
renders de lateral, frontal y detrás de la mano más el cenital;
`npx tsc --noEmit` y `npm run build` en verde; `npm run captura` en
verde: **187 llamadas y 42 456 triángulos** (presupuesto 200 /
300 000). No se tocó TypeScript.
