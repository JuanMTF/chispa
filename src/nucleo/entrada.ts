// entrada.ts — Paso 3 de la sesión 3: LA ENTRADA.
//
// Teclado, ratón y mando acaban en la MISMA estructura `Entrada`: el resto
// del juego no sabe de qué dispositivo viene nada (y más adelante, en red,
// los robots remotos podrán rellenarla a mano sin tocar el control).
//
// Salto y embestida son PULSACIONES: solo valen en el paso en que se pulsan.
// Si no, mantener pulsado Espacio saltaría sin parar (tropiezo de la sesión).
import { config } from "../config";

/** Lo que pide el jugador en un paso de lógica, venga de donde venga. */
export interface Entrada {
  /** Empuje adelante/atrás (-1..1): W/S, flechas o stick izquierdo en Y. */
  adelante: number;
  /** Empuje lateral (-1..1): A/D, flechas o stick izquierdo en X. */
  lateral: number;
  /** true SOLO en el paso en que se pulsa saltar (Espacio o A del mando). */
  saltar: boolean;
  /** true SOLO en el paso en que se pulsa embestir (Mayúsculas, clic o X). */
  embestir: boolean;
  /** true MIENTRAS se pida correr: tecla F mantenida o stick del mando a tope. */
  correr: boolean;
  /** Pixeles que ha girado el ratón en ESTE paso (0 si no giró). */
  miradaX: number;
  miradaY: number;
  /** Giro pedido con Q/E o stick derecho (-1..1): +1 = a la derecha. */
  giroX: number;
  /** Inclinación con el stick derecho (-1..1): +1 = hacia arriba. */
  giroY: number;
  /** Muescas de rueda del ratón en ESTE paso (+ = acercar, - = alejar; 0 si no giró). */
  zoom: number;
}

/** Quien lee los dispositivos: pídele la entrada de cuando en cuando. */
export interface LectorEntrada {
  /** Fotografía los dispositivos para ESTE paso y devuelve lo pedido. */
  paso(): Entrada;
}

/**
 * Monta la entrada sobre un lienzo: el teclado y el ratón se escuchan en la
 * ventana, el clic (que además embiste) captura el ratón en el lienzo para
 * poder girar la cámara moviéndolo, y el mando se lee paso a paso.
 */
export function crearEntrada(lienzo: HTMLCanvasElement): LectorEntrada {
  // Teclas mantenidas (código físico `KeyW`: vale con cualquier idioma).
  const teclas = new Set<string>();
  // Pulsaciones ocurridas desde el último paso, aún sin consumir.
  let saltarPendiente = false;
  let embestirPendiente = false;
  // Mirada del ratón acumulada desde el último paso.
  let miradaX = 0;
  let miradaY = 0;
  // Rueda del ratón acumulada desde el último paso (+ = acercar).
  let zoomRueda = 0;
  // Botones del mando en el paso anterior (para detectar el borde: solo
  // importa el momento en que se pasan a pulsados).
  let mandoAAntes = false;
  let mandoXAntes = false;

  const alPulsar = (evento: KeyboardEvent): void => {
    // La tecla se apunta SIEMPRE: si se cambia de ventana con la tecla
    // pulsada, al volver el navegador la entrega como `repeat` y, sin
    // esto, no volvería a registrarse (quedaría muerta hasta soltarla).
    teclas.add(evento.code);
    // Mantener pulsado no repite la pulsación: el salto es un salto.
    if (evento.repeat) return;
    if (evento.code === "Space") {
      saltarPendiente = true;
      evento.preventDefault(); // que la barra no mueva la página
    }
    if (evento.code === "ShiftLeft" || evento.code === "ShiftRight") {
      embestirPendiente = true;
    }
    // Las flechas mueven la página si no se las calla.
    if (evento.code.startsWith("Arrow")) evento.preventDefault();
  };

  const alSoltar = (evento: KeyboardEvent): void => {
    teclas.delete(evento.code);
  };

  const alPerderFoco = (): void => {
    teclas.clear(); // si el juego pierde el foco con una tecla pulsada, se suelta
  };

  const alClicar = (evento: MouseEvent): void => {
    if (evento.button !== 0) return;
    // El clic hace dos cosas (tabla de controles del diseño): captura el
    // ratón para girar la cámara moviéndolo, y embiste.
    embestirPendiente = true;
    // Si el navegador rechaza la captura (sin ventana, por ejemplo), aquí
    // no pasa nada: se sigue pudiendo girar con Q/E.
    void Promise.resolve(lienzo.requestPointerLock()).catch(() => {});
  };

  const alMoverRaton = (evento: MouseEvent): void => {
    // Solo gira con el ratón quien lo tiene capturado; si no, el cursor
    // está para pulsar el HUD.
    if (document.pointerLockElement !== lienzo) return;
    miradaX += evento.movementX;
    miradaY += evento.movementY;
  };

  // La rueda hace zoom: se acumula aquí y se consume en el siguiente paso,
  // igual que la mirada. Hacia arriba (deltaY < 0) = acercar.
  const alRueda = (evento: WheelEvent): void => {
    zoomRueda -= evento.deltaY;
  };

  window.addEventListener("keydown", alPulsar);
  window.addEventListener("keyup", alSoltar);
  window.addEventListener("blur", alPerderFoco);
  lienzo.addEventListener("mousedown", alClicar);
  window.addEventListener("mousemove", alMoverRaton);
  lienzo.addEventListener("wheel", alRueda, { passive: true });

  const paso = (): Entrada => {
    // ── Mando (si hay uno conectado) ────────────────────────────────
    let adelanteMando = 0;
    let lateralMando = 0;
    let giroXMando = 0;
    let giroYMando = 0;
    let saltarMando = false;
    let embestirMando = false;
    let correrMando = false;

    const mando = encontrarMando();
    if (mando) {
      lateralMando = zonaMuerta(mando.axes[0] ?? 0);
      adelanteMando = -zonaMuerta(mando.axes[1] ?? 0); // arriba = adelante
      giroXMando = zonaMuerta(mando.axes[2] ?? 0);
      giroYMando = -zonaMuerta(mando.axes[3] ?? 0); // arriba = +1 (mira arriba)
      saltarMando = mando.buttons[0]?.pressed ?? false; // A
      embestirMando = mando.buttons[2]?.pressed ?? false; // X
      // El stick a tope corre; a medias, anda (el mismo umbral de `config`).
      correrMando = Math.hypot(lateralMando, adelanteMando) >= config.controlUmbralCorrer;
    }

    // ── Teclado (mantenido) ─────────────────────────────────────────
    let adelante = (teclas.has("KeyW") || teclas.has("ArrowUp") ? 1 : 0)
      + (teclas.has("KeyS") || teclas.has("ArrowDown") ? -1 : 0);
    let lateral = (teclas.has("KeyD") || teclas.has("ArrowRight") ? 1 : 0)
      + (teclas.has("KeyA") || teclas.has("ArrowLeft") ? -1 : 0);
    let giroX = (teclas.has("KeyE") ? 1 : 0) + (teclas.has("KeyQ") ? -1 : 0);
    // Andar es lo normal; correr se pide (tecla F mantenida o stick a tope).
    const correr = teclas.has("KeyF") || correrMando;

    // ── Las pulsaciones: SOLO el paso en que ocurren ────────────────
    const saltar = saltarPendiente || (saltarMando && !mandoAAntes);
    const embestir = embestirPendiente || (embestirMando && !mandoXAntes);
    saltarPendiente = false;
    embestirPendiente = false;
    mandoAAntes = saltarMando;
    mandoXAntes = embestirMando;

    // ── Unir dispositivos: el mando suma donde el teclado no llega ──
    adelante = limitar(adelante + adelanteMando);
    lateral = limitar(lateral + lateralMando);
    giroX = limitar(giroX + giroXMando);

    // ── La rueda: muescas de zoom de ESTE paso ──────────────────────
    // 100 de `deltaY` = una muesca; se limita por seguridad (una rueda
    // loca no puede disparar el zoom de un salto a otro).
    const zoom = Math.max(-3, Math.min(3, zoomRueda / 100));
    zoomRueda = 0;

    const entrada: Entrada = {
      adelante,
      lateral,
      saltar,
      embestir,
      correr,
      miradaX,
      miradaY,
      giroX,
      giroY: giroYMando,
      zoom,
    };
    // La mirada es de ESTE paso: se limpia para el siguiente.
    miradaX = 0;
    miradaY = 0;
    return entrada;
  };

  return { paso };
}

/** El primer mando conectado; si no hay ninguno, null. */
function encontrarMando(): Gamepad | null {
  for (const mando of navigator.getGamepads()) {
    if (mando?.connected) return mando;
  }
  return null;
}

/**
 * Aplica la zona muerta y reajusta el resto al rango 0..1: así el stick
 * quieto se cuenta quieto y el empuje a tope sigue llegando a 1.
 */
function zonaMuerta(valor: number): number {
  const muerta = config.entradaZonaMuerta;
  const modulo = Math.abs(valor);
  if (modulo < muerta) return 0;
  return Math.sign(valor) * ((modulo - muerta) / (1 - muerta));
}

/** Deja un empuje entre -1 y 1 (teclado y mando sumados a la vez). */
function limitar(valor: number): number {
  return Math.max(-1, Math.min(1, valor));
}
