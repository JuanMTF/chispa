import { defineConfig } from "vite";

// base: "./" → los ficheros se piden relativos a la página, así el juego
// funciona igual en la raíz del servidor que en una subcarpeta.
// (Tropiezo de la sesión 1: sin esto, publicado en subcarpeta sale en blanco.)
export default defineConfig({
  base: "./",
});
