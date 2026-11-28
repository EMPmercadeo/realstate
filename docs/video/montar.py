"""Monta el video promocional de la Residencia Altos de San Cristóbal (1920x1080, 30 fps).
Todo se dibuja cuadro a cuadro en Python y va por tubería a un solo ffmpeg (los fundidos quedan dentro del archivo).
Uso: python3 montar.py [salida.mp4] [--desde s --hasta s] [--cuadros 12.5,40]  (cuadros sueltos para revisar)"""
import sys, os, math, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
PUB = '/home/claude/empmercadeo/realstate/web/public'
V = '/home/claude/video'
FR = f'{V}/fonts/fraunces.ttf'
OU = f'{V}/fonts/outfit.ttf'
OCRE = (214, 169, 74)
TINTA = (14, 26, 20)


def fuente(ruta, tam, peso=None, opsz=None):
    f = ImageFont.truetype(ruta, tam)
    try:
        if ruta == FR:
            f.set_variation_by_axes([opsz or min(144, tam), peso or 420])
        else:
            f.set_variation_by_axes([peso or 400])
    except Exception:
        pass
    return f


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


# ---------------------------------------------------------------- imágenes
_cache = {}


def cargar(ruta, ancho_min=W, alto_min=H):
    """Imagen como float32 RGB, escalada para cubrir al menos (ancho_min, alto_min) con margen para el zoom."""
    k = (ruta, ancho_min, alto_min)
    if k not in _cache:
        im = Image.open(ruta).convert('RGB')
        s = max(ancho_min * 1.16 / im.width, alto_min * 1.16 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        if s > 1.05:     # las imágenes agrandadas, un poco más nítidas
            im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2))
        _cache[k] = np.asarray(im).astype(np.float32)
    return _cache[k]


def kenburns(src, t, z0=1.0, z1=1.08, px=(0.5, 0.5), qx=(0.5, 0.5), w=W, h=H):
    """Recorte que se acerca de z0 a z1 y se desplaza de px a qx (centros relativos)."""
    sh, sw = src.shape[:2]
    e = ease(t)
    z = z0 + (z1 - z0) * e
    cw, ch = sw / 1.16 / z, sh / 1.16 / z
    # recorte del tamaño de la salida con la proporción correcta
    if cw / ch > w / h:
        cw = ch * w / h
    else:
        ch = cw * h / w
    cx = (px[0] + (qx[0] - px[0]) * e) * sw
    cy = (px[1] + (qx[1] - px[1]) * e) * sh
    cx = min(max(cx, cw / 2), sw - cw / 2); cy = min(max(cy, ch / 2), sh - ch / 2)
    s = w / cw
    M = np.float32([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]])
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Clip:
    def __init__(self, ruta):
        self.cap = cv2.VideoCapture(ruta); self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)); self.i = -1; self.f = None

    def cuadro(self, t):
        k = min(self.n - 1, max(0, int(t * FPS)))
        if k < self.i:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, k); self.i = k - 1
        while self.i < k:
            ok, f = self.cap.read()
            if not ok:
                break
            self.f = f; self.i += 1
        f = cv2.cvtColor(self.f, cv2.COLOR_BGR2RGB).astype(np.float32)
        if f.shape[1] != W:
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
        return f


# ---------------------------------------------------------------- texto
def capa_texto(eyebrow, titulo, sub=None, pos='abajo', ancho=1200, tam=74):
    """Capa RGBA con eyebrow (mayúsculas espaciadas, ocre), título serif y subtítulo."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fe = fuente(OU, 26, 600); ft = fuente(FR, tam, 400); fs = fuente(OU, 32, 400)
    lineas = []
    pal = titulo.split(); cur = ''
    for p in pal:
        prueba = (cur + ' ' + p).strip()
        if d.textlength(prueba, font=ft) > ancho and cur:
            lineas.append(cur); cur = p
        else:
            cur = prueba
    lineas.append(cur)
    alto = (40 if eyebrow else 0) + len(lineas) * int(tam * 1.08) + (58 if sub else 0)
    x = 120
    y = H - 150 - alto if pos == 'abajo' else (H - alto) // 2 if pos == 'centro' else 120
    if eyebrow:
        e = eyebrow.upper()
        xx = x
        for ch in e:
            d.text((xx, y), ch, font=fe, fill=OCRE + (255,))
            xx += d.textlength(ch, font=fe) + 4.5
        y += 48
    for l in lineas:
        d.text((x, y), l, font=ft, fill=(255, 255, 255, 255))
        y += int(tam * 1.08)
    if sub:
        d.text((x, y + 14), sub, font=fs, fill=(255, 255, 255, 225))
    # sombra: copia oscura y desenfocada debajo del texto, para que se lea sobre fotos claras
    a = im.split()[3]
    sombra = Image.new('RGBA', im.size, (8, 14, 10, 0)); sombra.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55)))
    sombra.alpha_composite(im)
    return np.asarray(sombra).astype(np.float32)


def componer(base, capa, a, dy=0):
    if a <= 0.001:
        return base
    c = capa
    if dy:
        c = np.roll(capa, int(dy), axis=0)
    al = c[..., 3:4] / 255.0 * a
    return base * (1 - al) + c[..., :3] * al


def degradado(base, fuerza=0.75, desde=0.42):
    """Oscurece la parte de abajo para que el texto se lea."""
    if not hasattr(degradado, 'g'):
        yy = np.linspace(0, 1, H)[:, None, None]
        degradado.g = np.clip((yy - desde) / (1 - desde), 0, 1) ** 1.3
    return base * (1 - degradado.g * fuerza)


def vineta(base, k=0.32):
    if not hasattr(vineta, 'v'):
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        vineta.v = (1 - np.clip((r - 0.65) / 0.75, 0, 1) ** 1.8 * k)[..., None].astype(np.float32)
    return base * vineta.v


def texto_anim(base, capa, t, dur, entra=0.5, sale=0.45, retraso=0.35):
    a_in = ease_out((t - retraso) / entra)
    a_out = 1 - ease((t - (dur - sale - 0.1)) / sale)
    a = a_in * a_out
    return componer(base, capa, a, dy=(1 - a_in) * 24)


def chip(texto, fondo, color, tam=24):
    f = fuente(OU, tam, 600)
    tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(texto, font=f))
    im = Image.new('RGBA', (tw + 36, tam + 22), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=fondo)
    d.text((18, 9), texto, font=f, fill=color)
    return np.asarray(im).astype(np.float32)


def pegar(base, rgba, x, y, a=1.0):
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return base
    sub = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255.0 * a
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al
    return base


# ---------------------------------------------------------------- escenas
class Escena:
    def __init__(self, dur):
        self.dur = dur

    def cuadro(self, t):
        raise NotImplementedError


class Video3D(Escena):
    def __init__(self, ruta, dur, eyebrow=None, titulo=None, sub=None, pos='abajo', tam=74, retraso=0.8, gradiente=0.7):
        super().__init__(dur); self.clip = Clip(ruta); self.capa = capa_texto(eyebrow, titulo, sub, pos, tam=tam) if titulo else None
        self.retraso = retraso; self.g = gradiente

    def cuadro(self, t):
        f = self.clip.cuadro(t * self.clip.n / FPS / self.dur)
        f = vineta(f)
        if self.capa is not None:
            f = degradado(f, self.g)
            f = texto_anim(f, self.capa, t, self.dur, retraso=self.retraso)
        return f


class Foto(Escena):
    def __init__(self, ruta, dur, eyebrow=None, titulo=None, sub=None, z=(1.0, 1.09), p=(0.5, 0.5), q=(0.5, 0.5), tam=74, etiqueta=None):
        super().__init__(dur); self.src = cargar(ruta); self.z, self.p, self.q = z, p, q
        self.capa = capa_texto(eyebrow, titulo, sub, tam=tam) if titulo else None
        self.chip = chip(etiqueta, (14, 22, 18, 200), (255, 255, 255, 255)) if etiqueta else None

    def cuadro(self, t):
        f = kenburns(self.src, t / self.dur, self.z[0], self.z[1], self.p, self.q)
        f = vineta(f)
        if self.capa is not None:
            f = degradado(f, 0.72)
            f = texto_anim(f, self.capa, t, self.dur)
        if self.chip is not None:
            f = pegar(f, self.chip, 120, 110, min(1, t / 0.5))
        return f


class AntesDespues(Escena):
    """La foto de hoy y, con una cortina que barre de izquierda a derecha, la propuesta sobre la misma foto."""
    def __init__(self, antes, despues, dur, titulo, sub=None):
        super().__init__(dur)
        self.a = cargar(antes); self.b = cargar(despues)
        self.capa = capa_texto('Hoy · así quedará', titulo, sub, tam=64)
        self.hoy = chip('HOY', (14, 22, 18, 210), (255, 255, 255, 255), 22)
        self.asi = chip('ASÍ QUEDARÁ', OCRE + (255,), TINTA + (255,), 22)

    def cuadro(self, t):
        u = t / self.dur
        fa = kenburns(self.a, u, 1.02, 1.08); fb = kenburns(self.b, u, 1.02, 1.08)
        w0, w1 = 0.20 * self.dur, 0.58 * self.dur
        k = ease((t - w0) / (w1 - w0))
        xb = int((1 - k) * W)          # borde que barre de derecha a izquierda
        f = fa.copy()
        if xb < W:
            m = np.clip((np.arange(W) - xb) / 18.0, 0, 1)[None, :, None]
            f = fa * (1 - m) + fb * m
        if 0 < xb < W:
            f[:, max(0, xb - 2):xb + 2] = 255
        f = vineta(f); f = degradado(f, 0.7, 0.5)
        f = texto_anim(f, self.capa, t, self.dur, retraso=0.25)
        f = pegar(f, self.hoy, 120, 110, (1 - k) * min(1, t / 0.4))
        f = pegar(f, self.asi, W - 120 - self.asi.shape[1], 110, k)
        return f


class Datos(Escena):
    def __init__(self, fondo, dur):
        super().__init__(dur)
        im = Image.open(fondo).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
        a = np.asarray(im).astype(np.float32) * 0.32 + np.array(TINTA, np.float32) * 0.55
        self.fondo = a
        self.items = [('2.500', 'm² de terreno cercado'), ('2', 'edificios de dos plantas'), ('26', 'camas en el programa'), ('4', 'cuartos privados para estadías')]
        self.capas = []
        fn = fuente(FR, 120, 380); fl = fuente(OU, 30, 400)
        for i, (n, l) in enumerate(self.items):
            im = Image.new('RGBA', (440, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.line((0, 0, 380, 0), fill=OCRE + (255,), width=3)
            d.text((0, 30), n, font=fn, fill=(255, 255, 255, 255))
            d.text((2, 190), l, font=fl, fill=(255, 255, 255, 200))
            self.capas.append(np.asarray(im).astype(np.float32))
        self.tit = capa_texto('La propiedad', 'Una residencia de retiro lista para adecuar y operar', None, pos='arriba', ancho=1500, tam=64)

    def cuadro(self, t):
        z = 1 + 0.04 * t / self.dur
        f = cv2.resize(self.fondo, None, fx=z, fy=z)[int((H * z - H) / 2):int((H * z - H) / 2) + H, int((W * z - W) / 2):int((W * z - W) / 2) + W].copy()
        f = texto_anim(f, self.tit, t, self.dur, retraso=0.1)
        for i, c in enumerate(self.capas):
            a = ease_out((t - 0.5 - i * 0.28) / 0.6) * (1 - ease((t - (self.dur - 0.55)) / 0.45))
            f = pegar(f, np.roll(c, int((1 - a) * 30), axis=0) if a < 1 else c, 120 + i * 430, 520, a)
        return f


class Web(Escena):
    """Capturas del sitio dentro de una ventana de navegador sobre fondo verde oscuro."""
    def __init__(self, capturas, dur, titulo, sub):
        super().__init__(dur)
        self.ventanas = []
        for c in capturas:
            im = Image.open(c).convert('RGB')
            ww = 1160; hh = int(ww * 900 / 1440)
            im = im.crop((0, 0, im.width, int(im.width * 900 / 1440))).resize((ww, hh), Image.LANCZOS)
            marco = Image.new('RGBA', (ww + 2, hh + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(marco)
            d.rounded_rectangle((0, 0, ww + 1, hh + 45), radius=16, fill=(245, 243, 238, 255))
            for k, col in enumerate([(232, 106, 94), (240, 190, 80), (110, 190, 100)]):
                d.ellipse((18 + k * 22, 16, 30 + k * 22, 28), fill=col + (255,))
            d.rounded_rectangle((ww // 2 - 220, 10, ww // 2 + 220, 34), radius=12, fill=(255, 255, 255, 255))
            fu = fuente(OU, 17, 500); tx = 'realstatepanama.com'
            d.text((ww // 2 - d.textlength(tx, font=fu) / 2, 13), tx, font=fu, fill=(90, 100, 95, 255))
            marco.paste(im, (1, 45))
            m = Image.new('L', marco.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ww + 1, hh + 45), radius=16, fill=255)
            marco.putalpha(m)
            self.ventanas.append(np.asarray(marco).astype(np.float32))
        yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
        g = 0.55 + 0.45 * np.exp(-((xx - 0.7) ** 2 + (yy - 0.3) ** 2) * 3)
        self.fondo = (np.array([18, 44, 33], np.float32) * g[..., None]).astype(np.float32)
        self.capa = capa_texto('En línea', titulo, sub, pos='abajo', ancho=470, tam=56)

    def cuadro(self, t):
        f = self.fondo.copy()
        n = len(self.ventanas); seg = self.dur / n
        for i, v in enumerate(self.ventanas):
            lt = t - i * seg
            a = ease_out(lt / 0.7) * (1 if i == n - 1 else 1 - ease((lt - seg + 0.3) / 0.5))
            if a <= 0:
                continue
            x = W - v.shape[1] - 80 + int((1 - a) * 60) - int(lt * 5)
            y = (H - v.shape[0]) // 2 - 10
            sombra = np.zeros_like(v); sombra[..., 3] = v[..., 3] * 0.45
            f = pegar(f, sombra, x + 18, y + 30, a * 0.6)
            f = pegar(f, v, x, y, a)
        # el texto a la izquierda, debajo
        f = texto_anim(f, self.capa, t, self.dur, retraso=0.3)
        return f


class Cierre(Escena):
    def __init__(self, ruta_clip, dur):
        super().__init__(dur); self.clip = Clip(ruta_clip)
        self.capa = capa_texto('En venta · David, Chiriquí, Panamá', 'Solicite el expediente para inversionistas', None, pos='centro', ancho=1300, tam=78)
        im = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f1 = fuente(OU, 44, 600); f2 = fuente(OU, 30, 400)
        d.text((120, 20), 'realstatepanama.com', font=f1, fill=OCRE + (255,))
        d.text((120, 92), 'WhatsApp +507 6317-6183', font=f2, fill=(255, 255, 255, 225))
        self.datos = np.asarray(im).astype(np.float32)

    def cuadro(self, t):
        f = self.clip.cuadro(t * self.clip.n / FPS / self.dur)
        oscuro = 0.25 + 0.4 * ease((t - 0.5) / 1.5)
        f = f * (1 - oscuro) + np.array(TINTA, np.float32) * oscuro
        f = vineta(f, 0.4)
        f = texto_anim(f, self.capa, t, self.dur + 5, retraso=0.9)
        a = ease_out((t - 1.8) / 0.8)
        f = pegar(f, self.datos, 0, H // 2 + 130, a)
        # fundido a negro final
        fb = ease((t - (self.dur - 1.0)) / 1.0)
        return f * (1 - fb)


# ---------------------------------------------------------------- guion
F = PUB
C = f'{V}/clips'
A = f'{V}/assets'
GUION = [
    Video3D(f'{C}/tm_llegada.mp4', 10.0, 'David, Chiriquí · Panamá', 'Residencia Altos de San Cristóbal', 'Una propiedad lista para convertirse en residencia de retiro', retraso=1.0, tam=88),
    Foto(f'{F}/fotos-reales/fachada-frontal.jpg', 3.4, None, None, z=(1.0, 1.1), p=(0.45, 0.55), q=(0.55, 0.5), etiqueta='LA PROPIEDAD HOY'),
    Foto(f'{F}/fotos-reales/porche-arcos.jpg', 3.2, None, None, z=(1.08, 1.0), p=(0.5, 0.5), q=(0.45, 0.5), etiqueta='CASA AMARILLA'),
    Foto(f'{F}/fotos-reales/edificio-gris.jpg', 3.6, 'Hoy', 'Dos edificios en un terreno cercado, con portones eléctricos', z=(1.0, 1.08), p=(0.55, 0.5), q=(0.48, 0.48), tam=64, etiqueta='EDIFICIO GRIS'),
    Datos(f'{F}/fotos-despues/comedor.jpg', 5.2),
    AntesDespues(f'{F}/fotos-antes/hospitalizacion.jpg', f'{F}/fotos-despues/hospitalizacion.jpg', 4.6, 'Personas encamadas', 'El antiguo salón de conferencias, con estación de enfermería'),
    AntesDespues(f'{F}/fotos-antes/salon-2.jpg', f'{F}/fotos-despues/salon-2.jpg', 4.4, 'Salón amarillo', 'Para personas con movilidad reducida, con baño nuevo'),
    AntesDespues(f'{F}/fotos-antes/recepcion.jpg', f'{F}/fotos-despues/recepcion.jpg', 4.4, 'Recepción 24 horas', 'Casa amarilla, planta baja'),
    Foto(f'{F}/fotos-despues/refrigerios.jpg', 4.0, 'Así quedará', 'Área recreativa y de coffee break', 'La galería en L con verjas del edificio gris', z=(1.0, 1.08), p=(0.5, 0.5), q=(0.56, 0.5), tam=64),
    AntesDespues(f'{F}/fotos-antes/terapia.jpg', f'{F}/fotos-despues/terapia.jpg', 4.6, 'Terapia con familiares', 'Sala de estar privada para reunirse con el especialista'),
    AntesDespues(f'{F}/fotos-antes/comedor.jpg', f'{F}/fotos-despues/comedor.jpg', 4.4, 'Comedor y TV', 'Casa amarilla'),
    AntesDespues(f'{F}/fotos-antes/cocina.jpg', f'{F}/fotos-despues/cocina.jpg', 4.2, 'Cocineta', 'Edificio gris, junto al área de coffee break'),
    AntesDespues(f'{F}/fotos-antes/bano-accesible.jpg', f'{F}/fotos-despues/bano-accesible.jpg', 4.2, 'Baño accesible', 'Para huéspedes o usuarios, con regadera nueva'),
    AntesDespues(f'{F}/fotos-antes/terraza.jpg', f'{F}/fotos-despues/terraza.jpg', 4.4, 'Terraza al aire libre', 'Para personas que deambulan o caminan'),
    AntesDespues(f'{F}/fotos-antes/terapia-acuatica.jpg', f'{F}/fotos-despues/terapia-acuatica.jpg', 4.4, 'Tina de hidroterapia', 'En el jardín, con agua tibia en movimiento'),
    AntesDespues(f'{F}/fotos-antes/cuarto-vip.jpg', f'{F}/fotos-despues/cuarto-vip.jpg', 4.4, 'Cuartos privados', 'Cuatro en la casa amarilla, también para estadías temporales'),
    Video3D(f'{C}/tm_jardin.mp4', 11.0, 'Jardín interno', 'Gazebo, huerto y caminos con rampas entre los dos edificios', None, tam=62, retraso=0.8),
    Web([f'{A}/web-recorrido.jpg', f'{A}/web-blog.jpg'], 6.4, 'Recorrido 3D, vistas 360° y planos', 'Blog para inversionistas en 7 idiomas'),
    Cierre(f'{C}/tm_final.mp4', 9.5),
]
XF = 0.6   # fundido entre escenas


def linea_tiempo():
    t, out = 0.0, []
    for i, e in enumerate(GUION):
        out.append((t, e))
        t += e.dur - (XF if i < len(GUION) - 1 else 0)
    return out, t


def cuadro_en(T, lt):
    act = [(t0, e) for (t0, e) in lt if t0 <= T < t0 + e.dur]
    if not act:
        return np.zeros((H, W, 3), np.float32)
    if len(act) == 1:
        t0, e = act[0]; return e.cuadro(T - t0)
    (ta, ea), (tb, eb) = act[-2], act[-1]
    k = ease((T - tb) / XF)
    return ea.cuadro(T - ta) * (1 - k) + eb.cuadro(T - tb) * k


def main():
    args = sys.argv[1:]
    lt, total = linea_tiempo()
    print(f'duración {total:.1f} s, {len(GUION)} escenas', flush=True)
    if '--cuadros' in args:
        for s in args[args.index('--cuadros') + 1].split(','):
            T = float(s)
            Image.fromarray(np.clip(cuadro_en(T, lt), 0, 255).astype(np.uint8)).save(f'{V}/revision_{T:05.1f}.jpg', quality=88)
        return
    out = args[0] if args and not args[0].startswith('--') else f'{V}/video_sin_audio.mp4'
    tmp = out.replace('.mp4', '.tmp.mp4')
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    n = int(total * FPS)
    for i in range(n):
        f = cuadro_en(i / FPS, lt)
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        if i % 150 == 0:
            print(f'{i}/{n}', flush=True)
    ff.stdin.close(); r = ff.wait()
    if r == 0:
        os.replace(tmp, out)
    print('listo', out, r)


if __name__ == '__main__':
    main()
