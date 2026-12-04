// La escena: las piezas que necesita cualquier escena de Three.js para verse
// (sesión 1) más la cámara que da vueltas alrededor de la azotea (sesión 2).
// El cubo, el suelo y la rejilla de la sesión 1 los sustituye la azotea.
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { config } from "../config";

/** Las piezas que el bucle necesita para dibujar cada frame. */
export interface Escena {
  escena: THREE.Scene;
  camara: THREE.PerspectiveCamera;
  renderizador: THREE.WebGLRenderer;
  controles: OrbitControls;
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
  camara.position.set(...config.camaraPosicion); // vista de tres cuartos sobre la azotea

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

  // OrbitControls: la cámara que se mueve con el ratón (clic para capturarlo).
  // Mira a media altura, girado hacia el norte: ahí están la isla y el
  // puente; apuntando al centro exacto se salían por el borde de la imagen.
  const controles = new OrbitControls(camara, renderizador.domElement);
  controles.target.set(...config.camaraMirada);
  controles.enableDamping = true; // movimiento con retardo, más suave

  // Al cambiar el tamaño de la ventana hay que recalcular el aspecto:
  // si no, la imagen se deforma (check de «para comprobarlo»).
  const alRedimensionar = (): void => {
    camara.aspect = window.innerWidth / window.innerHeight;
    camara.updateProjectionMatrix();
    renderizador.setSize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener("resize", alRedimensionar);

  escena.add(relleno, sol);

  return { escena, camara, renderizador, controles };
}
