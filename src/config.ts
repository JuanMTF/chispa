/**
 * Todos los números del juego en un solo sitio.
 * (Sesión 3, «los números, juntos»): para ajustar cómo se siente el juego se
 * cambia un número aquí, no se busca código por todo el proyecto.
 */
export const config = {
  // ── Bucle (paso 5) ──────────────────────────────────────────────
  /** Segundos que avanza la lógica en cada paso: el juego piensa siempre a 1/60 s. */
  paso: 1 / 60,
  /** Tope de pasos de lógica por frame: evita la «tormenta de pasos» si el equipo se atasca. */
  maxPasosPorFrame: 5,

  // ── Cámara (paso 4) ─────────────────────────────────────────────
  /** Campo de visión en grados: poco = teleobjetivo, mucho = gran angular. */
  fov: 70,
  /** Planos de recorte: solo se dibuja lo que queda entre cerca y lejos.
   *  OJO: `lejos` tiene que superar `cieloRadio` + la distancia de la cámara
   *  al centro (150 + 54 ≈ 204). Con 200 la cara de enfrente de la cúpula se
   *  recortaba y salía un agujero negro en el cielo (hallazgo 2026-12-03). */
  cerca: 0.1,
  lejos: 300,

  // ── Luces (sesión 2, paso 6) ─────────────────────────────────────
  /** Luz de relleno: fuerte de más tapa las sombras (tropiezo de la sesión). */
  relleno: 0.3,
  /** Sol: la luz principal, la que da volumen y sombras. */
  sol: 2.3,
  /** De dónde pega el sol: [x, y, z] en metros. OJO: si queda casi en la
   *  dirección de la cámara, las sombras caen escondidas detrás de los
   *  objetos y las caras salen planas (hay que ponerlo de lado).
   *  Está a la misma escala que el escenario (×1.5). */
  solPosicion: [-21, 27, 24] as const,
  /** Lado del cuadrado del mapa de sombras: tiene que cubrir la azotea entera
   *  (con el puente nuevo, la isla llega a ~47 m del centro). */
  sombraLado: 52,
  /** Hasta dónde llega el mapa de sombras desde el sol: si no alcanza la
   *  esquina más lejana del cuadrado de `sombraLado`, la sombra se corta. */
  sombraLejos: 140,
  /** Compensa el sesgo en caras de canto: sin él, la torre sale rayada.
   *  (Número en metros: con el escenario ×1.5 sube un poco.) */
  normalBias: 0.03,
  // (La vista de tres cuartos de la sesión 2 —`camaraPosicion` y
  //  `camaraMirada`— la sustituye la cámara en tercera persona de la sesión 3:
  //  ver «Cámara en tercera persona» más abajo.)
  /** Peso del mapa de entorno (el cielo reflejado): sube → el metal brilla más,
   *  pero demasiado aplana las caras (todo lo tiñe de azul del cielo). */
  entorno: 0.45,

  // ── Cielo (sesión 2, paso 5) ─────────────────────────────────────
  /** Radio de la cúpula del cielo, en metros: `lejos` tiene que superar
   *  `cieloRadio` + la distancia de la cámara al centro (si no, se recorta). */
  cieloRadio: 150,
  /** Nubes: copias de la misma malla → 48 en UNA sola llamada de dibujo. */
  nubes: 48,
  /** El degradado: cenital (arriba), medio (a media altura) y horizonte. */
  cieloCenital: "#1f5fc4",
  cieloMedio: "#7fb3ea",
  cieloHorizonte: "#dceaff",
  /** La niebla empieza a notarse a `nieblaCerca` y satura en `nieblaLejos`. */
  nieblaCerca: 70,
  nieblaLejos: 190,

  // ── Personaje (sesión 3, vista previa) ──────────────────────────
  /** Altura a la que se normaliza el robot cargado, en metros: el modelo
   *  trae su propia escala (el tropiezo de la sesión: medido en crudo sale
   *  100 veces mayor) y esta cifra lo iguala al suelo sin importar de dónde
   *  venga el GLB. */
  personajeAlto: 1.8,
  /** Dónde sale el robot en la azotea: [x, y, z] en metros (los pies, en y). */
  personajePosicion: [-12, 0, -17] as const,
  /** Color de la vista previa en el material `Main` (cada robot tendrá el suyo). */
  personajeColor: "#f2f2f2",
  /** Segundos de fundido al pasar de una animación a otra (la «Mezcla»
   *  del check: ni un corte seco, medio segundo de cruce). */
  personajeFundido: 0.5,

  // ── Entrada (sesión 3, paso 3) ──────────────────────────────────
  /** Zona muerta del stick del mando: por debajo de este empuje se cuenta
   *  que está quieto (los sticks se solapan un poco solos). */
  entradaZonaMuerta: 0.15,

  // ── Control del robot (sesión 3, paso 4) ────────────────────────
  /** Velocidad al andar, en m/s: el paso normal (teclado sin F, stick a medias). */
  controlVelocidadAndar: 1.8,
  /** Velocidad al correr, en m/s (mantener F, o stick del mando a tope). */
  controlVelocidadCorrer: 5.5,
  /** A partir de qué empuje (0..1) del STICK del mando se pasa de andar a
   *  correr. El teclado no usa este umbral: anda siempre y corre manteniendo
   *  la tecla F (se decide en `entrada.ts`). */
  controlUmbralCorrer: 0.75,
  /** Aceleración máxima, en m/s²: cuánto puede ganar de velocidad por
   *  segundo. Es la «inercia»: la velocidad no salta, sube de golpe. */
  controlAceleracion: 35,
  /** Freno al soltar, en m/s²: tiene que frenar «en un instante, no en
   *  seco» (de 5,5 a 0 en 0,1 s). */
  controlFreno: 55,
  /** Giro máximo hacia donde va el robot, en rad/s. */
  controlGiro: 12,
  /** Impulso del salto, en m/s hacia arriba. */
  controlSalto: 7.5,
  /** Gravedad, en m/s² (negativa: tira hacia abajo). */
  controlGravedad: -22,
  /** El suelo imaginario en el que se apoya el robot, en metros: las
   *  físicas reales (paredes, rampas, caídas) llegan en la sesión 4. */
  sueloY: 0,
  /** Cuánto dura la embestida, en segundos: la misma duración que el clip
   *  Punch (24 fotogramas a 30 fps), para que no se corte a mitad. */
  embestidaDuracion: 0.8,

  // ── Cámara en tercera persona (sesión 3, paso 5) ────────────────
  /** Distancia al jugador, en metros. */
  camaraDistancia: 6.5,
  /** A qué altura sobre los pies mira (más o menos la cabeza). */
  camaraMiradaAlto: 1.5,
  /** Retardo del seguimiento, en 1/s: mayor = más pegada al jugador;
   *  0 = no lo sigue. El avance es un porcentaje del hueco que queda
   *  (exponencial), así el retardo es igual a 60 que a 144 fps. */
  camaraRetardo: 10,
  /** Radianes que gira por píxel que mueves el ratón. */
  camaraSensibilidadRaton: 0.0022,
  /** Radianes por segundo que gira con Q/E o con el stick derecho. */
  camaraGiro: 2.4,
  /** Zoom de la rueda del ratón, en metros por muesca: acerca o aleja sin
   *  cambiar el rumbo (hacia arriba = acercar). */
  camaraZoomPaso: 0.8,
  /** Qué tan cerca y qué tan lejos deja acercar la rueda, en metros. */
  camaraZoomMin: 2.5,
  camaraZoomMax: 12,
  /** Rumbo inicial, en radianes: 0 = mira al norte (-Z). El valor apunta
   *  desde el punto de aparición hacia el centro de la azotea, para abrir
   *  con la isla y la torre de fondo. */
  camaraYawInicial: -2.53,
  /** Inclinación inicial, en radianes: positiva = desde arriba. */
  camaraPitchInicial: 0.35,
  /** Límites de inclinación, en radianes: sin ellos, un empujón del ratón
   *  mandaría la cámara bajo el suelo. */
  camaraPitchMin: -0.1,
  camaraPitchMax: 1.15,
} as const;
