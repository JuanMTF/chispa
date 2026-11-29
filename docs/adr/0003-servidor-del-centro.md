# ADR-0003: Publicar en el servidor del centro, no en GitHub Pages

- Estado: aceptada (implementación: `npm run desplegar` hecho el 2026-11-29; falta rellenar `RUTA_REMOTA`)
- Fecha: 2026-11-28
- Autor/a: Juan Manuel Tudo
- Sesión: 01

## Contexto

El curso pide que el juego esté publicado desde la sesión 1, aunque solo sea
un cubo. El curso también usa Supabase (multijugador, ranking) servido por el
mismo centro: si el juego vive en otro dominio, las peticiones cruzan orígenes
(CORS) y hay que configurar permisos en ambos lados.

## Decisión

El juego se publica en el **servidor del centro**, en el mismo origen que el
Supabase del curso, con `npm run desplegar`. `vite.config.ts` lleva
`base: "./"` para que funcione tanto en la raíz como en una subcarpeta.

La subida es por **SSH/`scp`** (`herramientas/desplegar.mjs`): el script solo
invoca `ssh` y `scp`, que usan la clave que ya haya puesta en el equipo. **Ni
contraseñas ni usuarios en el repo** (norma de `AGENTS.md`). Todo lo que puede
cambiar —servidor, ruta, URL pública— vive en constantes al principio del
fichero, para que «cambiar de ruta» siga siendo tocar un sitio solo.

## Alternativas consideradas

1. GitHub Pages.
   - A favor: gratis, integrado con el repo, publicación automática con Actions.
   - En contra: otro dominio → CORS con Supabase; el curso lo descarta.
2. Servidor propio que arbitre el juego.
   - A favor: control total del juego.
   - En contra: fuera del alcance («fuera» en el filtro de la sesión 1); en la
     versión 1.0 el árbitro es un jugador más (el anfitrión).
3. La elegida: servidor del centro, mismo origen que Supabase.

## Consecuencias

- Positivas: cero CORS y cero permisos raros; una sola casa para juego y
  datos; publicar es un comando.
- Negativas: dependemos del servidor del centro (si cae, no hay demo); publicar
  en subcarpeta obliga a `base: "./"` (ya configurado desde el día 1); y **la
  URL solo carga dentro del instituto** —fuera del centro el nombre `titan` ni
  siquiera resuelve—, así que no se puede abrir desde casa: quien quiera ver el
  juego tiene que estar en la red del centro, con cable.
- Qué haré si cambia: si el centro cambia de ruta, solo toca la URL de
  despliegue; si algún día hay que vivir en otro origen, se configura CORS en
  Supabase con un ADR nuevo.

## Verificación (2026-11-29)

- `npm run desplegar -- --lista` → compila y lista lo que se subiría (3
  ficheros, 546,7 kB) sin tocar el servidor. En verde.
- `node herramientas/desplegar.mjs` → se para con **código de salida 1** y
  explica qué falta (`RUTA_REMOTA`), sin subir nada a medias.
- `npm run build` en verde (tsc estricto + vite; el aviso de chunk >500 kB es
  three.js).
- **No verificable desde fuera:** la subida real y la URL pública se comprueban
  solo en el centro. Comprobado el 2026-11-29 desde fuera:
  `ssh -o ConnectTimeout=5 titan true` → «Could not resolve hostname titan», y
  el script lo detecta antes de subir nada.
