// herramientas/captura.mjs — LOS OJOS DEL AGENTE (sesión 1, paso 6).
//
// Qué hace y por qué: quien programa 3D con IA no ve la pantalla, así que
// puede jurar que el cubo gira y en realidad la imagen sale negra. Esta
// herramienta abre el juego en Chromium SIN ventana (headless), espera a que
// el bucle arranque y guarda una foto en `capturas/captura.png`, para que el
// agente (y tú) pueda MIRAR el resultado en vez de imaginarlo:
// de «creo que funciona» a «mira».
//
// Uso (en la carpeta del juego):
//   node herramientas/captura.mjs        → espera 3 segundos y fotografía
//   node herramientas/captura.mjs 6      → espera 6 segundos (el cubo gira más)
//   npm run captura                      → lo mismo, con el atajo de package.json
//
// Si el servidor de desarrollo no está corriendo, lo arranca él mismo y lo
// cierra al terminar (en Windows mata todo el árbol con `taskkill /T`, para
// que no quede un vite huérfano ocupando el puerto).

import { exec, spawn } from "node:child_process";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer";

/** Dirección del servidor de desarrollo (Vite la escucha por defecto). */
const URL_JUEGO = "http://localhost:5173/";
/** Carpeta de salida: al lado de la raíz del proyecto, no dentro de herramientas/. */
const CARPETA_CAPTURAS = path.join(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
  "capturas",
);
/** Segundos de espera por defecto antes de disparar el obturador. */
const ESPERA_DEFECTO = 3;
/** Tamaño de la foto: 16:9, el mismo que verás en el navegador. */
const ANCHO = 1280;
const ALTO = 720;
/** Cuánto se espera a que el servidor arranque: 40 intentos × 500 ms = 20 s. */
const INTENTOS_SERVIDOR = 40;
const INTERVALO_MS = 500;

/** Duerme los ms dados (para esperar sin bloquear el resto del proceso). */
const dormir = (ms) => new Promise((resolver) => setTimeout(resolver, ms));

/**
 * Lee los segundos del argumento de la línea de comandos.
 * Si no viene nada, usa los de por defecto; si es basura, avisa en español.
 */
function leerEspera() {
  const texto = process.argv[2];
  if (texto === undefined) return ESPERA_DEFECTO;
  const segundos = Number(texto);
  if (!Number.isFinite(segundos) || segundos < 0) {
    throw new Error(
      `«${texto}» no son segundos. Uso: node herramientas/captura.mjs [segundos]`,
    );
  }
  return segundos;
}

/** ¿Responde ya alguien en la dirección del juego? (false = nadie escucha) */
async function servidorListo() {
  try {
    const respuesta = await fetch(URL_JUEGO);
    await respuesta.body?.cancel(); // no nos interesa el HTML, solo saber que responde
    return respuesta.ok;
  } catch {
    return false; // conexión rechazada: el servidor aún no está
  }
}

/**
 * Garantiza que hay servidor: si ya corre, devuelve null (¡no lo tocamos!);
 * si no, arranca `npm run dev` y espera a que responda.
 * Devuelve el proceso solo si lo hemos arrancado nosotros, para poder cerrarlo.
 */
async function garantizarServidor() {
  if (await servidorListo()) return null;

  console.log("· No hay servidor: arranco `npm run dev`…");
  const hijo = spawn("npm", ["run", "dev"], {
    shell: process.platform === "win32", // en Windows npm es un .cmd y necesita shell
    stdio: "ignore", // sus mensajes no nos estorban; lo que importa es que responda
    detached: process.platform !== "win32", // en POSIX, grupo propio para matar el árbol
  });

  for (let intento = 0; intento < INTENTOS_SERVIDOR; intento++) {
    if (await servidorListo()) return hijo;
    await dormir(INTERVALO_MS);
  }
  pararServidor(hijo); // no dejamos un huérfano ocupando el puerto si no arranca
  throw new Error(
    `El servidor no respondió en ${(INTENTOS_SERVIDOR * INTERVALO_MS) / 1000} s. ` +
      "Prueba a ejecutar `npm run dev` a mano para ver el error.",
  );
}

/** Cierra el servidor SOLO si lo arrancamos nosotros (nunca uno del usuario). */
function pararServidor(hijo) {
  if (!hijo?.pid) return;
  if (process.platform === "win32") {
    // /T mata todo el árbol (cmd → npm → vite): si no, queda un huérfano.
    // La salida se captura y se descarta: taskkill queja si algún proceso ya
    // se había ido solo, y esos mensajes solo ensucian la terminal.
    exec(`taskkill /pid ${hijo.pid} /T /F`, () => {});
  } else {
    process.kill(-hijo.pid, "SIGTERM"); // grupo de procesos creado con detached
  }
}

/** El paso 6 entero: preparar carpeta, servidor, navegador, foto y cierre. */
async function main() {
  const espera = leerEspera();
  await mkdir(CARPETA_CAPTURAS, { recursive: true }); // la carpeta capturas/ si no existe
  const servidor = await garantizarServidor();

  let navegador;
  try {
    navegador = await puppeteer.launch({
      headless: true, // sin ventana: el navegador fantasma que no estorba
      args: [
        // Tropiezo del curso: sin tarjeta gráfica (o en contenedores) WebGL no
        // arranca; con SwiftShader el navegador dibuja por software y la foto
        // sale igual. Si algún día sale negra, es que falta este flag.
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader", // Chrome ≥ 137 exige permiso explícito a SwiftShader
      ],
    });

    const pagina = await navegador.newPage();
    await pagina.setViewport({ width: ANCHO, height: ALTO });

    // Diagnóstico: lo que la página dice. Una foto en blanco sin estos avisos
    // no explica nada; con ellos, el agente ve el error real de un vistazo.
    pagina.on("pageerror", (error) => {
      console.log(`  · ERROR de JS en la página: ${error.message}`);
    });
    pagina.on("console", (mensaje) => {
      if (mensaje.type() === "error") {
        console.log(`  · consola (error): ${mensaje.text()}`);
      }
    });
    pagina.on("requestfailed", (peticion) => {
      if (peticion.url().startsWith("http")) {
        console.log(`  · petición fallida: ${peticion.url()} (${peticion.failure()?.errorText})`);
      }
    });
    // Recursos que el servidor contesta con error (404 y demás): si falta un
    // fichero, aquí se ve cuál, no solo «falló algo».
    pagina.on("response", (respuesta) => {
      if (respuesta.status() >= 400) {
        console.log(`  · respuesta ${respuesta.status()}: ${respuesta.url()}`);
      }
    });

    await pagina.goto(URL_JUEGO, { waitUntil: "load", timeout: 30_000 });

    // El lienzo de Three.js tiene que existir ANTES de fotografiar: si no
    // aparece, la escena no arrancó y la foto sería solo blanco.
    try {
      await pagina.waitForSelector("#app canvas", { timeout: 15_000 });
    } catch {
      throw new Error(
        "No hay lienzo (#app canvas): la escena no arrancó. Mira los avisos de arriba.",
      );
    }

    // Espera antes de la foto: el bucle necesita unos frames para arrancar y
    // el cubo dar unas vueltas. Con 0 s saldría casi parado (y sirve para eso).
    await dormir(espera * 1000);

    const destino = path.join(CARPETA_CAPTURAS, "captura.png");
    await pagina.screenshot({ path: destino });
    console.log(`✅ Captura guardada en ${destino} (espera de ${espera} s).`);
  } finally {
    // Orden siempre: primero el navegador, después el servidor que encendimos.
    await navegador?.close();
    pararServidor(servidor);
  }
}

main().catch((error) => {
  console.error(`❌ No se pudo hacer la captura: ${error.message}`);
  process.exit(1);
});
