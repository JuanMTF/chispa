"""
azotea.py — la azotea flotante de Chispa, construida por guion (ADR-0004).

Uso (en la carpeta del juego):
    blender --background --python herramientas/blender/azotea.py

Qué hace: borra la escena, construye el escenario pieza a pieza con las
medidas de abajo y exporta `public/modelos/azotea.glb`. El escenario va a
escala ×1.5 (`ESCALA`) e incluye las dos plantas del edificio y el agua
de la inundación, que queda a ras de la base del edificio.

Por qué un guion y no modelarlo a mano: las medidas quedan a la vista, en
git se ve qué cambió y cambiar una cifra recoloca el escenario entero.

Convenio con el juego (ADR-0005): el juego NO busca objetos por nombre.
  · `colision = 1` → el objeto choca y entra en las físicas.
  · `tipo`         → marca un punto especial en un vacío (aparicion, chispa,
                     turbo, muelle, ascensor, antena).
  · `rotacion`, `altura` → datos extra que el juego lee en `userData`.

Tropiezos de la sesión 2 que este guion resuelve:
  · Los colores de Blender son lineales: `hex_a_rgb` convierte el sRGB.
  · Una malla por guion no tiene UV: `_uv` proyecta por cubo (4 m = 1 UV).
  · Blender es Z arriba y Three.js Y: el exportador lo convierte, pero los
    ángulos guardados como propiedad no (los convierte `azotea.ts`).
"""

import math
import os

import bmesh
import bpy
from mathutils import Matrix

# ═══════════════════════════════════════════════════════════════════
#  MEDIDAS DEL ESCENARIO — lo único que se toca para ajustarlo
# ═══════════════════════════════════════════════════════════════════

# ── Escala general ──────────────────────────────────────────────────
# El boceto medía la mitad: con ×1.5 la azotea no se queda pequeña para
# un juego de robots. TODA medida lineal se escribe como `… * ESCALA`,
# así que cambiar esta cifra recoloca o redimensiona el escenario entero.
# Los ángulos y los contadores no se multiplican.
ESCALA = 1.5

# ── La cubierta: el octógono que flota ─────────────────────────────
RADIO_CUBIERTA = 16.0 * ESCALA   # circunradio del octógono (m)
GRUESO_CUBIERTA = 1.5 * ESCALA   # grosor de la losa (m); la cara de arriba, z=0

# ── La tarima central: el escenario del centro ─────────────────────
RADIO_TARIMA = 5.0 * ESCALA      # circunradio (m)
ALTO_TARIMA = 1.5 * ESCALA       # cuánto sube sobre la cubierta (m)

# ── Las dos terrazas (este y oeste) con su rampa ───────────────────
ANCHO_TERRAZA = 6.0 * ESCALA     # lado en X (m)
FONDO_TERRAZA = 8.0 * ESCALA     # lado en Y (m)
ALTO_TERRAZA = 2.0 * ESCALA      # altura sobre la cubierta (m)
X_TERRAZA = 9.0 * ESCALA         # distancia del centro (m)
ANCHO_RAMPA = 3.0 * ESCALA
LARGO_RAMPA = 5.0 * ESCALA       # de la cubierta al borde de la terraza

# ── La torre con su ascensor ───────────────────────────────────────
# Cambia ALTO_TORRE, reexporta: la torre crece y el ascensor y el
# muelle de la cúspide se ajustan solos (check de la sesión 2).
ALTO_TORRE = 8.0 * ESCALA
LADO_TORRE = 6.0 * ESCALA        # lado exterior (m)
GRUESO_PARED = 0.4 * ESCALA
Y_TORRE = -9.0 * ESCALA          # la torre vive al sur de la cubierta
GRUESO_TECHO = 0.4 * ESCALA
ANCHO_ASCENSOR = 4.0 * ESCALA
GRUESO_ASCENSOR = 0.4 * ESCALA

# ── La isla con su puente (al norte) ───────────────────────────────
RADIO_ISLA = 4.0 * ESCALA
Y_ISLA = 27.0 * ESCALA          # bastante más separada (antes 22): el puente
                                # se estira hasta ~13 m y ya da juego
ANCHO_PUENTE = 3.0 * ESCALA
# El puente NO lleva una cifra a mano: mide el hueco real entre el borde de
# la cubierta y el de la isla, y los dos lados del octógono se miden por el
# APOTEMA (el radio hasta el lado plano), no por el circunradio. Así, al
# mover Y_ISLA el puente crece o encoge solo y no queda ni una rendija:
# una cifra fija dejaba 16 cm de hueco (revisión del 2026-12-02).
LARGO_PUENTE = (
    Y_ISLA
    - RADIO_ISLA * math.cos(math.pi / 8)
    - RADIO_CUBIERTA * math.cos(math.pi / 8)
)
GRUESO_PUENTE = 0.5 * ESCALA

# ── La base de la isla: zócalo y pilares (petición 2026-12-03) ─────
# Solo con la losa la isla se veía volada («parecía un helipuerto»). El
# zócalo estrecha la losa por abajo y le da cuerpo; los cuatro pilares
# bajan de él hasta el agua, igual que los de la base grande. Van a la
# MISMA fase que esos pilares: ángulos del octógono (22,5° + k·45°), no
# caras, para que se empotren en el canto del zócalo y no quedan rendijas.
GRUESO_ZOCALO_ISLA = 0.8 * ESCALA
RADIO_ZOCALO_ISLA = RADIO_ISLA - 0.8 * ESCALA
RADIO_PILAR_ISLA = 0.6 * ESCALA
NUM_PILARES_ISLA = 4
RADIO_PILARES_ISLA = RADIO_ZOCALO_ISLA - RADIO_PILAR_ISLA

# ── La antena: la meta del juego ────────────────────────────────────
# Tiene que ser lo más alto de la azotea (más que la torre, que llega a
# ALTO_TARIMA + GRUESO_TECHO): si queda por debajo no se distingue desde
# lejos. El mástil va a bandas blancas y rojas alternas, como se pintan
# las antenas reales a cierta altura para que se vean (petición del
# 2026-12-03).
ALTO_MASTIL = 9.0 * ESCALA
ALTO_PLATO = 6.0 * ESCALA       # a qué altura sobre la base del mástil va el plato
RADIO_MASTIL = 0.18 * ESCALA
NUM_BANDAS = 8                  # tramos alternos; con número par, el de arriba es rojo

# ── Los obstáculos del puente y de la isla (petición del 2026-12-03) ─
ALTO_VALLA = 0.8 * ESCALA       # 1,2 m: por debajo del salto de ~1,5 m (diseno.md)
GRUESO_VALLA = 0.4 * ESCALA
FRACCION_VALLA = 0.25           # a lo largo del puente: 0 = cubierta, 1 = isla
LARGO_MURETE_ISLA = 3.6 * ESCALA
Y_MURETE_ISLA = -2.0 * ESCALA   # local a la isla: entre el puente y la chispa

# ── El edificio bajo la azotea: las 2 últimas plantas (diseno.md) ──
# Solo el exterior por ahora: muros, forjados y ventanas. El interior se
# juega en la sesión de niveles, cuando el agua empiece a subir.
NUM_PLANTAS = 2
ALTO_PLANTA = 4.0 * ESCALA       # 6 m por planta
RADIO_EDIFICIO = 14.0 * ESCALA   # la azotea sobresale ~3 m como alero
GRUESO_FORJADO = 0.35 * ESCALA   # el canto del forjado, que se ve desde fuera
ANCHO_VENTANA = 1.4 * ESCALA
ALTO_VENTANA = 1.8 * ESCALA
MARCO_VENTANA = 0.12 * ESCALA    # grosor del marco (y lo que sobresale)
GRUESO_VIDRIO = 0.06 * ESCALA

# ── El agua de la inundación (solo visual) ─────────────────────────
# Un plano azul y transparente en la cota `NIVEL_AGUA`. Va a ras de la
# BASE del edificio, no pegada al alero: con el agua a -4×ESCALA solo se
# veía una franja del edificio y el escenario entero parecía flotar
# (petición del 2026-12-03). La cota se calcula de NUM_PLANTAS y
# ALTO_PLANTA, así que si cambias el número de plantas el agua se
# recoloca sola. Subirla es como hacer subir el agua; el mecanismo de la
# subida llega en la sesión de niveles (diseno.md).
NIVEL_AGUA = -(GRUESO_CUBIERTA + NUM_PLANTAS * ALTO_PLANTA)
LADO_AGUA = 160.0 * ESCALA       # grande para perderse en la niebla

# ── Los pilares que sostienen el alero ─────────────────────────────
# Van empotrados en las ESQUINAS del edificio (fase pi/8, es decir
# 22,5° + k·45°). Estaban en el centro de cada cara, a 1,4 m de los
# muros: se veían volados, con una rendija de aire de fondo por medio, y
# además tapaban la ventana del medio. En la esquina el pilar se cruza
# con el muro y el forjado y no queda hueco (revisión del 2026-12-03).
RADIO_PILAR = 0.8 * ESCALA
HUNDIMIENTO_PILAR = 0.6 * ESCALA    # lo que se hunde por debajo del agua:
                                    # acabar a ras del plano hace parpadear
LARGO_PILAR = NUM_PLANTAS * ALTO_PLANTA + HUNDIMIENTO_PILAR
NUM_PILARES = 8
FASE_PILARES = math.pi / 8          # ángulos de las esquinas del octógono
RADIO_PILARES = RADIO_EDIFICIO + 0.5 * ESCALA  # se empotra en el ángulo

# ── Cajas, muretes y muelles ───────────────────────────────────────
LADO_CAJA = 1.0 * ESCALA
LARGO_MURETE = 3.0 * ESCALA
GRUESO_MURETE = 0.4 * ESCALA
ALTO_MURETE = 1.0 * ESCALA
ANCHO_MUELLE = 1.5 * ESCALA
LARGO_MUELLE = 3.0 * ESCALA
ALTO_MUELLE = 0.6 * ESCALA       # cuánto sube la cara alta del trampolín (m)

# ── Texturas: 1 unidad de UV = 4 m (proyección de cubo) ────────────
# No se multiplica por ESCALA: las losas siguen midiendo 2 m.
UV_METROS = 4.0

# ── Colores en sRGB; el guion los pasa a lineal (tropiezo) ─────────
COLOR_SUELO = "#8a93a3"
COLOR_LOSA = "#9aa4b2"
COLOR_METAL = "#8b94a3"
COLOR_ACERO = "#70798a"
COLOR_MADERA = "#a1744f"
COLOR_CAJA = "#c8a06a"
COLOR_MURO = "#7c8698"           # hormigón de las plantas de abajo
COLOR_VIDRIO = "#1b2733"         # ventanas: casi negro azulado
COLOR_AGUA = "#2f6fa8"           # la inundación
COLOR_ANTENA_BLANCO = "#e9edf2"  # bandas del mástil: blanco y rojo, como
COLOR_ANTENA_ROJO = "#d2352c"    # las antenas reales (petición 2026-12-03)

# Ruta de salida: relativa a la raíz del juego, no al CWD.
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUTA_GLB = os.path.join(RAIZ, "public", "modelos", "azotea.glb")


# ═══════════════════════════════════════════════════════════════════
#  AUXILIARES
# ═══════════════════════════════════════════════════════════════════

def _lineal(c):
    """sRGB → lineal: la corrección de gamma que Blender espera."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_a_rgb(hexadecimal):
    """`#rrggbb` (sRGB) → los cuatro componentes lineales de Blender.
    Escrito tal cual, un color sRGB sale lavado (tropiezo de la sesión)."""
    h = hexadecimal.lstrip("#")
    r, g, b = (int(h[i: i + 2], 16) / 255 for i in (0, 2, 4))
    return (_lineal(r), _lineal(g), _lineal(b), 1.0)


def material(nombre, color, rugosidad=0.9, metalico=0.0, alpha=1.0):
    """Material Principled con el color ya convertido a lineal.
    El nodo se busca por SU TIPO y no por su nombre: con la interfaz en
    español el nodo por defecto se traduce y `nodes["Principled BSDF"]`
    revienta con KeyError (hallazgo de la revisión del 2026-12-02).
    `alpha` < 1 deja el material transparente (el agua)."""
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    r, g, b, _ = hex_a_rgb(color)
    bsdf.inputs["Base Color"].default_value = (r, g, b, alpha)
    bsdf.inputs["Roughness"].default_value = rugosidad
    bsdf.inputs["Metallic"].default_value = metalico
    return mat


def _objeto(nombre, bm, mat, colision=False, tipo=None, **extras):
    """Convierte un bmesh en objeto de escena y le escribe las propiedades
    que el juego leerá como `userData` (ADR-0005)."""
    malla = bpy.data.meshes.new(nombre)
    bm.to_mesh(malla)
    bm.free()
    obj = bpy.data.objects.new(nombre, malla)
    bpy.context.scene.collection.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if colision:
        obj["colision"] = 1
    if tipo:
        obj["tipo"] = tipo
    for clave, valor in extras.items():
        obj[clave] = valor
    return obj


def _uv(obj):
    """Da UVs a la malla por proyección de cubo (1 UV = 4 m).
    Sin UV la textura no sabe dónde ir (tropiezo de la sesión)."""
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=UV_METROS, correct_aspect=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def _caja_bm(ancho, fondo, alto, base_en_cero=True):
    """Caja de `ancho` × `fondo` × `alto`; con la base en z=0 por defecto."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(ancho, fondo, alto), verts=bm.verts)
    if base_en_cero:
        bmesh.ops.translate(bm, vec=(0, 0, alto / 2), verts=bm.verts)
    return bm


def _caja_en(bm, centro, giro, dx, dy, dz):
    """Añade una caja YA COLOCADA a la malla `bm`: `centro` (x, y, z),
    `giro` sobre Z y dimensiones en las X/Y/Z locales (antes del giro).
    Así muchas cajas caben en una sola malla = una sola llamada de
    dibujo: es como se construyen las ventanas del edificio."""
    verts = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    matriz = (
        Matrix.Translation(centro)
        @ Matrix.Rotation(giro, 4, "Z")
        @ Matrix.Diagonal((dx, dy, dz, 1.0))
    )
    bmesh.ops.transform(bm, matrix=matriz, verts=verts)


def _octogono_bm(radio, alto):
    """Prisma octogonal: la cubierta, la tarima y la isla."""
    bm = bmesh.new()
    abajo, arriba = [], []
    for i in range(8):
        angulo = 2 * math.pi * i / 8 + math.pi / 8  # lados planos a ±X y ±Y
        x = radio * math.cos(angulo)
        y = radio * math.sin(angulo)
        abajo.append(bm.verts.new((x, y, 0)))
        arriba.append(bm.verts.new((x, y, alto)))
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((abajo[i], abajo[j], arriba[j], arriba[i]))
    bm.faces.new(arriba)
    bm.faces.new(list(reversed(abajo)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _cilindro_en(bm, centro, radio, alto, lados=8):
    """Añade un cilindro YA COLOCADO a la malla `bm`: base en `centro`
    (x, y, z). Igual que `_caja_en`, pero redondo: así los tramos de color
    del mástil caben en DOS mallas (una por color) en vez de en ocho
    objetos sueltos, que serían ocho llamadas de dibujo más."""
    verts = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=lados,
        radius1=radio, radius2=radio, depth=alto,
    )["verts"]
    matriz = Matrix.Translation((centro[0], centro[1], centro[2] + alto / 2))
    bmesh.ops.transform(bm, matrix=matriz, verts=verts)


def _cilindro_bm(radio, alto, lados=8):
    """Cilindro con `lados` caras y la base en z=0: pilares y tuberías."""
    bm = bmesh.new()
    _cilindro_en(bm, (0.0, 0.0, 0.0), radio, alto, lados)
    return bm


def _rampa_bm(ancho, largo, alto):
    """Rampa que sube de z=0 a z=`alto` a lo largo del eje Y
    (el borde alto queda en +Y)."""
    bm = bmesh.new()
    v = [
        bm.verts.new((-ancho / 2, -largo / 2, 0)),
        bm.verts.new((ancho / 2, -largo / 2, 0)),
        bm.verts.new((ancho / 2, largo / 2, 0)),
        bm.verts.new((-ancho / 2, largo / 2, 0)),
        bm.verts.new((ancho / 2, largo / 2, alto)),
        bm.verts.new((-ancho / 2, largo / 2, alto)),
    ]
    bm.faces.new((v[0], v[1], v[2], v[3]))   # base
    bm.faces.new((v[3], v[2], v[4], v[5]))   # pared trasera
    bm.faces.new((v[1], v[2], v[4]))         # costado +X
    bm.faces.new((v[0], v[5], v[3]))         # costado -X
    bm.faces.new((v[0], v[1], v[4], v[5]))   # la cara por la que se sube
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def vacio(nombre, x, y, z, tipo, rotacion=None, **datos):
    """Vacío que marca un punto especial: no dibuja, pero el juego lo lee
    por su `tipo` (ADR-0005). `rotacion` es el giro en grados (Z de Blender)
    con el que el personaje debe aparecer mirando."""
    obj = bpy.data.objects.new(nombre, None)
    obj.empty_display_type = "PLAIN_AXES"
    obj.location = (x, y, z)
    bpy.context.scene.collection.objects.link(obj)
    obj["tipo"] = tipo
    if rotacion is not None:
        obj["rotacion"] = rotacion
        obj.rotation_euler = (0.0, 0.0, math.radians(rotacion))
    for clave, valor in datos.items():
        obj[clave] = valor
    return obj


def _hacia(x, y):
    """Ángulo (grados) para que un personaje en (x, y) mire al centro."""
    return round(math.degrees(math.atan2(-x, y)), 2)


# ═══════════════════════════════════════════════════════════════════
#  EL ESCENARIO, PIEZA A PIEZA
# ═══════════════════════════════════════════════════════════════════

def _cubierta(mat):
    """El octógono que flota: su cara de arriba es z=0, el nivel del juego."""
    bm = _octogono_bm(RADIO_CUBIERTA, GRUESO_CUBIERTA)
    bmesh.ops.translate(bm, vec=(0, 0, -GRUESO_CUBIERTA), verts=bm.verts)
    cubierta = _objeto("cubierta", bm, mat, colision=True)
    _uv(cubierta)


def _tarima(mat):
    """La tarima central: un octógono elevado en el centro de la cubierta."""
    tarima = _objeto("tarima", _octogono_bm(RADIO_TARIMA, ALTO_TARIMA), mat, colision=True)
    _uv(tarima)


def _terraza_y_rampa(mats, signo, nombre):
    """Una terraza con su rampa. `signo` +1 (este) o -1 (oeste): la rampa
    del este sube desde el sur y la del oeste desde el norte, para que las
    dos se vean distintas desde fuera."""
    x = signo * X_TERRAZA
    terraza = _objeto(
        f"terraza_{nombre}",
        _caja_bm(ANCHO_TERRAZA, FONDO_TERRAZA, ALTO_TERRAZA),
        mats["losa"], colision=True,
    )
    terraza.location = (x, 0, 0)
    _uv(terraza)

    rampa = _objeto(
        f"rampa_{nombre}",
        _rampa_bm(ANCHO_RAMPA, LARGO_RAMPA, ALTO_TERRAZA),
        mats["suelo"], colision=True,
    )
    if signo > 0:
        rampa.location = (x, -FONDO_TERRAZA / 2 - LARGO_RAMPA / 2, 0)
    else:
        rampa.location = (x, FONDO_TERRAZA / 2 + LARGO_RAMPA / 2, 0)
        rampa.rotation_euler = (0, 0, math.pi)  # 180°: el borde alto, al sur
    _uv(rampa)


def _muelle(x, y, z, lanzamiento, mats, nombre):
    """Un muelle (trampolín): su cara alta apunta en `lanzamiento` (grados,
    90 = al norte), que es la dirección en la que empuja a quien lo pisa."""
    muelle = _objeto(
        f"muelle_{nombre}",
        _rampa_bm(ANCHO_MUELLE, LARGO_MUELLE, ALTO_MUELLE),
        mats["madera"], colision=True, tipo="muelle",
    )
    muelle.location = (x, y, z)
    muelle.rotation_euler = (0, 0, math.radians(lanzamiento - 90))
    _uv(muelle)


def _torre(mats):
    """La torre con su ascensor: cuatro paredes, el ascensor pegado a la
    cara este, el techo donde se baja y el muelle de la cúspide."""
    mitad = LADO_TORRE / 2
    interno = LADO_TORRE - 2 * GRUESO_PARED
    paredes = [
        ("sur", 0.0, Y_TORRE - mitad + GRUESO_PARED / 2, LADO_TORRE, GRUESO_PARED),
        ("norte", 0.0, Y_TORRE + mitad - GRUESO_PARED / 2, LADO_TORRE, GRUESO_PARED),
        ("oeste", -mitad + GRUESO_PARED / 2, Y_TORRE, GRUESO_PARED, interno),
        ("este", mitad - GRUESO_PARED / 2, Y_TORRE, GRUESO_PARED, interno),
    ]
    for nombre, px, py, ancho, fondo in paredes:
        pared = _objeto(f"pared_{nombre}", _caja_bm(ancho, fondo, ALTO_TORRE), mats["acero"], colision=True)
        pared.location = (px, py, 0)
        _uv(pared)

    # El ascensor: sube desde la cubierta hasta ALTO_TORRE. Ese tope viaja
    # en la propiedad `altura`, así que al cambiar la cifra se recoloca.
    ascensor = _objeto(
        "ascensor",
        _caja_bm(ANCHO_ASCENSOR, ANCHO_ASCENSOR, GRUESO_ASCENSOR),
        mats["metal"], colision=True, tipo="ascensor", altura=ALTO_TORRE,
    )
    ascensor.location = (mitad + ANCHO_ASCENSOR / 2, Y_TORRE, 0)
    _uv(ascensor)

    # El techo: donde se pisa el ascensor cuando llega arriba.
    techo = _objeto(
        "techo_torre",
        _caja_bm(LADO_TORRE + 0.6, LADO_TORRE + 0.6, GRUESO_TECHO),
        mats["acero"], colision=True,
    )
    techo.location = (0, Y_TORRE, ALTO_TORRE)
    _uv(techo)

    # El muelle de la cúspide: su altura sale de ALTO_TORRE, así que al
    # cambiar la cifra del guion se recoloca solo (check de la sesión).
    _muelle(0, Y_TORRE, ALTO_TORRE + GRUESO_TECHO, 90, mats, "torre")


def _isla(mats):
    """La isla al norte, el puente que la une con la cubierta y el pilar
    que sujeta el vano. Devuelve la Y del puente, que es donde van sus
    obstáculos: así la fórmula del hueco se escribe una sola vez."""
    bm_isla = _octogono_bm(RADIO_ISLA, GRUESO_CUBIERTA)
    # La cara de arriba tiene que quedar a z=0, como la cubierta: sin este
    # translate la isla quedaba 2,25 m más alta que el puente y los
    # obstáculos salían enterrados dentro (error del 2026-12-03).
    bmesh.ops.translate(bm_isla, vec=(0, 0, -GRUESO_CUBIERTA), verts=bm_isla.verts)
    isla = _objeto("isla", bm_isla, mats["suelo"], colision=True)
    isla.location = (0, Y_ISLA, 0)
    _uv(isla)

    # ── La base: zócalo y cuatro pilares (petición 2026-12-03) ─────
    # Sin esto la isla se veía volada. El zócalo estrecha la losa por
    # abajo y le da cuerpo; los pilares bajan de él hasta el agua,
    # hundidos por debajo de la cota (como los de la base grande). Los
    # cuatro van en UNA sola malla: sueltos serían 4 llamadas más.
    z_fondo_zocalo = -(GRUESO_CUBIERTA + GRUESO_ZOCALO_ISLA)
    bm_z = _octogono_bm(RADIO_ZOCALO_ISLA, GRUESO_ZOCALO_ISLA)
    bmesh.ops.translate(bm_z, vec=(0, 0, z_fondo_zocalo), verts=bm_z.verts)
    zocalo = _objeto("zocalo_isla", bm_z, mats["muro"], colision=True)
    zocalo.location = (0, Y_ISLA, 0)
    _uv(zocalo)

    bm_pil = bmesh.new()
    z_pilares = NIVEL_AGUA - HUNDIMIENTO_PILAR
    alto_pilares = z_fondo_zocalo - z_pilares
    for k in range(NUM_PILARES_ISLA):
        angulo = FASE_PILARES + k * 2 * math.pi / NUM_PILARES_ISLA
        _cilindro_en(
            bm_pil,
            (
                RADIO_PILARES_ISLA * math.cos(angulo),
                RADIO_PILARES_ISLA * math.sin(angulo),
                z_pilares,
            ),
            RADIO_PILAR_ISLA, alto_pilares, lados=12,
        )
    pilares = _objeto("pilares_isla", bm_pil, mats["acero"], colision=True)
    pilares.location = (0, Y_ISLA, 0)  # sin esto salían en el origen
    _uv(pilares)

    # El puente: del borde de la cubierta al borde de la isla, a ras.
    # Los dos lados octogonales se miden por el APOTEMA (el radio hasta el
    # lado plano): con el circunradio el puente se quedaba corto y dejaba
    # un hueco de ~16 cm (hallazgo de la revisión del 2026-12-02).
    borde_cubierta = RADIO_CUBIERTA * math.cos(math.pi / 8)  # apotema
    borde_isla = Y_ISLA - RADIO_ISLA * math.cos(math.pi / 8)  # apotema
    y_puente = (borde_cubierta + borde_isla) / 2
    bm_p = _caja_bm(ANCHO_PUENTE, LARGO_PUENTE, GRUESO_PUENTE)
    bmesh.ops.translate(bm_p, vec=(0, 0, -GRUESO_PUENTE), verts=bm_p.verts)
    puente = _objeto("puente", bm_p, mats["suelo"], colision=True)
    puente.location = (0, y_puente, 0)
    _uv(puente)

    # El pilar que sujeta el vano: el puente pasó de 5 a 13 m y, suelto en
    # el aire, se ve raro. El cilindro se construye SUBIENDO desde su
    # origen, así que se ancla en el agua (NIVEL_AGUA) y llega hasta el
    # fondo de la losa. (Anclado en el borde del puente salía para arriba:
    # era la barra de 13 m que se veía en la captura del 2026-12-03.)
    soporte = _objeto(
        "soporte_puente",
        _cilindro_bm(0.5 * ESCALA, -GRUESO_PUENTE - NIVEL_AGUA, lados=12),
        mats["acero"], colision=True,
    )
    soporte.location = (0, y_puente, NIVEL_AGUA)
    _uv(soporte)

    return y_puente


def _edificio(mats):
    """Las plantas de debajo de la azotea: el edificio que se está
    inundando. Solo el exterior (el interior llega con la sesión de
    niveles): ocho muros por planta, el forjado que marca cada planta y
    las ventanas. Los muros van todos en UNA malla y las ventanas en dos
    (marco y vidrio) para no sumar llamadas de dibujo."""
    apotema = RADIO_EDIFICIO * math.cos(math.pi / 8)   # hasta la cara del muro
    lado = 2 * RADIO_EDIFICIO * math.tan(math.pi / 8)  # longitud de cada muro
    ventanas_por_muro = 3

    bm_muros = bmesh.new()
    bm_marco = bmesh.new()
    bm_vidrio = bmesh.new()

    for planta in range(NUM_PLANTAS):
        z_cima = -GRUESO_CUBIERTA - planta * ALTO_PLANTA  # cara de arriba
        z_centro_planta = z_cima - ALTO_PLANTA / 2
        for i in range(8):
            angulo = 2 * math.pi * i / 8  # normal del muro i (0 = +X)
            nx, ny = math.cos(angulo), math.sin(angulo)
            tx, ty = -ny, nx  # tangente: hacia la izquierda del muro

            # El muro: caja con el canto hacia fuera, pegada por dentro del
            # borde del octógono (el forjado luego sobresale ~0,5 m).
            centro_muro = (
                nx * (apotema - GRUESO_PARED / 2),
                ny * (apotema - GRUESO_PARED / 2),
                z_centro_planta,
            )
            _caja_en(bm_muros, centro_muro, angulo, GRUESO_PARED, lado, ALTO_PLANTA)

            # Las ventanas de este muro, repartidas a tercios.
            for j in range(ventanas_por_muro):
                desvio = (j - (ventanas_por_muro - 1) / 2) * lado / 3
                cx = nx * (apotema + MARCO_VENTANA / 2) + tx * desvio
                cy = ny * (apotema + MARCO_VENTANA / 2) + ty * desvio
                # Barra inferior y superior (toda la anchura del hueco).
                for signo in (-1, +1):
                    bz = z_centro_planta + signo * (ALTO_VENTANA + MARCO_VENTANA) / 2
                    _caja_en(
                        bm_marco,
                        (cx, cy, bz), angulo,
                        MARCO_VENTANA, ANCHO_VENTANA + 2 * MARCO_VENTANA, MARCO_VENTANA,
                    )
                # Barra izquierda y derecha (la altura ya la da el hueco).
                for signo in (-1, +1):
                    desvio_lateral = signo * (ANCHO_VENTANA + MARCO_VENTANA) / 2
                    _caja_en(
                        bm_marco,
                        (cx + tx * desvio_lateral, cy + ty * desvio_lateral, z_centro_planta),
                        angulo,
                        MARCO_VENTANA, MARCO_VENTANA, ALTO_VENTANA,
                    )
                # El vidrio, un poco por detrás del marco.
                cxv = nx * (apotema + GRUESO_VIDRIO / 2) + tx * desvio
                cyv = ny * (apotema + GRUESO_VIDRIO / 2) + ty * desvio
                _caja_en(bm_vidrio, (cxv, cyv, z_centro_planta), angulo,
                         GRUESO_VIDRIO, ANCHO_VENTANA, ALTO_VENTANA)

    _objeto("muros_edificio", bm_muros, mats["muro"], colision=True)
    _objeto("ventanas_marco", bm_marco, mats["acero"])
    _objeto("ventanas_vidrio", bm_vidrio, mats["vidrio"])

    # Los forjados: un octógono por planta que sobresale de los muros y
    # dibuja la banda horizontal por la que se distingue cada planta.
    # (Sin UV: el material `muro` no lleva textura.)
    for planta in range(NUM_PLANTAS + 1):
        z_banda = -GRUESO_CUBIERTA - planta * ALTO_PLANTA
        bm_f = _octogono_bm(RADIO_EDIFICIO + GRUESO_FORJADO, GRUESO_FORJADO)
        bmesh.ops.translate(bm_f, vec=(0, 0, z_banda - GRUESO_FORJADO), verts=bm_f.verts)
        _objeto(f"forjado_{planta}", bm_f, mats["muro"], colision=True)


def _agua(mat):
    """El plano de la inundación: azul, transparente y SIN colisión (por
    ahora es solo lo que se ve; el mecanismo de subida llega con los
    niveles). `NIVEL_AGUA` es la cota hasta la que llega el agua."""
    bm = bmesh.new()
    h = LADO_AGUA / 2
    v = [
        bm.verts.new((-h, -h, 0)),
        bm.verts.new((h, -h, 0)),
        bm.verts.new((h, h, 0)),
        bm.verts.new((-h, h, 0)),
    ]
    bm.faces.new(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    agua = _objeto("agua", bm, mat)
    agua.location = (0, 0, NIVEL_AGUA)


def _pilares(mat):
    """Ocho pilares que sostienen el alero, empotrados en las ESQUINAS del
    edificio: cada uno toca por arriba con la base de la losa
    (z = -GRUESO_CUBIERTA), se cruza con el muro y el forjado de la esquina
    y por abajo se hunde en el agua. En las esquinas no queda rendija (antes
    estaban en el centro de la cara, a 1,4 m de los muros)."""
    for i in range(NUM_PILARES):
        angulo = FASE_PILARES + 2 * math.pi * i / NUM_PILARES
        pilar = _objeto(f"pilar_{i}", _cilindro_bm(RADIO_PILAR, LARGO_PILAR, lados=16), mat, colision=True)
        pilar.location = (
            RADIO_PILARES * math.cos(angulo),
            RADIO_PILARES * math.sin(angulo),
            -GRUESO_CUBIERTA - LARGO_PILAR,
        )
        _uv(pilar)


def _cajas(mats):
    """Cajas repartidas por la cubierta; en tres sitios van apiladas.
    Cada caja es un objeto aparte: son las llamadas de dibujo que cuenta
    el panel de datos (se fundirán en la sesión 7)."""
    # (x, y, cuántas apiladas)
    cajas = [
        (4, -13, 2), (8, -11, 1), (4, -14, 1), (-4, -14, 2), (-8, -6, 1),
        (4, 6, 2), (-4, 6, 1), (7, 7, 1), (-5, -7, 1), (2, 8, 1),
        (-2, 8, 1), (5, -6, 1), (-5, -6, 1), (11, 8, 1), (-11, 8, 1),
        (13, -4, 1), (-13, -4, 1), (6, 12, 1), (-6, 12, 1),
    ]
    numero = 0
    for x, y, niveles in cajas:
        for nivel in range(niveles):
            numero += 1
            caja = _objeto(
                f"caja_{numero:02d}",
                _caja_bm(LADO_CAJA, LADO_CAJA, LADO_CAJA),
                mats["caja"], colision=True,
            )
            caja.location = (x * ESCALA, y * ESCALA, nivel * LADO_CAJA)
            _uv(caja)


def _muretes(mat):
    """Seis muretes a ras del suelo, a lo largo del borde: dos al norte
    (dejando libre el paso del puente), dos al sur (la torre) y dos en
    las diagonales."""
    muretes = [
        (4.5, 13.5, 0.0), (-4.5, 13.5, 0.0),
        (6.5, -13.5, 0.0), (-5.5, -13.5, 0.0),
        (12.0, 6.0, math.radians(135)), (-12.0, -6.0, math.radians(135)),
    ]
    for i, (x, y, giro) in enumerate(muretes):
        murete = _objeto(f"murete_{i}", _caja_bm(LARGO_MURETE, GRUESO_MURETE, ALTO_MURETE), mat, colision=True)
        murete.location = (x * ESCALA, y * ESCALA, 0)
        murete.rotation_euler = (0, 0, giro)
        _uv(murete)


def _decorado(mats):
    """Lo que da vida a la azotea: ventiladores, tuberías y el depósito
    de agua. Todo objeto aparte, para que el panel de datos cuente."""
    for i, (x, y) in enumerate([(6, -10), (-6, -10), (6, 10), (-6, 10)]):
        ventilador = _objeto(f"ventilador_{i}", _caja_bm(1.0 * ESCALA, 1.0 * ESCALA, 0.8 * ESCALA), mats["metal"], colision=True)
        ventilador.location = (x * ESCALA, y * ESCALA, 0)
        _uv(ventilador)

    for i, (x, y) in enumerate([(13, -3), (-13, -3), (13, 3), (-13, 3)]):
        tubo = _objeto(f"tuberia_{i}", _cilindro_bm(0.2 * ESCALA, 2.0 * ESCALA, lados=12), mats["acero"], colision=True)
        tubo.location = (x * ESCALA, y * ESCALA, 0)
        _uv(tubo)

    base = _objeto("deposito_base", _caja_bm(3.4 * ESCALA, 3.4 * ESCALA, 0.4 * ESCALA), mats["acero"], colision=True)
    base.location = (-7 * ESCALA, 7 * ESCALA, 0)
    _uv(base)
    deposito = _objeto("deposito", _cilindro_bm(1.5 * ESCALA, 2.5 * ESCALA, lados=24), mats["metal"], colision=True)
    deposito.location = (-7 * ESCALA, 7 * ESCALA, 0.4 * ESCALA)
    _uv(deposito)


def _antena(mats):
    """La antena vieja de la azotea: la meta del juego. Base, mástil a
    bandas blancas y rojas (así se pintan las antenas reales para que se
    vean), plato; el punto hasta el que hay que llegar es un vacío con
    `tipo`. El mástil es lo más alto del escenario: si no, la torre lo
    tapa y no se distingue desde lejos."""
    base = _objeto("antena_base", _caja_bm(1.2 * ESCALA, 1.2 * ESCALA, 0.3 * ESCALA), mats["acero"], colision=True)
    base.location = (0, 0, ALTO_TARIMA)
    _uv(base)

    # El mástil en DOS mallas (una por color), no en NUM_BANDAS sueltas:
    # ocho objetos serían ocho llamadas de dibujo más en el panel.
    z_base = ALTO_TARIMA + 0.3 * ESCALA
    alto_banda = ALTO_MASTIL / NUM_BANDAS
    bm_blanco = bmesh.new()
    bm_rojo = bmesh.new()
    for i in range(NUM_BANDAS):
        # Par = blanco, impar = rojo: con NUM_BANDAS par, el tramo de
        # arriba queda rojo, que es como se ve en las antenas reales.
        bm = bm_blanco if i % 2 == 0 else bm_rojo
        _cilindro_en(bm, (0, 0, z_base + i * alto_banda), RADIO_MASTIL, alto_banda, lados=12)
    mastil_blanco = _objeto("antena_mastil_blanco", bm_blanco, mats["antena_blanco"], colision=True)
    mastil_rojo = _objeto("antena_mastil_rojo", bm_rojo, mats["antena_rojo"], colision=True)
    _uv(mastil_blanco)
    _uv(mastil_rojo)

    # El plato: un cono cortado, inclinado para mirar al norte.
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12,
                          radius1=1.1 * ESCALA, radius2=0.15 * ESCALA, depth=0.4 * ESCALA)
    plato = _objeto("antena_plato", bm, mats["metal"])
    plato.location = (0, 0, z_base + ALTO_PLATO)
    plato.rotation_euler = (math.radians(-60), 0, 0)
    _uv(plato)

    vacio("antena", 0, 0, ALTO_TARIMA, "antena")


def _obstaculos(mats, y_puente):
    """Lo que obliga a moverse en el puente y en la isla (petición del
    2026-12-03). En el puente, una valla de borde a borde: a los lados está
    el vacío, así que no se rodea, se salta. En la isla, un murete que
    parte el paso y cajas que impiden ir en línea recta hasta la chispa."""
    # ── El puente ────────────────────────────────────────────────────
    # 1,2 m de alto: por debajo del salto de ~1,5 m que da el robot, así
    # que se salta, pero obliga a frenar justo en medio del vano.
    valla = _objeto(
        "valla_puente",
        _caja_bm(ANCHO_PUENTE, GRUESO_VALLA, ALTO_VALLA),
        mats["acero"], colision=True,
    )
    valla.location = (0, y_puente + (FRACCION_VALLA - 0.5) * LARGO_PUENTE, 0)
    _uv(valla)

    # ── La isla ──────────────────────────────────────────────────────
    # El murete, justo al salir del puente: hay que elegir lado antes de
    # llegar a la chispa. Ahí la isla mide ~9,7 m de ancho y el murete
    # 5,4, así que deja ~2,1 m de paso a cada lado: se pasa de lado, pero
    # no en línea recta. (Con 6,3 m y más al norte solo quedaban 0,9 m.)
    murete = _objeto(
        "murete_isla",
        _caja_bm(LARGO_MURETE_ISLA, GRUESO_MURETE, ALTO_MURETE),
        mats["losa"], colision=True,
    )
    murete.location = (0, Y_ISLA + Y_MURETE_ISLA, 0)
    _uv(murete)

    # Cajas: una apilada junto a la chispa y dos sueltas. Todas a más de
    # 1,5 m del centro, para no tapar el punto de recogida.
    for i, (dx, dy, niveles) in enumerate([(-2.2, 1.0, 2), (2.0, 1.6, 1), (-0.6, 2.6, 1)]):
        for nivel in range(niveles):
            caja = _objeto(
                f"caja_isla_{i}_{nivel}",
                _caja_bm(LADO_CAJA, LADO_CAJA, LADO_CAJA),
                mats["caja"], colision=True,
            )
            caja.location = (dx * ESCALA, Y_ISLA + dy * ESCALA, nivel * LADO_CAJA)
            _uv(caja)


def _puntos():
    """Los vacíos que el juego lee (ADR-0005): dónde apareces, dónde está
    la chispa, los turbos y la antena. `altura` es cuánto flota sobre el
    suelo del sitio; `rotacion` es hacia dónde mira al aparecer."""
    apariciones = [(11, 5), (-11, 5), (11, -5), (-11, -5), (0, 12), (0, -13)]
    for i, (x, y) in enumerate(apariciones):
        px, py = x * ESCALA, y * ESCALA
        vacio(f"aparicion_{i}", px, py, 0, "aparicion", rotacion=_hacia(px, py), altura=0.5 * ESCALA)
    vacio("chispa", 0, Y_ISLA, 0, "chispa", altura=1.0 * ESCALA)
    vacio("turbo_este", X_TERRAZA, 0, ALTO_TERRAZA, "turbo", altura=0.5 * ESCALA)
    vacio("turbo_oeste", -X_TERRAZA, 0, ALTO_TERRAZA, "turbo", altura=0.5 * ESCALA)


def _materiales():
    """Los materiales del escenario, con el color ya en lineal."""
    return {
        "suelo": material("suelo", COLOR_SUELO, rugosidad=0.95),
        "losa": material("losa", COLOR_LOSA, rugosidad=0.9),
        "metal": material("metal", COLOR_METAL, rugosidad=0.35, metalico=0.6),
        "acero": material("acero", COLOR_ACERO, rugosidad=0.5, metalico=0.25),
        "madera": material("madera", COLOR_MADERA, rugosidad=0.85),
        "caja": material("caja", COLOR_CAJA, rugosidad=0.95),
        "muro": material("muro", COLOR_MURO, rugosidad=0.95),
        "vidrio": material("vidrio", COLOR_VIDRIO, rugosidad=0.15, metalico=0.3),
        "agua": material("agua", COLOR_AGUA, rugosidad=0.15, alpha=0.8),
        "antena_blanco": material("antena_blanco", COLOR_ANTENA_BLANCO, rugosidad=0.6),
        "antena_rojo": material("antena_rojo", COLOR_ANTENA_ROJO, rugosidad=0.6),
    }


def _construir():
    """Monta el escenario entero en el orden en que se ve."""
    mats = _materiales()
    _cubierta(mats["suelo"])
    _tarima(mats["losa"])
    _terraza_y_rampa(mats, +1, "este")
    _terraza_y_rampa(mats, -1, "oeste")
    _torre(mats)
    y_puente = _isla(mats)
    _edificio(mats)
    _pilares(mats["acero"])
    _cajas(mats)
    _muretes(mats["losa"])
    _muelle(8.9 * ESCALA, 8.9 * ESCALA, 0, 45, mats, "noreste")
    _muelle(-8.9 * ESCALA, -8.9 * ESCALA, 0, 225, mats, "suroeste")
    _decorado(mats)
    _antena(mats)
    _obstaculos(mats, y_puente)
    _agua(mats["agua"])
    _puntos()


def _vaciar_escena():
    """Borra lo que trae Blender por defecto (el cubo, la luz y la cámara)."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for bloque in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for dato in list(bloque):
            if dato.users == 0:
                bloque.remove(dato)


def _exportar():
    """Vuelca la escena a `public/modelos/azotea.glb`.
    `export_extras` es el que convierte las propiedades en `userData`."""
    os.makedirs(os.path.dirname(RUTA_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=RUTA_GLB,
        export_format="GLB",
        export_extras=True,
        export_yup=True,
        export_cameras=False,
        export_lights=False,
    )


def _resumen():
    """Lo que pesa el escenario: mallas, marcas, triángulos y kilobytes."""
    mallas = [o for o in bpy.data.objects if o.type == "MESH"]
    marcas = [o for o in bpy.data.objects if o.type == "EMPTY"]
    triangulos = sum(len(p.vertices) - 2 for o in mallas for p in o.data.polygons)
    kB = os.path.getsize(RUTA_GLB) / 1024
    print(f"azotea.glb → {len(mallas)} mallas, {len(marcas)} marcas, "
          f"{triangulos} triángulos, {kB:.0f} kB")


if __name__ == "__main__":
    _vaciar_escena()
    _construir()
    _exportar()
    _resumen()
