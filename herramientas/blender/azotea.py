"""
azotea.py — la azotea flotante de Chispa, construida por guion (ADR-0004).

Uso (en la carpeta del juego):
    blender --background --python herramientas/blender/azotea.py

Qué hace: borra la escena, construye el escenario pieza a pieza con las
medidas de abajo y exporta `public/modelos/azotea.glb`.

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

# ═══════════════════════════════════════════════════════════════════
#  MEDIDAS DEL ESCENARIO — lo único que se toca para ajustarlo
# ═══════════════════════════════════════════════════════════════════

# ── La cubierta: el octógono que flota ─────────────────────────────
RADIO_CUBIERTA = 16.0        # circunradio del octógono (m)
GRUESO_CUBIERTA = 1.5        # grosor de la losa (m); la cara de arriba, z=0

# ── La tarima central: el escenario del centro ─────────────────────
RADIO_TARIMA = 5.0           # circunradio (m)
ALTO_TARIMA = 1.5            # cuánto sube sobre la cubierta (m)

# ── Las dos terrazas (este y oeste) con su rampa ───────────────────
ANCHO_TERRAZA = 6.0          # lado en X (m)
FONDO_TERRAZA = 8.0          # lado en Y (m)
ALTO_TERRAZA = 2.0           # altura sobre la cubierta (m)
X_TERRAZA = 9.0              # distancia del centro (m)
ANCHO_RAMPA = 3.0
LARGO_RAMPA = 5.0            # de la cubierta al borde de la terraza

# ── La torre con su ascensor ───────────────────────────────────────
# Cambia ALTO_TORRE, reexporta: la torre crece y el ascensor y el
# muelle de la cúspide se ajustan solos (check de la sesión 2).
ALTO_TORRE = 8.0
LADO_TORRE = 6.0             # lado exterior (m)
GRUESO_PARED = 0.4
Y_TORRE = -9.0               # la torre vive al sur de la cubierta
GRUESO_TECHO = 0.4
ANCHO_ASCENSOR = 4.0
GRUESO_ASCENSOR = 0.4

# ── La isla con su puente (al norte) ───────────────────────────────
RADIO_ISLA = 4.0
Y_ISLA = 22.0
ANCHO_PUENTE = 3.0
LARGO_PUENTE = 3.5
GRUESO_PUENTE = 0.5

# ── Los pilares que sostienen la cubierta ──────────────────────────
RADIO_PILAR = 0.8
LARGO_PILAR = 10.0
NUM_PILARES = 8
RADIO_PILARES = 11.0

# ── Cajas, muretes y muelles ───────────────────────────────────────
LADO_CAJA = 1.0
LARGO_MURETE = 3.0
GRUESO_MURETE = 0.4
ALTO_MURETE = 1.0
ANCHO_MUELLE = 1.5
LARGO_MUELLE = 3.0
ALTO_MUELLE = 0.6           # cuánto sube la cara alta del trampolín (m)

# ── Texturas: 1 unidad de UV = 4 m (proyección de cubo) ────────────
UV_METROS = 4.0

# ── Colores en sRGB; el guion los pasa a lineal (tropiezo) ─────────
COLOR_SUELO = "#8a93a3"
COLOR_LOSA = "#9aa4b2"
COLOR_METAL = "#8b94a3"
COLOR_ACERO = "#70798a"
COLOR_MADERA = "#a1744f"
COLOR_CAJA = "#c8a06a"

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


def material(nombre, color, rugosidad=0.9, metalico=0.0):
    """Material Principled con el color ya convertido a lineal."""
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hex_a_rgb(color)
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


def _cilindro_bm(radio, alto, lados=8):
    """Cilindro con `lados` caras: pilares, tuberías, mástil de la antena."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=lados,
        radius1=radio, radius2=radio, depth=alto,
    )
    bmesh.ops.translate(bm, vec=(0, 0, alto / 2), verts=bm.verts)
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


def _isla(mat):
    """La isla al norte y el puente que la une con la cubierta."""
    bm = _octogono_bm(RADIO_ISLA, GRUESO_CUBIERTA)
    bmesh.ops.translate(bm, vec=(0, 0, -GRUESO_CUBIERTA), verts=bm.verts)
    isla = _objeto("isla", bm, mat, colision=True)
    isla.location = (0, Y_ISLA, 0)
    _uv(isla)

    # El puente: del borde de la cubierta al borde de la isla, a ras.
    borde_cubierta = RADIO_CUBIERTA * math.cos(math.pi / 8)  # apotema
    borde_isla = Y_ISLA - RADIO_ISLA
    bm_p = _caja_bm(ANCHO_PUENTE, LARGO_PUENTE, GRUESO_PUENTE)
    bmesh.ops.translate(bm_p, vec=(0, 0, -GRUESO_PUENTE), verts=bm_p.verts)
    puente = _objeto("puente", bm_p, mat, colision=True)
    puente.location = (0, (borde_cubierta + borde_isla) / 2, 0)
    _uv(puente)


def _pilares(mat):
    """Ocho pilares que sostienen la cubierta: cada uno toca por arriba
    con la base de la losa (z = -GRUESO_CUBIERTA)."""
    for i in range(NUM_PILARES):
        angulo = 2 * math.pi * i / NUM_PILARES
        pilar = _objeto(f"pilar_{i}", _cilindro_bm(RADIO_PILAR, LARGO_PILAR), mat, colision=True)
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
            caja.location = (x, y, nivel * LADO_CAJA)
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
        murete.location = (x, y, 0)
        murete.rotation_euler = (0, 0, giro)
        _uv(murete)


def _decorado(mats):
    """Lo que da vida a la azotea: ventiladores, tuberías y el depósito
    de agua. Todo objeto aparte, para que el panel de datos cuente."""
    for i, (x, y) in enumerate([(6, -10), (-6, -10), (6, 10), (-6, 10)]):
        ventilador = _objeto(f"ventilador_{i}", _caja_bm(1.0, 1.0, 0.8), mats["metal"], colision=True)
        ventilador.location = (x, y, 0)
        _uv(ventilador)

    for i, (x, y) in enumerate([(13, -3), (-13, -3), (13, 3), (-13, 3)]):
        tubo = _objeto(f"tuberia_{i}", _cilindro_bm(0.2, 2.0), mats["acero"], colision=True)
        tubo.location = (x, y, 0)
        _uv(tubo)

    base = _objeto("deposito_base", _caja_bm(3.4, 3.4, 0.4), mats["acero"], colision=True)
    base.location = (-7, 7, 0)
    _uv(base)
    deposito = _objeto("deposito", _cilindro_bm(1.5, 2.5, lados=12), mats["metal"], colision=True)
    deposito.location = (-7, 7, 0.4)
    _uv(deposito)


def _antena(mats):
    """La antena vieja de la azotea: la meta del juego. Base, mástil y
    plato; el punto hasta el que hay que llegar es un vacío con `tipo`."""
    base = _objeto("antena_base", _caja_bm(1.2, 1.2, 0.3), mats["acero"], colision=True)
    base.location = (0, 0, ALTO_TARIMA)
    _uv(base)

    mastil = _objeto("antena_mastil", _cilindro_bm(0.15, 4.0), mats["acero"], colision=True)
    mastil.location = (0, 0, ALTO_TARIMA + 0.3)
    _uv(mastil)

    # El plato: un cono cortado, inclinado para mirar al norte.
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=12, radius1=1.1, radius2=0.15, depth=0.4)
    plato = _objeto("antena_plato", bm, mats["metal"])
    plato.location = (0, 0, ALTO_TARIMA + 3.4)
    plato.rotation_euler = (math.radians(-60), 0, 0)
    _uv(plato)

    vacio("antena", 0, 0, ALTO_TARIMA, "antena")


def _puntos():
    """Los vacíos que el juego lee (ADR-0005): dónde apareces, dónde está
    la chispa, los turbos y la antena. `altura` es cuánto flota sobre el
    suelo del sitio; `rotacion` es hacia dónde mira al aparecer."""
    apariciones = [(11, 5), (-11, 5), (11, -5), (-11, -5), (0, 12), (0, -13)]
    for i, (x, y) in enumerate(apariciones):
        vacio(f"aparicion_{i}", x, y, 0, "aparicion", rotacion=_hacia(x, y), altura=0.5)
    vacio("chispa", 0, Y_ISLA, 0, "chispa", altura=1.0)
    vacio("turbo_este", X_TERRAZA, 0, ALTO_TERRAZA, "turbo", altura=0.5)
    vacio("turbo_oeste", -X_TERRAZA, 0, ALTO_TERRAZA, "turbo", altura=0.5)


def _materiales():
    """Los seis materiales del escenario, con el color ya en lineal."""
    return {
        "suelo": material("suelo", COLOR_SUELO, rugosidad=0.95),
        "losa": material("losa", COLOR_LOSA, rugosidad=0.9),
        "metal": material("metal", COLOR_METAL, rugosidad=0.35, metalico=0.6),
        "acero": material("acero", COLOR_ACERO, rugosidad=0.5, metalico=0.25),
        "madera": material("madera", COLOR_MADERA, rugosidad=0.85),
        "caja": material("caja", COLOR_CAJA, rugosidad=0.95),
    }


def _construir():
    """Monta el escenario entero en el orden en que se ve."""
    mats = _materiales()
    _cubierta(mats["suelo"])
    _tarima(mats["losa"])
    _terraza_y_rampa(mats, +1, "este")
    _terraza_y_rampa(mats, -1, "oeste")
    _torre(mats)
    _isla(mats["suelo"])
    _pilares(mats["acero"])
    _cajas(mats)
    _muretes(mats["losa"])
    _muelle(8.9, 8.9, 0, 45, mats, "noreste")
    _muelle(-8.9, -8.9, 0, 225, mats, "suroeste")
    _decorado(mats)
    _antena(mats)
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
