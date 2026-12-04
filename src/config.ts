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
  /** Vista inicial de tres cuartos sobre la azotea: [x, y, z] en metros.
   *  La Y baja a petición (2026-12-03): a 21 la vista era tan cenital que se
   *  perdían las plantas de abajo y la antena. La mirada pasa al noroeste
   *  porque la isla y el puente (lo nuevo del escenario) están AL NORTE y
   *  desde el sureste los tapaba la torre. */
  camaraPosicion: [-44, 14, -30] as const,
  /** A qué punto mira la cámara al arrancar (el centro de mirada de los
   *  OrbitControls): 1 m de altura y girado al noroeste por lo mismo que la
   *  posición —la isla y el puente están al norte y desde el sureste los
   *  tapaba la torre—. */
  camaraMirada: [0, 1, -12] as const,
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
} as const;
