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

  // ── Luces (paso 4) ──────────────────────────────────────────────
  /** Luz de relleno: fuerte de más tapa las sombras (tropiezo de la sesión 2). */
  relleno: 0.6,
  /** Sol: la luz principal, la que da volumen y sombras al cubo. */
  sol: 2.5,

  // ── Escenario (paso 4) ──────────────────────────────────────────
  /** Lado de la rejilla del suelo, en unidades (1 celda = 1 unidad). */
  rejillaLado: 20,
  /** Lado del plano que recibe la sombra (más grande que la rejilla para que no se corte). */
  sueloLado: 40,

  // ── Acción (paso 4) ─────────────────────────────────────────────
  /** Rad/s que gira el cubo: es velocidad de LÓGICA, no del frame. */
  giroCubo: 1.2,
} as const;
