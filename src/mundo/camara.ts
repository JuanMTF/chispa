// camara.ts — Paso 5 de la sesión 3: LA CÁMARA EN TERCERA PERSONA.
//
// Está detrás del personaje y lo sigue con un pequeño retardo. Gira con el
// ratón (clic en el lienzo para capturarlo), con Q/E o con el stick derecho,
// y hace zoom con la rueda del ratón.
//
// El rumbo que lleva lo expone para que el movimiento sea RELATIVO A LA
// CÁMARA: W siempre es «hacia donde miras» (lo usa `src/jugador/control.ts`).
import * as THREE from "three";
import { config } from "../config";
import type { Entrada } from "../nucleo/entrada";

/** La cámara de juego: gírala y síguelo con ella. */
export interface Camara {
  /** Rumbo actual en radianes (0 = norte): el WASD se rige por él. */
  readonly yaw: number;
  /** Gira según la entrada y sigue al objetivo con retardo (cada paso). */
  actualizar(objetivo: THREE.Vector3, entrada: Entrada, dt: number): void;
}

/**
 * Monta la cámara en tercera persona sobre una cámara ya creada y la deja
 * colocada detrás de `inicio` (el punto de aparición) antes del primer frame.
 */
export function crearCamara(camara: THREE.PerspectiveCamera, inicio: THREE.Vector3): Camara {
  // Rumbo (izquierda/derecha) e inclinación (arriba/abajo): la posición
  // sale de estos dos, como una esfera alrededor del punto que se mira.
  // (`number` explícito: `config` es `as const` y sin él el tipo sería el
  // valor literal de partida y no admitiría girar.)
  let yaw: number = config.camaraYawInicial;
  let pitch: number = config.camaraPitchInicial;
  // Distancia al jugador: la mueve la rueda del ratón (zoom), con sus
  // límites; hasta que no se gira, vale la de `config`.
  let distancia: number = config.camaraDistancia;

  // Punto mirado (más o menos la cabeza) y posición deseada de la cámara.
  const mirada = new THREE.Vector3();
  const deseada = new THREE.Vector3();

  /** Recoloca mirada y posición deseadas alrededor del objetivo. */
  const calcular = (objetivo: THREE.Vector3): void => {
    mirada.set(objetivo.x, objetivo.y + config.camaraMiradaAlto, objetivo.z);
    deseada.set(
      mirada.x + Math.sin(yaw) * Math.cos(pitch) * distancia,
      mirada.y + Math.sin(pitch) * distancia,
      mirada.z + Math.cos(yaw) * Math.cos(pitch) * distancia,
    );
  };

  // Colocada ya en su sitio: si no, el primer frame se pintaría desde el
  // origen (dentro del edificio) hasta que el bucle dé su primer paso.
  // El `lookAt` también: sin él, hasta el primer paso de lógica la cámara
  // miraría con su rotación por defecto (hacia -Z) y saldría torcida.
  calcular(inicio);
  camara.position.copy(deseada);
  camara.lookAt(mirada);

  const actualizar = (objetivo: THREE.Vector3, entrada: Entrada, dt: number): void => {
    // Giro: el ratón viene en pixeles y Q/E y el stick en rad/s. Las tres
    // señales apuntan igual: girar a la derecha baja el rumbo.
    yaw -= entrada.miradaX * config.camaraSensibilidadRaton;
    yaw -= entrada.giroX * config.camaraGiro * dt;
    // Subir el ratón o el stick baja la cámara (que mira desde más alto).
    pitch += entrada.miradaY * config.camaraSensibilidadRaton;
    pitch -= entrada.giroY * config.camaraGiro * dt;
    // Sin límites, un empujón la mandaría bajo el suelo.
    pitch = THREE.MathUtils.clamp(pitch, config.camaraPitchMin, config.camaraPitchMax);

    // Zoom de la rueda: acerca o aleja sin tocar el rumbo, siempre
    // entre los límites de `config` (ni dentro del robot ni a infinito).
    distancia = THREE.MathUtils.clamp(
      distancia - entrada.zoom * config.camaraZoomPaso,
      config.camaraZoomMin,
      config.camaraZoomMax,
    );

    calcular(objetivo);
    // Retardo: no salta a la posición deseada, se acerca una fracción del
    // hueco que queda. Es exponencial (1 - e^(-r·dt)) para que el retardo
    // sea el mismo a 60 que a 144 fps.
    const suave = 1 - Math.exp(-config.camaraRetardo * dt);
    camara.position.lerp(deseada, suave);
    camara.lookAt(mirada);
  };

  return {
    get yaw(): number {
      return yaw;
    },
    actualizar,
  };
}
