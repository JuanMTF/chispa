// texturas.ts — Paso 4 de la sesión 2: texturas sin descargar nada.
//
// Pinta losas de hormigón en un <canvas> y saca del MISMO dibujo tres mapas:
//   · color      — la imagen pegada a la malla (las coordenadas UV dicen dónde);
//   · normales   — relieve falso: la luz reacciona como si las juntas estuvieran hundidas;
//   · rugosidad  — qué zonas brillan (la baldosa) y cuáles no (la junta).
// Nada de PNG: el dibujo nace en el navegador, en el arranque del juego.
import * as THREE from "three";

/** Píxeles del cuadro. Potencia de dos: se comprime y escala sin borrosidad. */
const LADO = 512;
/** Baldosas por lado. Los UV del guion miden 4 m por unidad: 2 baldosas = losa de 2 m. */
const BALDOSAS = 2;
/** Ancho de la junta entre baldosas, en píxeles. */
const JUNTA = 8;
/** Cuánto destaca el relieve en el mapa de normales. */
const FUERZA_NORMAL = 1.8;
/** Semilla fija: la textura sale idéntica en cada carga (reproducible). */
const SEMILLA = 20261129;

/**
 * Los tres mapas de la textura de losas, listos para colgar de un material.
 * Todos comparten el mismo dibujo, así que las juntas del color coinciden
 * con las del relieve y con las de la rugosidad.
 */
export interface TexturasLosas {
  color: THREE.CanvasTexture;
  normales: THREE.CanvasTexture;
  rugosidad: THREE.CanvasTexture;
}

/** Generador pseudoaleatorio con semilla: mismo orden de números en cada carga. */
function creadorDeAzar(semilla: number): () => number {
  let estado = semilla >>> 0;
  return () => {
    estado = (estado * 1664525 + 1013904223) >>> 0;
    return estado / 4294967296;
  };
}

/**
 * Pinta losas y devuelve los tres mapas ya codificados.
 * Primero se calcula la ALTURA de cada píxel (baldosa alta, junta hundida y
 * grano de hormigón); de ahí salen el color (más oscuro en la junta), el mapa
 * de normales (la pendiente de la altura) y la rugosidad (la junta es mate,
 * la baldosa algo menos).
 */
function pintarLosas(): TexturasLosas {
  const total = LADO * LADO;
  const altura = new Float32Array(total);
  const color = new Uint8ClampedArray(total * 4);
  const normales = new Uint8ClampedArray(total * 4);
  const rugosidad = new Uint8ClampedArray(total * 4);
  const azar = creadorDeAzar(SEMILLA);

  // Tinte por baldosa (uno solo, no por píxel): cada losa es distinta.
  const celda = LADO / BALDOSAS;
  const tintes: number[] = [];
  for (let i = 0; i < BALDOSAS * BALDOSAS; i += 1) tintes.push(0.86 + azar() * 0.14);

  for (let y = 0; y < LADO; y += 1) {
    for (let x = 0; x < LADO; x += 1) {
      const i = y * LADO + x;
      const esJunta = x % celda < JUNTA || y % celda < JUNTA;
      const grano = azar() - 0.5; // ruido fino, ±0.5
      const tinte = tintes[(Math.floor(y / celda) * BALDOSAS + Math.floor(x / celda)) % tintes.length];

      // ALTURA: 1 en la baldosa, 0.25 en la junta, más el grano del hormigón.
      altura[i] = (esJunta ? 0.25 : 1) + grano * 0.12;

      // COLOR: modulación clara (el color manda el material); junta oscura.
      const brillo = esJunta ? 0.42 + grano * 0.06 : tinte + grano * 0.05;
      color[i * 4] = 255 * brillo * 0.99;
      color[i * 4 + 1] = 255 * brillo;
      color[i * 4 + 2] = 255 * brillo * 1.02; // hormigón ligeramente frío
      color[i * 4 + 3] = 255;

      // RUGOSIDAD (canal verde): junta muy mate, baldosa algo menos.
      const mate = esJunta ? 1 : 0.68 + grano * 0.08;
      rugosidad[i * 4] = 255 * mate;
      rugosidad[i * 4 + 1] = 255 * mate;
      rugosidad[i * 4 + 2] = 255 * mate;
      rugosidad[i * 4 + 3] = 255;
    }
  }

  // NORMALES por la pendiente de la altura, con las puntas envueltas para que
  // la textura siga siendo continua al repetirse (la junta del borde derecho
  // tiene que empalmar con la del izquierdo).
  const altoEn = (x: number, y: number): number =>
    altura[((y + LADO) % LADO) * LADO + ((x + LADO) % LADO)];
  for (let y = 0; y < LADO; y += 1) {
    for (let x = 0; x < LADO; x += 1) {
      const dx = (altoEn(x + 1, y) - altoEn(x - 1, y)) * FUERZA_NORMAL;
      // La fila de la imagen crece hacia abajo y v hacia arriba: el signo se invierte.
      const dy = (altoEn(x, y + 1) - altoEn(x, y - 1)) * FUERZA_NORMAL;
      const largo = Math.sqrt(dx * dx + dy * dy + 1);
      const i = (y * LADO + x) * 4;
      normales[i] = 255 * ((-dx / largo) * 0.5 + 0.5);
      normales[i + 1] = 255 * ((dy / largo) * 0.5 + 0.5);
      normales[i + 2] = 255 * ((1 / largo) * 0.5 + 0.5);
      normales[i + 3] = 255;
    }
  }

  return {
    color: aTextura(color, true),
    normales: aTextura(normales, false),
    rugosidad: aTextura(rugosidad, false),
  };
}

/** Mete un buffer de píxeles en un canvas y lo devuelve como textura de Three. */
function aTextura(pixeles: Uint8ClampedArray, esColor: boolean): THREE.CanvasTexture {
  const lienzo = document.createElement("canvas");
  lienzo.width = LADO;
  lienzo.height = LADO;
  const contexto = lienzo.getContext("2d");
  if (!contexto) throw new Error("El navegador no da un contexto 2D para la textura.");
  const imagen = contexto.createImageData(LADO, LADO);
  imagen.data.set(pixeles);
  contexto.putImageData(imagen, 0, 0);

  const textura = new THREE.CanvasTexture(lienzo);
  // Repetir: los UV llegan hasta 4 y más allá, la textura tiene que seguir.
  textura.wrapS = THREE.RepeatWrapping;
  textura.wrapT = THREE.RepeatWrapping;
  // Anisotropía: sin ella, las losas vistas de canto hacen moiré.
  textura.anisotropy = 4;
  // Solo el color se interpreta en sRGB; normales y rugosidad son datos.
  if (esColor) textura.colorSpace = THREE.SRGBColorSpace;
  return textura;
}

/**
 * Aplica losas a los materiales `suelo` y `losa` de la azotea.
 * Aquí sí se usa el nombre del MATERIAL (no del objeto): el guion de Blender
 * crea cada material una sola vez y no se duplica; los objetos sí se renombran
 * en Blender, y por eso esos se leen por propiedad (ADR-0005).
 */
export function aplicarTexturas(raiz: THREE.Object3D): void {
  const texturas = pintarLosas();
  const conLosas = new Set(["suelo", "losa"]);
  raiz.traverse((nodo) => {
    if (!(nodo instanceof THREE.Mesh)) return;
    const materiales = Array.isArray(nodo.material) ? nodo.material : [nodo.material];
    for (const material of materiales) {
      if (!(material instanceof THREE.MeshStandardMaterial)) continue;
      if (!conLosas.has(material.name)) continue;
      material.map = texturas.color;
      material.normalMap = texturas.normales;
      material.roughnessMap = texturas.rugosidad;
      material.needsUpdate = true; // el shader tiene que volver a compilar con los mapas
    }
  });
}
