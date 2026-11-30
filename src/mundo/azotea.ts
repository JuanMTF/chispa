// azotea.ts — Paso 3 de la sesión 2: la carga del GLB.
//
// Lee `public/modelos/azotea.glb` (que genera el guion de Blender), activa
// las sombras en todo lo que dibuja, reparte las texturas y devuelve las
// marcas del escenario. Nunca busca un objeto por nombre: solo lee
// `userData`, que es donde el guion escribió las propiedades (ADR-0005).
import * as THREE from "three";
import { GLTFLoader, type GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";
import { aplicarTexturas } from "./texturas";

/** Las propiedades que el guion puso en cada objeto (convenio ADR-0005). */
interface DatosAzotea {
  /** 1 = el objeto choca y entra en las físicas. */
  colision?: number;
  /** Marca un punto especial: aparicion, chispa, turbo, muelle, ascensor, antena. */
  tipo?: string;
  /** Giro en grados (Z de Blender) con el que hay que mirar al aparecer. */
  rotacion?: number;
  /** Cuánto flota sobre el suelo del sitio, en metros. */
  altura?: number;
}

/** Un punto especial del escenario, ya convertido a unidades de Three. */
export interface Marca {
  tipo: string;
  /** Posición mundial en la escena. */
  posicion: THREE.Vector3;
  /** Giro en radianes sobre Y: la orientación al aparecer. */
  rotacion: number;
  /** Altura a la que flota sobre el suelo del sitio. */
  altura: number;
  /** La malla que lleva la marca, cuando va pegada a una (muelle, ascensor). */
  objeto?: THREE.Object3D;
}

/** La azotea cargada: la raíz para añadir a la escena y las marcas del juego. */
export interface Azotea {
  raiz: THREE.Group;
  apariciones: Marca[];
  chispa: Marca;
  turbos: Marca[];
  muelles: Marca[];
  ascensor: Marca;
  antena: Marca;
}

/**
 * Carga el GLB y devuelve la azotea con sus marcas.
 * Todo el recorrido se hace en una sola pasada por la jerarquía: sombras,
 * marcas y texturas, sin volver a visitar nada.
 */
export async function cargarAzotea(): Promise<Azotea> {
  const ruta = `${import.meta.env.BASE_URL}modelos/azotea.glb`;
  let gltf: GLTF;
  try {
    gltf = await new GLTFLoader().loadAsync(ruta);
  } catch (error) {
    throw new Error(
      `No se pudo cargar ${ruta}. ¿Has exportado el escenario con el guion de Blender? (${String(error)})`,
    );
  }

  const raiz = gltf.scene;
  raiz.updateMatrixWorld(true); // los vacíos no tienen malla: calcular su posición mundial una vez

  const apariciones: Marca[] = [];
  const turbos: Marca[] = [];
  const muelles: Marca[] = [];
  let chispa: Marca | undefined;
  let ascensor: Marca | undefined;
  let antena: Marca | undefined;

  raiz.traverse((nodo) => {
    const datos = nodo.userData as DatosAzotea;

    // Sombras en todo lo que dibuja: el sol recorta y la azotea recibe.
    if (nodo instanceof THREE.Mesh) {
      nodo.castShadow = true;
      nodo.receiveShadow = true;
    }

    if (!datos.tipo) return; // es una malla normal: ya está, no es marca
    const marca = crearMarca(nodo, datos);
    switch (datos.tipo) {
      case "aparicion":
        apariciones.push(marca);
        break;
      case "turbo":
        turbos.push(marca);
        break;
      case "muelle":
        muelles.push(marca);
        break;
      case "chispa":
        chispa = marca;
        break;
      case "ascensor":
        ascensor = marca;
        break;
      case "antena":
        antena = marca;
        break;
      default:
        break; // un tipo nuevo del guion que el juego aún no usa: se ignora
    }
  });

  aplicarTexturas(raiz); // losas de hormigón en los materiales suelo y losa

  // Sin estas marcas el juego no puede empezar: avisar aquí, no en mitad de la partida.
  if (apariciones.length === 0) {
    throw new Error("El GLB no trae marcas `aparicion`: ¿se exportó con extras?");
  }
  if (!chispa || !ascensor || !antena) {
    throw new Error("Faltan marcas obligatorias en el GLB (chispa, ascensor o antena).");
  }

  return { raiz, apariciones, chispa, turbos, muelles, ascensor, antena };
}

/** Convierte un nodo del GLB en una marca: posición mundial y giro en radianes. */
function crearMarca(nodo: THREE.Object3D, datos: DatosAzotea): Marca {
  const posicion = new THREE.Vector3();
  nodo.getWorldPosition(posicion);
  return {
    tipo: datos.tipo ?? "sin-tipo",
    posicion,
    // Blender guarda GRADOS sobre Z; el juego gira en RADIANES sobre Y.
    // El número no cambia de signo (el eje Y ya lo invierte el exportador al
    // pasar coordenadas), pero la unidad y el eje sí hay que convertirlos
    // a mano: es el tropiezo «Z→Y» de la sesión.
    rotacion: THREE.MathUtils.degToRad(datos.rotacion ?? 0),
    altura: datos.altura ?? 0,
    objeto: nodo,
  };
}
