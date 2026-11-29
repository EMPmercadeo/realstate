"""
Exteriores del lote según las fotos y videos del 31-10-2026 (carpeta "VIDEOS REFERENCIA MAS REAL") y el
satélite (Google, Esri y Bing). Ver docs/fase-mapa.md.

Lo que EXISTE hoy (fotos):
  - Camino de baldosa de abanico con franjas antideslizantes, paralelo al muro de la calle de tierra,
    desde la plazoleta del norte del gris hasta el muro con portón entre el jardín y el fondo de la casa.
  - Rampas de concreto con muretes grises y barandas negras de tubo, descansos azules con el símbolo de
    accesibilidad (al lado este del camino).
  - Oficinita blanca con puerta corrediza de vidrio y techo de lámina (al noreste del gris; el satélite
    la muestra), con el bananal al lado ("donde están los tallos", probablemente).
  - Quiosco amarillo de dos vanos, muro amarillo, pilares color arena con bola blanca y portones negros
    en la calle de tierra; palmas fénix junto a la galería norte del gris; parqueo de grava al costado noroeste
    de la casa, junto a la caseta del carro (01-11-2026).
Lo PROPUESTO (contexto del proyecto, no existe hoy): gazebo de juegos con letrero, tina de hidroterapia
donde estaba el mango (tocón en el césped al oeste del camino) y huerto de 4 surcos con cerca al lado
de la oficinita.

Todo se define en el marco del edificio gris (x de norte a sur, y de oeste a este) en UNIDADES DE DISEÑO
(sitio.kp() las pasa a metros), pero las piezas se construyen con su tamaño real en metros. El terreno
del modelo es plano: el desnivel real entre la casa y el gris (que explica las rampas) falta medirlo.
"""
import math, random
import bpy
from mathutils import Vector
import sitio
from muebles3d import Malla

R = math.radians


class Marco:
    """Malla en el marco del gris: coordenadas de entrada en unidades de diseño, piezas en metros."""
    def __init__(self):
        self.ox, self.oy, self.ang = sitio.marco(sitio.GRIS)
        self.k = sitio.kp()

    def P(self, x, y):
        return (x * self.k, y * self.k)

    def malla(self):
        m = Malla()
        m._ctx = m.at(self.ox, self.oy, 0, g=math.degrees(self.ang))
        m._ctx.__enter__()
        return m


def cerrar(m, nombre, M, C):
    m._ctx.__exit__(None, None, None)
    ob = m.objeto(nombre, M, C)
    from lib import box_uv
    box_uv(ob, 1.0)
    return ob


# ------------------------------------------------------------------ piezas (metros, en el marco del gris)
def tramo(m, p, q, ancho, z0, z1, mat, off=0.0):
    """Caja a lo largo del segmento p→q (puntos en metros del marco) con ancho y desplazamiento lateral."""
    p, q = Vector((p[0], p[1], 0)), Vector((q[0], q[1], 0))
    d = q - p
    L = d.length
    g = math.degrees(math.atan2(d.y, d.x))
    with m.at(p.x, p.y, 0, g=g):
        m.caja(0, off - ancho / 2, z0, L, off + ancho / 2, z1, mat)


def baranda_tubo(m, p, q, alto=0.92, paso=1.4, mat='metal_negro', base=True, z0=0.0, medio=0.48):
    """Baranda tubular metálica: bases cilíndricas de concreto (si base), postes cilíndricos,
    pasamanos superior y travesaño intermedio, apoyada a la altura z0 (p. ej. sobre un murete)."""
    p, q = Vector((p[0], p[1], 0)), Vector((q[0], q[1], 0))
    d = q - p
    L = d.length
    if L < 1e-4:
        return
    g = math.degrees(math.atan2(d.y, d.x))
    n = max(1, round(L / paso))
    with m.at(p.x, p.y, z0, g=g):
        for i in range(n + 1):
            u = L * i / n
            if base:
                m.cil(u, 0, 0.0, 0.14, 0.075, 'concreto_claro', segs=12)
            m.cil(u, 0, 0.12 if base else 0.0, alto, 0.022, mat, segs=10)
        z_med = min(medio, alto * 0.55) if medio else alto * 0.5
        m.tubo((0, 0, alto), (L, 0, alto), 0.024, mat, segs=10)
        m.tubo((0, 0, z_med), (L, 0, z_med), 0.017, mat, segs=10)
        for u in (0.0, L):
            m.esfera(u, 0, alto, 0.024, mat, seg=8)
            m.esfera(u, 0, z_med, 0.017, mat, seg=8)


def camino_baldosa(m, p, q, ancho=1.25, paso_franja=0.62):
    """Camino de baldosa de abanico con franjas negras antideslizantes (fotos 113820 y 113831)."""
    tramo(m, p, q, ancho, 0.0, 0.045, 'baldosa_abanico')
    p, q = Vector((p[0], p[1], 0)), Vector((q[0], q[1], 0))
    d = q - p
    L = d.length
    g = math.degrees(math.atan2(d.y, d.x))
    with m.at(p.x, p.y, 0, g=g):
        u = 0.4
        while u < L - 0.2:
            m.caja(u - 0.025, -0.16, 0.045, u + 0.025, 0.16, 0.05, 'banda_negra')
            u += paso_franja


def rampa(m, p, q, ancho=1.3, muro=0.42):
    """Rampa de concreto con juntas de expansión, muretes grises con tapa de concreto claro
    y baranda tubular metálica negra encima de cada murete (foto 20261031_113831.jpg)."""
    tramo(m, p, q, ancho, 0.0, 0.06, 'concreto_rampa')
    pp, qq = Vector((p[0], p[1], 0)), Vector((q[0], q[1], 0))
    d_vec = qq - pp
    L = d_vec.length
    g = math.degrees(math.atan2(d_vec.y, d_vec.x))
    with m.at(pp.x, pp.y, 0, g=g):
        u = 1.2
        while u < L - 0.25:
            m.caja(u - 0.009, -ancho / 2 + 0.015, 0.058, u + 0.009, ancho / 2 - 0.015, 0.062, 'junta_concreto')
            u += 1.2
    d = d_vec.normalized()
    for s in (-1, 1):
        off = s * (ancho / 2 + 0.075)
        tramo(m, p, q, 0.15, 0.0, muro - 0.035, 'murete_gris', off=off)
        with m.at(pp.x, pp.y, 0, g=g):
            m.caja(-0.02, off - 0.095, muro - 0.035, L + 0.02, off + 0.095, muro, 'concreto_claro')
        n = Vector((-d.y, d.x, 0)) * off
        baranda_tubo(m, pp + n, qq + n, alto=0.92, paso=1.4, mat='metal_negro', base=True, z0=muro, medio=0.48)


def descanso(m, x0, y0, x1, y1, simbolo=True):
    """Losa base de concreto claro (z=0..0.060) con cuadro azul accesible por encima (z=0.060..0.072,
    margen de 0.15 m), marco blanco (z=0.072..0.076, ancho 0.05 m) y símbolo accesible (z=0.076..0.080)."""
    mg, mf = 0.15, 0.05
    # Losa base de concreto claro (z=0..0.060)
    m.caja(x0, y0, 0.0, x1, y1, 0.060, 'concreto_claro')
    # Cuadro azul accesible por encima (z=0.060..0.072), cero caras coplanares
    ix0, iy0, ix1, iy1 = x0 + mg, y0 + mg, x1 - mg, y1 - mg
    bx0, by0, bx1, by1 = ix0 + mf, iy0 + mf, ix1 - mf, iy1 - mf
    m.caja(ix0, iy0, 0.060, ix1, iy1, 0.072, 'azul_accesible')
    # Marco blanco de 0.05 m sobre el perímetro del cuadro azul (z=0.072..0.076)
    m.caja(ix0, iy0, 0.072, ix1, by0, 0.076, 'blanco')
    m.caja(ix0, by1, 0.072, ix1, iy1, 0.076, 'blanco')
    m.caja(ix0, by0, 0.072, bx0, by1, 0.076, 'blanco')
    m.caja(bx1, by0, 0.072, ix1, by1, 0.076, 'blanco')
    if simbolo:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        m.toro(cx - 0.03, cy - 0.08, 0.078, 0.22, 0.014, 'blanco', seg=20, seg2=6)
        m.cil(cx - 0.08, cy + 0.29, 0.076, 0.080, 0.075, 'blanco', segs=12)
        m.caja(cx - 0.11, cy + 0.01, 0.076, cx - 0.05, cy + 0.20, 0.080, 'blanco')
        m.caja(cx - 0.11, cy - 0.01, 0.076, cx + 0.14, cy + 0.05, 0.080, 'blanco')
        m.caja(cx - 0.07, cy + 0.12, 0.076, cx + 0.10, cy + 0.17, 0.080, 'blanco')
        with m.at(cx + 0.12, cy + 0.02, 0, g=-18):
            m.caja(-0.028, -0.22, 0.076, 0.028, 0.02, 0.080, 'blanco')
        m.caja(cx + 0.15, cy - 0.20, 0.076, cx + 0.25, cy - 0.15, 0.080, 'blanco')


def panel_curvo(m, p, q, grueso, alto_ext, alto_min, mat, remate='teja', n=12):
    """Paño de muro con el remate cóncavo entre pilares (muro amarillo de la casa, fotos 114821 y del garaje):
    alto en los extremos, baja en el centro, con canto de color teja."""
    p, q = Vector((p[0], p[1], 0)), Vector((q[0], q[1], 0))
    d = q - p; L = d.length
    g = math.degrees(math.atan2(d.y, d.x))
    with m.at(p.x, p.y, 0, g=g):
        for i in range(n):
            u0, u1 = L * i / n, L * (i + 1) / n
            t = (u0 + u1) / (2 * L)
            h = alto_min + (alto_ext - alto_min) * (2 * t - 1) ** 2
            m.caja(u0, -grueso / 2, 0.0, u1, grueso / 2, h, mat)
            m.caja(u0, -grueso / 2 - 0.03, h, u1, grueso / 2 + 0.03, h + 0.06, remate)


def muro_bloques(m, p, q, alto=2.1, grueso=0.15, paso=3.0):
    """Muro de bloques de concreto con columnas (lindero hacia los vecinos; indicación de Ernesto del 01-11-2026)."""
    tramo(m, p, q, grueso, 0.0, alto, 'bloque')
    pp = Vector((p[0], p[1], 0)); qq = Vector((q[0], q[1], 0))
    L = (qq - pp).length
    n = max(1, round(L / paso))
    for i in range(n + 1):
        c = pp + (qq - pp) * (i / n)
        m.cc(c.x, c.y, 0.0, 0.25, 0.25, alto + 0.05, 'bloque')


def muro(m, p, q, alto=1.55, grueso=0.18, mat='amarillo_muro', pilares=3.0, mat_pilar=None, bola=True, remate='blanco'):
    """Muro con zócalo, albardilla superior, pilares cada `pilares` m y bola blanca (como los del lote)."""
    tramo(m, p, q, grueso + 0.05, 0.0, 0.14, 'murete_gris')
    tramo(m, p, q, grueso, 0.14, alto, mat)
    tramo(m, p, q, grueso + 0.06, alto, alto + 0.045, remate)
    pp = Vector((p[0], p[1], 0)); qq = Vector((q[0], q[1], 0))
    L = (qq - pp).length
    n = max(1, round(L / pilares))
    for i in range(n + 1):
        c = pp + (qq - pp) * (i / n)
        m.cc(c.x, c.y, 0.0, 0.44, 0.44, 0.14, 'murete_gris')
        m.cc(c.x, c.y, 0.14, 0.40, 0.40, alto + 0.21, mat_pilar or mat)
        m.cc(c.x, c.y, alto + 0.35, 0.48, 0.48, 0.07, 'blanco')
        if bola:
            m.cil(c.x, c.y, alto + 0.42, alto + 0.46, 0.065, 'blanco', segs=12)
            m.esfera(c.x, c.y, alto + 0.59, 0.15, 'blanco', seg=12)


def porton_negro(m, p, q, alto=1.8, arco=0.0, celosia=False, paso=0.12):
    """Portón de barrotes negros (opcional: remate en arco y celosía baja), en el segmento p→q."""
    pp = Vector((p[0], p[1], 0)); qq = Vector((q[0], q[1], 0))
    d = qq - pp
    L = d.length
    g = math.degrees(math.atan2(d.y, d.x))
    with m.at(pp.x, pp.y, 0, g=g):
        u = paso / 2
        while u < L:
            h = alto + arco * math.sin(math.pi * u / L)
            m.caja(u - 0.012, -0.012, 0.05, u + 0.012, 0.012, h, 'metal_negro')
            u += paso
        for z in (0.05, alto * 0.5, alto - 0.05):
            m.caja(0, -0.025, z, L, 0.025, z + 0.05, 'metal_negro')
        if arco:
            nn = 12
            for i in range(nn):
                a0, a1 = i / nn, (i + 1) / nn
                m.tubo((a0 * L, 0, alto + arco * math.sin(math.pi * a0) + 0.05),
                       (a1 * L, 0, alto + arco * math.sin(math.pi * a1) + 0.05), 0.022, 'metal_negro', segs=6)
        if celosia:
            nd = max(2, int(L / 0.22))
            for i in range(nd):
                for s in (1, -1):
                    with m.at(L * (i + 0.5) / nd, 0, 0.32, ry=s * 55):
                        m.caja(-0.2, -0.01, -0.01, 0.2, 0.01, 0.01, 'metal_negro')


# ------------------------------------------------------------------ construcciones pequeñas
def oficinita(m, cx, cy, g=0.0):
    """Oficinita blanca (iba a ser de fotocopias → oficina del huerto y bodega): 3,6 × 3,0 m, techo de
    lámina a un agua, frente con puerta corrediza de vidrio de piso a techo (video 113942)."""
    W, D, H = 3.6, 3.0, 2.55
    with m.at(cx, cy, 0, g=g):
        m.caja(-W / 2 - 0.5, -D / 2 - 0.9, 0.0, W / 2 + 0.5, D / 2 + 0.3, 0.12, 'concreto_claro')   # base y acera
        m.caja(-W / 2, -D / 2 + 0.15, 0.12, -W / 2 + 0.18, D / 2, H, 'blanco_muro')
        m.caja(W / 2 - 0.18, -D / 2 + 0.15, 0.12, W / 2, D / 2, H, 'blanco_muro')
        m.caja(-W / 2, D / 2 - 0.18, 0.12, W / 2, D / 2, H, 'blanco_muro')
        m.caja(-W / 2, -D / 2 + 0.15, 0.12, -0.2, -D / 2 + 0.33, H, 'blanco_muro')               # muro frontal ciego (izq.)
        m.caja(-0.2, -D / 2 + 0.2, 0.12, W / 2 - 0.18, -D / 2 + 0.24, H - 0.12, 'vidrio_osc')    # vidrio corredizo
        for u in (-0.2, 0.75, W / 2 - 0.2):
            m.caja(u - 0.03, -D / 2 + 0.17, 0.12, u + 0.03, -D / 2 + 0.27, H - 0.1, 'aluminio')
        m.caja(-0.2, -D / 2 + 0.17, H - 0.16, W / 2 - 0.18, -D / 2 + 0.27, H - 0.08, 'aluminio')
        m.caja(-W / 2 + 0.2, D / 2 - 0.22, 0.12, W / 2 - 0.2, D / 2 - 0.18, H - 0.1, 'rojo_interior')   # muro rojo de adentro
        m.caja(-W / 2 + 0.18, -D / 2 + 0.33, 0.12, W / 2 - 0.18, D / 2 - 0.18, 0.14, 'piso_gris')
        with m.at(0, 0, H, rx=-7):                                                               # techo a un agua
            m.caja(-W / 2 - 0.35, -D / 2 - 0.45, 0.0, W / 2 + 0.35, D / 2 + 0.3, 0.05, 'lamina_techo')
            m.caja(-W / 2 - 0.35, -D / 2 - 0.47, -0.12, W / 2 + 0.35, -D / 2 - 0.43, 0.05, 'blanco')
        m.caja(-W / 2 - 0.05, -D / 2 - 0.85, 0.12, W / 2 + 0.05, -D / 2 - 0.55, 0.32, 'concreto_claro')  # jardinera baja


def quiosco(m, cx, cy, g=0.0):
    """Quiosco amarillo de dos vanos abiertos con losa plana (foto 113841)."""
    W, D, H = 3.4, 1.7, 2.15
    with m.at(cx, cy, 0, g=g):
        m.caja(-W / 2, -D / 2, 0.0, W / 2, D / 2, 0.08, 'concreto_claro')
        m.caja(-W / 2, D / 2 - 0.15, 0.08, W / 2, D / 2, H, 'amarillo_muro')
        for u in (-W / 2, -0.075, W / 2 - 0.15):
            m.caja(u, -D / 2, 0.08, u + 0.15, D / 2, H, 'amarillo_muro')
        m.caja(-W / 2 - 0.12, -D / 2 - 0.12, H, W / 2 + 0.12, D / 2 + 0.12, H + 0.12, 'concreto_claro')
        m.caja(-W / 2 - 0.13, -D / 2 - 0.13, H + 0.12, W / 2 + 0.13, D / 2 + 0.13, H + 0.16, 'lamina')
        m.caja(-W / 2 - 0.13, -D / 2 - 0.13, H - 0.1, W / 2 + 0.13, -D / 2 - 0.1, H + 0.12, 'verde_borde')


def vaso_hueco(m, cx, cy, z0, z1, r_int, r_ext, mat, segs=32):
    """Anillo cilíndrico hueco (pared de tina/vaso) con normales consistentes."""
    bot_ext, top_ext, bot_int, top_int = [], [], [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        bot_ext.append(m.bm.verts.new((cx + r_ext * ca, cy + r_ext * sa, z0)))
        top_ext.append(m.bm.verts.new((cx + r_ext * ca, cy + r_ext * sa, z1)))
        bot_int.append(m.bm.verts.new((cx + r_int * ca, cy + r_int * sa, z0)))
        top_int.append(m.bm.verts.new((cx + r_int * ca, cy + r_int * sa, z1)))
    for i in range(segs):
        j = (i + 1) % segs
        m.bm.faces.new((bot_ext[i], bot_ext[j], top_ext[j], top_ext[i]))
        m.bm.faces.new((top_int[i], top_int[j], bot_int[j], bot_int[i]))
        m.bm.faces.new((top_ext[i], top_ext[j], top_int[j], top_int[i]))
        m.bm.faces.new((bot_int[i], bot_int[j], bot_ext[j], bot_ext[i]))
    m._fin(bot_ext + top_ext + bot_int + top_int, mat, suave_lados=True)


def _rampa_cuña(m, x0, x1, y0, y1, z_top, z_bot, mat):
    """Prisma trapezoidal sólido inclinado de (x0, z_top) a (x1, z_bot) con base en z=0."""
    vs = [
        m.bm.verts.new((x0, y0, 0.0)), m.bm.verts.new((x1, y0, 0.0)),
        m.bm.verts.new((x1, y1, 0.0)), m.bm.verts.new((x0, y1, 0.0)),
        m.bm.verts.new((x0, y0, z_top)), m.bm.verts.new((x1, y0, z_bot)),
        m.bm.verts.new((x1, y1, z_bot)), m.bm.verts.new((x0, y1, z_top)),
    ]
    m.bm.faces.new((vs[3], vs[2], vs[1], vs[0]))
    m.bm.faces.new((vs[4], vs[5], vs[6], vs[7]))
    m.bm.faces.new((vs[0], vs[1], vs[5], vs[4]))
    m.bm.faces.new((vs[1], vs[2], vs[6], vs[5]))
    m.bm.faces.new((vs[2], vs[3], vs[7], vs[6]))
    m.bm.faces.new((vs[3], vs[0], vs[4], vs[7]))
    m._fin(vs, mat)


def _silla_madera(m, x, y, z, g):
    """Silla completa de madera (4 patas, travesaños, asiento biselado y respaldo con listones)."""
    with m.at(x, y, z, g=g):
        # 4 patas (las traseras continúan hasta el respaldo)
        for sx in (-0.18, 0.18):
            m.caja(sx - 0.02, 0.15, 0.0, sx + 0.02, 0.19, 0.43, 'madera_oscura')
            m.caja(sx - 0.02, -0.19, 0.0, sx + 0.02, -0.15, 0.90, 'madera_oscura')
        # travesaños bajo el asiento
        for sy in (-0.17, 0.17):
            m.caja(-0.18, sy - 0.015, 0.36, 0.18, sy + 0.015, 0.42, 'madera_oscura')
        for sx in (-0.18, 0.18):
            m.caja(sx - 0.015, -0.17, 0.36, sx + 0.015, 0.17, 0.42, 'madera_oscura')
        # asiento
        m.caja(-0.21, -0.20, 0.43, 0.21, 0.20, 0.465, 'madera_clara')
        # respaldo (2 travesaños horizontales + 3 listones verticales)
        m.caja(-0.18, -0.185, 0.56, 0.18, -0.155, 0.61, 'madera_clara')
        m.caja(-0.19, -0.19, 0.83, 0.19, -0.15, 0.90, 'madera_clara')
        for lx in (-0.09, 0.0, 0.09):
            m.caja(lx - 0.018, -0.18, 0.465, lx + 0.018, -0.16, 0.84, 'madera_clara')


def gazebo(m, cx, cy, r=2.1):
    """PROPUESTA: gazebo octogonal de juegos de mesa a detalle arquitectónico real."""
    with m.at(cx, cy, 0):
        verts8 = [(r * math.cos(R(22.5 + 45 * i)), r * math.sin(R(22.5 + 45 * i))) for i in range(8)]
        # Base octogonal escalonada (z=0..0.18) alineada con verts8
        r_step = r + 0.38
        r_main = r + 0.14
        with m.at(0, 0, 0, g=22.5):
            m.cil(0, 0, 0.0, 0.09, r_step, 'piso_terraza', segs=8)
            m.cil(0, 0, 0.09, 0.18, r_main, 'piso_terraza', segs=8)
        # Rampa accesible frente a la entrada (i == 6, dirección -45°) con pasamanos de madera
        with m.at(0, 0, 0, g=-45.0):
            x_top = r_main * math.cos(R(22.5))
            x_bot = x_top + 1.80
            _rampa_cuña(m, x_top - 0.05, x_bot, -0.62, 0.62, 0.18, 0.02, 'piso_terraza')
            m.caja(x_bot, -0.65, 0.0, x_bot + 0.30, 0.65, 0.025, 'piso_terraza')
            for sy in (-0.64, 0.64):
                m.caja(x_top + 0.02, sy - 0.035, 0.16, x_top + 0.09, sy + 0.035, 1.04, 'madera_clara')
                m.caja(x_bot - 0.12, sy - 0.035, 0.0, x_bot - 0.05, sy + 0.035, 0.88, 'madera_clara')
                m.tubo((x_top + 0.055, sy, 1.02), (x_bot - 0.085, sy, 0.86), 0.028, 'madera_clara', segs=8)
                m.tubo((x_top + 0.055, sy, 0.62), (x_bot - 0.085, sy, 0.46), 0.020, 'madera_clara', segs=8)
        # 8 columnas de madera con zócalo de concreto (0.18..0.38) y ménsulas/riostras diagonales
        cols = [(x * 0.93, y * 0.93) for (x, y) in verts8]
        for i, (xc, yc) in enumerate(cols):
            ang_c = 22.5 + 45 * i
            with m.at(xc, yc, 0, g=ang_c):
                m.cc(0, 0, 0.18, 0.22, 0.22, 0.18, 'concreto_claro')
                m.cc(0, 0, 0.36, 0.25, 0.25, 0.025, 'concreto_claro')
                m.cc(0, 0, 0.38, 0.145, 0.145, 2.20, 'madera_clara')
        # Viga anular, ménsulas/riostras diagonales y baranda perimetral (7 lados cerrados)
        for i in range(8):
            (x0, y0), (x1, y1) = cols[i], cols[(i + 1) % 8]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            g = math.degrees(math.atan2(dy, dx))
            with m.at(x0, y0, 0, g=g):
                # viga anular superior
                m.caja(0.0, -0.08, 2.54, L, 0.08, 2.72, 'madera_clara')
                # ménsulas / riostras diagonales en ambos extremos de la viga
                m.tubo((0.06, 0.0, 2.12), (0.48, 0.0, 2.55), 0.042, 'madera_clara', segs=6)
                m.tubo((L - 0.06, 0.0, 2.12), (L - 0.48, 0.0, 2.55), 0.042, 'madera_clara', segs=6)
                if i == 6:
                    continue  # entrada abierta
                # baranda perimetral de madera: pasamanos (z=0.92), travesaño (z=0.26), balaustres cada 0.22 m
                m.caja(0.07, -0.042, 0.90, L - 0.07, 0.042, 0.95, 'madera_clara')
                m.caja(0.07, -0.032, 0.24, L - 0.07, 0.032, 0.285, 'madera_clara')
                u = 0.20
                while u < L - 0.16:
                    m.caja(u - 0.02, -0.02, 0.285, u + 0.02, 0.02, 0.90, 'madera_clara')
                    u += 0.22
        # Cubierta octogonal de teja con alero generoso, fascia de madera, 8 limatesas y pináculo
        r_techo = r + 0.65
        with m.at(0, 0, 0, g=22.5):
            m.cil(0, 0, 2.66, 2.74, r_techo - 0.02, 'madera_clara', segs=8)       # fascia octogonal
            m.cil(0, 0, 2.74, 3.88, r_techo, 'teja', segs=8, r2=0.14)             # cubierta de teja
            m.cil(0, 0, 3.86, 3.96, 0.22, 'teja', segs=8, r2=0.16)                # corona superior
            m.cil(0, 0, 3.96, 4.20, 0.085, 'madera_oscura', segs=10, r2=0.04)     # cuello pináculo
            m.esfera(0, 0, 4.26, 0.085, 'teja', seg=10)                           # remate/pináculo
        for (vx, vy) in verts8:
            sc = r_techo / r
            sa = 0.14 / r
            m.tubo((vx * sc, vy * sc, 2.75), (vx * sa, vy * sa, 3.90), 0.062, 'teja', segs=8)  # 8 limatesas
        # Adentro: mesa octogonal de juegos + 4 sillas completas de madera
        m.cil(0, 0, 0.18, 0.85, 0.08, 'madera_oscura', segs=8)
        m.caja(-0.34, -0.05, 0.18, 0.34, 0.05, 0.24, 'madera_oscura')
        m.caja(-0.05, -0.34, 0.18, 0.05, 0.34, 0.24, 'madera_oscura')
        m.cil(0, 0, 0.85, 0.90, 0.60, 'madera_clara', segs=8)
        m.cc(0, 0, 0.898, 0.38, 0.38, 0.008, 'madera_oscura')                     # tablero incrustado
        for i in range(4):
            a = R(45 + 90 * i)
            _silla_madera(m, math.cos(a) * 0.96, math.sin(a) * 0.96, 0.18, math.degrees(a) + 90.0)
        # Letrero enmarcado en letrero_verde con marco de madera sobre la entrada (i == 6)
        x0, y0 = cols[6]
        x1, y1 = cols[7]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        g = math.degrees(math.atan2(y1 - y0, x1 - x0))
        with m.at(mx, my, 2.16, g=g):
            # marco perimetral de madera
            m.caja(-0.72, -0.04, 0.0, 0.72, 0.04, 0.04, 'madera_oscura')
            m.caja(-0.72, -0.04, 0.32, 0.72, 0.04, 0.36, 'madera_oscura')
            m.caja(-0.72, -0.04, 0.04, -0.68, 0.04, 0.32, 'madera_oscura')
            m.caja(0.68, -0.04, 0.04, 0.72, 0.04, 0.32, 'madera_oscura')
            m.caja(-0.68, -0.028, 0.04, 0.68, 0.028, 0.32, 'letrero_verde')
            m.caja(-0.60, -0.033, 0.09, 0.60, -0.028, 0.27, 'blanco')


def _pasamanos_curvo_tina(m, sx):
    """Pasamanos doble curvo de acero inoxidable para la tina de hidroterapia."""
    pts_sup = [
        (sx, -2.14, 0.14),
        (sx, -2.14, 0.85),
        (sx, -2.06, 1.05),
        (sx, -1.86, 1.18),
        (sx, -1.58, 1.24),
        (sx, -1.32, 1.18),
        (sx, -1.18, 0.98),
        (sx, -1.14, 0.72),
    ]
    pts_inf = [
        (sx, -1.96, 0.28),
        (sx, -1.96, 0.74),
        (sx, -1.86, 0.90),
        (sx, -1.62, 0.96),
        (sx, -1.36, 0.90),
        (sx, -1.24, 0.74),
        (sx, -1.22, 0.48),
    ]
    for pts, rad in ((pts_sup, 0.022), (pts_inf, 0.017)):
        m.cil(pts[0][0], pts[0][1], pts[0][2], pts[0][2] + 0.02, 0.05, 'acero', segs=10)
        for p, q in zip(pts[:-1], pts[1:]):
            m.tubo(p, q, rad, 'acero', segs=8)
            m.esfera(q[0], q[1], q[2], rad, 'acero', seg=6)


def tina(m, cx, cy, m_macetas=None):
    """PROPUESTA: tina de hidroterapia sobre deck de tablones (z=0..0.28) con vaso hueco de piedra
    emergiendo por encima (z=0.28..0.72), lámina de agua visible en z=0.63, dos escalones con
    doble pasamanos curvo de acero y 4 macetas con hojas 3D."""
    with m.at(cx, cy, 0):
        # Sub-base y deck de tablones con ranuras sutiles (z=0..0.28)
        m.caja(-1.58, -1.58, 0.0, 1.58, 1.58, 0.23, 'madera_oscura')
        n_tab = 18
        ancho_slot = 3.24 / n_tab
        for i in range(n_tab):
            y0 = -1.62 + i * ancho_slot + 0.008
            y1 = -1.62 + (i + 1) * ancho_slot - 0.008
            m.caja(-1.62, y0, 0.23, 1.62, y1, 0.28, 'madera_deck')
        # Vaso circular hueco de piedra clara emergiendo encima del deck (r_ext=1.22, z=0.28..0.72)
        m.cil(0, 0, 0.28, 0.34, 1.07, 'piedra_clara', segs=32)                 # fondo del vaso
        vaso_hueco(m, 0, 0, 0.34, 0.48, 0.76, 1.06, 'piedra_clara', segs=24)    # banca interior hundida
        vaso_hueco(m, 0, 0, 0.28, 0.72, 1.06, 1.22, 'piedra_clara', segs=32)    # pared del vaso (abierta arriba)
        m.toro(0, 0, 0.72, 1.14, 0.085, 'piedra_clara', seg=32, seg2=8)         # coping toroidal
        # Lámina de agua claramente visible en z=0.63 (encima del deck z=0.28!)
        m.cil(0, 0, 0.34, 0.63, 1.055, 'agua', segs=32)
        # Boquillas de hidromasaje en la pared interior
        for i in range(6):
            a = R(30 + 60 * i)
            m.cil(math.cos(a) * 1.045, math.sin(a) * 1.045, 0.52, 0.56, 0.025, 'acero', segs=8)
        # Dos escalones firmes de piedra/madera al frente (z=0.14 y z=0.28) + peldaño de apoyo (z=0.48)
        m.caja(-0.68, -2.30, 0.0, 0.68, -1.96, 0.10, 'piedra_clara')
        m.caja(-0.68, -2.30, 0.10, 0.68, -1.96, 0.14, 'madera_deck')
        m.caja(-0.68, -1.96, 0.0, 0.68, -1.62, 0.24, 'piedra_clara')
        m.caja(-0.68, -1.96, 0.24, 0.68, -1.62, 0.28, 'madera_deck')
        m.caja(-0.56, -1.46, 0.28, 0.56, -1.18, 0.44, 'piedra_clara')
        m.caja(-0.56, -1.46, 0.44, 0.56, -1.18, 0.48, 'madera_deck')
        # Doble pasamanos curvo de acero inoxidable
        for sx in (-0.48, 0.48):
            _pasamanos_curvo_tina(m, sx)
    # 4 macetas terracota en las esquinas con hojas 3D reales
    mm = m_macetas if m_macetas is not None else m
    with mm.at(cx, cy, 0):
        rnd = random.Random(23)
        for (x, y) in ((-1.34, -1.34), (1.34, -1.34), (-1.34, 1.34), (1.34, 1.34)):
            mm.cil(x, y, 0.28, 0.64, 0.15, 'maceta_terracota', segs=12, r2=0.22)
            mm.toro(x, y, 0.64, 0.215, 0.025, 'maceta_terracota', seg=12, seg2=6)
            mm.cil(x, y, 0.58, 0.62, 0.19, 'tierra_surco', segs=12)
            for k in range(7):
                a = 2 * math.pi * k / 7 + rnd.uniform(-0.2, 0.2)
                d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.55, 0.95)))
                mat_h = 'croton_verde' if k % 2 else 'hoja_hortaliza'
                mm.hoja((x, y, 0.62), d, rnd.uniform(0.28, 0.40), rnd.uniform(0.11, 0.16), mat_h, curva=0.35)


def huerto_cama_plantas(m, bx0, bx1, yc, rnd):
    """Rosetas de hojas 3D reales (abanico de 5-6 hojas por planta) en una cama del huerto."""
    for ry in (-0.18, 0.18):
        u = bx0 + 0.32
        while u < bx1 - 0.28:
            px = u + rnd.uniform(-0.04, 0.04)
            py = yc + ry + rnd.uniform(-0.04, 0.04)
            nh = rnd.randint(5, 6)
            base_a = rnd.uniform(0, 2 * math.pi)
            for k in range(nh):
                a = base_a + 2 * math.pi * k / nh + rnd.uniform(-0.2, 0.2)
                d = Vector((math.cos(a), math.sin(a), rnd.uniform(0.45, 0.85)))
                mat_h = 'hoja_hortaliza' if (k + int(u * 3)) % 3 else 'croton_verde'
                m.hoja((px, py, 0.33), d, rnd.uniform(0.20, 0.30), rnd.uniform(0.09, 0.14), mat_h, curva=0.4)
            u += 0.52


def huerto(m, x0, y0, x1, y1, n=4, m_plantas=None):
    """PROPUESTA: huerto de `n` camas elevadas con marcos de tablones de madera (z=0..0.38),
    postes en las esquinas, tierra oscura interior (z=0..0.33), rosetas de hojas 3D y cerca de malla."""
    sep = (y1 - y0) / n
    rnd = random.Random(11)
    for i in range(n):
        yc = y0 + sep * (i + 0.5)
        bx0, bx1 = x0 + 0.55, x1 - 0.55
        by0, by1 = yc - 0.45, yc + 0.45
        # Marcos de tablones de madera (3 hiladas, z=0..0.38)
        for z0, z1 in ((0.0, 0.12), (0.125, 0.245), (0.25, 0.38)):
            m.caja(bx0, by0, z0, bx1, by0 + 0.045, z1, 'madera_oscura')
            m.caja(bx0, by1 - 0.045, z0, bx1, by1, z1, 'madera_oscura')
            m.caja(bx0, by0 + 0.045, z0, bx0 + 0.045, by1 - 0.045, z1, 'madera_oscura')
            m.caja(bx1 - 0.045, by0 + 0.045, z0, bx1, by1 - 0.045, z1, 'madera_oscura')
        # Postes en las 4 esquinas y refuerzos intermedios de cada cama
        xm = (bx0 + bx1) / 2
        for px, py in ((bx0 + 0.03, by0 + 0.03), (bx1 - 0.03, by0 + 0.03),
                       (bx1 - 0.03, by1 - 0.03), (bx0 + 0.03, by1 - 0.03),
                       (xm, by0 + 0.03), (xm, by1 - 0.03)):
            m.cc(px, py, 0.0, 0.085, 0.085, 0.42, 'madera_oscura')
        # Tierra oscura interior (z=0..0.33)
        m.caja(bx0 + 0.045, by0 + 0.045, 0.0, bx1 - 0.045, by1 - 0.045, 0.33, 'tierra_surco')
        mp = m_plantas[i] if m_plantas is not None else m
        huerto_cama_plantas(mp, bx0, bx1, yc, rnd)
    for (p, q) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0 + 1.6))):
        pp, qq = Vector((p[0], p[1], 0)), Vector((q[0], q[1], 0))
        Ls = (qq - pp).length
        k = max(1, round(Ls / 2.0))
        for j in range(k + 1):
            c = pp + (qq - pp) * (j / k)
            m.cil(c.x, c.y, 0.0, 1.25, 0.045, 'madera_oscura', segs=6)
        tramo(m, (pp.x, pp.y), (qq.x, qq.y), 0.01, 0.1, 1.15, 'malla_cerca')


def borde_piedras_rio(m_list, anillos, paso=0.30):
    """Borde orgánico de piedras de río (piedritas) junto al perímetro del parqueo de grava."""
    rnd = random.Random(42)
    mats = ('piedritas', 'piedra_clara', 'murete_gris')
    cnt = 0
    for pts in anillos:
        n = len(pts)
        for i in range(n):
            p = Vector((pts[i][0], pts[i][1], 0))
            q = Vector((pts[(i + 1) % n][0], pts[(i + 1) % n][1], 0))
            d = q - p
            L = d.length
            if L < 0.3:
                continue
            g = math.degrees(math.atan2(d.y, d.x))
            k = max(1, int(L / paso))
            for j in range(k):
                m = m_list[cnt % len(m_list)] if isinstance(m_list, (list, tuple)) else m_list
                cnt += 1
                u = (j + 0.5) * L / k + rnd.uniform(-0.04, 0.04)
                off = rnd.uniform(-0.04, 0.05)
                r = rnd.uniform(0.08, 0.125)
                with m.at(p.x, p.y, 0, g=g):
                    m.esfera(u, off, r * 0.35, r, rnd.choice(mats), seg=6,
                             esc=(rnd.uniform(1.05, 1.35), rnd.uniform(0.8, 1.05), rnd.uniform(0.45, 0.6)))


# ------------------------------------------------------------------ vegetación con geometría (para la web)
def banano(m, x, y, h, rnd):
    """Mata de banano: pseudotallo y 7-9 hojas grandes arqueadas, algunas secas (video 113911)."""
    m.cil(x, y, 0.0, h * 0.62, 0.11, 'tallo_banano', segs=8, r2=0.08)
    nh = rnd.randint(7, 9)
    for i in range(nh):
        a = 2 * math.pi * i / nh + rnd.uniform(-0.3, 0.3)
        sube = rnd.uniform(0.35, 0.9)
        d = Vector((math.cos(a), math.sin(a), sube))
        seca = rnd.random() < 0.25
        m.hoja((x, y, h * 0.6 + rnd.uniform(-0.1, 0.15)), d, rnd.uniform(1.5, 2.1), rnd.uniform(0.75, 0.95),
               'hoja_seca' if seca else 'hoja_banano', curva=0.55 if seca else 0.3, giro=rnd.uniform(-0.3, 0.3))
    if rnd.random() < 0.4:                                                        # racimo
        m.cil(x + 0.15, y, h * 0.35, h * 0.55, 0.12, 'racimo', segs=8, r2=0.05)


def palma_fenix(m, x, y, h, rnd, troncos=4):
    """Palma fénix en macolla (varios troncos con frondas finas y raíces colgantes) junto al gris."""
    for t in range(troncos):
        a = 2 * math.pi * t / troncos + rnd.uniform(0, 0.6)
        lean = rnd.uniform(0.15, 0.45)
        ht = h * rnd.uniform(0.7, 1.0)
        top = (x + math.cos(a) * lean * ht * 0.3, y + math.sin(a) * lean * ht * 0.3, ht)
        m.tubo((x + math.cos(a) * 0.2, y + math.sin(a) * 0.2, 0), top, 0.13, 'tronco_palma', segs=7)
        m.cil(top[0], top[1], ht - 0.9, ht - 0.05, 0.17, 'fronda_seca', segs=8, r2=0.13)   # barba seca
        nf = 22
        for i in range(nf):
            b = 2 * math.pi * i / nf + rnd.uniform(-0.15, 0.15)
            d = Vector((math.cos(b), math.sin(b), rnd.uniform(-0.25, 0.7)))
            m.hoja(top, d, rnd.uniform(1.7, 2.3), 0.26, 'fronda', curva=0.4, giro=R(90))


def palma_navidad(m, x, y, h, rnd):
    """Palma de navidad (Adonidia) de un tronco, como las del portón del gris (Street View y video 113649)."""
    lean = rnd.uniform(-0.25, 0.25)
    top = (x + lean, y + rnd.uniform(-0.2, 0.2), h)
    m.tubo((x, y, 0), top, 0.11, 'tronco_gris', segs=8)
    m.cil(top[0], top[1], h - 0.9, h + 0.05, 0.13, 'tallo_banano', segs=8, r2=0.10)      # capitel verde
    for i in range(11):
        b = 2 * math.pi * i / 11 + rnd.uniform(-0.15, 0.15)
        d = Vector((math.cos(b), math.sin(b), rnd.uniform(0.0, 0.9)))
        m.hoja((top[0], top[1], h + 0.02), d, rnd.uniform(1.6, 2.1), 0.5, 'fronda', curva=0.45, giro=R(90))


def cipres(m, x, y, h, rnd):
    """Árbol columnar oscuro (tuya o ciprés) de la hilera de la calle de tierra (Street View)."""
    m.cil(x, y, 0.0, 0.5, 0.12, 'tronco_palma', segs=6)
    r = rnd.uniform(0.75, 1.0)
    for k, (z, rr) in enumerate(((0.35, 1.0), (0.55, 0.9), (0.75, 0.7), (0.9, 0.45))):
        m.esfera(x + rnd.uniform(-0.08, 0.08), y + rnd.uniform(-0.08, 0.08), h * z, r * rr, 'cipres', seg=8,
                 esc=(1, 1, h * 0.22 / max(0.3, r * rr)))


def croton(m, x, y, h, rnd):
    for i in range(10):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0, 0.35)
        m.esfera(x + math.cos(a) * r, y + math.sin(a) * r, rnd.uniform(0.35, 0.8) * h, rnd.uniform(0.22, 0.32),
                 rnd.choice(('croton_amarillo', 'croton_rojo', 'croton_verde')), seg=7, esc=(1, 1, 0.8))


# ------------------------------------------------------------------ armado
def parqueo_casa(x0=12.8, y0=3.6, x1=40.0, y1=15.6, margen=0.3):
    """Planta del parqueo de grava de la casa: rectángulo en unidades de la casa recortado por el lote (menos el
    grueso de la cerca). Devuelve anillos en unidades de diseño del marco del gris (las que recibe Marco.P)."""
    from shapely.geometry import Polygon
    g = sitio.geometria_px()
    lote = Polygon(sitio.poly_m(g['lote'])).buffer(-margen)
    rect = Polygon([sitio.local_a_m(sitio.CASA, x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    zona = rect.intersection(lote)
    geoms = [zona] if zona.geom_type == 'Polygon' else list(zona.geoms)
    out = []
    for z in geoms:
        z = z.simplify(0.05)
        if not z.exterior.is_ccw:
            z = Polygon(list(z.exterior.coords)[::-1])
        pts = list(z.exterior.coords)[:-1]
        # metros del modelo -> unidades del gris; el giro del marco no cambia el sentido antihorario
        out.append([sitio.m_a_local(sitio.GRIS, X, Y) for X, Y in pts])
    return out


def construir(M, C):
    F = Marco()
    P = F.P
    rnd = random.Random(31)
    objs = []

    # ---- plazoleta al norte del gris, caminos de baldosa y descansos accesibles
    m = F.malla()
    x0, y0 = P(-4.2, 1.6); x1, y1 = P(0.2, 13.0)
    m.caja(x0, y0, 0.0, x1, y1, 0.04, 'concreto_claro')
    descanso(m, *P(-4.6, 4.5), *P(-3.0, 6.0))
    camino_baldosa(m, P(-4.2, 3.0), P(-19.2, 3.0))
    camino_baldosa(m, P(-12.8, 7.7), P(-12.8, 14.3), ancho=1.1)                    # a la oficinita
    descanso(m, *P(-11.5, 4.5), *P(-10.0, 7.7))
    descanso(m, *P(-18.8, 3.6), *P(-17.2, 7.7))
    objs.append(cerrar(m, 'ext_caminos_descansos', M, C))

    # ---- rampas de concreto con muretes, remate claro, juntas de expansión y barandas tubulares
    m = F.malla()
    rampa(m, P(-4.6, 5.25), P(-10.0, 5.25))
    rampa(m, P(-11.5, 7.0), P(-17.2, 7.0))
    objs.append(cerrar(m, 'ext_rampas', M, C))

    # ---- muro amarillo central (y_este = 19.34 intacto) con su portón negro abierto (foto 113831)
    m = F.malla()
    muro(m, P(-19.6, -0.84), P(-19.6, 2.3), alto=1.5)
    muro(m, P(-19.6, 3.8), P(-19.6, 19.34), alto=1.5)  # lindero este en x=-19.6: y_lote=19.52, empotra limpio en muro de bloques
    p_bis = P(-19.6, 2.46)
    p_fin = P(-19.6, 3.64)
    tramo(m, P(-19.6, 2.3), P(-19.6, 3.8), 0.44, 0.0, 0.042, 'concreto_claro')    # umbral limpio de paso
    L_hoja = math.hypot(p_fin[0] - p_bis[0], p_fin[1] - p_bis[1])
    ang_abierto = R(80)
    p_abierto = (p_bis[0] - L_hoja * math.sin(ang_abierto), p_bis[1] + L_hoja * math.cos(ang_abierto))
    porton_negro(m, p_bis, p_abierto, alto=1.55)
    objs.append(cerrar(m, 'ext_muro_porton', M, C))

    # ---- parqueo de grava al costado noroeste de la casa + borde de piedras de río (piedritas)
    anillos_parqueo = [[P(*p) for p in anillo] for anillo in parqueo_casa()]
    m = F.malla()
    for pts in anillos_parqueo:
        m.prisma(pts, 0.0, 0.035, 'grava')
    objs.append(cerrar(m, 'ext_parqueo_grava', M, C))

    m_piedras = [F.malla() for _ in range(3)]
    borde_piedras_rio(m_piedras, anillos_parqueo, paso=0.30)
    for i, mp in enumerate(m_piedras):
        objs.append(cerrar(mp, f'ext_piedras_rio_{i}', M, C))

    # ---- construcciones pequeñas existentes
    m = F.malla()
    oficinita(m, *P(-12.8, 16.2), g=90.0)            # frente (vidrio) hacia el camino, al oeste
    quiosco(m, *P(-8.6, -0.12), g=180.0)             # contra el muro de la calle de tierra
    objs.append(cerrar(m, 'ext_oficinita_quiosco', M, C))

    # ---- propuesta (contexto del proyecto): gazebo, tina de hidroterapia y huerto (en objetos separados <4500 tri)
    m = F.malla()
    gazebo(m, *P(-16.2, 13.2))                        # jardín del noreste, entre la oficinita y el patio
    objs.append(cerrar(m, 'ext_gazebo', M, C))

    m = F.malla()
    m_macetas = F.malla()
    tina(m, *P(-12.2, 0.75), m_macetas=m_macetas)     # donde estaba el mango (tocón al oeste del camino)
    objs.append(cerrar(m, 'ext_tina', M, C))
    objs.append(cerrar(m_macetas, 'ext_tina_macetas', M, C))

    m = F.malla()
    m_plantas = [F.malla() for _ in range(4)]
    hx0, hy0 = P(-10.6, 10.6); hx1, hy1 = P(-4.8, 17.6)
    huerto(m, hx0, hy0, hx1, hy1, n=4, m_plantas=m_plantas)
    objs.append(cerrar(m, 'ext_huerto_camas', M, C))
    for i, mp in enumerate(m_plantas):
        objs.append(cerrar(mp, f'ext_huerto_plantas_{i}', M, C))

    # ---- vegetación de las fotos: bananal, palmas fénix, crotos, tocón del mango
    m = F.malla()
    bananos = []
    for i in range(16):
        x = rnd.uniform(-11.5, -3.0); y = rnd.uniform(17.9, 21.5) if i < 10 else rnd.uniform(9.0, 10.3)
        if i >= 10:
            x = rnd.uniform(-10.5, -4.5)
        bananos.append((x, y, rnd.uniform(3.0, 4.2)))
    for (x, y) in ((-17.0, 1.2), (-15.2, 0.2), (-19.0, 8.8), (-8.2, 8.4), (-5.5, 8.6)):
        croton(m, *P(x, y), rnd.uniform(1.0, 1.5), rnd)
    tx, ty = P(-14.4, 0.6)
    m.cil(tx, ty, 0.0, 0.55, 0.16, 'tronco_palma', segs=9, r2=0.12)               # tocón (foto 113831)
    objs.append(cerrar(m, 'ext_vegetacion', M, C))
    # palmas y árboles columnares: objeto aparte; la web no los exporta y dibuja los suyos (follaje con
    # textura) en las mismas posiciones, guardadas en la propiedad 'arboles_web' (tipo, x, y, alto), con x, y en
    # metros del marco del gris (las que devuelve Marco.P)
    m = F.malla()
    web = []
    for (x, y, h) in bananos:                     # el bananal también lo dibuja la web (hojas con textura)
        banano(m, *P(x, y), h, rnd)
        web.append(('banano', *P(x, y), h))
    for (x, y, h) in ((-1.7, 10.4, 4.6), (-1.9, 12.6, 4.0), (-5.0, 1.2, 4.2), (-3.4, 0.0, 3.6)):
        n = rnd.randint(3, 5)
        palma_fenix(m, *P(x, y), h, rnd, troncos=n)
        web.append(('fenix', *P(x, y), h))
    # hilera de árboles columnares en la orilla de la calle de tierra y palmas de navidad frente al gris
    # (Street View en la calle de tierra, panorama de 8,41245 N 82,44374 O)
    for k, x in enumerate((-4.4, -6.5, -8.1, -10.6, -12.9, -15.8, -17.6)):
        q = P(x + rnd.uniform(-0.3, 0.3), -2.0 + rnd.uniform(-0.25, 0.25)); h = rnd.uniform(3.6, 5.2)
        cipres(m, *q, h, rnd)
        web.append(('cipres', *q, h))
    for x in (9.4, 11.3, 13.2):
        h = rnd.uniform(5.5, 7.0)
        palma_navidad(m, *P(x, -1.6), h, rnd)
        web.append(('navidad', *P(x, -1.6), h))
    ob = cerrar(m, 'ext_arboles', M, C)
    import json
    ob['arboles_web'] = json.dumps([(t, round(a, 2), round(b, 2), round(h, 2)) for t, a, b, h in web])
    objs.append(ob)
    for o in objs:
        o['exterior_fotos'] = 1
    return objs


def materiales(mat, neutro):
    """Materiales nuevos (colores medidos a ojo en las fotos del 31-10-2026)."""
    return dict(
        baldosa_abanico=mat('ex_baldosa_abanico', color=(0.36, 0.25, 0.17, 1), rough=0.75),
        banda_negra=neutro('banda_negra', 0.03, 0.8),
        concreto_rampa=neutro('concreto_rampa', (0.47, 0.47, 0.45), 0.9),
        concreto_claro=neutro('concreto_claro', (0.55, 0.55, 0.53), 0.9),
        junta_concreto=neutro('junta_concreto', (0.28, 0.28, 0.27), 0.92),
        murete_gris=neutro('murete_gris', (0.50, 0.52, 0.53), 0.85),
        azul_accesible=neutro('azul_accesible', (0.02, 0.11, 0.55), 0.6),
        amarillo_muro=neutro('amarillo_muro', (0.70, 0.52, 0.07), 0.85),
        arena=neutro('pilar_arena', (0.43, 0.29, 0.16), 0.85),
        blanco_muro=neutro('blanco_muro', 0.80, 0.85),
        rojo_interior=neutro('rojo_interior', (0.33, 0.04, 0.04), 0.8),
        verde_borde=neutro('verde_borde', (0.10, 0.30, 0.10), 0.7),
        grava=neutro('grava', (0.40, 0.39, 0.37), 0.95),
        piedritas=neutro('piedritas', (0.46, 0.44, 0.40), 0.78),
        bloque=neutro('bloque', (0.50, 0.50, 0.48), 0.93),
        madera_deck=neutro('madera_deck', (0.30, 0.17, 0.08), 0.7),
        piedra_clara=neutro('piedra_clara', (0.62, 0.60, 0.55), 0.7),
        agua=mat('ex_agua', color=(0.06, 0.32, 0.40, 1), rough=0.12),
        acero=neutro('acero', 0.7, 0.25, 1.0),
        maceta_terracota=neutro('maceta_terracota', (0.45, 0.18, 0.08), 0.8),
        letrero_verde=neutro('letrero_verde', (0.05, 0.25, 0.12), 0.6),
        tierra_surco=neutro('tierra_surco', (0.20, 0.12, 0.07), 1.0),
        hoja_hortaliza=neutro('hoja_hortaliza', (0.12, 0.35, 0.07), 0.8),
        malla_cerca=mat('ex_malla_cerca', color=(0.25, 0.27, 0.25, 1), rough=0.6, alpha=0.35),
        tallo_banano=neutro('tallo_banano', (0.22, 0.25, 0.10), 0.8),
        hoja_banano=neutro('hoja_banano', (0.10, 0.30, 0.06), 0.7),
        hoja_seca=neutro('hoja_seca', (0.33, 0.25, 0.13), 0.9),
        racimo=neutro('racimo', (0.22, 0.38, 0.06), 0.7),
        tronco_palma=neutro('tronco_palma', (0.24, 0.18, 0.12), 0.95),
        fronda=neutro('fronda', (0.09, 0.24, 0.05), 0.75),
        fronda_seca=neutro('fronda_seca', (0.30, 0.24, 0.14), 0.95),
        croton_amarillo=neutro('croton_amarillo', (0.55, 0.40, 0.03), 0.7),
        croton_rojo=neutro('croton_rojo', (0.40, 0.08, 0.03), 0.7),
        croton_verde=neutro('croton_verde', (0.12, 0.28, 0.05), 0.7),
        toldo_rojo=neutro('toldo_rojo', (0.42, 0.04, 0.05), 0.75),
        cipres=neutro('cipres', (0.13, 0.24, 0.04), 0.85),          # tuya verde amarillento (Street View)
        tronco_gris=neutro('tronco_gris', (0.40, 0.38, 0.34), 0.9),
    )
