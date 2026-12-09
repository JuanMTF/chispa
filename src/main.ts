// Punto de entrada del juego: monta la escena, carga la azotea (sesión 2),
// define la lógica y el dibujo, y arranca el bucle (sesión 1).
import "./estilos/pagina.css";
import * as THREE from "three";
import { config } from "./config";
import { crearControl } from "./jugador/control";
import { cargarPlantilla, crearPersonaje } from "./jugador/personaje";
import { cargarAzotea } from "./mundo/azotea";
import { crearCamara } from "./mundo/camara";
import { crearCielo } from "./mundo/cielo";
import { crearEscena } from "./mundo/escena";
import { crearEntrada } from "./nucleo/entrada";
import { iniciarBucle } from "./nucleo/bucle";

// El lienzo vive en index.html: <div id="app"></div>
const contenedor = document.querySelector<HTMLDivElement>("#app");
if (!contenedor) {
  throw new Error('Falta <div id="app"> en index.html: ahí cuelga el lienzo.');
}

// Las piezas de la escena: renderer, cámara, relleno y sol con sombras.
const mundo = crearEscena(contenedor);

// El cielo (sesión 2, paso 5): cúpula con degradado, niebla y 48 nubes
// instanciadas —estas últimas en una sola llamada de dibujo—, más el mapa
// de entorno con el que los metálicos reflejan (paso 6).
crearCielo(mundo.escena, mundo.renderizador);

// La azotea (sesión 2, paso 3): se lee el GLB y se añade a la escena.
// Al cargar, azotea.ts activa las sombras, aplica las texturas y devuelve
// las marcas (apariciones, chispa, turbos, muelles, ascensor y antena).
const azotea = await cargarAzotea();
mundo.escena.add(azotea.raiz);

// El robot (sesión 3, paso 2): la plantilla se carga UNA vez y de ahí
// saldrán todos los robots; de momento, uno solo de vista previa, teñido
// con el color de `config` y parado en el clip Idle.
await cargarPlantilla();
const robot = crearPersonaje(config.personajeColor);
robot.raiz.position.set(...config.personajePosicion);
mundo.escena.add(robot.raiz);
robot.reproducir("Idle");

// La entrada (sesión 3, paso 3): teclado, ratón y mando acaban en la misma
// `Entrada`; el resto del juego no sabe qué dispositivo hay.
const entrada = crearEntrada(mundo.renderizador.domElement);

// La cámara en tercera persona (paso 5): colocada detrás del punto de
// aparición y siguiendo al robot con retardo. Su rumbo es el que hace que
// W sea «hacia donde miras».
const camaraJuego = crearCamara(
  mundo.camara,
  new THREE.Vector3(...config.personajePosicion),
);

// El control (paso 4): mueve y gira el robot y decide el ESTADO, del que
// sale el clip que suena (Decisión 007). El robot arranca mirando igual
// que la cámara: se ve su espalda, como en todo juego de tercera persona.
robot.raiz.rotation.y = camaraJuego.yaw;
const control = crearControl(robot.raiz);

// LÓGICA: un paso de 1/60 s en orden claro — se lee lo que pide el jugador,
// gira la cámara, se mueve el robot, suena su clip y avanza la animación.
const logica = (paso: number): void => {
  const peticion = entrada.paso();
  camaraJuego.actualizar(robot.raiz.position, peticion, paso);
  control.paso(peticion, camaraJuego.yaw);
  robot.reproducir(control.clip);
  robot.avanzar(paso);
};

// DIBUJO: pinta el estado que dejó la lógica (la cámara ya se colocó en ella).
const dibujo = (): void => {
  mundo.renderizador.render(mundo.escena, mundo.camara);
  publicarDatos();
};

// Contador de fps del HUD: cuenta frames enteros, no pasos de lógica.
const etiquetaFps = document.querySelector<HTMLElement>("#fps");
const alActualizarFps = (fps: number): void => {
  if (etiquetaFps) etiquetaFps.textContent = `${fps} fps`;
};

// Panel de datos: lo que pinta la tarjeta en cada frame (se lee DESPUÉS de
// render(), porque renderizador.info se reinicia en cada pintada).
const etiquetaDatos = document.querySelector<HTMLElement>("#datos");
const publicarDatos = (): void => {
  if (!etiquetaDatos) return;
  const { calls, triangles } = mundo.renderizador.info.render;
  etiquetaDatos.textContent = `${calls} llamadas · ${triangles} triángulos`;
};

// Y arranca el juego con los dos relojes separados.
iniciarBucle(logica, dibujo, alActualizarFps);
