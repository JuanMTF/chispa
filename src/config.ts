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
  /** Planos de recorte: solo se dibuja lo que queda entre cerca y lejos. */
  cerca: 0.1,
  lejos: 200,

  // ── Luces (sesión 2, paso 6) ─────────────────────────────────────
  /** Luz de relleno: fuerte de más tapa las sombras (tropiezo de la sesión). */
  relleno: 0.3,
  /** Sol: la luz principal, la que da volumen y sombras. */
  sol: 2.3,
  /** De dónde pega el sol: [x, y, z] en metros. OJO: si queda casi en la
   *  dirección de la cámara, las sombras caen escondidas detrás de los
   *  objetos y las caras salen planas (hay que ponerlo de lado). */
  solPosicion: [-14, 18, 16] as const,
  /** Lado del cuadrado del mapa de sombras: tiene que cubrir la azotea entera. */
  sombraLado: 30,
  /** Peso del mapa de entorno (el cielo reflejado): sube → el metal brilla más,
   *  pero demasiado aplana las caras (todo lo tiñe de azul del cielo). */
  entorno: 0.45,

  // ── Cielo (sesión 2, paso 5) ─────────────────────────────────────
  /** Radio de la cúpula del cielo, en metros (tiene que caber en `lejos`). */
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
} as const;
