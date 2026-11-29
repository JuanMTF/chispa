// El bucle (sesión 1, paso 5): DOS RELOJES SEPARADOS.
//
// POR QUÉ PASO FIJO DE 1/60 s Y NO MULTIPLICAR POR EL dt DE CADA FRAME:
// La pantalla no pinta siempre igual: 30, 60 o 144 fps, y un frame puede
// tardar 16 ms... o 80 ms si el equipo va justo. Si multiplicáramos el
// movimiento por el dt de cada fotograma:
//   · en un equipo lento el juego iría distinto que en uno rápido;
//   · las físicas se descontrolarían (un frame largo = un salto que atraviesa
//     paredes);
//   · en red (sesiones 5-6), cada jugador simularía a su ritmo y no podrían
//     sincronizarse: todos deben avanzar con el MISMO paso.
// Con paso fijo, la lógica avanza siempre en trozos de 1/60 s: igual en un
// equipo tostado que en uno potente, y en red todos hablan el mismo idioma.
// El dibujo va aparte: pinta lo que hay en ese momento y su velocidad (los
// fps) no toca la lógica.
import { config } from "../config";

/** Un paso de lógica: recibe los segundos a avanzar (siempre 1/60). */
type Logica = (paso: number) => void;
/** Un frame de dibujo: pinta el estado actual, sin modificar la lógica. */
type Dibujo = () => void;
/** Callback opcional para publicar los fps en el HUD (cuentan frames, no pasos). */
type AlActualizarFps = (fps: number) => void;

/**
 * Arranca el bucle del juego con `requestAnimationFrame`.
 * @param logica se ejecuta siempre a pasos de 1/60 s (con tope anti-tormenta).
 * @param dibujo se ejecuta una vez por frame, después de la lógica.
 * @param alActualizarFps publica los fps una vez por segundo (opcional).
 */
export function iniciarBucle(
  logica: Logica,
  dibujo: Dibujo,
  alActualizarFps?: AlActualizarFps,
): void {
  const paso = config.paso;
  let anterior = performance.now(); // reloj de la pantalla, en ms
  let acumulado = 0; // tiempo pendiente de convertir en pasos de lógica
  let frames = 0; // frames dibujados desde la última medición
  let marcaFps = anterior;

  /** Un frame: primero la lógica que quepa, luego se pinta. */
  const frame = (ahora: number): void => {
    requestAnimationFrame(frame); // volver a llamarme cuando toque pintar

    // Reloj de la pantalla: cuánto ha pasado desde el frame anterior.
    acumulado += (ahora - anterior) / 1000; // ms → segundos
    anterior = ahora;

    // LÓGICA: siempre a pasos de 1/60 s, aunque un frame tarde más.
    let pasos = 0;
    while (acumulado >= paso && pasos < config.maxPasosPorFrame) {
      logica(paso);
      acumulado -= paso;
      pasos += 1;
    }
    // Si tras el tope sigue sobrando tiempo (un bache largo), se descarta:
    // mejor perder unos frames de lógica que entrar en «tormenta de pasos».
    if (pasos === config.maxPasosPorFrame) {
      acumulado = 0;
    }

    // DIBUJO: una sola vez por frame, con el estado que dejó la lógica.
    dibujo();

    // FPS: cuentan solo los frames dibujados, no los pasos de lógica.
    frames += 1;
    if (ahora - marcaFps >= 1000) {
      alActualizarFps?.(frames);
      frames = 0;
      marcaFps = ahora;
    }
  };

  requestAnimationFrame(frame);
}
