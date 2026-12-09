// control.ts — Paso 4 de la sesión 3: EL MOVIMIENTO.
//
// El robot se mueve sobre un suelo imaginario en `config.sueloY` (las
// físicas reales, con paredes, rampas y caídas, llegan en la sesión 4) y se
// gira hacia donde va.
//
// La animación la decide el ESTADO (Decisión 007): este fichero solo dice
// en qué estado está y en qué rumbo va; el clip que suena sale de ahí, así
// sirve igual para el jugador, para los robots remotos y para los bots.
import * as THREE from "three";
import { config } from "../config";
import type { Entrada } from "../nucleo/entrada";
import type { Clip } from "./personaje";

/** En qué está el robot ahora: de aquí sale el clip que suena. */
export type Estado = "reposo" | "andando" | "corriendo" | "saltando" | "embestida";

/** Quien mueve un robot: pídele un paso por cada paso de lógica. */
export interface Control {
  /** El clip que pide el estado actual (para pasárselo al personaje). */
  readonly clip: Clip;
  /** Avanza UN paso (1/60 s): se mueve, gira y actualiza el estado. */
  paso(entrada: Entrada, rumboCamara: number): void;
}

/**
 * Crea el control de un robot sobre su `raiz` (la mueve y la gira él).
 * `rumboCamara` llega en cada paso: es lo que hace que el movimiento sea
 * relativo a la cámara (W = «hacia donde miras»).
 */
export function crearControl(raiz: THREE.Object3D): Control {
  // Velocidad horizontal (metros por segundo) y vertical (el salto).
  let velocidadX = 0;
  let velocidadZ = 0;
  let velocidadY = 0;
  // ¿Toca el suelo? Se calcula contra el suelo imaginario de `config`.
  let enSuelo = raiz.position.y <= config.sueloY;
  // Rumbo que lleva el robot (giro hacia donde va).
  let rumbo = raiz.rotation.y;
  // Cuánto le queda de embestida (0 = no está embistiendo).
  let embestidaRestante = 0;
  let estado: Estado = "reposo";

  const paso = (entrada: Entrada, rumboCamara: number): void => {
    const dt = config.paso;

    // 1 · HACIA DÓNDE QUIERE IR: la petición es relativa a la cámara, así
    //      que W apunta a donde mira la cámara y A/D a sus lados. Después
    //      se normaliza: en diagonal no puede ir más rápido que en recto.
    const adelanteX = -Math.sin(rumboCamara);
    const adelanteZ = -Math.cos(rumboCamara);
    const derechaX = Math.cos(rumboCamara);
    const derechaZ = -Math.sin(rumboCamara);
    let direccionX = entrada.adelante * adelanteX + entrada.lateral * derechaX;
    let direccionZ = entrada.adelante * adelanteZ + entrada.lateral * derechaZ;
    const empuje = Math.hypot(direccionX, direccionZ); // √2 ≈ 1,41 a tope en diagonal
    if (empuje > 0) {
      direccionX /= empuje;
      direccionZ /= empuje;
    }
    // El empuje (0..1) decide además si anda o corre: ANDAR es lo normal
    // (el teclado sin F, el stick a medias) y se pide correr con la tecla
    // F mantenida o el stick a tope (`entrada.correr`).
    const corriendo = entrada.correr;
    const velocidadObjetivo = empuje === 0
      ? 0
      : corriendo ? config.controlVelocidadCorrer : config.controlVelocidadAndar;
    const objetivoX = direccionX * velocidadObjetivo;
    const objetivoZ = direccionZ * velocidadObjetivo;

    // 2 · ACELERACIÓN Y FRENO: la velocidad no salta al objetivo, avanza
    //      hacia él como mucho `aceleración * dt` por paso (eso es la
    //      inercia). Al soltarlo todo manda el freno, que tiene que parar
    //      «en un instante, no en seco».
    const maximo = (velocidadObjetivo === 0 ? config.controlFreno : config.controlAceleracion) * dt;
    const deltaX = objetivoX - velocidadX;
    const deltaZ = objetivoZ - velocidadZ;
    const distancia = Math.hypot(deltaX, deltaZ);
    if (distancia <= maximo) {
      velocidadX = objetivoX;
      velocidadZ = objetivoZ;
    } else {
      const parte = maximo / distancia;
      velocidadX += deltaX * parte;
      velocidadZ += deltaZ * parte;
    }

    // 3 · MOVER: la posición es de la raíz (los pies, en y).
    raiz.position.x += velocidadX * dt;
    raiz.position.z += velocidadZ * dt;

    // 4 · SALTO Y GRAVEDAD: solo se salta desde el suelo, y al caer se
    //      vuelve a apoyar en el suelo imaginario (sin paredes aún: se
    //      atraviesa todo, es lo de la sesión 4).
    if (entrada.saltar && enSuelo) {
      velocidadY = config.controlSalto;
      enSuelo = false;
      embestidaRestante = 0; // nunca salto y embestida a la vez: el salto la corta
    }
    if (!enSuelo) {
      velocidadY += config.controlGravedad * dt;
      raiz.position.y += velocidadY * dt;
      if (raiz.position.y <= config.sueloY) {
        raiz.position.y = config.sueloY;
        velocidadY = 0;
        enSuelo = true;
      }
    }

    // 5 · EMBESTIDA: una pulsación que dura un rato (la misma duración que
    //      el clip Punch). De momento solo cambia la animación: el empuje
    //      de verdad llega con las físicas, en la sesión 4.
    if (entrada.embestir && enSuelo && embestidaRestante <= 0) {
      embestidaRestante = config.embestidaDuracion;
    }
    if (embestidaRestante > 0) {
      embestidaRestante -= dt;
    }

    // 6 · GIRO HACIA DONDE VA: el rumbo deseado es el de la velocidad, y
    //      se acerca como mucho `controlGiro * dt` por paso (tampoco el
    //      giro salta: gira, no teletransporta).
    if (velocidadX !== 0 || velocidadZ !== 0) {
      const rumboDeseado = Math.atan2(-velocidadX, -velocidadZ);
      const diferencia = acortarAngulo(rumboDeseado - rumbo);
      const giro = THREE.MathUtils.clamp(
        diferencia,
        -config.controlGiro * dt,
        config.controlGiro * dt,
      );
      rumbo += giro;
      raiz.rotation.y = rumbo;
    }

    // 7 · EL ESTADO (y de él sale el clip, en `clipDeEstado`).
    if (!enSuelo) {
      estado = "saltando";
    } else if (embestidaRestante > 0) {
      estado = "embestida";
    } else if (empuje === 0) {
      estado = "reposo";
    } else if (corriendo) {
      estado = "corriendo";
    } else {
      estado = "andando";
    }
  };

  return {
    get clip(): Clip {
      return clipDeEstado(estado);
    },
    paso,
  };
}

/** El clip que suena en cada estado (Decisión 007: lo decide el estado). */
function clipDeEstado(estado: Estado): Clip {
  switch (estado) {
    case "reposo":
      return "Idle";
    case "andando":
      return "Walking";
    case "corriendo":
      return "Running";
    case "saltando":
      return "Jump";
    case "embestida":
      return "Punch";
  }
}

/**
 * La diferencia entre dos rumbo en [-π, π]: girar 350° hacia delante es en
 * realidad retroceder 10°, y sin esto el robot daría la vuelta larga.
 */
function acortarAngulo(radianes: number): number {
  return Math.atan2(Math.sin(radianes), Math.cos(radianes));
}
