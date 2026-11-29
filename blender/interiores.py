"""
Etapa 3 · interiores: cuartos, muros con huecos reales, losas con hueco de escalera y escaleras en U.

La distribución sale de los croquis originales (docs/croquis-*.jpg), de los esquemas de relaciones de
Codex y de las fotos interiores (carpeta drive-download-20261028…). Es INTERPRETATIVA: los rectángulos
fijan relaciones y proporciones aproximadas, no muros medidos. Los puntos dudosos están en SUPUESTOS.

Coordenadas en el marco local de cada edificio (ver fachadas.py / sitio.py), metros.
La geometría (qué muros, dónde van las puertas) se calcula aquí sin Blender para que los planos 2D
y el modelo 3D salgan de la misma fuente.
"""
import math
from shapely.geometry import box as sbox, LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, linemerge

T_EXT = 0.20      # muro exterior (hacia adentro desde la cara de fachada)
T_INT = 0.12      # tabique interior (centrado en la línea)
PUERTA_ALTO = 2.10


# ===================================================================== DATOS
# tipo: 'cerrado' (lleva muros) o 'abierto' (circulación: no levanta muros contra otros abiertos)
# conecta: ids con los que se abre una puerta interior en el muro compartido más largo
def R(*r):
    return tuple(r)


CASA = dict(
    nombre='Casa amarilla', marco_int='madera_media',
    niveles=[
        dict(id='pb', nombre='Planta baja', z0=0.0, z1=3.0,
             masas=[R(0, 0, 4.4, 13.8), R(4.4, 0, 10.0, 13.8), R(10.0, 0.9, 12.6, 13.8), R(5.3, -0.6, 9.1, 0)],
             # usos según docs/contexto-proyecto.md (29-10-2026); las medidas de la etapa 3 no cambian
             cuartos=[
                 dict(id='consultorio', nombre='Consultorio de salud', rects=[R(0, 0, 3.4, 3.6)], conecta=['comedor']),
                 dict(id='cocina', nombre='Cocina', rects=[R(0, 3.6, 3.4, 7.0)], conecta=['comedor', 'pasillo']),
                 dict(id='comedor', nombre='Comedor y TV', tipo='abierto',
                      rects=[R(3.4, 0, 6.6, 7.0), R(5.3, -0.6, 6.6, 0)]),
                 dict(id='recepcion', nombre='Recepción 24 h', tipo='abierto',
                      rects=[R(6.6, -0.6, 9.1, 0), R(6.6, 0, 10.0, 0.9), R(6.6, 0.9, 9.4, 3.6)]),
                 # el cuarto de las puertas corredizas de vidrio con arcos (foto "recepcion" de Antigravity):
                 # tenía cama; es un cuarto privado tipo VIP que da al comedor
                 dict(id='vip', nombre='Cuarto semiprivado 2', rects=[R(6.6, 3.6, 9.4, 7.0)], conecta=['comedor']),
                 dict(id='terapia', nombre='Terapia con familiares', rects=[R(9.4, 0.9, 12.6, 4.2)],
                      conecta=['recepcion']),
                 dict(id='talleres', nombre='Talleres (pintura, acuarela, costura)', rects=[R(9.4, 4.2, 12.6, 7.0)],
                      conecta=['pasillo', 'terapia']),
                 dict(id='pasillo', nombre='Pasillo', tipo='abierto', rects=[R(0, 7.0, 12.6, 8.4)]),
                 dict(id='lavanderia', nombre='Lavandería', rects=[R(0, 8.4, 2.4, 11.0)], conecta=['pasillo']),
                 dict(id='psicologia', nombre='Atención psicológica', rects=[R(0, 11.0, 2.4, 13.8)],
                      conecta=['lavanderia']),
                 dict(id='semipriv', nombre='Cuarto semiprivado 1', rects=[R(2.4, 8.4, 5.4, 13.8)],
                      conecta=['pasillo']),
                 dict(id='bano1', nombre='Baño compartido de huéspedes', rects=[R(5.4, 8.4, 7.5, 13.8)], conecta=['pasillo']),
                 dict(id='escalera', nombre='Escalera', tipo='abierto', escalera=True, rects=[R(7.5, 8.4, 9.5, 12.0)]),
                 dict(id='bano2', nombre='Baño de la suite', rects=[R(7.5, 12.0, 9.5, 13.8)], conecta=['suite']),
                 dict(id='suite', nombre='Suite', rects=[R(9.5, 8.4, 12.6, 13.8)], conecta=['pasillo']),
             ],
             puertas=[dict(entre=('vip', 'comedor'), u=5.3, ancho=1.8, tipo='corrediza'),
                      dict(entre=('semipriv', 'pasillo'), u=4.75, abre='semipriv', bisagra='hi'),
                      dict(entre=('bano1', 'pasillo'), u=6.0, abre='bano1', bisagra='lo'),
                      dict(entre=('suite', 'pasillo'), u=10.1, abre='suite', bisagra='lo'),
                      dict(entre=('bano2', 'suite'), u=12.9, abre='bano2', bisagra='hi'),
                      dict(entre=('lavanderia', 'pasillo'), u=1.75, abre='lavanderia', bisagra='hi'),
                      dict(entre=('psicologia', 'lavanderia'), u=1.85, abre='psicologia', bisagra='hi'),
                      dict(entre=('consultorio', 'comedor'), u=3.0, abre='consultorio', bisagra='hi'),
                      dict(entre=('cocina', 'comedor'), u=4.4, abre='cocina', bisagra='lo'),
                      dict(entre=('cocina', 'pasillo'), u=2.6, abre='cocina', bisagra='hi'),
                      dict(entre=('terapia', 'recepcion'), u=2.7, ancho=1.2, abre='terapia', bisagra='hi'),
                      dict(entre=('talleres', 'pasillo'), u=11.7, abre='talleres', bisagra='hi'),
                      dict(entre=('talleres', 'terapia'), u=11.85, abre='talleres', bisagra='hi')]),
        dict(id='pa', nombre='Planta alta (torre)', z0=3.15, z1=6.1, losa=(3.0, 3.15),
             losa_rects=[R(4.4, 1.4, 10.0, 13.8)],
             masas=[R(4.7, 1.4, 9.7, 13.8)],
             cuartos=[
                 dict(id='recamara', nombre='Recámara alta (4.º cuarto privado)', rects=[R(4.7, 1.4, 9.7, 7.0)], conecta=['hall']),
                 dict(id='hall', nombre='Vestíbulo', tipo='abierto', rects=[R(4.7, 7.0, 9.7, 8.4)]),
                 dict(id='escalera', nombre='Escalera', tipo='abierto', escalera=True, rects=[R(7.5, 8.4, 9.5, 12.0)]),
                 dict(id='pasillo_alto', nombre='Pasillo', tipo='abierto', rects=[R(6.4, 8.4, 7.5, 12.0)]),
                 dict(id='bano_rec', nombre='Baño de la recámara alta', rects=[R(4.7, 8.4, 6.4, 12.0)], conecta=['pasillo_alto']),
                 dict(id='oficina_ger', nombre='Oficina del gerente (por confirmar)', rects=[R(4.7, 12.0, 9.7, 13.8)],
                      conecta=['pasillo_alto']),
             ],
             puertas=[dict(entre=('recamara', 'hall'), u=6.0, ancho=1.0, abre='recamara', bisagra='lo'),
                      dict(entre=('bano_rec', 'pasillo_alto'), u=11.3, abre='bano_rec', bisagra='hi'),
                      dict(entre=('oficina_ger', 'pasillo_alto'), u=7.0, abre='oficina_ger', bisagra='lo')]),
    ],
    escaleras=[dict(caja=R(7.5, 8.4, 9.5, 12.0), eje='y', inicio='min', mitad1='hi', descanso=1.0,
                    z0=0.0, z1=3.15, barandas_sup=[((8.5, 8.4), (9.5, 8.4)), ((7.5, 8.4), (7.5, 12.0))])],
    luces_extra=[],
)

GRIS = dict(
    nombre='Edificio gris', marco_int='metal_cafe',
    # Distribución según Ernesto (01-11-2026), mirando desde la calle de tierra: se entra por la puerta café
    # del tramo norte (bajo la galería) a un vestíbulo en L; baño a la izquierda, las dos oficinas al frente,
    # y a la derecha el pasillo con la escalera al frente y los dos salones de abajo, mitad y mitad.
    niveles=[
        dict(id='pb', nombre='Planta baja', z0=0.0, z1=2.95,
             # 28-11-2026 (Ernesto, comparado con las fotos): la planta baja del tramo norte llega hasta el fondo como los
             # otros tramos; ya no queda un porche abierto con postes junto al parqueo
             masas=[R(1.1, 4.8, 4.6, 12.7), R(4.6, 2.4, 6.7, 12.7), R(6.7, 0.5, 13.9, 12.7)],
             cuartos=[
                 dict(id='acceso', nombre='Entrada', tipo='abierto', rects=[R(1.1, 4.8, 4.6, 6.6)]),
                 dict(id='bano_acc', nombre='Baño accesible para huéspedes o usuarios', rects=[R(1.1, 6.6, 2.9, 10.2)]),
                 dict(id='oficina1', nombre='Oficina 1 · supervisor', rects=[R(2.9, 6.6, 4.6, 12.7)]),
                 dict(id='servicio', nombre='Cuarto de servicio (uso por confirmar)', rects=[R(1.1, 10.2, 2.9, 12.7)]),
                 dict(id='oficina2', nombre='Oficina 2 · administrativa', rects=[R(4.6, 6.6, 6.7, 12.7)]),
                 dict(id='pasillo', nombre='Pasillo', tipo='abierto', rects=[R(4.6, 4.8, 8.7, 6.6), R(6.7, 6.6, 8.7, 9.6)]),
                 dict(id='estar', nombre='Estar al final del pasillo', tipo='abierto', rects=[R(6.7, 9.6, 8.7, 12.7)]),
                 dict(id='deposito', nombre='Depósito (junto a la escalera)', rects=[R(4.6, 2.4, 6.7, 4.8)]),
                 dict(id='escalera', nombre='Escalera', tipo='abierto', escalera=True, rects=[R(6.7, 0.5, 8.7, 4.8)]),
                 dict(id='salonA', nombre='Salón grande 1 · personas que deambulan', rects=[R(8.7, 0.5, 13.9, 6.6)]),
                 dict(id='salonB', nombre='Salón grande 2 · personas que deambulan', rects=[R(8.7, 6.6, 13.9, 12.7)]),
             ],
             puertas=[dict(entre=('bano_acc', 'acceso'), u=2.0, ancho=1.0, abre='acceso', bisagra='lo'),
                      dict(entre=('oficina1', 'acceso'), u=3.75, abre='oficina1', bisagra='hi'),
                      dict(entre=('oficina2', 'pasillo'), u=5.65, abre='oficina2', bisagra='lo'),
                      dict(entre=('deposito', 'pasillo'), u=5.65, ancho=0.8, abre='deposito', bisagra='lo'),
                      dict(entre=('salonA', 'pasillo'), u=5.7, ancho=1.0, abre='salonA', bisagra='lo'),
                      dict(entre=('salonB', 'pasillo'), u=8.95, ancho=1.0, abre='salonB', bisagra='hi')]),
        dict(id='pa', nombre='Planta alta', z0=3.2, z1=6.15, losa=(2.95, 3.2),
             # la losa cubre la planta alta; las franjas de planta baja fuera de ella quedan bajo las
             # losas de las galerías (fachadas.py), sin caras coplanares
             losa_rects=[R(2.5, 4.8, 4.6, 10.2), R(4.6, 2.4, 6.7, 11.0), R(6.7, 0.5, 13.9, 11.0)],
             # el tramo norte arriba empieza en y = 5,8: delante queda el brazo oeste de la galería con verjas
             masas=[R(2.5, 5.8, 4.6, 10.2), R(4.6, 2.4, 6.7, 11.0), R(6.7, 0.5, 13.9, 11.0)],
             cuartos=[
                 dict(id='escalera', nombre='Escalera', tipo='abierto', escalera=True, rects=[R(6.7, 0.5, 8.7, 4.8)]),
                 dict(id='pasillo', nombre='Pasillo', tipo='abierto', rects=[R(4.6, 4.8, 8.7, 7.4)]),
                 # servicio de la terraza: queda como está, solo inodoro (indicación del 30-10-2026)
                 dict(id='bano', nombre='Servicio de la terraza (solo inodoro)', rects=[R(4.6, 2.4, 6.7, 4.8)]),
                 # el antiguo salón de conferencias, al frente (lado de la calle), junto a la escalera
                 dict(id='hosp', nombre='Personas encamadas', rects=[R(8.7, 0.5, 13.9, 7.4)]),
                 dict(id='salon2', nombre='Salón amarillo · personas con movilidad reducida',
                      rects=[R(4.6, 7.4, 6.4, 8.6), R(6.4, 7.4, 13.9, 11.0)]),
                 # baño nuevo dentro del salón amarillo, al lado de la biblioteca (obra nueva)
                 dict(id='bano_s2', nombre='Baño nuevo del salón amarillo (huéspedes o usuarios)',
                      rects=[R(4.6, 8.6, 6.4, 11.0)]),
                 dict(id='cocina', nombre='Cocineta del área de coffee break', rects=[R(2.5, 5.8, 4.6, 8.0)]),
                 dict(id='biblioteca', nombre='Biblioteca (o depósito y cuarto de ropa)', rects=[R(2.5, 8.0, 4.6, 10.2)]),
             ],
             puertas=[dict(entre=('hosp', 'pasillo'), u=6.8, ancho=0.95, abre='hosp', bisagra='hi'),
                      dict(entre=('salon2', 'pasillo'), u=7.6, ancho=0.95, abre='salon2', bisagra='lo'),
                      dict(entre=('bano_s2', 'salon2'), u=9.2, ancho=0.9, abre='bano_s2', bisagra='lo'),
                      dict(entre=('bano', 'pasillo'), u=6.0, abre='bano', bisagra='hi'),
                      dict(entre=('cocina', 'pasillo'), u=6.6, abre='pasillo', bisagra='lo')]),
    ],
    # escalera en U al frente del pasillo: arranca y llega a y = 4,8; descansa contra la fachada de la calle
    escaleras=[dict(caja=R(6.7, 0.5, 8.7, 4.8), eje='y', inicio='max', mitad1='hi', descanso=1.6,
                    z0=0.0, z1=3.2, barandas_sup=[((7.7, 4.8), (8.7, 4.8))])],
)

SUPUESTOS = [
    'Distribución interpretada de los croquis manuscritos y fotos; medidas proporcionales al satélite, no un '
    'levantamiento. Usos y nombres según docs/contexto-proyecto.md (información de la propietaria, 30-10-2026).',
    'Casa amarilla: la recepción 24 h queda en la entrada principal (torre). La foto que se usó para "recepción" '
    'muestra un cuarto con cama: se ubicó como el cuarto de puertas corredizas de vidrio con arcos que da al comedor.',
    'Casa amarilla, 4 cuartos privados: 2 semiprivados que comparten baño (uno al pasillo y el de puertas de vidrio), '
    'la suite con su baño y la recámara alta con su baño. Atención psicológica dentro de la lavandería; talleres '
    'detrás de la terapia.',
    'Casa amarilla, planta alta: la recámara pasó a ser el 4.º cuarto privado; el gerente se propone en el cuarto '
    'pequeño del fondo (por confirmar). Escalera interior en U en la torre, junto al pasillo.',
    'Edificio gris según Ernesto (01-11-2026), visto desde la calle de tierra: la única entrada es la puerta café '
    'del tramo norte, bajo la galería. Adentro, un vestíbulo en L: baño accesible a la izquierda, oficinas 1 '
    '(supervisor) y 2 (administrativa) al frente y, a la derecha, el pasillo con la escalera en U al frente (lado '
    'de la calle) y el depósito al lado. La metálica exterior sigue al sur. Sin recepción: está en la casa.',
    'Escala (01-11-2026): las medidas de planta de este archivo son unidades de diseño; en metros valen x1,21 '
    '(sitio.kp(), escala medida con la barra de Google, Esri y Bing). Las alturas no cambian.',
    'Programa colocado: 26 camas. Gris: personas encamadas 10, salón amarillo 4, salones grandes de abajo 4 + 4 '
    '(mitad y mitad, ~46 m² cada uno). Casa: 4.',
    'Planta alta: subiendo, el salón amarillo y el antiguo salón de conferencias (personas encamadas, al frente '
    'del lado de la calle), luego la biblioteca y la cocineta, que dan a la galería en L con verjas de canto a '
    'canto (área recreativa y de coffee break). La galería este queda como terraza al aire libre.',
    'Personas encamadas (~53 m² con la escala medida): 10 camas de hospital con cabecera contra los muros largos, '
    'mesita entre camas, pasillo central de ~1,8 m y la estación de enfermería a la cabeza del pasillo, junto a '
    'la puerta (donde estaba el podio). Luz sobre cada cama.',
    'Biblioteca: área de lectura que abre a la galería (la propietaria dijo también depósito y ropería; por '
    'confirmar). Baño nuevo dentro del salón amarillo, al lado de la biblioteca, con regadera. El servicio de la '
    'terraza queda igual: solo inodoro y lavamanos, junto a la puerta del pasillo a la galería.',
    'Baño accesible de abajo: puerta que abre hacia el vestíbulo para dejar libre el giro de la silla de ruedas; '
    'regadera a ras de piso con asiento abatible y barras de apoyo.',
    'Porche del tramo norte en planta alta: se cierra el piso entre la galería norte y la terraza este para que '
    'el área recreativa sea continua (por confirmar en sitio).',
    'Muebles, equipos y acabados son modelos procedurales de referencia (no son productos cotizados).',
    'No hay ascensor ni rampa entre niveles: el traslado de personas encamadas a la planta alta sigue sin resolver.',
]


# ===================================================================== GEOMETRÍA (sin Blender)
def poly_cuarto(c):
    return unary_union([sbox(*r) for r in c['rects']])


def exterior(nivel):
    return orient(unary_union([sbox(*r) for r in nivel['masas']]).simplify(0.001), 1.0)


def _segmentos(geom):
    """LineString(s) -> lista de segmentos ((x0,y0),(x1,y1)) ortogonales."""
    out = []
    if geom.is_empty:
        return out
    if geom.geom_type in ('MultiLineString', 'GeometryCollection'):
        parts = [g for g in geom.geoms if g.geom_type in ('LineString', 'MultiLineString')]
        geom = linemerge(unary_union(parts)) if parts else None
        if geom is None or geom.is_empty:
            return out
    lines = geom.geoms if geom.geom_type == 'MultiLineString' else [geom]
    for ln in lines:
        cs = list(ln.coords)
        for a, b in zip(cs[:-1], cs[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.05:
                out.append((a, b))
    return out


def muros_exteriores(nivel, aberturas):
    """Cada arista del contorno -> muro hacia adentro con sus huecos (ventanas/puertas registradas)."""
    ext = exterior(nivel)
    cs = list(ext.exterior.coords)[:-1]
    n = len(cs)
    out = []
    for i in range(n):
        a, b = cs[i], cs[(i + 1) % n]
        prev, nxt = cs[i - 1], cs[(i + 2) % n]
        d = (b[0] - a[0], b[1] - a[1])
        L = math.hypot(*d)
        if L < 0.05:
            continue
        horizontal = abs(d[1]) < 1e-6
        if not horizontal and abs(d[0]) > 1e-6:
            continue                     # solo aristas ortogonales
        nrm = (-d[1] / L, d[0] / L)       # izquierda = adentro (anillo antihorario)
        # vértices reflejos: prolongar el muro para cerrar la esquina
        def giro(p, q, r):
            return (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
        ext0 = T_EXT if giro(prev, a, b) < 0 else 0.0
        ext1 = T_EXT if giro(a, b, nxt) < 0 else 0.0
        if horizontal:
            u0, u1 = sorted((a[0], b[0]))
            if a[0] < b[0]:
                u0 -= ext0; u1 += ext1
            else:
                u0 -= ext1; u1 += ext0
            plano = a[1]
            huecos = [(h[2], h[3], h[4], h[5]) for h in aberturas if h[0] == 'x' and abs(h[1] - plano) < 0.04
                      and h[3] > u0 and h[2] < u1 and h[5] > nivel['z0'] + 0.05 and h[4] < nivel['z1'] - 0.05]
            out.append(dict(eje='x', c0=plano, c1=plano + nrm[1] * T_EXT, u0=u0, u1=u1, huecos=huecos, ext=True))
        else:
            u0, u1 = sorted((a[1], b[1]))
            if a[1] < b[1]:
                u0 -= ext0; u1 += ext1
            else:
                u0 -= ext1; u1 += ext0
            plano = a[0]
            huecos = [(h[2], h[3], h[4], h[5]) for h in aberturas if h[0] == 'y' and abs(h[1] - plano) < 0.04
                      and h[3] > u0 and h[2] < u1 and h[5] > nivel['z0'] + 0.05 and h[4] < nivel['z1'] - 0.05]
            out.append(dict(eje='y', c0=plano, c1=plano + nrm[0] * T_EXT, u0=u0, u1=u1, huecos=huecos, ext=True))
    return out


def muros_interiores(nivel):
    """Muros entre cuartos (no entre dos abiertos) y puertas en el muro compartido más largo."""
    cuartos = nivel['cuartos']
    polys = {c['id']: poly_cuarto(c) for c in cuartos}
    tipos = {c['id']: c.get('tipo', 'cerrado') for c in cuartos}
    enlaces = {}
    for c in cuartos:
        for o in c.get('conecta', []):
            enlaces.setdefault(frozenset((c['id'], o)), dict(abre=c['id']))
    for p in nivel.get('puertas', []):          # puertas con posición, ancho, giro o tipo explícitos
        k = frozenset(p['entre'])
        enlaces[k] = dict(enlaces.get(k, {}), **p)
    out, puertas = [], []
    ids = [c['id'] for c in cuartos]
    for i, A in enumerate(ids):
        for B in ids[i + 1:]:
            if tipos[A] == 'abierto' and tipos[B] == 'abierto':
                continue
            comp = polys[A].boundary.intersection(polys[B].boundary)
            segs = _segmentos(comp)
            if not segs:
                continue
            huecos_por_seg = {k: [] for k in range(len(segs))}
            spec = enlaces.get(frozenset((A, B)))
            if spec is not None:
                def largo(j):
                    return math.hypot(segs[j][1][0] - segs[j][0][0], segs[j][1][1] - segs[j][0][1])

                def rango(j):
                    a, b = segs[j]
                    h = abs(a[1] - b[1]) < 1e-6
                    return sorted((a[0], b[0])) if h else sorted((a[1], b[1]))
                k = max(range(len(segs)), key=largo)
                if 'u' in spec:
                    dentro = [j for j in range(len(segs)) if rango(j)[0] - 1e-6 <= spec['u'] <= rango(j)[1] + 1e-6]
                    k = dentro[0] if dentro else k
                (a, b) = segs[k]
                horiz = abs(a[1] - b[1]) < 1e-6
                lo, hi = rango(k)
                ancho = min(spec.get('ancho', 0.9), hi - lo - 0.3)
                if ancho > 0.6:
                    m = spec.get('u', (lo + hi) / 2)
                    m = min(max(m, lo + 0.15 + ancho / 2), hi - 0.15 - ancho / 2)
                    huecos_por_seg[k].append((m - ancho / 2, m + ancho / 2, nivel['z0'], nivel['z0'] + PUERTA_ALTO))
                    c_ = a[1] if horiz else a[0]
                    # lado hacia el que abre la hoja: el cuarto `abre` (por defecto el cerrado / el que conecta)
                    abre = spec.get('abre')
                    if abre not in (A, B):
                        abre = B if tipos[A] == 'abierto' else A
                    px, py = ((m, c_ + 0.3) if horiz else (c_ + 0.3, m))
                    lado = 1 if polys[abre].contains(Point(px, py)) else -1
                    bis = spec.get('bisagra')
                    if bis not in ('lo', 'hi'):
                        bis = 'lo' if (m - lo) <= (hi - m) else 'hi'
                    puertas.append(dict(eje='x' if horiz else 'y', c=c_, u0=m - ancho / 2, u1=m + ancho / 2,
                                        entre=(A, B), abre=abre, lado=lado, bisagra=bis,
                                        tipo=spec.get('tipo', 'batiente')))
            for k, (a, b) in enumerate(segs):
                horiz = abs(a[1] - b[1]) < 1e-6
                if horiz:
                    u0, u1 = sorted((a[0], b[0])); c = a[1]
                    out.append(dict(eje='x', c0=c - T_INT / 2, c1=c + T_INT / 2, u0=u0, u1=u1, huecos=huecos_por_seg[k], ext=False))
                else:
                    u0, u1 = sorted((a[1], b[1])); c = a[0]
                    out.append(dict(eje='y', c0=c - T_INT / 2, c1=c + T_INT / 2, u0=u0, u1=u1, huecos=huecos_por_seg[k], ext=False))
    return out, puertas


def piezas_muro(m, z0, z1):
    """Muro con huecos -> lista de cajas (u0,u1,za,zb) en coordenadas del muro."""
    hs = sorted((max(h[0], m['u0']), min(h[1], m['u1']), max(h[2], z0), min(h[3], z1)) for h in m['huecos'])
    out = []
    cur = m['u0']
    for (a, b, za, zb) in hs:
        if b - a < 0.05:
            continue
        if a > cur + 0.01:
            out.append((cur, a, z0, z1))
        if za > z0 + 0.01:
            out.append((a, b, z0, za))
        if zb < z1 - 0.01:
            out.append((a, b, zb, z1))
        cur = max(cur, b)
    if m['u1'] > cur + 0.01:
        out.append((cur, m['u1'], z0, z1))
    return out


def celdas(poly):
    """Descompone un polígono ortogonal (con huecos) en rectángulos por franjas."""
    if poly.is_empty:
        return []
    xs, ys = set(), set()
    geoms = poly.geoms if poly.geom_type == 'MultiPolygon' else [poly]
    for g in geoms:
        for ring in [g.exterior] + list(g.interiors):
            for x, y in ring.coords:
                xs.add(round(x, 4)); ys.add(round(y, 4))
    xs, ys = sorted(xs), sorted(ys)
    out = []
    for j in range(len(ys) - 1):
        run = None
        for i in range(len(xs) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if poly.contains(Point(cx, cy)):
                if run is None:
                    run = [xs[i], ys[j], xs[i + 1], ys[j + 1]]
                else:
                    run[2] = xs[i + 1]
            elif run is not None:
                out.append(tuple(run)); run = None
        if run is not None:
            out.append(tuple(run))
    return out


def piso(nivel, E):
    """Piso terminado del nivel: contorno menos el hueco de la escalera que llega a este nivel."""
    p = exterior(nivel)
    for esc in E['escaleras']:
        if abs(esc['z1'] - nivel['z0']) < 0.06:
            p = p.difference(sbox(*esc['caja']))
    return celdas(p)


def losa(nivel, E):
    rects = nivel.get('losa_rects')
    if not rects:
        return []
    p = unary_union([sbox(*r) for r in rects])
    for esc in E['escaleras']:
        if abs(esc['z1'] - nivel['z0']) < 0.06:
            p = p.difference(sbox(*esc['caja']))
    return celdas(p)


def tramos_escalera(esc):
    """Escalones macizos, descanso y datos de barandas de una escalera en U."""
    x0, y0, x1, y1 = esc['caja']
    eje = esc['eje']
    Hn = esc['z1'] - esc['z0']
    n = max(2, round(Hn / 0.175 / 2))     # contrahuellas por tramo
    sube = Hn / (2 * n)
    if eje == 'y':
        a0, a1, b0, b1 = y0, y1, x0, x1
    else:
        a0, a1, b0, b1 = x0, x1, y0, y1
    gap = 0.1
    bm = (b0 + b1) / 2
    lo, hi = (b0, bm - gap / 2), (bm + gap / 2, b1)
    m1, m2 = (hi, lo) if esc['mitad1'] == 'hi' else (lo, hi)
    D = esc['descanso']
    if esc['inicio'] == 'min':
        f_ini, f_fin, d_lo, d_hi = a0 + 0.05, a1 - D, a1 - D, a1
    else:
        f_ini, f_fin, d_lo, d_hi = a1 - 0.05, a0 + D, a0, a0 + D
    run = (f_fin - f_ini) / (n - 1)
    cajas = []
    # tramo 1: de f_ini hacia el descanso
    for i in range(n - 1):
        u0, u1 = sorted((f_ini + i * run, f_ini + (i + 1) * run))
        cajas.append((u0, u1, m1[0], m1[1], esc['z0'], esc['z0'] + (i + 1) * sube))
    zd = esc['z0'] + n * sube
    cajas.append((d_lo, d_hi, b0, b1, esc['z0'], zd))
    # tramo 2: del descanso de vuelta hacia f_ini
    borde = a0 if esc['inicio'] == 'min' else a1
    for i in range(n - 1):
        ua, ub = f_fin - i * run, f_fin - (i + 1) * run
        if i == n - 2:
            ub = borde                     # el último escalón llega al borde de la losa (sin rendija)
        u0, u1 = sorted((ua, ub))
        cajas.append((u0, u1, m2[0], m2[1], esc['z0'], zd + (i + 1) * sube))
    # barandas inclinadas sobre el borde interior de cada tramo
    bi1 = m1[0] if m1[0] > b0 + 0.01 else m1[1]
    bi2 = m2[0] if m2[0] > b0 + 0.01 else m2[1]
    barandas = [((f_ini, bi1, esc['z0']), (f_fin, bi1, zd)), ((f_fin, bi2, zd), (f_ini, bi2, esc['z1']))]

    def xy(u, v):
        return (v, u) if eje == 'y' else (u, v)
    cajas_xy = []
    for (u0, u1, v0, v1, za, zb) in cajas:
        (X0, Y0), (X1, Y1) = xy(u0, v0), xy(u1, v1)
        cajas_xy.append((min(X0, X1), min(Y0, Y1), max(X0, X1), max(Y0, Y1), za, zb))
    bar_xy = [(xy(p[0], p[1]) + (p[2],), xy(q[0], q[1]) + (q[2],)) for p, q in barandas]
    # eje de la línea de marcha (para la prueba de recorrido)
    c1, c2 = (m1[0] + m1[1]) / 2, (m2[0] + m2[1]) / 2
    dm = (d_lo + d_hi) / 2
    marcha = [xy(f_ini - (0.6 if esc['inicio'] == 'min' else -0.6), c1), xy(f_ini, c1), xy(f_fin, c1), xy(dm, c1), xy(dm, c2),
              xy(f_fin, c2), xy(f_ini, c2), xy(f_ini + (-0.6 if esc['inicio'] == 'min' else 0.6), c2)]
    return dict(cajas=cajas_xy, barandas=bar_xy, n=n, sube=sube, huella=abs(run), marcha=marcha)


# ===================================================================== CONSTRUCCIÓN (Blender)
def construir(K, E, mat_ext, mat_int='muro_int', mat_piso='piso_int', mat_losa='concreto'):
    """Levanta muros, pisos, losas, escaleras, barandas y luces de un edificio dentro del Kit K."""
    import bpy
    from fachadas import baranda
    res = dict(muros=[], puertas=[])
    for nv in E['niveles']:
        z0, z1 = nv['z0'], nv['z1']
        # piso terminado sobre el contorno del nivel
        for (a, b, c, d) in piso(nv, E):
            K.B(f'piso_{nv["id"]}', a, b, z0, c, d, z0 + 0.02, mat_piso)
        for (a, b, c, d) in losa(nv, E):
            K.B(f'losa_{nv["id"]}', a, b, nv['losa'][0], c, d, nv['losa'][1], mat_losa)
        mext = muros_exteriores(nv, K.aberturas)
        mint, puertas = muros_interiores(nv)
        borde = exterior(nv).exterior
        for m in mext + mint:
            mm = mat_ext if m['ext'] else mat_int
            for (u0, u1, za, zb) in piezas_muro(m, z0, z1 - 0.004):     # sin tocar la losa (caras coplanares)
                c0, c1 = sorted((m['c0'], m['c1']))
                if m['eje'] == 'x':
                    ob = K.B('muro', u0, c0, za, u1, c1, zb, mm)
                else:
                    ob = K.B('muro', c0, u0, za, c1, u1, zb, mm)
                if m['ext'] and mat_int in K.M:
                    _caras_interiores(ob, K.M[mat_int], borde)
        for p in puertas:   # marcos de puertas interiores
            c0, c1 = p['c'] - T_INT / 2 - 0.02, p['c'] + T_INT / 2 + 0.02
            # el marco entra 3-4 cm en el vano para no compartir caras con el muro (evita manchas negras)
            for (u0, u1, za, zb) in ((p['u0'] - 0.03, p['u0'] + 0.03, z0 + 0.021, z0 + PUERTA_ALTO - 0.01),
                                     (p['u1'] - 0.03, p['u1'] + 0.03, z0 + 0.021, z0 + PUERTA_ALTO - 0.01),
                                     (p['u0'] - 0.03, p['u1'] + 0.03, z0 + PUERTA_ALTO - 0.04, z0 + PUERTA_ALTO - 0.01)):
                if p['eje'] == 'x':
                    K.B('pmarco_int', u0, c0, za, u1, c1, zb, E.get('marco_int', 'marco'))
                else:
                    K.B('pmarco_int', c0, u0, za, c1, u1, zb, E.get('marco_int', 'marco'))
        res['muros'].append(dict(nivel=nv['id'], ext=mext, int=mint, puertas=puertas))
    # escaleras
    for esc in E['escaleras']:
        t = tramos_escalera(esc)
        for (a, b, c, d, za, zb) in t['cajas']:
            K.B('escalon', a - 0.004, b - 0.004, za, c + 0.004, d + 0.004, zb, 'escalon')   # se traslapan 8 mm: sin rendijas
        for (p, q) in t['barandas']:
            baranda_inclinada(K, p, q)
        for (p, q) in esc.get('barandas_sup', []):
            baranda(K, p[0], p[1], q[0], q[1], esc['z1'], h=1.0, paso=0.12)
        res['escalera'] = t
    return res


def _caras_interiores(ob, mat_int, borde):
    """Muro exterior: la cara de fachada conserva el material de fuera; las demás llevan la pintura interior."""
    me = ob.data
    me.materials.append(mat_int)
    for p in me.polygons:
        c = ob.location + p.center
        p.material_index = 0 if Point(c.x, c.y).distance(borde) < 0.003 else 1


def baranda_inclinada(K, p, q, h=0.95, paso=0.3):
    """Pasamanos inclinado con balaustres (escaleras)."""
    import bpy
    from lib import box
    L2 = math.hypot(q[0] - p[0], q[1] - p[1])
    n = max(2, int(L2 / paso))
    for i in range(n + 1):
        t = i / n
        x, y, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t
        K.B('balaustre', x - 0.012, y - 0.012, z, x + 0.012, y + 0.012, z + h, 'hierro')
    L3 = math.dist(p, q)
    o = box(K.nm('pasamanos'), (L3, 0.04, 0.04), (0, -0.02, -0.02), K.M['hierro'], K.c)
    ang_z = math.atan2(q[1] - p[1], q[0] - p[0])
    ang_y = -math.atan2(q[2] - p[2], L2)
    o.rotation_euler = (0, ang_y, ang_z)
    o.location = (p[0], p[1], p[2] + h)
    K.objs.append(o)


def luces(K, E, coleccion, potencia_m2=18.0):
    """Una luz de área por cuarto cerrado o abierto, pegada al cielo raso (solo para vistas interiores)."""
    import bpy
    out = []
    for nv in E['niveles']:
        for c in nv['cuartos']:
            p = poly_cuarto(c)
            a, b, cc, d = p.bounds
            area = p.area
            ld = bpy.data.lights.new(f'{K.pfx}_luz_{nv["id"]}_{c["id"]}', 'AREA')
            ld.shape = 'RECTANGLE'
            ld.size = max(0.3, (cc - a) * 0.6); ld.size_y = max(0.3, (d - b) * 0.6)
            ld.energy = potencia_m2 * area
            ld.color = (1.0, 0.95, 0.88)
            o = bpy.data.objects.new(ld.name, ld)
            coleccion.objects.link(o)
            o.location = ((a + cc) / 2, (b + d) / 2, nv['z1'] - 0.25)
            out.append(o)
    return out


# ===================================================================== MOBILIARIO DE REFERENCIA
# Bloques neutros para dar escala y leer el uso de cada cuarto. No es el amueblado final.
def _puertas_de(cid, puertas_nivel, exteriores, rect, z0=0.0):
    """Tramos (eje, c, u0, u1) de puertas que tocan el cuarto (interiores y exteriores)."""
    out = []
    for p in puertas_nivel:
        if cid in p['entre']:
            out.append((p['eje'], p['c'], p['u0'], p['u1']))
    x0, y0, x1, y1 = rect
    for (cara, plano, a0, a1, za, zb) in exteriores:
        if not (abs(za - z0) < 0.35 and zb > z0 + 1.6):     # solo puertas de este nivel (no ventanas)
            continue
        if cara == 'x' and (abs(plano - y0) < 0.05 or abs(plano - y1) < 0.05) and a1 > x0 and a0 < x1:
            out.append(('x', plano, a0, a1))
        if cara == 'y' and (abs(plano - x0) < 0.05 or abs(plano - x1) < 0.05) and a1 > y0 and a0 < y1:
            out.append(('y', plano, a0, a1))
    return out


def _libre(caja, puertas, margen=0.9):
    """True si la caja (x0,y0,x1,y1) no invade la zona de barrido de ninguna puerta."""
    x0, y0, x1, y1 = caja
    for (eje, c, u0, u1) in puertas:
        if eje == 'x':
            z = (u0 - 0.15, c - margen, u1 + 0.15, c + margen)
        else:
            z = (c - margen, u0 - 0.15, c + margen, u1 + 0.15)
        if x0 < z[2] and x1 > z[0] and y0 < z[3] and y1 > z[1]:
            return False
    return True


def muebles(K, E):
    """Camas, mesas, escritorios y mostradores según el nombre de cada cuarto."""
    import re
    cuenta = {}
    K.muebles = []
    for nv, mu in zip(E['niveles'], K.interior['muros']):
        z = nv['z0'] + 0.02
        K._nivel = nv['id']
        for c in nv['cuartos']:
            if c.get('escalera'):
                continue
            r = max(c['rects'], key=lambda q: (q[2] - q[0]) * (q[3] - q[1]))
            x0, y0, x1, y1 = r[0] + 0.15, r[1] + 0.15, r[2] - 0.15, r[3] - 0.15
            pu = _puertas_de(c['id'], mu['puertas'], K.aberturas, r, nv['z0'])
            cid = c['id']
            m = re.search(r'(\d+)\s*camas', c['nombre'])
            puestas = 0
            if m:                                   # sala de camas: cabecera contra los muros largos
                n = int(m.group(1))
                largo_x = (x1 - x0) >= (y1 - y0)
                L0, L1 = (x0, x1) if largo_x else (y0, y1)
                lados = [(y0, 1), (y1, -1)] if largo_x else [(x0, 1), (x1, -1)]
                paso = 1.25
                ocupado = []
                def choca(cj, mg=0.45):
                    # pasillo de ~0,9 m entre pies de camas enfrentadas; de lado basta con no tocarse
                    mx, my = (0.02, mg) if largo_x else (mg, 0.02)
                    return any(cj[0] < o[2] + mx and cj[2] > o[0] - mx and cj[1] < o[3] + my and cj[3] > o[1] - my
                               for o in ocupado)
                for (borde, sgn) in lados:
                    u = L0 + 0.2
                    while u + 0.95 <= L1 and puestas < n:
                        if largo_x:
                            caja = (u, min(borde, borde + sgn * 2.05), u + 0.95, max(borde, borde + sgn * 2.05))
                        else:
                            caja = (min(borde, borde + sgn * 2.05), u, max(borde, borde + sgn * 2.05), u + 0.95)
                        if _libre(caja, pu) and not choca(caja):
                            cama(K, caja, z, largo_x, sgn)
                            ocupado.append(caja)
                            puestas += 1
                        u += paso
                if 'estación' in c['nombre'] or 'estacion' in c['nombre']:
                    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                    est = (cx - 0.35, cy - 1.0, cx + 0.35, cy + 1.0) if not largo_x else (cx - 1.0, cy - 0.35, cx + 1.0, cy + 0.35)
                    if not choca(est, 0.6):
                        K.B('estacion', est[0], est[1], z, est[2], est[3], z + 1.0, 'mueble')
                        K.muebles.append((nv['id'], 'estacion') + tuple(est))
                cuenta[c['nombre']] = (n, puestas)
            elif cid.startswith(('cuarto', 'recamara', 'sala_alta')):
                w, l = 1.4, 2.0
                for cand in ((x0, y1 - l, x0 + w, y1), (x1 - w, y1 - l, x1, y1), (x0, y0, x0 + w, y0 + l), (x1 - w, y0, x1, y0 + l)):
                    if _libre(cand, pu):
                        cama(K, cand, z, False, -1 if cand[3] == y1 else 1, ancho=w)
                        break
            elif cid in ('comedor',):
                cx, cy = (x0 + x1) / 2 - 0.2, (y0 + y1) / 2 + 0.6
                mesa(K, cx - 0.5, cy - 1.2, cx + 0.5, cy + 1.2, z, sillas=8)
            elif cid in ('gerencia', 'oficina1', 'oficina2', 'consultorio'):
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                for dx, dy in ((0, 0), (0, 0.8), (0, -0.8), (0.8, 0), (-0.8, 0)):
                    caja = (cx + dx - 0.8, cy + dy - 0.35, cx + dx + 0.8, cy + dy + 0.35)
                    if _libre(caja, pu, 1.0):
                        mesa(K, *caja, z, sillas=2)
                        break
            elif cid == 'recepcion':
                cx = (x0 + x1) / 2
                caja = (cx - 1.0, y0 + 0.6, cx + 1.0, y0 + 1.2) if E is GRIS else (x0 + 0.4, y1 - 1.0, x0 + 2.2, y1 - 0.4)
                if _libre(caja, pu, 1.0):
                    K.B('mostrador', *caja[:2], z, *caja[2:], z + 1.05, 'mueble')
            elif cid in ('terapia', 'talleres', 'biblioteca'):
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                mesa(K, cx - 0.9, cy - 0.45, cx + 0.9, cy + 0.45, z, sillas=4 if cid != 'biblioteca' else 2)
            elif cid == 'cocina':
                for caja in ((x0, y0, x1, y0 + 0.6), (x0, y0, x0 + 0.6, y1)):
                    if _libre(caja, pu, 1.0):
                        K.B('mueble_cocina', *caja[:2], z, *caja[2:], z + 0.9, 'mueble')
                        break
            elif cid.startswith('bano'):
                for caja in ((x0, y1 - 0.7, x0 + 0.45, y1), (x1 - 0.45, y1 - 0.7, x1, y1), (x0, y0, x0 + 0.45, y0 + 0.7)):
                    if _libre(caja, pu, 0.8):
                        K.B('inodoro', *caja[:2], z, *caja[2:], z + 0.42, 'loza')
                        break
    return cuenta


def cama(K, caja, z, largo_x, sgn, ancho=0.95):
    x0, y0, x1, y1 = caja
    K.muebles.append((getattr(K, '_nivel', ''), 'cama', x0, y0, x1, y1))
    K.B('cama_base', x0, y0, z, x1, y1, z + 0.45, 'mueble')
    K.B('colchon', x0 + 0.03, y0 + 0.03, z + 0.45, x1 - 0.03, y1 - 0.03, z + 0.6, 'colchon')
    # cabecera contra el muro (lado del borde)
    if largo_x:
        yb = y0 if sgn > 0 else y1 - 0.06
        K.B('cabecera', x0, yb, z, x1, yb + 0.06, z + 1.0, 'mueble')
    else:
        if abs(x1 - x0) < abs(y1 - y0):            # cama orientada en y (cuartos)
            yb = y0 if sgn > 0 else y1 - 0.06
            K.B('cabecera', x0, yb, z, x1, yb + 0.06, z + 1.0, 'mueble')
        else:
            xb = x0 if sgn > 0 else x1 - 0.06
            K.B('cabecera', xb, y0, z, xb + 0.06, y1, z + 1.0, 'mueble')


def mesa(K, x0, y0, x1, y1, z, sillas=0):
    K.muebles.append((getattr(K, '_nivel', ''), 'mesa', x0, y0, x1, y1))
    K.B('mesa', x0, y0, z + 0.72, x1, y1, z + 0.76, 'mueble')
    for (px, py) in ((x0 + 0.05, y0 + 0.05), (x1 - 0.1, y0 + 0.05), (x0 + 0.05, y1 - 0.1), (x1 - 0.1, y1 - 0.1)):
        K.B('pata', px, py, z, px + 0.05, py + 0.05, z + 0.72, 'mueble')
    larga_x = (x1 - x0) >= (y1 - y0)
    n = sillas // 2
    for i in range(n):
        t = (i + 0.5) / n
        if larga_x:
            u = x0 + (x1 - x0) * t
            for yy in (y0 - 0.55, y1 + 0.1):
                K.B('silla', u - 0.22, yy, z, u + 0.22, yy + 0.45, z + 0.46, 'mueble2')
        else:
            u = y0 + (y1 - y0) * t
            for xx in (x0 - 0.55, x1 + 0.1):
                K.B('silla', xx, u - 0.22, z, xx + 0.45, u + 0.22, z + 0.46, 'mueble2')
