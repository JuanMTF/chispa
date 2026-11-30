// cielo.ts — Paso 5 de la sesión 2: cielo, niebla, nubes y entorno.
//
// Cuatro piezas:
//   · la CÚPULA: una esfera enorme vista por dentro, con un degradado
//     pintado en un <canvas> (nada descargado);
//   · la NIEBLA: del color del horizonte, para que lo lejano se funda con el cielo;
//   · las NUBES: 48 copias de la MISMA malla con InstancedMesh → una sola
//     llamada de dibujo. Si cada nube fuera un objeto suelto serían 48 llamadas
//     (y 4800 no darían abasto: es el concepto «muchos objetos, uno solo»);
//   · el ENTORNO: el mismo cielo convertido en mapa de reflejo, para que los
//     materiales metálicos tengan algo que devolver (si no, salen negros).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { config } from "../config";

/**
 * Monta el cielo entero dentro de la escena.
 * Se pasa el renderizador porque el mapa de entorno se genera con él (paso 6).
 */
export function crearCielo(escena: THREE.Scene, renderizador: THREE.WebGLRenderer): void {
  escena.add(cupula(), nubes());

  // La niebla pinta lo lejano del tono del horizonte: los bordes de la azotea
  // y las nubes lejanas se funden con el cielo en lugar de cortarse en seco.
  escena.fog = new THREE.Fog(config.cieloHorizonte, config.nieblaCerca, config.nieblaLejos);

  // El cielo reflejado: la torre, los pilares y las tuberías dejan de verse
  // negros al tener algo que devolver (mapa de entorno con PMREM).
  escena.environment = entornoCielo(renderizador);
  escena.environmentIntensity = config.entorno;
}

/** El lienzo del degradado: cenital arriba, horizonte abajo.
 * Lo comparten la cúpula y el mapa de entorno, así el reflejo es el cielo
 * que se ve. `v = 1` (arriba) es el borde superior del canvas. */
function lienzoDelCielo(): HTMLCanvasElement {
  const lienzo = document.createElement("canvas");
  lienzo.width = 4;
  lienzo.height = 256;
  const contexto = lienzo.getContext("2d");
  if (!contexto) throw new Error("El navegador no da un contexto 2D para el cielo.");

  const degradado = contexto.createLinearGradient(0, 0, 0, 256);
  // Con una sola parada el azul se queda en lo más alto y el cielo se ve
  // lavado; el tono medio baja el color hasta unos 30° sobre el horizonte.
  degradado.addColorStop(0, config.cieloCenital);
  degradado.addColorStop(0.35, config.cieloMedio);
  degradado.addColorStop(0.52, config.cieloHorizonte); // el horizonte (v = 0.48) ya es llano
  degradado.addColorStop(1, config.cieloHorizonte);
  contexto.fillStyle = degradado;
  contexto.fillRect(0, 0, 4, 256);
  return lienzo;
}

/** La cúpula: el degradado del canvas colgado de una esfera vista por dentro. */
function cupula(): THREE.Mesh {
  const textura = new THREE.CanvasTexture(lienzoDelCielo());
  textura.colorSpace = THREE.SRGBColorSpace;

  // MeshBasicMaterial: el cielo no se ilumina, es él mismo la luz que se ve.
  // `fog: false` para que la niebla no tiña la propia cúpula, y BackSide
  // porque se ve desde dentro.
  const material = new THREE.MeshBasicMaterial({
    map: textura,
    side: THREE.BackSide,
    fog: false,
  });
  return new THREE.Mesh(new THREE.SphereGeometry(config.cieloRadio, 32, 16), material);
}

/**
 * Mapa de entorno: el cielo en forma de reflejo, listo para PBR.
 * Un material metálico sin entorno no tiene qué reflejar y se ve negro
 * (tropiezo de la sesión 2). PMREM convierte el degradado en el formato
 * que los materiales estándar leen.
 */
function entornoCielo(renderizador: THREE.WebGLRenderer): THREE.Texture {
  const cielo = new THREE.CanvasTexture(lienzoDelCielo());
  cielo.colorSpace = THREE.SRGBColorSpace;
  cielo.mapping = THREE.EquirectangularReflectionMapping;

  const pmrem = new THREE.PMREMGenerator(renderizador);
  const mapa = pmrem.fromEquirectangular(cielo).texture;
  pmrem.dispose();
  cielo.dispose(); // el PMREM ya se comió el original
  return mapa;
}

/** La malla de una nube: cuatro bolas unidas, achatadas por arriba. */
function nubeGeometria(): THREE.BufferGeometry {
  const bolas = [
    bola(1.2, 0, 0, 0),
    bola(0.9, 1.1, 0.1, 0),
    bola(0.8, -1.0, 0.05, 0.2),
    bola(0.7, 0.3, 0.4, -0.6),
  ];
  const unida = mergeGeometries(bolas);
  for (const b of bolas) b.dispose(); // la unión ya copió los datos
  if (!unida) throw new Error("No se pudieron unir las bolas de la nube.");
  return unida;
}

/** Una bola desplazada, con pocos segmentos: la silueta estilizada basta. */
function bola(radio: number, x: number, y: number, z: number): THREE.BufferGeometry {
  const geo = new THREE.SphereGeometry(radio, 6, 4);
  geo.translate(x, y, z);
  return geo;
}

/** Las 48 nubes repartidas en el cielo, todas en una sola llamada. */
function nubes(): THREE.InstancedMesh {
  const material = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: 1, // nube mate: no brilla
    metalness: 0,
  });
  const nubes = new THREE.InstancedMesh(nubeGeometria(), material, config.nubes);

  const matriz = new THREE.Matrix4();
  const posicion = new THREE.Vector3();
  const escala = new THREE.Vector3();
  const giro = new THREE.Quaternion();
  const ejeArriba = new THREE.Vector3(0, 1, 0);

  for (let i = 0; i < config.nubes; i += 1) {
    // Anillo alto alrededor de la azotea: por encima de la cámara, para que
    // no tape la vista ni se cruce con ella al girar.
    const angulo = Math.random() * Math.PI * 2;
    const radio = 60 + Math.random() * 80;
    posicion.set(Math.cos(angulo) * radio, 24 + Math.random() * 30, Math.sin(angulo) * radio);

    // Misma malla, tamaños distintos: el achatado vertical da forma de nube.
    escala.set(4 + Math.random() * 7, 0, 4 + Math.random() * 7);
    escala.y = escala.x * 0.5;
    giro.setFromAxisAngle(ejeArriba, Math.random() * Math.PI * 2);

    matriz.compose(posicion, giro, escala);
    nubes.setMatrixAt(i, matriz);
  }
  nubes.instanceMatrix.needsUpdate = true;
  // Sin esto, Three miraría solo la malla original (en el origen) y descartaría
  // las instancias que quedan fuera de la vista de la cámara.
  nubes.computeBoundingSphere();
  return nubes;
}
