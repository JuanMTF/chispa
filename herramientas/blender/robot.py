"""
robot.py — Luciérnaga, el robot de Chispa, construido por guion (ADR-0006).

Uso (en la carpeta del juego):
    blender --background --python herramientas/blender/robot.py

Qué hace: borra la escena, monta el robot estilo Funko —cabeza blanca de
CAJA redondeada con orejas, cara negra, ojos y labios verdes que brillan,
boca de DOS labios, cuello, logo de Windows en el pecho y OVEROL VAQUERO
(peto con tirantes y pantalón)— con manos redondeadas de cuatro dedos y
pulgar en agarre suave, pies de tres dedos, esqueleto y cinco clips de
animación (Idle, Walking, Running, Jump y Punch), y exporta
`public/modelos/robot.glb`.

Por qué un guion y no modelarlo a mano (mismo porqué que la azotea,
ADR-0004): las medidas quedan a la vista, en git se ve qué cambió y
cambiar una cifra recoloca una pieza entera. Además el robot y sus
animaciones nacen juntos: si tocas un clip, vuelves a exportar y listo.

Convenio con el juego (ADR-0005, igual que la azotea):
  · Material `Main` → el juego lo tiñe con el color de cada jugador.
  · Material `vaquero` → NO lo tiñe: el overol es azul en todos los
    robots (el juego solo tiñe los nodos llamados `Main`).
  · Los clips se exportan con su nombre (Idle, Walking, Running, Jump,
    Punch): el juego los pide por nombre, no por número.

Tropiezos de la sesión 3 que este guion esquiva:
  · Malla sin esqueleto = estatua: aquí TODA la malla va pegada a un hueso
    con peso rígido (robot = piezas duras), sin «peso por calor», que
    falla cuando las piezas se tocan.
  · Cada clip es una ACCIÓN con nombre (no keyframes suelos mezclados).

Convención de ejes (verificada con Blender 4.5 antes de escribir los clips):
los huesos de brazos y piernas apuntan HACIA ABAJO → `x>0` balancea hacia
delante (+Y), `z>0` los abre hacia −X. Los del tronco y la cabeza apuntan
ARRIBA → `x>0` inclina hacia atrás, `y>0` gira a la izquierda. El robot
mira a +Y en Blender; el exportador lo convierte a −Z en Three.js.
"""
import math
import os

import bmesh
import bpy
from mathutils import Matrix, Vector

# ═══════════════════════════════════════════════════════════════════
#  MEDIDAS Y COLORES  (cambia una cifra, reexporta y ya está)
# ═══════════════════════════════════════════════════════════════════

# Colores sRGB: el cuerpo es blanco porque es el material `Main` que el
# juego tiñe por jugador; la cara y los acentos son los que no cambian.
COLOR_MAIN = "#f4f4f6"   # cuerpo y cabeza: blanco, el juego lo recolorea
COLOR_CARA = "#14141a"   # la cara negra de tipo Funko
COLOR_ACENTO = "#3ddc84"  # ojos y labios: verde ecológico que brilla
COLOR_LOGO = "#0078d4"   # las cuatro ventanas del logo del pecho (azul)
COLOR_VAQUERO = "#3b5f8a"  # el overol: azul vaquero, NO lo tiñe el juego

# La cara: un óvalo negro. Comparten la malla de la cara y la trayectoria
# de los labios, que se calcula SOBRE esta elipse (si no, en las esquinas
# la boca queda flotando por delante del óvalo).
# La cara es MÁS PLANA que la de una bola (semieje Y 0,04): con la
# cabeza cuadrada el óvalo tiene que asomar por DELANTE de la frente,
# no hundirse en ella. La cabeza entera sube 0,05 (centro 1,30 → 1,35)
# para dejar sitio al CUELLO visible entre tronco y cabeza.
CABEZA_CENTRO_Z = 1.35
CARA_CENTRO = (0, 0.29, CABEZA_CENTRO_Z)
CARA_SEMIEJES = (0.24, 0.04, 0.19)

# La cabeza: caja de cantos redondeados, estilo Funko (petición del
# 2026-12-07: «más cuadrada tipo Funko», no una bola). Es un
# superelipsoide con exponente 0,3 (ver `_superelipse_bm`); la mitad
# de altura baja de 0,28 a 0,23: con el centro en 1,35 la coronilla
# sigue en 1,58 y abajo queda el hueco del CUELLO (1,02 → 1,12).
CABEZA_SEMIEJES = (0.34, 0.30, 0.23)
CABEZA_EXPON = 0.3

# El perfil del tronco [(z, radio), ...] de abajo arriba: lo comparten
# el cuerpo, el PETO del overol y los TIRANTES, que tienen que calcarse
# a esta misma superficie. Si cambia la cintura, cambia todo junto.
TRONCO_PERFIL = [
    (0.500, 0.075),   # canto inferior redondeado
    (0.510, 0.135),
    (0.528, 0.172),
    (0.558, 0.189),   # cadera
    (0.615, 0.183),
    (0.675, 0.165),   # cintura
    (0.735, 0.171),
    (0.805, 0.186),   # pecho
    (0.895, 0.195),
    (0.955, 0.192),
    (0.998, 0.176),
    (1.013, 0.140),
    (1.020, 0.088),   # canto superior redondeado
]

# Las manos (petición del 2026-12-07): los dedos y el pulgar se curvan
# este ángulo HACIA LA PALMA, que mira a +Y —hacia donde camina el
# robot—: así la mano abre la taza por delante y puede asir la chispa
# que lleva delante, sin cerrarse del todo (agarre suave, todos clips).
# Corregido el 2026-12-07 («las manos al revés, los dedos gordos van
# hacia dentro»): con la palma hacia −Y los pulgares apuntaban hacia
# dentro y, de espaldas, se veían las palmas. La palma va a +Y y el
# pulgar, en el borde exterior, se curva hacia FUERA.
MANO_AGARRE_GRADOS = 35
# El pulgar se curva más que los dedos: es el que opone la mano.
PULGAR_AGARRE_GRADOS = MANO_AGARRE_GRADOS + 10

# Ruta de salida: relativa a la raíz del juego, no al CWD.
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUTA_GLB = os.path.join(RAIZ, "public", "modelos", "robot.glb")


# ═══════════════════════════════════════════════════════════════════
#  AUXILIARES  (los mismos criterios que azotea.py; ahí no se toca nada)
# ═══════════════════════════════════════════════════════════════════

def _lineal(c):
    """sRGB → lineal: la corrección de gamma que Blender espera."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_a_rgb(hexadecimal):
    """`#rrggbb` (sRGB) → los cuatro componentes lineales de Blender.
    Escrito tal cual, un color sRGB sale lavado (tropiezo de la sesión 2)."""
    h = hexadecimal.lstrip("#")
    r, g, b = (int(h[i: i + 2], 16) / 255 for i in (0, 2, 4))
    return (_lineal(r), _lineal(g), _lineal(b), 1.0)


def material(nombre, color, rugosidad=0.9, metalico=0.0):
    """Material Principled con el color ya convertido a lineal.
    El nodo se busca por SU TIPO y no por su nombre: con la interfaz en
    español el nodo por defecto se traduce y `nodes["Principled BSDF"]`
    revienta con KeyError (hallazgo de la revisión del 2026-12-02)."""
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    r, g, b, _ = hex_a_rgb(color)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = rugosidad
    bsdf.inputs["Metallic"].default_value = metalico
    return mat


def material_emisivo(nombre, color, intensidad=2.0):
    """Material que emite luz por su cuenta (ojos y labios): en
    Three.js se ven brillantes aunque el sol no les dé de lleno.
    `Emission Color` es el color que sale y `Emission Strength` cuánto."""
    mat = material(nombre, color, rugosidad=0.4)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    r, g, b, _ = hex_a_rgb(color)
    bsdf.inputs["Emission Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Emission Strength"].default_value = intensidad
    return mat


def _esfera_bm(radio, lados=16, anillos=10):
    """Esfera cerrada polo a polo, hecha a mano (como la `_semiesfera_bm`
    de la azotea) para no depender de firmas de `bmesh` que cambian entre
    versiones de Blender. Todas las caras van suaves."""
    bm = bmesh.new()
    filas = []
    for i in range(1, anillos):
        phi = math.pi * i / anillos          # 0 = polo norte, pi = polo sur
        r = radio * math.sin(phi)
        z = radio * math.cos(phi)
        fila = [
            bm.verts.new((r * math.cos(2 * math.pi * k / lados),
                          r * math.sin(2 * math.pi * k / lados), z))
            for k in range(lados)
        ]
        filas.append(fila)
    norte = bm.verts.new((0, 0, radio))
    sur = bm.verts.new((0, 0, -radio))
    for i in range(len(filas) - 1):
        a, b = filas[i], filas[i + 1]
        for k in range(lados):
            j = (k + 1) % lados
            bm.faces.new((a[k], a[j], b[j], b[k]))
    for k in range(lados):
        j = (k + 1) % lados
        bm.faces.new((filas[0][k], filas[0][j], norte))
        bm.faces.new((filas[-1][j], filas[-1][k], sur))
    for cara in bm.faces:
        cara.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _cilindro_bm(radio, alto, lados=16):
    """Cilindro con la base en z=0 (igual que el de la azotea). Las caras
    laterales van suaves y los tapones planos: si no, el canto superior
    sale con un degradado raro en los cantos."""
    bm = bmesh.new()
    verts = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=lados,
        radius1=radio, radius2=radio, depth=alto,
    )["verts"]
    bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, alto / 2)), verts=verts)
    for cara in bm.faces:
        cara.smooth = len(cara.verts) == 4
    return bm


def _revolucion_bm(perfil, lados=20, escala_y=1.0):
    """Cuerpo revuelto a partir de un perfil `[(z, radio), ...]` de abajo
    arriba: las paredes van suaves y los cantos salen redondeados si el
    perfil empieza y termina en radio pequeño. A diferencia de
    `_cilindro_bm`, el radio puede cambiar de altura (caderas, cintura,
    pecho): un cilindro liso se ve como un bidón (queja del 2026-12-05)."""
    bm = bmesh.new()
    anillos = []
    for z, r in perfil:
        anillos.append([
            bm.verts.new((r * math.cos(2 * math.pi * k / lados),
                          escala_y * r * math.sin(2 * math.pi * k / lados), z))
            for k in range(lados)
        ])
    for i in range(len(anillos) - 1):
        a, b = anillos[i], anillos[i + 1]
        for k in range(lados):
            j = (k + 1) % lados
            bm.faces.new((a[k], a[j], b[j], b[k]))
    abajo = bm.verts.new((0, 0, perfil[0][0]))
    arriba = bm.verts.new((0, 0, perfil[-1][0]))
    for k in range(lados):
        j = (k + 1) % lados
        bm.faces.new((abajo, anillos[0][j], anillos[0][k]))
        bm.faces.new((arriba, anillos[-1][k], anillos[-1][j]))
    for cara in bm.faces:
        cara.smooth = len(cara.verts) == 4
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _caja_bm(semiejes, exponente=0.3, lados=24, filas=12):
    """Caja de cantos redondeados, estilo Funko (petición del
    2026-12-07: cabeza «más cuadrada tipo Funko», no una bola). Es un
    superelipsoide: como la bola de siempre (`_esfera_bm`) pero
    elevando el seno y el coseno a `exponente` —0,3, casi plano—, lo
    que aplana las caras y deja el redondeo solo en los 12 cantos.
    Se probó primero el bisel de bmesh y salía con escalones en las
    esquinas (renders del 2026-12-07), de aquí el cambio de método.
    `lados` y `filas` bajan en las piezas pequeñas (orejas) para no
    gastar triángulos en algo que apenas se ve."""
    a, b, c = semiejes

    def pot(v):
        """|v| elevado a `exponente` conservando el signo: es lo que
        convierte la esfera en caja (sin signo no habría cuadrantes)."""
        return math.copysign(abs(v) ** exponente, v)

    bm = bmesh.new()
    anillos = []
    for i in range(1, filas):
        u = -math.pi / 2 + math.pi * i / filas
        cu, su = pot(math.cos(u)), pot(math.sin(u))
        anillos.append([
            bm.verts.new((a * cu * pot(math.cos(2 * math.pi * k / lados)),
                          b * cu * pot(math.sin(2 * math.pi * k / lados)),
                          c * su))
            for k in range(lados)
        ])
    abajo = bm.verts.new((0, 0, -c))
    arriba = bm.verts.new((0, 0, c))
    for i in range(len(anillos) - 1):
        x, y = anillos[i], anillos[i + 1]
        for k in range(lados):
            j = (k + 1) % lados
            bm.faces.new((x[k], x[j], y[j], y[k]))
    for k in range(lados):
        j = (k + 1) % lados
        bm.faces.new((abajo, anillos[0][j], anillos[0][k]))
        bm.faces.new((arriba, anillos[-1][k], anillos[-1][j]))
    # Sombreado suave en todo: las caras planas lo son de verdad
    # (geometría), y el degradado en el borde ES el redondeo que se ve.
    for cara in bm.faces:
        cara.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _dedo_bm(largo, radio, lados=16):
    """Dedo con forma de dedo (queja del 2026-12-07: «no se han quedado
    naturales y están muy cuadrados»): una revolución cuyo radio baja
    desde la base —gruesa, el nudillo— hasta la punta, que remata en
    bole redondo. La base queda en z=0 y el eje apunta +Z: para colgarlo
    se rota la BASE, que es de donde cuelga un dedo de verdad (si se
    rota el centro, el dedo queda flotando fuera de la palma)."""
    perfil = [
        (0.0, radio * 0.88),              # base: se hunde en la palma
        (largo * 0.10, radio),            # nudillo
        (largo * 0.45, radio * 0.97),     # falange
        (largo * 0.72, radio * 0.86),     # de aquí adelgaza
        (largo * 0.87, radio * 0.70),
        (largo * 0.94, radio * 0.50),     # bole
        (largo * 0.98, radio * 0.30),
        (largo, radio * 0.12),            # punta redonda
    ]
    return _revolucion_bm(perfil, lados=lados)


def _contorno_estadio(ancho, fondo, lados=8):
    """Contorno de «estadio» —rectángulo con los dos extremos redondos—
    en el plano XY y centrado en el origen: la planta de un zapato.
    Requiere `fondo ≥ ancho`; `lados` es cuántos trozos tiene cada
    semicírculo. Sale en sentido antihorario, como pide `faces.new`."""
    radio = ancho / 2
    dy = fondo / 2 - radio          # distancia entre los dos centros
    puntos = []
    for i in range(lados + 1):      # puntera (+Y), de +X a −X
        t = math.pi * i / lados
        puntos.append((radio * math.cos(t), dy + radio * math.sin(t)))
    for i in range(lados + 1):      # talón (−Y), de −X a +X
        t = math.pi + math.pi * i / lados
        puntos.append((radio * math.cos(t), -dy + radio * math.sin(t)))
    return puntos


def _prisma_bm(contorno, alto):
    """Extrude un contorno plano (lista de (x, y)) hasta `alto` con la
    base en z=0: paredes suaves y tapones planos, como `_cilindro_bm`."""
    bm = bmesh.new()
    abajo = [bm.verts.new((x, y, 0.0)) for x, y in contorno]
    arriba = [bm.verts.new((x, y, alto)) for x, y in contorno]
    bm.faces.new(list(reversed(abajo)))
    bm.faces.new(arriba)
    n = len(contorno)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((abajo[i], abajo[j], arriba[j], arriba[i]))
    for cara in bm.faces:
        cara.smooth = len(cara.verts) == 4
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _tubo_bm(puntos, radio, lados=8):
    """Tubo cerrado que pasa por los puntos dados (lista de (x, y, z)):
    anillos perpendiculares a la trayectoria unidos por caras y con los
    extremos tapados. Es la sonrisa de la cara: su trayectoria se calcula
    sobre la superficie del óvalo para no quedar flotando ni metida."""
    bm = bmesh.new()
    centros = [Vector(p) for p in puntos]
    anillos = []
    for i, c in enumerate(centros):
        # tangente: hacia el siguiente punto (o desde el anterior, al final)
        paso = centros[i + 1] - c if i + 1 < len(centros) else c - centros[i - 1]
        t = paso.normalized()
        # una dirección perpendicular a la tangente: «arriba» fuera de ella
        arriba = Vector((0.0, 1.0, 0.0))
        if abs(t.dot(arriba)) > 0.99:      # la tangente mira a +Y: otra base
            arriba = Vector((0.0, 0.0, 1.0))
        n1 = (arriba - t * arriba.dot(t)).normalized()
        n2 = t.cross(n1)
        anillos.append([
            bm.verts.new(c + radio * (math.cos(a) * n1 + math.sin(a) * n2))
            for a in (2 * math.pi * k / lados for k in range(lados))
        ])
    for i in range(len(anillos) - 1):
        a, b = anillos[i], anillos[i + 1]
        for k in range(lados):
            j = (k + 1) % lados
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(anillos[0])))
    bm.faces.new(anillos[-1])
    for cara in bm.faces:
        cara.smooth = len(cara.verts) == 4
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _puntos_boca(z_base, x_max=0.13, curvatura=2.55):
    """Trayectoria de un labio sobre la superficie de la cara: recorre
    una parábola (`z_base + curvatura·x²`, las comisuras más arriba que
    el centro = sonrisa) y el eje Y se resuelve sobre la elipse de la
    cara para no quedar flotando ni metido en el óvalo negro."""
    puntos = []
    n = 17
    for i in range(n):
        x = -x_max + 2 * x_max * i / (n - 1)
        z = z_base + curvatura * x * x
        dentro = 1 - (x / CARA_SEMIEJES[0]) ** 2 \
            - ((z - CARA_CENTRO[2]) / CARA_SEMIEJES[2]) ** 2
        y = CARA_CENTRO[1] + CARA_SEMIEJES[1] * math.sqrt(max(dentro, 0.0)) + 0.006
        puntos.append((x, y, z))
    return puntos


def _radio_tronco(z):
    """Radio del tronco en la altura `z`, interpolando `TRONCO_PERFIL`.
    Lo usan el peto y los tirantes para calcarse a la superficie real
    del cuerpo (si se pone a ojo, al cambiar la cintura se despegan)."""
    for (z0, r0), (z1, r1) in zip(TRONCO_PERFIL, TRONCO_PERFIL[1:]):
        if z <= z1:
            t = (z - z0) / (z1 - z0)
            return r0 + t * (r1 - r0)
    return TRONCO_PERFIL[-1][1]


def _suave(t):
    """Smoothstep de 0 a 1: sube sin escalón, que es lo que quiero en
    los bordes del peto (un filo ahusado se ve como un corte raro)."""
    t = max(0.0, min(t, 1.0))
    return t * t * (3 - 2 * t)


def _peto_bm(semiangulo=math.radians(60), saliente=0.012,
             z0=0.60, z1=0.79):
    """Parche del PETO del overol (petición del 2026-12-07): una losa
    que sigue la superficie del tronco —el mismo perfil de revolución—
    separada `saliente` por delante. En los bordes el saliente baja a
    −0,002, o sea el borde se HUNDE en el cuerpo: así no flota ni se
    ve el canto en el aire. El borde de arriba queda por debajo del
    logo del pecho, que sigue en su sitio sobre la camiseta blanca."""
    n_z, n_a = 10, 12
    bm = bmesh.new()
    filas = []
    for i in range(n_z):
        u = i / (n_z - 1)
        z = z0 + (z1 - z0) * u
        rampa_z = _suave(min(u, 1 - u) * 2 / 0.24)   # banda de borde: 12%
        fila = []
        for j in range(n_a):
            v = j / (n_a - 1)
            phi = -semiangulo + 2 * semiangulo * v
            rampa_a = _suave(min(v, 1 - v) * 2 / 0.20)   # banda: 10%
            r = _radio_tronco(z) + (saliente + 0.002) * rampa_z * rampa_a - 0.002
            # φ = 0 es el frente (+Y): las caras se crean en el orden
            # que deja la normal hacia fuera, sin recalcular (la lámina
            # está abierta y `recalc` se la puede dar la vuelta).
            fila.append(bm.verts.new((r * math.sin(phi),
                                      0.75 * r * math.cos(phi), z)))
        filas.append(fila)
    for i in range(n_z - 1):
        for j in range(n_a - 1):
            bm.faces.new((filas[i][j], filas[i + 1][j],
                          filas[i + 1][j + 1], filas[i][j + 1]))
    for cara in bm.faces:
        cara.smooth = True
    return bm


def _puntos_tirante(x):
    """Trayectoria de un tirante del overol: sube por el pecho —sobre
    el peto al principio, sobre la camiseta después—, remata por
    encima del canto superior del tronco y baja por la espalda. Cada
    punto sale del perfil del tronco más 0,008 de holgura, para que el
    tubo se hunda un poco en el cuerpo en vez de flotar; el remate del
    hombro es el único punto en el aire, y ahí el borde del tronco
    muerde el tubo por dentro."""
    def pegado(z):
        r = _radio_tronco(z)
        return 0.75 * math.sqrt(max(r * r - x * x, 0.0)) + 0.008
    subida = (0.76, 0.82, 0.90, 0.96, 1.00)
    puntos = [(x, pegado(z), z) for z in subida]
    puntos.append((x, 0.015, 1.016))       # por encima del canto (1,014)
    puntos.append((x, -0.015, 1.016))
    puntos += [(x, -pegado(z), z) for z in reversed(subida)]
    return puntos


def _colocar(bm, centro, escala=None):
    """Escala (si hace falta) y coloca un bmesh ya construido en `centro`.
    El orden importa: la escala se aplica antes, en el origen."""
    if escala is not None:
        bmesh.ops.scale(bm, vec=escala, verts=bm.verts)
    bmesh.ops.translate(bm, vec=centro, verts=bm.verts)


def _pieza(nombre, bm, mat, hueso):
    """Convierte un bmesh en pieza del robot: malla + material + el hueso
    al que queda pegada. El peso es 100% rígido: cada pieza entera viaja
    con su hueso, sin mezclas (un robot son piezas duras, no gelatina)."""
    malla = bpy.data.meshes.new(nombre)
    bm.to_mesh(malla)
    bm.free()
    obj = bpy.data.objects.new(nombre, malla)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    grupo = obj.vertex_groups.new(name=hueso)
    grupo.add(list(range(len(malla.vertices))), 1.0, "REPLACE")
    return obj


def _materiales():
    """Los cinco materiales del robot. Solo `Main` es el que el juego
    tiñe: cada material es un grupo de la malla = una llamada de dibujo
    (5 para el robot entero, con el presupuesto de 200 de la sesión 2)."""
    return {
        "Main": material("Main", COLOR_MAIN, rugosidad=0.5),
        "cara": material("cara", COLOR_CARA, rugosidad=0.35),
        "acento": material_emisivo("acento", COLOR_ACENTO, intensidad=2.5),
        "logo": material("logo", COLOR_LOGO, rugosidad=0.5),
        "vaquero": material("vaquero", COLOR_VAQUERO, rugosidad=0.95),
    }


# ═══════════════════════════════════════════════════════════════════
#  EL ESQUELETO
# ═══════════════════════════════════════════════════════════════════

def _esqueleto():
    """Crea el armadura con los 11 huesos del robot.

    Jerarquía: la `cadera` es la raíz (NO se anima: el juego moverá el
    robot entero desde su raíz) y de ella cuelgan el `torso` —con `cabeza`
    y los dos brazos encima— y las dos piernas. Las articulaciones están
    EXACTAMENTE donde giran las piezas: hombro en el hombro, rodilla en la
    rodilla... si un hueso nace en otro sitio, la pieza gira alrededor de
    un punto equivocado y se desmonta."""
    arm = bpy.data.armatures.new("esqueleto")
    obj = bpy.data.objects.new("esqueleto", arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def hueso(nombre, cabeza, cola, padre=None):
        h = arm.edit_bones.new(nombre)
        h.head, h.tail = cabeza, cola
        h.parent = padre
        return h

    cadera = hueso("cadera", (0, 0, 0.45), (0, 0, 0.60))
    torso = hueso("torso", (0, 0, 0.60), (0, 0, 1.05), cadera)
    hueso("cabeza", (0, 0, 1.05), (0, 0, 1.55), torso)
    for lado, x in (("izq", -0.26), ("der", 0.26)):
        brazo = hueso(f"brazo_{lado}", (x, 0, 0.95), (x, 0, 0.69), torso)
        hueso(f"antebrazo_{lado}", (x, 0, 0.69), (x, 0, 0.40), brazo)
    for lado, x in (("izq", -0.13), ("der", 0.13)):
        muslo = hueso(f"muslo_{lado}", (x, 0, 0.50), (x, 0, 0.27), cadera)
        hueso(f"pantorrilla_{lado}", (x, 0, 0.27), (x, 0, 0.05), muslo)

    bpy.ops.object.mode_set(mode="OBJECT")
    # Por defecto los huesos rotan en cuaterniones: los clips se escriben
    # en ejes XYZ para poder razonarlos en grados (y se exportan igual).
    for pb in obj.pose.bones:
        pb.rotation_mode = "XYZ"
    obj.select_set(False)
    return obj


# ═══════════════════════════════════════════════════════════════════
#  LAS PIEZAS
# ═══════════════════════════════════════════════════════════════════

def _piezas(mats):
    """Todas las piezas del robot: nombre, geometría, material y hueso.
    El robot mide 1,58 m (de la base de los pies a la coronilla) y mira
    a +Y. `izq` es −X y `der` +X (visto desde arriba, mirando él a +Y)."""
    piezas = []

    def poner(nombre, bm, mat, hueso):
        piezas.append(_pieza(nombre, bm, mat, hueso))

    # ── Cabeza: caja de canto redondeado, estilo Funko (1,12 → 1,58) ──
    # Petición del 2026-12-07: «más cuadrada tipo Funko», no una bola.
    # El centro sube a 1,35 para dejar abajo el hueco del cuello; la
    # cara, los ojos y la boca se recolocan con él.
    bm = _caja_bm(CABEZA_SEMIEJES, exponente=CABEZA_EXPON)
    _colocar(bm, (0, 0, CABEZA_CENTRO_Z))
    poner("cabeza", bm, mats["Main"], "cabeza")

    # Orejas: cajitas redondeadas pegadas a los lados de la cabeza,
    # mitad dentro y mitad fuera, para romper la silueta de cubo.
    for lado, x in (("izq", -CABEZA_SEMIEJES[0]), ("der", CABEZA_SEMIEJES[0])):
        bm = _caja_bm((0.035, 0.05, 0.075), lados=12, filas=6)
        _colocar(bm, (x, 0, CABEZA_CENTRO_Z))
        poner(f"oreja_{lado}", bm, mats["Main"], "cabeza")

    # La cara negra: un óvalo que asoma por delante de la cabeza.
    bm = _esfera_bm(1.0, lados=16, anillos=10)
    _colocar(bm, CARA_CENTRO, escala=CARA_SEMIEJES)
    poner("cara", bm, mats["cara"], "cabeza")

    # Los ojos: salen un poco de la cara para que se asomen brillantes.
    # Suben 0,05 con la cara (centro 1,30 → 1,35) y el centro en Y se
    # apoya en la superficie del óvalo: del radio 0,055, la mitad de
    # dentro va metida en la cara y la mitad de fuera asoma.
    for lado, x in (("izq", -0.10), ("der", 0.10)):
        bm = _esfera_bm(0.055, lados=12, anillos=8)
        _colocar(bm, (x, 0.325, 1.39))
        poner(f"ojo_{lado}", bm, mats["acento"], "cabeza")

    # El cuello: cilindro corto que cierra el hueco entre el tronco
    # (1,02) y la cabeza (1,12). Va en el hueso `torso` y no en
    # `cabeza`: si girara con la cabeza, al inclinarla se abriría un
    # escalón en la base del cuello.
    bm = _cilindro_bm(0.09, 0.14)
    _colocar(bm, (0, 0, 1.00))
    poner("cuello", bm, mats["Main"], "torso")

    # La boca: DOS labios (petición del 2026-12-05: la sonrisa de un
    # solo tubo se veía «obligada»). Cada labio recorre su parábola
    # sobre la elipse de la cara (`_puntos_boca`); entre los dos queda
    # un hueco de 0,008 que se llena del negro de la cara. El inferior
    # es más grueso, como en las bocas de muñeco. Mismo material
    # emisivo que los ojos: el robot entero sigue en 5 llamadas.
    # Ancho 0,115 (no 0,13): más ancho, en las esquinas el labio se
    # salía de la cara negra y rozaba el ojo (render del 2026-12-06).
    # Suben 0,05 con la cara (centro 1,30 → 1,35), como los ojos.
    bm = _tubo_bm(_puntos_boca(1.288, x_max=0.115), radio=0.012, lados=8)
    poner("labio_sup", bm, mats["acento"], "cabeza")
    bm = _tubo_bm(_puntos_boca(1.253, x_max=0.115), radio=0.015, lados=8)
    poner("labio_inf", bm, mats["acento"], "cabeza")

    # ── Tronco: cuerpo de radio variable, 0,50 → 1,02 ──
    # Antes era un cilindro liso («un bidón puesto ahí», queja del
    # 2026-12-05). El perfil da caderas, cintura y pecho, y los cantos
    # salen redondeados porque empieza y termina en radio pequeño.
    # Escala 0,75 en Y: más hondo que ancho, como el cilindro viejo.
    # El perfil es `TRONCO_PERFIL`, que también lo usan el peto y los
    # tirantes del overol (tienen que calcarse a esta misma superficie).
    bm = _revolucion_bm(TRONCO_PERFIL, lados=20, escala_y=0.75)
    poner("tronco", bm, mats["Main"], "torso")

    # El logo del pecho: las cuatro ventanas de Windows (la referencia
    # del usuario), en azul y en el sitio donde antes estaba la luz de
    # pecho. La superficie en z = 0,85 está en y ≈ 0,1425 (radio 0,19 ×
    # escala 0,75): las cajas se incrustan un poco para no flotar sobre
    # la curvatura ni levantarse en las esquinas.
    ventanas = ((-0.025, -0.025), (0.025, -0.025),
                (-0.025, 0.025), (0.025, 0.025))
    for i, (dx, dz) in enumerate(ventanas):
        bm = bmesh.new()
        verts = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        bmesh.ops.scale(bm, vec=(0.042, 0.014, 0.042), verts=verts)
        bmesh.ops.translate(bm, vec=(dx, 0.144, 0.85 + dz), verts=verts)
        poner(f"logo_{i}", bm, mats["logo"], "torso")

    # ── Overol vaquero (petición del 2026-12-07): peto + tirantes ──
    # El peto va en el material `vaquero`, que el juego NO tiñe (todos
    # los robots llevan el mismo vaquero). `_peto_bm` lo calcula sobre
    # el perfil del tronco: por eso el logo de arriba sigue donde
    # estaba, por encima del peto y sobre la camiseta blanca.
    bm = _peto_bm()
    poner("peto", bm, mats["vaquero"], "torso")

    # Los tirantes: dos tubos que suben por el pecho —sobre el peto al
    # principio—, cruzan por encima del canto del tronco y bajan por
    # la espalda. Misma holgura que el peto: se miden contra el perfil
    # (`_puntos_tirante`), no a ojo.
    for lado, x in (("izq", -0.13), ("der", 0.13)):
        bm = _tubo_bm(_puntos_tirante(x), radio=0.015, lados=6)
        poner(f"tirante_{lado}", bm, mats["vaquero"], "torso")

    # ── Brazos: hombro, brazo, codo, antebrazo y mano por lado ──
    # Las bolas de articulación se REBAJAN (petición del 2026-12-07:
    # «que no parezcan balones»): 0,09 → 0,080/0,082. Siguen siendo
    # más anchas que los cilindros que unen, que es lo que hace que se
    # lea la articulación al doblar.
    for lado, x in (("izq", -0.26), ("der", 0.26)):
        bm = _esfera_bm(0.080, lados=14, anillos=9)
        _colocar(bm, (x, 0, 0.95))
        poner(f"hombro_{lado}", bm, mats["Main"], f"brazo_{lado}")

        bm = _cilindro_bm(0.075, 0.26)          # 0,69 → 0,95
        _colocar(bm, (x, 0, 0.69))
        poner(f"brazo_sup_{lado}", bm, mats["Main"], f"brazo_{lado}")

        # Codo: bola de 0,082 (con 0,075, igual que el brazo, quedaba
        # embebida y el brazo era un tubo sin codo). Al ser más ancha
        # que los dos cilindros, se ve la articulación al doblarse.
        bm = _esfera_bm(0.082, lados=14, anillos=9)
        _colocar(bm, (x, 0, 0.69))
        poner(f"codo_{lado}", bm, mats["Main"], f"antebrazo_{lado}")

        bm = _cilindro_bm(0.068, 0.24)          # 0,45 → 0,69
        _colocar(bm, (x, 0, 0.45))
        poner(f"brazo_inf_{lado}", bm, mats["Main"], f"antebrazo_{lado}")

        # Mano en agarre suave (petición del 2026-12-07: «las manos no
        # son naturales, deben ser más redondeados y funcionales: debe
        # llevar la chispa»; y luego «no se han quedado naturales y están
        # muy cuadrados»). La palma sigue siendo un elipsoide plano; los
        # dedos ahora son `_dedo_bm`: se adelgazan, rematan en punta
        # redonda, van de distinta longitud —índice junto al pulgar,
        # meñique el más corto—, se abren en abanico y se curvan HACIA
        # LA PALMA (+Y, hacia donde camina el robot): antes apuntaban al
        # dorso y, de espaldas, se veían de canto como paletas cuadradas.
        # Mismo
        # material y mismas piezas que siempre (6 por mano): siguen
        # siendo 4 primitivas de dibujo.
        signo = -1 if x < 0 else 1         # lado del pulgar
        bm = _esfera_bm(1.0, lados=14, anillos=9)
        _colocar(bm, (x, 0, 0.385), escala=(0.065, 0.05, 0.075))  # palma: 0,31 → 0,46
        poner(f"mano_{lado}", bm, mats["Main"], f"antebrazo_{lado}")
        # Cuatro dedos: (largo, radio, abanico). El `dx` lleva el signo
        # del lado para que el índice quede SIEMPRE junto al pulgar.
        for i, (largo, radio, abanico) in enumerate((
            (0.125, 0.0160, -2),   # índice
            (0.135, 0.0160, 0),    # medio: el más largo
            (0.130, 0.0155, 4),    # anular
            (0.110, 0.0140, 7),    # meñique: el más corto
        )):
            dx = signo * (0.054, 0.018, -0.018, -0.054)[i]
            bm = _dedo_bm(largo, radio)
            # De +Z (en pie) a colgado hacia abajo y curvado hacia la
            # PALMA (+Y): se rota la base, que hace de nudillo (si se
            # rota el centro, el dedo queda flotando fuera de la palma).
            bmesh.ops.rotate(bm, cent=(0, 0, 0),
                             matrix=Matrix.Rotation(math.radians(MANO_AGARRE_GRADOS - 180), 3, "X"),
                             verts=bm.verts)
            # Abanico: el dedo se abre hacia fuera (el meñique, más).
            bmesh.ops.rotate(bm, cent=(0, 0, 0),
                             matrix=Matrix.Rotation(math.radians(signo * abanico), 3, "Y"),
                             verts=bm.verts)
            _colocar(bm, (x + dx, 0, 0.328))       # nudillo dentro de la palma
            poner(f"dedo_mano_{lado}_{i}", bm, mats["Main"], f"antebrazo_{lado}")
        # Pulgar en el borde EXTERIOR —ahí es donde va el pulgar: por eso
        # la palma mira a +Y—, más grueso y más curvado que los dedos.
        # El giro en Y lleva el signo NEGADO (petición del 2026-12-07:
        # «los dedos gordos van hacia dentro, no hacia fuera»): con el
        # signo directo la punta entraba hacia el cuerpo (−X en la mano
        # derecha) y el pulgar cruzaba por dentro de la palma; con el
        # negado sale hacia fuera (+X), que es donde va con la palma
        # mirando a delante.
        bm = _dedo_bm(0.105, 0.019)
        bmesh.ops.rotate(bm, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.radians(PULGAR_AGARRE_GRADOS - 180), 3, "X"),
                         verts=bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0),
                         matrix=Matrix.Rotation(math.radians(-signo * 18), 3, "Y"),
                         verts=bm.verts)
        _colocar(bm, (x + signo * 0.058, 0, 0.362))
        poner(f"pulgar_{lado}", bm, mats["Main"], f"antebrazo_{lado}")

    # ── Piernas: cadera, muslo, rodilla, pantorrilla y pie por lado ──
    # El PANTALÓN del overol va en `vaquero`: cadera, muslo y
    # pantorrilla. La rodilla se queda blanca —es la articulación que
    # se ve al doblar— y también se rebaja (0,085 → 0,080).
    for lado, x in (("izq", -0.13), ("der", 0.13)):
        bm = _esfera_bm(0.11, lados=14, anillos=9)
        _colocar(bm, (x, 0, 0.47))
        poner(f"cadera_{lado}", bm, mats["vaquero"], "cadera")

        bm = _cilindro_bm(0.09, 0.24)           # 0,26 → 0,50
        _colocar(bm, (x, 0, 0.26))
        poner(f"muslo_{lado}", bm, mats["vaquero"], f"muslo_{lado}")

        bm = _esfera_bm(0.080, lados=14, anillos=9)
        _colocar(bm, (x, 0, 0.265))
        poner(f"rodilla_{lado}", bm, mats["Main"], f"pantorrilla_{lado}")

        bm = _cilindro_bm(0.075, 0.22)          # 0,045 → 0,265
        _colocar(bm, (x, 0, 0.045))
        poner(f"pantorrilla_{lado}", bm, mats["vaquero"], f"pantorrilla_{lado}")

        # Pie: talón redondo y TRES DEDOS delante (antes: un ladrillo
        # cuadrado). El cuerpo llega hasta la mitad del pie y los dedos
        # sobresalen con un hueco entre ellos: la separación se ve sola,
        # sin materiales ni cortes.
        bm = _prisma_bm(_contorno_estadio(0.16, 0.22), 0.09)
        _colocar(bm, (x, 0.02, 0))               # talón en y = −0,09
        poner(f"pie_{lado}", bm, mats["Main"], f"pantorrilla_{lado}")
        for i, dx in enumerate((-0.054, 0.0, 0.054)):
            bm = _prisma_bm(_contorno_estadio(0.046, 0.14), 0.075)
            _colocar(bm, (x + dx, 0.12, 0))      # dedos: y = 0,05 → 0,19
            poner(f"dedo_{lado}_{i}", bm, mats["Main"], f"pantorrilla_{lado}")

    return piezas


def _unir(piezas):
    """Une TODAS las piezas en una sola malla. Cada pieza con su material
    se exporta como un grupo de la malla: 5 materiales = 5 llamadas de
    dibujo para el robot entero (el presupuesto de la sesión 2 eran 200)."""
    for obj in piezas:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = piezas[0]
    bpy.ops.object.join()
    robot = piezas[0]
    robot.name = robot.data.name = "robot"
    robot.select_set(False)
    return robot


# ═══════════════════════════════════════════════════════════════════
#  LOS CLIPS
# ═══════════════════════════════════════════════════════════════════

# Los huesos que se animan. La cadera no: el juego mueve el robot entero.
HUESOS = [
    "torso", "cabeza",
    "brazo_izq", "antebrazo_izq", "brazo_der", "antebrazo_der",
    "muslo_izq", "pantorrilla_izq", "muslo_der", "pantorrilla_der",
]


def _pose(cambios):
    """Posición COMPLETA del esqueleto en un fotograma: el hueso que no
    aparece, a cero. Hace falta escribirlos todos en todos los fotogramas:
    si un hueso se salta uno, arrastra el valor anterior y el clip sale
    torcido."""
    return {h: cambios.get(h, (0.0, 0.0, 0.0)) for h in HUESOS}


# ── Idle (2 s): parado, mirando a un lado y otro, con un leve respire. ──
# Los codos SEMI DOBLADOS en todos los fotogramas: con el brazo recto
# el robot parecía un palo y ni se veía el codo. Primero y último
# fotograma IGUALES: así el ciclo cierra sin saltos.
_CODO_REPOSO = {"antebrazo_izq": (14, 0, 0), "antebrazo_der": (14, 0, 0)}
_IDLE = [
    (1, _pose(_CODO_REPOSO)),
    (15, _pose({**_CODO_REPOSO, "cabeza": (0, 8, 0)})),
    (30, _pose({**_CODO_REPOSO, "torso": (-3, 0, 0), "cabeza": (0, 0, 0)})),
    (45, _pose({**_CODO_REPOSO, "cabeza": (0, -8, 0)})),
    (60, _pose(_CODO_REPOSO)),
]

# ── Walking (40 fotogramas = 1,33 s por ciclo): pierna y brazo OPUESTOS,
# como al andar. Grados: muslo `+` = hacia delante; pantorrilla `−` = la
# rodilla se dobla hacia atrás; brazo `+` = hacia delante. Los codos
# quedan doblados (14°) como en el Idle: brazo recto = palo. ──
_paso_delante = _pose({
    **_CODO_REPOSO,
    "torso": (-6, 0, 0),
    "muslo_der": (25, 0, 0), "pantorrilla_der": (-5, 0, 0),
    "muslo_izq": (-25, 0, 0), "pantorrilla_izq": (-30, 0, 0),
    "brazo_der": (-20, 0, 0), "brazo_izq": (20, 0, 0),
})
_paso_al_medio = _pose({
    **_CODO_REPOSO,
    "torso": (-6, 0, 0),
    "pantorrilla_der": (-25, 0, 0), "pantorrilla_izq": (-25, 0, 0),
})
_paso_detras = _pose({
    **_CODO_REPOSO,
    "torso": (-6, 0, 0),
    "muslo_der": (-25, 0, 0), "pantorrilla_der": (-30, 0, 0),
    "muslo_izq": (25, 0, 0), "pantorrilla_izq": (-5, 0, 0),
    "brazo_der": (20, 0, 0), "brazo_izq": (-20, 0, 0),
})
_CAMINAR = [
    (1, _paso_delante), (10, _paso_al_medio), (20, _paso_detras),
    (30, _paso_al_medio), (40, _paso_delante),
]

# ── Running (30 fotogramas = 1 s): lo mismo con más batimiento, más
# inclinación del torso y los CUEBOS doblados (antebrazo a 75°). ──
_correr_delante = _pose({
    "torso": (-15, 0, 0),
    "muslo_der": (45, 0, 0), "pantorrilla_der": (-20, 0, 0),
    "muslo_izq": (-45, 0, 0), "pantorrilla_izq": (-75, 0, 0),
    "brazo_der": (-50, 0, 0), "antebrazo_der": (75, 0, 0),
    "brazo_izq": (50, 0, 0), "antebrazo_izq": (75, 0, 0),
})
_correr_al_medio = _pose({
    "torso": (-15, 0, 0),
    "pantorrilla_der": (-60, 0, 0), "pantorrilla_izq": (-60, 0, 0),
    "antebrazo_der": (75, 0, 0), "antebrazo_izq": (75, 0, 0),
})
_correr_detras = _pose({
    "torso": (-15, 0, 0),
    "muslo_der": (-45, 0, 0), "pantorrilla_der": (-75, 0, 0),
    "muslo_izq": (45, 0, 0), "pantorrilla_izq": (-20, 0, 0),
    "brazo_der": (50, 0, 0), "antebrazo_der": (75, 0, 0),
    "brazo_izq": (-50, 0, 0), "antebrazo_izq": (75, 0, 0),
})
_CORRER = [
    (1, _correr_delante), (8, _correr_al_medio), (15, _correr_detras),
    (22, _correr_al_medio), (30, _correr_delante),
]

# ── Jump (30 fotogramas = 1 s): se encoge, estira en el aire con los
# brazos arriba, aterriza agachado y vuelve al reposo. DE UNA SOLA VEZ:
# el juego la dispara con Espacio y al terminar funde con Idle. ──
_SALTAR = [
    (1, _pose({})),
    (6, _pose({
        "torso": (-25, 0, 0), "cabeza": (-10, 0, 0),
        "muslo_der": (55, 0, 0), "muslo_izq": (55, 0, 0),
        "pantorrilla_der": (-95, 0, 0), "pantorrilla_izq": (-95, 0, 0),
        "brazo_der": (-35, 0, 0), "brazo_izq": (-35, 0, 0),
    })),
    (12, _pose({
        "muslo_der": (25, 0, 0), "muslo_izq": (25, 0, 0),
        "pantorrilla_der": (-35, 0, 0), "pantorrilla_izq": (-35, 0, 0),
        "brazo_der": (140, 0, 0), "brazo_izq": (140, 0, 0),
    })),
    (18, _pose({
        "muslo_der": (15, 0, 0), "muslo_izq": (15, 0, 0),
        "pantorrilla_der": (-25, 0, 0), "pantorrilla_izq": (-25, 0, 0),
        "brazo_der": (90, 0, 0), "brazo_izq": (90, 0, 0),
    })),
    (24, _pose({
        "torso": (-20, 0, 0),
        "muslo_der": (45, 0, 0), "muslo_izq": (45, 0, 0),
        "pantorrilla_der": (-80, 0, 0), "pantorrilla_izq": (-80, 0, 0),
        "brazo_der": (-20, 0, 0), "brazo_izq": (-20, 0, 0),
    })),
    (30, _pose({})),
]

# ── Punch (24 fotogramas = 0,8 s): el golpe de la embestida (sesión 4).
# Golpea el brazo DERECHO: el torso se echa atrás (−y = gira a la derecha)
# y en el golpe sale girado al revés (+y), con la pierna derecha lanzada. ──
_GOLPEAR = [
    (1, _pose({})),
    (6, _pose({
        "torso": (0, -12, 0),
        "muslo_der": (-10, 0, 0), "muslo_izq": (10, 0, 0),
        "brazo_der": (-45, 0, 0), "antebrazo_der": (95, 0, 0),
        "brazo_izq": (15, 0, 0), "antebrazo_izq": (30, 0, 0),
    })),
    (10, _pose({
        "torso": (0, 14, 0),
        "muslo_der": (25, 0, 0), "muslo_izq": (-15, 0, 0),
        "brazo_der": (85, 0, 0), "antebrazo_der": (5, 0, 0),
        "brazo_izq": (-20, 0, 0), "antebrazo_izq": (45, 0, 0),
    })),
    (16, _pose({
        "torso": (0, 10, 0),
        "brazo_der": (75, 0, 0), "antebrazo_der": (10, 0, 0),
        "brazo_izq": (-15, 0, 0), "antebrazo_izq": (40, 0, 0),
    })),
    (24, _pose({})),
]


def _clips():
    """Los cinco clips en el orden en que los usa el juego."""
    return [
        ("Idle", _IDLE),
        ("Walking", _CAMINAR),
        ("Running", _CORRER),
        ("Jump", _SALTAR),
        ("Punch", _GOLPEAR),
    ]


def _clip(armadura, nombre, fotogramas):
    """Crea la ACCIÓN `nombre` con los fotogramas dados y la deja activa
    en la armadura.

    Antes de cada clip se borra la animación anterior: así cada clip es
    una acción aparte con su nombre (lo que el juego pide después), no
    todos los keyframes mezclados en uno. Al terminar, la última queda
    asignada a la armadura; con eso el exportador de glTF de Blender 4.5
    recoge las cinco (verificado en `io_scene_gltf2`, modo ACTIONS).
    """
    if armadura.animation_data:
        armadura.animation_data_clear()
    for pb in armadura.pose.bones:
        pb.rotation_euler = (0.0, 0.0, 0.0)     # empezar cada clip de cero
    for fotograma, pose in fotogramas:
        for nombre_hueso, grados in pose.items():
            pb = armadura.pose.bones[nombre_hueso]
            pb.rotation_euler = tuple(math.radians(g) for g in grados)
            pb.keyframe_insert(data_path="rotation_euler", frame=fotograma)
    armadura.animation_data.action.name = nombre


# ═══════════════════════════════════════════════════════════════════
#  VACIAR, EXPORTAR Y RESUMIR
# ═══════════════════════════════════════════════════════════════════

def _vaciar_escena():
    """Borra lo que trae Blender por defecto (el cubo, la luz y la
    cámara) y las acciones huérfanas de una ejecución anterior."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for bloque in (bpy.data.meshes, bpy.data.materials, bpy.data.armatures,
                   bpy.data.actions):
        for dato in list(bloque):
            if dato.users == 0:
                bloque.remove(dato)


def _exportar():
    """Vuelca la escena a `public/modelos/robot.glb`.
    `export_animation_mode="ACTIONS"` escribe UNA animación por ACCIÓN con
    su nombre; `export_extras` convierte las propiedades en `userData`
    (convenio ADR-0005, por si el robot necesita marcas en el futuro)."""
    os.makedirs(os.path.dirname(RUTA_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=RUTA_GLB,
        export_format="GLB",
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_skins=True,
        export_extras=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
    )


def _resumen():
    """Lo que pesa el robot: vértices, triángulos, huesos, clips y kB."""
    robot = next(o for o in bpy.data.objects if o.type == "MESH")
    triangulos = sum(len(p.vertices) - 2 for p in robot.data.polygons)
    acciones = sorted(a.name for a in bpy.data.actions)
    kB = os.path.getsize(RUTA_GLB) / 1024
    print(f"robot.glb → {len(robot.data.vertices)} vértices, {triangulos} triángulos, "
          f"{len(robot.vertex_groups)} grupos de hueso, "
          f"{len(acciones)} clips ({', '.join(acciones)}), {kB:.0f} kB")


if __name__ == "__main__":
    # El glTF mide los clips en SEGUNDOS: a 30 fps, Walking (40 fotogramas)
    # dura 1,33 s y Running (30) 1 s. Blender trae 24 fps por defecto.
    bpy.context.scene.render.fps = 30
    _vaciar_escena()
    armadura = _esqueleto()
    mats = _materiales()
    robot = _unir(_piezas(mats))
    robot.modifiers.new("huesos", "ARMATURE").object = armadura
    for nombre, fotogramas in _clips():
        _clip(armadura, nombre, fotogramas)
    _exportar()
    _resumen()
