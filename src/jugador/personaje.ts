// personaje.ts — Paso 2 de la sesión 3: EL PERSONAJE.
//
// Carga `robot.glb` UNA vez (la plantilla) y de ella saca todos los
// robots de la partida: cada uno con su propio esqueleto, sus propios
// materiales (de su color) y su propio mezclador de animaciones.
//
// Tres tropiezos de la sesión 3 que evita este fichero:
//   · `clone()` de Three clonaba la malla PERO compartía los huesos: todos
//     los robots se movían a la vez → se usa `SkeletonUtils.clone`.
//   · Los materiales se comparten entre clones: sin copiarlos, todos los
//     robots pintarían del mismo color.
//   · La caja de la malla en reposo no sigue a la animación: sin
//     `frustumCulled = false` el robot desaparecía al salir del encuadre.
import * as THREE from "three";
import { GLTFLoader, type GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";
import { clone as clonarConEsqueleto } from "three/examples/jsm/utils/SkeletonUtils.js";
import { config } from "../config";

/** Los clips que trae `robot.glb` (los que exporta el guion de Blender). */
export type Clip = "Idle" | "Walking" | "Running" | "Jump" | "Punch";

/** Todos los clips que tienen que venir en el GLB, para avisar si falta alguno. */
const CLIPS: readonly Clip[] = ["Idle", "Walking", "Running", "Jump", "Punch"];

/** La plantilla cargada: compartida por todos los robots de la partida. */
let plantilla: GLTF | null = null;

/** Un robot en la escena: su malla y cómo pedirle animaciones. */
export interface Personaje {
  /** Raíz del robot: para añadirla a la escena y colocarla. */
  raiz: THREE.Group;
  /** Pide un clip; si ya está sonando, no hace nada. Fundido de medio segundo. */
  reproducir(clip: Clip): void;
  /** Avanza la animación: se llama en cada paso de lógica (1/60 s). */
  avanzar(paso: number): void;
}

/**
 * Carga `public/modelos/robot.glb` una sola vez (lo genera el guion de
 * Blender). Las llamadas siguientes devuelven la misma plantilla: el GLB
 * se descarga y se decodifica solo una vez para todos los robots.
 */
export async function cargarPlantilla(): Promise<void> {
  if (plantilla) return;
  const ruta = `${import.meta.env.BASE_URL}modelos/robot.glb`;
  try {
    plantilla = await new GLTFLoader().loadAsync(ruta);
  } catch (error) {
    throw new Error(
      `No se pudo cargar ${ruta}. ¿Has exportado el robot con el guion de Blender? (${String(error)})`,
    );
  }
}

/**
 * Crea un robot nuevo a partir de la plantilla: esqueleto, materiales y
 * animación PROPIOS, con el color dado en el material `Main`.
 */
export function crearPersonaje(color: string): Personaje {
  if (!plantilla) {
    throw new Error("Falta la plantilla: llama antes a cargarPlantilla().");
  }

  // Su propio esqueleto: con un clone() simple todos los robots
  // compartirían huesos y se moverían a la vez (tropiezo de la sesión).
  // (El tipo de SkeletonUtils es conservador: en realidad clona la escena,
  // que es un Group de toda la vida.)
  const raiz = clonarConEsqueleto(plantilla.scene) as THREE.Group;
  pintarMateriales(raiz, color);

  // Tamaño: se normaliza a `personajeAlto` midiendo con el esqueleto
  // APLICADO (tropiezo: medida en crudo, el robot salía 100 veces mayor).
  raiz.scale.setScalar(config.personajeAlto / medirAlto(raiz));

  return montarAnimaciones(raiz, plantilla.animations);
}

/**
 * Copia los materiales del clon y tiñe los `Main` con el color dado.
 * Sin copiarlos, todos los robots compartirían el mismo material y al
 * pintar uno se pintarían todos.
 */
function pintarMateriales(raiz: THREE.Object3D, color: string): void {
  raiz.traverse((nodo) => {
    if (!(nodo instanceof THREE.Mesh)) return;
    nodo.castShadow = true;
    nodo.receiveShadow = true;
    // La caja de la malla en reposo no sigue a la animación: sin esto el
    // robot se cortaba solo al salir del encuadre (tropiezo de la sesión).
    nodo.frustumCulled = false;

    const originales = Array.isArray(nodo.material) ? nodo.material : [nodo.material];
    const propios = originales.map((original) => {
      const propio = original.clone();
      // `Main` es el material PBR blanco que exporta Blender: el único que
      // el juego tiñe por jugador (la cara y los ojos no se tocan).
      if (propio.name === "Main" && propio instanceof THREE.MeshStandardMaterial) {
        propio.color.set(color);
      }
      return propio;
    });
    nodo.material = Array.isArray(nodo.material) ? propios : propios[0];
  });
}

/**
 * Altura real del robot en metros, midiendo con el esqueleto APLICADO:
 * `SkinnedMesh.computeBoundingBox` tiene en cuenta los huesos (tropiezo
 * de la sesión: la caja medida «en crudo» no corresponde a lo que se ve).
 */
function medirAlto(raiz: THREE.Object3D): number {
  raiz.updateMatrixWorld(true);
  const caja = new THREE.Box3();
  raiz.traverse((nodo) => {
    if (!(nodo instanceof THREE.SkinnedMesh)) return;
    nodo.skeleton.update(); // los huesos al día antes de medir
    nodo.computeBoundingBox(); // caja con el esqueleto aplicado
    caja.union(nodo.boundingBox.clone().applyMatrix4(nodo.matrixWorld));
  });
  const alto = caja.max.y - caja.min.y;
  if (alto <= 0) {
    throw new Error("No se pudo medir el robot: ¿el GLB trae esqueleto?");
  }
  return alto;
}

/**
 * Monta el mezclador de animaciones del robot y devuelve sus funciones.
 * El personaje SOLO decide cuál suena y cuánto pesa cada uno: los clips
 * y sus fotogramas viven en `robot.glb` (guion de Blender).
 */
function montarAnimaciones(raiz: THREE.Group, clips: readonly THREE.AnimationClip[]): Personaje {
  const mezclador = new THREE.AnimationMixer(raiz);
  const acciones = new Map<string, THREE.AnimationAction>();
  for (const clip of clips) {
    const accion = mezclador.clipAction(clip);
    // Jump y Punch son de UNA SOLA VEZ: al terminar vuelven al reposo.
    if (clip.name === "Jump" || clip.name === "Punch") {
      accion.setLoop(THREE.LoopOnce, 1);
      accion.clampWhenFinished = true;
    }
    acciones.set(clip.name, accion);
  }
  const faltan = CLIPS.filter((nombre) => !acciones.has(nombre));
  if (faltan.length > 0) {
    throw new Error(
      `Al robot le faltan clips: ${faltan.join(", ")}. ¿Se exportó con modo ACTIONS?`,
    );
  }

  let sonando: THREE.AnimationAction | null = null;

  /** Pide un clip y funde desde el que estaba sonando (la «Mezcla»). */
  const reproducir = (clip: Clip): void => {
    const nueva = acciones.get(clip);
    if (!nueva || nueva === sonando) return;
    if (sonando) sonando.fadeOut(config.personajeFundido);
    nueva.reset().fadeIn(config.personajeFundido).play();
    sonando = nueva;
  };

  // Un clip de una sola vez termina y vuelve SOLO al reposo.
  mezclador.addEventListener("finished", (evento) => {
    if (sonando === evento.action && evento.action.loop === THREE.LoopOnce) {
      reproducir("Idle");
    }
  });

  return {
    raiz,
    reproducir,
    avanzar: (paso: number): void => {
      mezclador.update(paso);
    },
  };
}
