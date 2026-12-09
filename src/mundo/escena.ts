// La escena: las piezas que necesita cualquier escena de Three.js para verse
// (sesión 1). El cubo, el suelo y la rejilla los sustituye la azotea (sesión
// 2) y la cámara que miraba la azotea la sustituye la de tercera persona
// (sesión 3, `src/mundo/camara.ts` es quien la coloca y la mueve).
import * as THREE from "three";
import { config } from "../config";

/** Las piezas que el bucle necesita para dibujar cada frame. */
export interface Escena {
  escena: THREE.Scene;
  camara: THREE.PerspectiveCamera;
  renderizador: THREE.WebGLRenderer;
}

/**
 * Monta la escena completa dentro del contenedor dado.
 * Las 4 piezas: renderer (quien dibuja), cámara en perspectiva (desde dónde),
 * luz de relleno (que nada quede negro) y un sol con sombras (volumen).
 */
export function crearEscena(contenedor: HTMLElement): Escena {
  // 1 · QUIEN DIBUJA: convierte la escena en la imagen del lienzo.
  const renderizador = new THREE.WebGLRenderer({ antialias: true });
  renderizador.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderizador.setSize(window.innerWidth, window.innerHeight);
  renderizador.shadowMap.enabled = true;
  renderizador.shadowMap.type = THREE.PCFSoftShadowMap; // sombras suaves
  contenedor.appendChild(renderizador.domElement);

  // 2 · DESDE DÓNDE: cámara en perspectiva → lo lejano se ve más pequeño.
  const camara = new THREE.PerspectiveCamera(
    config.fov,
    window.innerWidth / window.innerHeight,
    config.cerca, // solo se dibuja lo que queda entre los dos planos
    config.lejos,
  );
  // La coloca `src/mundo/camara.ts` (tercera persona), antes del primer frame.

  // La escena y su fondo (tono oscuro, pero las piezas iluminadas no se ven negras).
  const escena = new THREE.Scene();
  escena.background = new THREE.Color(0x101826);

  // 3 · LUZ DE RELLENO: ilumina todo por igual, sin direcciones y sin sombras.
  // Débil a propósito: si es muy fuerte, tapa las sombras del sol.
  const relleno = new THREE.AmbientLight(0xffffff, config.relleno);

  // 4 · EL SOL CON SOMBRAS: rayos paralelos desde una dirección → da volumen.
  const sol = new THREE.DirectionalLight(0xffffff, config.sol);
  sol.position.set(...config.solPosicion);
  sol.castShadow = true;
  // El mapa de sombras tiene que cubrir la azotea entera (con el puente, la
  // isla llega a ~47 m del centro): si es más pequeño, se corta en el borde.
  sol.shadow.mapSize.set(2048, 2048);
  sol.shadow.camera.left = -config.sombraLado;
  sol.shadow.camera.right = config.sombraLado;
  sol.shadow.camera.top = config.sombraLado;
  sol.shadow.camera.bottom = -config.sombraLado;
  sol.shadow.camera.near = 1;
  sol.shadow.camera.far = config.sombraLejos;
  sol.shadow.bias = -0.0005; // evita el ruido de sombra («acne»)
  // Compensa el sesgo en caras de canto: sin él, la torre sale rayada.
  sol.shadow.normalBias = config.normalBias;

  // Al cambiar el tamaño de la ventana hay que recalcular el aspecto:
  // si no, la imagen se deforma (check de «para comprobarlo»).
  const alRedimensionar = (): void => {
    camara.aspect = window.innerWidth / window.innerHeight;
    camara.updateProjectionMatrix();
    renderizador.setSize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener("resize", alRedimensionar);

  escena.add(relleno, sol);

  return { escena, camara, renderizador };
}
