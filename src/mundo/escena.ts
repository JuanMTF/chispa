// La escena (sesión 1, paso 4): las cuatro piezas que necesita cualquier escena
// de Three.js para verse, más el suelo con rejilla, el cubo y OrbitControls.
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { config } from "../config";

/** Las piezas que el bucle necesita para dibujar cada frame. */
export interface Escena {
  escena: THREE.Scene;
  camara: THREE.PerspectiveCamera;
  renderizador: THREE.WebGLRenderer;
  controles: OrbitControls;
  cubo: THREE.Mesh;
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
  camara.position.set(0, 6, 12);

  // La escena y su fondo (tono oscuro, pero las piezas iluminadas no se ven negras).
  const escena = new THREE.Scene();
  escena.background = new THREE.Color(0x101826);

  // 3 · LUZ DE RELLENO: ilumina todo por igual, sin direcciones y sin sombras.
  // Débil a propósito: si es muy fuerte, tapa las sombras del sol.
  const relleno = new THREE.AmbientLight(0xffffff, config.relleno);

  // 4 · EL SOL CON SOMBRAS: rayos paralelos desde una dirección → da volumen.
  const sol = new THREE.DirectionalLight(0xffffff, config.sol);
  sol.position.set(8, 14, 6);
  sol.castShadow = true;
  // La sombra tiene que cubrir toda la rejilla para que no se corte por los bordes.
  sol.shadow.mapSize.set(2048, 2048);
  sol.shadow.camera.left = -config.rejillaLado;
  sol.shadow.camera.right = config.rejillaLado;
  sol.shadow.camera.top = config.rejillaLado;
  sol.shadow.camera.bottom = -config.rejillaLado;
  sol.shadow.camera.near = 1;
  sol.shadow.camera.far = 60;
  sol.shadow.bias = -0.0005; // evita el ruido de sombra («acne»)

  // Suelo que recibe la sombra del cubo (sin él, la sombra no se ve en la rejilla).
  const suelo = new THREE.Mesh(
    new THREE.PlaneGeometry(config.sueloLado, config.sueloLado),
    new THREE.MeshStandardMaterial({ color: 0x9aa4b2 }),
  );
  suelo.rotation.x = -Math.PI / 2; // de parado a tumbado
  suelo.receiveShadow = true;

  // La rejilla encima del suelo, a ras (1 celda = 1 unidad).
  const rejilla = new THREE.GridHelper(
    config.rejillaLado,
    config.rejillaLado,
    0x4a5568,
    0x2d3748,
  );
  rejilla.position.y = 0.01;

  // El protagonista de la sesión 1: un cubo con sombra, a 1 de altura (descansa en el suelo).
  const cubo = new THREE.Mesh(
    new THREE.BoxGeometry(2, 2, 2),
    new THREE.MeshStandardMaterial({ color: 0xf6ad55 }), // ámbar «chispa»
  );
  cubo.position.y = 1;
  cubo.castShadow = true;

  // OrbitControls: la cámara que se mueve con el ratón (clic para capturarlo).
  const controles = new OrbitControls(camara, renderizador.domElement);
  controles.target.set(0, 1, 0); // mira al centro del cubo
  controles.enableDamping = true; // movimiento con retardo, más suave

  // Al cambiar el tamaño de la ventana hay que recalcular el aspecto:
  // si no, la imagen se deforma (check de «para comprobarlo»).
  const alRedimensionar = (): void => {
    camara.aspect = window.innerWidth / window.innerHeight;
    camara.updateProjectionMatrix();
    renderizador.setSize(window.innerWidth, window.innerHeight);
  };
  window.addEventListener("resize", alRedimensionar);

  escena.add(relleno, sol, suelo, rejilla, cubo);

  return { escena, camara, renderizador, controles, cubo };
}
