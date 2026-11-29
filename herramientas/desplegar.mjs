// herramientas/desplegar.mjs — PASO 7: EL JUEGO EN EL SERVIDOR DEL CENTRO.
//
// Qué hace y por qué: el curso pide que el juego esté publicado desde la
// sesión 1, aunque solo sea un cubo. Compila (`npm run build`), sube `dist/`
// a TITAN por SSH y comprueba que la URL pública contesta. Publicar pasa a
// ser un solo comando (ADR-0003: servidor del centro, mismo origen que el
// Supabase del curso, sin CORS).
//
// ⚠️ SOLO FUNCIONA CON CABLE Y DENTRO DEL INSTITUTO: TITAN es un servidor
// interno; fuera de la red del centro el nombre ni siquiera resuelve. Si
// estás en casa o por wifi, el script lo dice claramente y no sube nada.
//
// Uso (en la carpeta del juego):
//   npm run desplegar                  → compila, sube y comprueba
//   npm run desplegar -- --lista       → compila y enseña lo que se subiría,
//                                         sin tocar el servidor
//
// LAS CREDENCIALES NO VIVEN AQUÍ: el script solo invoca `ssh` y `scp`, que
// usan la clave que ya tengas puesta (~/.ssh/config, alias `titan`). Ni
// contraseñas ni usuarios en el repo (norma de AGENTS.md: ni en ficheros ni
// en el chat).

import { spawnSync } from "node:child_process";
import { lookup } from "node:dns/promises";
import { readdir, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

// ── Configuración: TODO lo que puede cambiar vive aquí (ADR-0003) ──────────
/** Nombre del servidor en la red del centro (el de `https://titan/`). */
const HOST = "titan";
/** Usuario SSH. Vacío = el que ya tenga configurado `ssh` para ese alias. */
const USUARIO = "";
/**
 * ▼▼ RELLENAR CUANDO SE SEPA ▼▼ Carpeta del juego en el servidor.
 * Es lo único que falta: la URL pública no dice la ruta del disco.
 * Para descubrirla: `ssh titan 'ls /var/www'` (o lo que indique el admin).
 */
const RUTA_REMOTA = "";
/** Dirección pública del juego: así se comprueba que la subida se ve. */
const URL_PUBLICA = "https://titan/juegos/chispa/";
/** Carpeta que Vite compila: es lo que hay que subir, y solo eso. */
const CARPETA_SALIDA = "dist";
/** Segundos de espera de la conexión antes de rendirse. */
const ESPERA_CONEXION = 12;

/** Raíz del proyecto, para no depender de desde dónde se lance la orden. */
const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");

/**
 * Compila el juego con `npm run build` (tsc + vite).
 * Se hace aquí dentro para que publicar nunca mande código viejo: la última
 * compilación y la subida son el mismo paso, sin acordarse de nada.
 */
function compilar() {
  console.log("· Compilo el juego (`npm run build`):");
  // Una orden fija que escribimos nosotros, sin entrada del usuario: se puede
  // pasar como texto a la shell (en Windows npm es un .cmd y lo necesita).
  const r = spawnSync("npm run build", {
    shell: true,
    stdio: "inherit", // el progreso se ve tal cual en la terminal
    cwd: RAIZ,
  });
  if (r.error) throw new Error(`No pude ejecutar npm: ${r.error.message}`);
  if (r.status !== 0) {
    throw new Error("La compilación ha fallado; no subo nada a medias.");
  }
}

/**
 * Recorre `dist/` y devuelve todos los ficheros con su tamaño.
 * Para qué: enseñar exactamente qué se va a subir y con cuánto peso, en vez
 * de subir «algo» a ciegas.
 */
async function listarFicheros(dir = CARPETA_SALIDA, prefijo = "") {
  const ficheros = [];
  for (const entrada of await readdir(dir, { withFileTypes: true })) {
    const rel = prefijo ? `${prefijo}/${entrada.name}` : entrada.name;
    const absoluto = path.join(dir, entrada.name);
    if (entrada.isDirectory()) {
      ficheros.push(...(await listarFicheros(absoluto, rel)));
    } else {
      ficheros.push({ ruta: rel, bytes: (await stat(absoluto)).size });
    }
  }
  return ficheros;
}

/** `user@host` con el usuario que toque (vacío = el de la clave SSH). */
function destinoHost() {
  return USUARIO ? `${USUARIO}@${HOST}` : HOST;
}

/** `user@host:/ruta/` — el argumento final de scp. */
function destinoRuta() {
  return `${destinoHost()}:${RUTA_REMOTA.replace(/\/+$/, "")}/`;
}

/** El destino para enseñarlo: si falta la ruta, se dice en vez de fingir `titan:/`. */
function destinoMostrar() {
  if (RUTA_REMOTA.trim() === "") return `${destinoHost()}:<ruta pendiente>`;
  return destinoRuta();
}

/** Formato legible de los tamaños: 761 B / 545,6 kB / 3,4 MB (modo lista). */
function formatearBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  const kb = bytes / 1024;
  if (kb < 1024) return `${kb.toFixed(1).replace(".", ",")} kB`;
  return `${(kb / 1024).toFixed(1).replace(".", ",")} MB`;
}

/**
 * Comprueba que el nombre del servidor se resuelve desde aquí.
 * Para qué: es la forma barata de detectar «no estoy en el instituto» sin
 * gastar una conexión SSH ni pedirle la clave a nadie.
 */
async function comprobarRed() {
  try {
    await lookup(HOST);
  } catch {
    throw new Error(
      `El nombre «${HOST}» no resuelve: no estás en la red del centro. ` +
        "TITAN solo se ve CON CABLE Y DENTRO DEL INSTITUTO (y el juego, igual).",
    );
  }
}

/**
 * Crea la carpeta de destino en el servidor si no existe.
 * Para qué: la primera subida falla con un error críptico si la ruta no está;
 * así el mensaje es «no tengo permiso en /ruta», que sí se entiende.
 */
function crearCarpeta() {
  // ConnectTimeout en vez de un tope del proceso: si tu clave pide passphrase
  // y tardas en escribirla, el script te espera; lo que no se espera es a que
  // la red conteste.
  const r = spawnSync(
    "ssh",
    ["-o", `ConnectTimeout=${ESPERA_CONEXION}`, destinoHost(), `mkdir -p ${RUTA_REMOTA}`],
    { stdio: "inherit", cwd: RAIZ },
  );
  if (r.error) throw new Error(traducirErrorOrden("ssh", r.error));
  if (r.status !== 0) {
    throw new Error(
      `No he podido crear «${RUTA_REMOTA}» en ${HOST}. ` +
        "O la ruta está mal o no tienes permiso: normalmente hay que pedirle " +
        "al administrador la carpeta de tu proyecto.",
    );
  }
}

/** Sube el contenido de `dist/` a la carpeta del juego. */
function subir(entradas) {
  // Rutas relativas con barra normal: con letra de unidad (C:/…) scp
  // podría confundir el origen con «host:archivo». Y sin shell de por medio,
  // los espacios del camino del proyecto no hacen falta escapar.
  const origenes = entradas.map((n) => `${CARPETA_SALIDA}/${n}`);
  const r = spawnSync("scp", ["-r", ...origenes, destinoRuta()], {
    stdio: "inherit", // el progreso de subida se ve en la terminal
    cwd: RAIZ,
  });
  if (r.error) throw new Error(traducirErrorOrden("scp", r.error));
  if (r.status !== 0) {
    throw new Error(
      `scp ha devuelto el código ${r.status}: mira el mensaje de arriba. ` +
        "Suele ser la clave SSH (prueba `ssh titan` a mano), el usuario o la ruta.",
    );
  }
}

/** Traduce los errores de arrancar un programa a algo que se pueda leer. */
function traducirErrorOrden(orden, error) {
  if (error.code === "ENOENT") {
    return (
      `No encuentro la orden \`${orden}\`. En Windows hay que instalar el ` +
      "cliente OpenSSH: Configuración → Aplicaciones → Características " +
      "opcionales → Cliente OpenSSH."
    );
  }
  return `No pude ejecutar ${orden}: ${error.message}`;
}

/**
 * Pregunta a la URL publicada si el juego está ahí de verdad.
 * Para qué: una subida que acaba en una carpeta equivocada no se nota subiendo,
 * así que se comprueba la URL. Devuelve `{ fallo, aviso }`:
 * · un 404 o una página ajena SÍ es fallo (la subida no ha ido donde debía);
 * · un problema de certificado o de red es solo duda, porque TITAN usa la CA
 *   propia del centro y Node no la tiene montada.
 */
async function verificarPublicacion() {
  let respuesta;
  try {
    respuesta = await fetch(URL_PUBLICA, { redirect: "follow" });
  } catch (error) {
    const codigo = String(error?.cause?.code ?? "");
    if (codigo === "ENOTFOUND" || codigo === "EAI_AGAIN") {
      return { fallo: false, aviso: "la URL no resuelve desde aquí" };
    }
    // Los códigos reales de Node son UNABLE_TO_VERIFY_LEAF_SIGNATURE,
    // CERT_HAS_EXPIRED, DEPTH_ZERO_SELF_SIGNED_CERT…: no todos llevan «cert»
    // en el mensaje, por eso se mira el código Y el texto.
    const texto = `${codigo} ${String(error)}`.toUpperCase();
    if (texto.includes("CERT") || texto.includes("SIGNATURE") || texto.includes("SELF-SIGNED")) {
      return {
        fallo: false,
        aviso:
          "el certificado es del CA del centro y Node no lo tiene montado " +
          "(ábrelo en el navegador para confirmar)",
      };
    }
    return { fallo: false, aviso: `no he podido consultar la URL (${error.message})` };
  }

  if (!respuesta.ok) {
    return { fallo: true, aviso: `la URL contesta ${respuesta.status}: ¿está bien la ruta?` };
  }
  const html = await respuesta.text();
  if (!html.includes('id="app"')) {
    return { fallo: true, aviso: "esa URL no es la página del juego: revisa la ruta" };
  }
  return { fallo: false, aviso: null };
}

/** El paso 7 entero: configuración, red, compilación, subida y comprobación. */
async function main() {
  const modoLista = process.argv.includes("--lista");
  console.log(
    modoLista
      ? "· MODO LISTA: compilo y enseño qué se subiría, sin tocar el servidor.\n"
      : "· Despliego el juego en TITAN (red del instituto, con cable).\n",
  );

  // Sin ruta no hay adónde subir: mejor pararse aquí que dejarlo a medias.
  if (RUTA_REMOTA.trim() === "") {
    const aviso =
      "Falta la carpeta del juego en TITAN: rellena la constante RUTA_REMOTA " +
      `de este fichero (la URL pública es ${URL_PUBLICA}). ` +
      `Para mirar las candidatas: ssh ${HOST} 'ls /var/www'`;
    if (!modoLista) throw new Error(aviso);
    console.log(`  ⚠️  ${aviso}\n`);
  }

  compilar();

  const ficheros = await listarFicheros();
  if (ficheros.length === 0) {
    throw new Error(`La carpeta ${CARPETA_SALIDA}/ sale vacía: algo ha ido mal al compilar.`);
  }
  const entradas = [...new Set(ficheros.map((f) => f.ruta.split("/")[0]))];
  const peso = ficheros.reduce((suma, f) => suma + f.bytes, 0);

  console.log(`\n· Lo que se sube a ${destinoMostrar()}`);
  for (const fichero of ficheros) {
    console.log(`    ${fichero.ruta.padEnd(40)} ${formatearBytes(fichero.bytes).padStart(9)}`);
  }
  console.log(`    ${"TOTAL".padEnd(40)} ${formatearBytes(peso).padStart(9)}  (${ficheros.length} ficheros)\n`);

  if (modoLista) {
    console.log("✅ Modo lista: no se ha subido nada.");
    return;
  }

  await comprobarRed();
  crearCarpeta();
  subir(entradas);

  const comprobacion = await verificarPublicacion();
  if (comprobacion.fallo) {
    throw new Error(`Subido, pero la comprobación no cuadra: ${comprobacion.aviso}`);
  }
  if (comprobacion.aviso) {
    console.log(`⚠️  Subido, pero no he podido confirmarlo (${comprobacion.aviso}).`);
  } else {
    console.log("✅ La URL pública ya sirve el juego.");
  }
  console.log(`👉 Míralo en ${URL_PUBLICA}`);
}

main().catch((error) => {
  console.error(`\n❌ No se pudo desplegar: ${error.message}`);
  process.exit(1);
});
