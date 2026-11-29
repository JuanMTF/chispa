// Punto de entrada del juego (sesión 1): monta la escena (paso 4),
// define la lógica y el dibujo, y arranca el bucle (paso 5).
import "./estilos/pagina.css";
import { config } from "./config";
import { crearEscena } from "./mundo/escena";
import { iniciarBucle } from "./nucleo/bucle";

// El lienzo vive en index.html: <div id="app"></div>
const contenedor = document.querySelector<HTMLDivElement>("#app");
if (!contenedor) {
  throw new Error('Falta <div id="app"> en index.html: ahí cuelga el lienzo.');
}

// Las 4 piezas ya montadas: renderer, cámara, relleno y sol con sombras.
const mundo = crearEscena(contenedor);

// LÓGICA: avanza PASO segundos siempre (aquí: el giro del cubo a velocidad fija).
const logica = (paso: number): void => {
  mundo.cubo.rotation.y += config.giroCubo * paso;
};

// DIBUJO: pinta el estado que dejó la lógica + la cámara del ratón.
const dibujo = (): void => {
  mundo.controles.update();
  mundo.renderizador.render(mundo.escena, mundo.camara);
};

// Contador de fps del HUD: cuenta frames enteros, no pasos de lógica.
const etiquetaFps = document.querySelector<HTMLElement>("#fps");
const alActualizarFps = (fps: number): void => {
  if (etiquetaFps) etiquetaFps.textContent = `${fps} fps`;
};

// Y arranca el juego con los dos relojes separados.
iniciarBucle(logica, dibujo, alActualizarFps);
