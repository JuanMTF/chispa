// Punto de entrada del juego: monta la escena, carga la azotea (sesión 2),
// define la lógica y el dibujo, y arranca el bucle (sesión 1).
import "./estilos/pagina.css";
import { cargarAzotea } from "./mundo/azotea";
import { crearCielo } from "./mundo/cielo";
import { crearEscena } from "./mundo/escena";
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

// LÓGICA: por ahora la azotea está quieta; aquí avanzará el juego (sesión 3).
const logica = (_paso: number): void => {
  // sin nada que pensar todavía
};

// DIBUJO: pinta el estado que dejó la lógica + la cámara del ratón.
const dibujo = (): void => {
  mundo.controles.update();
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
