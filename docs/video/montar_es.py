"""Build the Spanish promotional video for Residencia Altos de San Cristóbal (1920x1080, 30 fps).
Draws every frame in Python and pipes raw RGB frames plus the mixed 48 kHz stereo audio master
into ffmpeg (H.264 crf 16 + AAC 192k +faststart).
Usage: python docs/video/montar_es.py [output.mp4] [--revision-only]
"""
import os
import sys
import wave
import subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile

W, H, FPS = 1920, 1080, 30
SR = 48000
XF = 0.6

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PUB = os.path.join(ROOT, 'web', 'public')
WORK_EN = os.path.join(ROOT, 'build', 'video_en_work')
WORK = os.path.join(ROOT, 'build', 'video_es_work')
UNREAL_SHOTS_DIR = os.path.join(ROOT, 'build', 'unreal', 'VideoShots')
UNREAL_VISTAS_DIR = os.path.join(ROOT, 'build', 'unreal', 'Vistas')
SHOT0_PATH = os.path.join(WORK_EN, 'Shot0_HeroFlyover_3D.mp4')
VO_DIR = os.path.join(WORK, 'vo')
REV_DIR = os.path.join(WORK, 'revision')
OUT_DIR = os.path.join(ROOT, 'build', 'video')

FR = os.path.join(WORK_EN, 'fonts', 'fraunces.ttf')
OU = os.path.join(WORK_EN, 'fonts', 'outfit.ttf')
MUSICA_WAV = os.path.join(WORK_EN, 'musica_48k.wav')
AUDIO_MASTER_WAV = os.path.join(WORK, 'audio_master_48k.wav')
DEFAULT_OUT = os.path.join(OUT_DIR, 'residencia-altos-espanol.mp4')

OCRE = (214, 169, 74)
TINTA = (14, 26, 20)


def fuente(ruta, tam, peso=None, opsz=None):
    """Load a variable font and configure axes by name so weights never fall back to 100 or 900."""
    f = ImageFont.truetype(ruta, tam)
    axes = f.get_variation_axes()
    is_fraunces = os.path.basename(ruta).lower().startswith('fraunces')
    vals = []
    for ax in axes:
        name = ax['name'].decode('utf-8', 'ignore').lower()
        lo, hi, default = ax['minimum'], ax['maximum'], ax['default']
        if 'optical' in name:
            v = opsz if opsz is not None else min(hi, max(lo, tam))
        elif 'weight' in name:
            v = peso if peso is not None else (420 if is_fraunces else 400)
        elif 'soft' in name or 'wonk' in name:
            v = lo
        else:
            v = default
        vals.append(int(round(min(hi, max(lo, v)))))
    if vals:
        f.set_variation_by_axes(vals)
    return f


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


# ---------------------------------------------------------------- images & video clips
_cache = {}


def cargar(ruta, ancho_min=W, alto_min=H):
    """Load image as float32 RGB scaled to cover (ancho_min, alto_min) with 16% zoom headroom."""
    k = (ruta, ancho_min, alto_min)
    if k not in _cache:
        im = Image.open(ruta).convert('RGB')
        s = max(ancho_min * 1.16 / im.width, alto_min * 1.16 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        if s > 1.05:
            im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=45, threshold=2))
        _cache[k] = np.asarray(im).astype(np.float32)
    return _cache[k]


def kenburns(src, t, z0=1.0, z1=1.08, px=(0.5, 0.5), qx=(0.5, 0.5), w=W, h=H):
    """Smooth zoom from z0 to z1 with pan from px to qx (relative centers)."""
    sh, sw = src.shape[:2]
    e = ease(t)
    z = z0 + (z1 - z0) * e
    cw, ch = sw / 1.16 / z, sh / 1.16 / z
    if cw / ch > w / h:
        cw = ch * w / h
    else:
        ch = cw * h / w
    cx = (px[0] + (qx[0] - px[0]) * e) * sw
    cy = (px[1] + (qx[1] - px[1]) * e) * sh
    cx = min(max(cx, cw / 2), sw - cw / 2)
    cy = min(max(cy, ch / 2), sh - ch / 2)
    s = w / cw
    m = np.float32([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]])
    return cv2.warpAffine(src, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def wav_dur(ruta):
    with wave.open(ruta, 'rb') as w:
        return w.getnframes() / float(w.getframerate())


class Clip:
    def __init__(self, ruta):
        self.ruta = ruta
        self.cap = cv2.VideoCapture(ruta)
        if not self.cap.isOpened():
            raise FileNotFoundError(f'No se pudo abrir el clip de video: {ruta}')
        self.n = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if self.n <= 0:
            raise ValueError(f'El clip de video tiene 0 cuadros: {ruta}')
        self.i = -1
        self._frames = {}

    def _leer_idx(self, k):
        k = min(self.n - 1, max(0, int(k)))
        if k in self._frames:
            return self._frames[k].astype(np.float32)
        if self.i < 0 or k < self.i:
            # Al reproducir en reversa (Cierre3D), decodifica bloques de 36 cuadros secuencialmente
            start_k = max(0, k - 35) if k < self.i else k
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, start_k)
            self.i = start_k - 1
        while self.i < k:
            ok, f = self.cap.read()
            if not ok:
                break
            self.i += 1
            rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            if rgb.shape[1] != W or rgb.shape[0] != H:
                rgb = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_AREA)
            self._frames[self.i] = rgb
            while len(self._frames) > 40:
                furthest = max(self._frames.keys(), key=lambda idx: abs(idx - k))
                del self._frames[furthest]
        if k in self._frames:
            return self._frames[k].astype(np.float32)
        last_k = max(self._frames.keys())
        return self._frames[last_k].astype(np.float32)

    def cuadro_prog(self, u):
        """Return exact sharp RGB float32 frame at normalized progress u in [0, 1]."""
        u = min(1.0, max(0.0, float(u)))
        k = int(round(u * (self.n - 1)))
        return self._leer_idx(k)

    def cuadro(self, t):
        return self.cuadro_prog(t * FPS / max(1, self.n - 1))


def grade_3d(f):
    """Subtle filmic color grade for Unreal 5.8 Lumen shots (gentle contrast & warm highlight lift)."""
    x = f / 255.0
    x = np.clip((x - 0.5) * 1.05 + 0.5 + 0.008, 0.0, 1.0)
    x[..., 0] = np.clip(x[..., 0] * 1.012, 0.0, 1.0)
    x[..., 2] = np.clip(x[..., 2] * 0.990, 0.0, 1.0)
    return x * 255.0


# ---------------------------------------------------------------- typography & compositing
def wrap_text(draw, text, font, max_width):
    lines, cur = [], ''
    for word in text.split():
        trial = (cur + ' ' + word).strip()
        if draw.textlength(trial, font=font) > max_width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def capa_texto(eyebrow, titulo, sub=None, pos='abajo', ancho=1200, tam=74):
    """RGBA overlay with tracked uppercase ochre eyebrow, Fraunces serif title, and Outfit subtitle."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fe = fuente(OU, 26, 600)
    ft = fuente(FR, tam, 420)
    fs = fuente(OU, 32, 400)
    lineas = wrap_text(d, titulo, ft, ancho) if titulo else []
    alto = (44 if eyebrow else 0) + len(lineas) * int(tam * 1.08) + (54 if sub else 0)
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
        d.text((x, y + 14), sub, font=fs, fill=(255, 255, 255, 230))
    a = im.split()[3]
    sombra = Image.new('RGBA', im.size, (8, 14, 10, 0))
    sombra.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.58)))
    sombra.alpha_composite(im)
    return np.asarray(sombra).astype(np.float32)


def componer(base, capa, a, dy=0):
    if a <= 0.001:
        return base
    c = np.roll(capa, int(dy), axis=0) if dy else capa
    al = c[..., 3:4] / 255.0 * a
    return base * (1 - al) + c[..., :3] * al


def degradado(base, fuerza=0.75, desde=0.42):
    if not hasattr(degradado, '_cache'):
        degradado._cache = {}
    key = round(desde, 3)
    if key not in degradado._cache:
        yy = np.linspace(0, 1, H)[:, None, None]
        degradado._cache[key] = (np.clip((yy - desde) / (1 - desde), 0, 1) ** 1.3).astype(np.float32)
    return base * (1 - degradado._cache[key] * fuerza)


def vineta(base, k=0.32):
    if not hasattr(vineta, '_cache'):
        vineta._cache = {}
    key = round(k, 3)
    if key not in vineta._cache:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        vineta._cache[key] = (1 - np.clip((r - 0.65) / 0.75, 0, 1) ** 1.8 * k)[..., None].astype(np.float32)
    return base * vineta._cache[key]


def texto_anim(base, capa, t, dur, entra=0.45, sale=0.4, retraso=0.3):
    a_in = ease_out((t - retraso) / entra)
    a_out = 1 - ease((t - (dur - sale - 0.1)) / sale)
    a = a_in * a_out
    return componer(base, capa, a, dy=(1 - a_in) * 24)


def chip(texto, fondo, color, tam=24):
    f = fuente(OU, tam, 600)
    tw = int(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(texto, font=f))
    im = Image.new('RGBA', (tw + 38, tam + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=fondo)
    d.text((19, 10), texto, font=f, fill=color)
    return np.asarray(im).astype(np.float32)


def pegar(base, rgba, x, y, a=1.0):
    if a <= 0.001:
        return base
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return base
    sub = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255.0 * a
    base[y0:y1, x0:x1] = base[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al
    return base


# ---------------------------------------------------------------- scenes
class Escena:
    def __init__(self, dur, label=''):
        self.dur = dur
        self.label = label

    def cuadro(self, t):
        raise NotImplementedError


class Video3D(Escena):
    def __init__(self, ruta, dur, eyebrow=None, titulo=None, sub=None, pos='abajo', tam=74,
                 etiqueta=None, retraso=0.65, gradiente=0.70, ancho=1240, u0=0.0, u1=1.0, label=''):
        super().__init__(dur, label)
        self.clip = Clip(ruta)
        self.capa = capa_texto(eyebrow, titulo, sub, pos, ancho=ancho, tam=tam) if (titulo or eyebrow or sub) else None
        self.chip = chip(etiqueta, (14, 22, 18, 210), (255, 255, 255, 255)) if etiqueta else None
        self.retraso = retraso
        self.g = gradiente
        self.u0, self.u1 = u0, u1

    def cuadro(self, t):
        u = self.u0 + (self.u1 - self.u0) * min(1.0, max(0.0, t / self.dur))
        f = grade_3d(self.clip.cuadro_prog(u))
        f = vineta(f, 0.28)
        if self.capa is not None:
            f = degradado(f, self.g, 0.44)
            f = texto_anim(f, self.capa, t, self.dur, retraso=self.retraso)
        if self.chip is not None:
            a_chip = min(1.0, t / 0.45) * (1.0 - ease((t - (self.dur - 0.5)) / 0.4))
            f = pegar(f, self.chip, 120, 110, max(0.0, a_chip))
        return f


class Foto(Escena):
    def __init__(self, ruta, dur, eyebrow=None, titulo=None, sub=None, z=(1.0, 1.09), p=(0.5, 0.5), q=(0.5, 0.5), tam=74, etiqueta=None, ancho=1240, retraso=0.28, gradiente=0.72, label=''):
        super().__init__(dur, label)
        self.src = cargar(ruta)
        self.z, self.p, self.q = z, p, q
        self.capa = capa_texto(eyebrow, titulo, sub, ancho=ancho, tam=tam) if (titulo or eyebrow or sub) else None
        self.chip = chip(etiqueta, (14, 22, 18, 210), (255, 255, 255, 255)) if etiqueta else None
        self.retraso = retraso
        self.gradiente = gradiente

    def cuadro(self, t):
        f = kenburns(self.src, t / self.dur, self.z[0], self.z[1], self.p, self.q)
        f = vineta(f)
        if self.capa is not None:
            f = degradado(f, self.gradiente)
            f = texto_anim(f, self.capa, t, self.dur, retraso=self.retraso)
        if self.chip is not None:
            f = pegar(f, self.chip, 120, 110, min(1.0, t / 0.45))
        return f


class AntesDespues(Escena):
    """Today photo wiped into the after-renovation visualization."""
    def __init__(self, antes, despues, dur, titulo, sub=None, label=''):
        super().__init__(dur, label)
        self.a = cargar(antes)
        self.b = cargar(despues)
        self.capa = capa_texto('Hoy · después de adecuar', titulo, sub, ancho=1260, tam=62)
        self.hoy = chip('HOY', (14, 22, 18, 215), (255, 255, 255, 255), 22)
        self.asi = chip('DESPUÉS DE ADECUAR', OCRE + (255,), TINTA + (255,), 22)

    def cuadro(self, t):
        u = t / self.dur
        fa = kenburns(self.a, u, 1.02, 1.08)
        fb = kenburns(self.b, u, 1.02, 1.08)
        w0, w1 = 0.22 * self.dur, 0.60 * self.dur
        k = ease((t - w0) / (w1 - w0))
        xb = int((1 - k) * W)
        f = fa.copy()
        if xb < W:
            m = np.clip((np.arange(W) - xb) / 18.0, 0, 1)[None, :, None].astype(np.float32)
            f = fa * (1 - m) + fb * m
        if 0 < xb < W:
            f[:, max(0, xb - 2):xb + 2] = 255.0
        f = vineta(f)
        f = degradado(f, 0.72, 0.5)
        f = texto_anim(f, self.capa, t, self.dur, retraso=0.22)
        f = pegar(f, self.hoy, 120, 110, (1 - k) * min(1.0, t / 0.35))
        f = pegar(f, self.asi, W - 120 - self.asi.shape[1], 110, k)
        return f


class Datos(Escena):
    def __init__(self, fondo, dur, label='Datos clave de inversión'):
        super().__init__(dur, label)
        im = Image.open(fondo).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
        self.fondo = np.asarray(im).astype(np.float32) * 0.28 + np.array(TINTA, np.float32) * 0.72
        self.items = [
            ('2,500', 'm² de terreno cercado'),
            ('2', 'edificios de dos plantas'),
            ('26', 'camas en el programa'),
            ('4', 'cuartos privados para estadías'),
        ]
        self.capas = []
        fn = fuente(FR, 120, 400)
        fl = fuente(OU, 28, 400)
        for n, l in self.items:
            card = Image.new('RGBA', (440, 260), (0, 0, 0, 0))
            d = ImageDraw.Draw(card)
            d.line((0, 0, 380, 0), fill=OCRE + (255,), width=3)
            d.text((0, 30), n, font=fn, fill=(255, 255, 255, 255))
            d.text((2, 190), l, font=fl, fill=(255, 255, 255, 215))
            self.capas.append(np.asarray(card).astype(np.float32))
        self.tit = capa_texto('La Propiedad', 'Una residencia de retiro lista para adecuar y operar', None, pos='arriba', ancho=1500, tam=62)

    def cuadro(self, t):
        z = 1 + 0.04 * t / self.dur
        scaled = cv2.resize(self.fondo, None, fx=z, fy=z)
        y0 = int((scaled.shape[0] - H) / 2)
        x0 = int((scaled.shape[1] - W) / 2)
        f = scaled[y0:y0 + H, x0:x0 + W].copy()
        f = texto_anim(f, self.tit, t, self.dur, retraso=0.1)
        for i, c in enumerate(self.capas):
            a = ease_out((t - 0.45 - i * 0.26) / 0.55) * (1 - ease((t - (self.dur - 0.55)) / 0.45))
            f = pegar(f, np.roll(c, int((1 - a) * 30), axis=0) if a < 1 else c, 120 + i * 430, 520, a)
        return f


class Cierre3D(Escena):
    def __init__(self, ruta_video, dur, u0=1.0, u1=0.05, label='Solicita el expediente para inversionistas'):
        super().__init__(dur, label)
        self.clip = Clip(ruta_video)
        self.u0, self.u1 = u0, u1
        self.capa = capa_texto('EN VENTA · DAVID, CHIRIQUÍ, PANAMÁ', 'Solicita el expediente para inversionistas', None, pos='centro', ancho=1360, tam=72)
        im = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f1 = fuente(OU, 44, 600)
        f2 = fuente(OU, 30, 400)
        d.text((120, 20), 'realstatepanama.com', font=f1, fill=OCRE + (255,))
        d.text((120, 92), 'WhatsApp +507 6317-6183', font=f2, fill=(255, 255, 255, 230))
        self.datos = np.asarray(im).astype(np.float32)

    def cuadro(self, t):
        t_clip = (self.clip.n - 1) / FPS
        if t <= t_clip:
            u = self.u0 + (self.u1 - self.u0) * (t / max(0.01, t_clip))
            f = grade_3d(self.clip.cuadro_prog(u))
        else:
            f = grade_3d(self.clip.cuadro_prog(self.u1))
            drift = ease((t - t_clip) / max(0.5, self.dur - t_clip))
            z = 1.0 + 0.025 * drift
            nw, nh = int(round(W * z)), int(round(H * z))
            scaled = cv2.resize(f, (nw, nh), interpolation=cv2.INTER_LINEAR)
            x0, y0 = (nw - W) // 2, (nh - H) // 2
            f = scaled[y0:y0 + H, x0:x0 + W]
        oscuro = 0.34 + 0.40 * ease((t - 0.45) / 1.4)
        f = f * (1 - oscuro) + np.array(TINTA, np.float32) * oscuro
        f = vineta(f, 0.45)
        f = texto_anim(f, self.capa, t, self.dur + 5, retraso=0.7)
        a = ease_out((t - 1.5) / 0.8)
        f = pegar(f, self.datos, 0, H // 2 + 120, a)
        fb = ease((t - (self.dur - 1.0)) / 1.0)
        return f * (1 - fb)


# ---------------------------------------------------------------- script / timeline
def construir_guion():
    shots = UNREAL_SHOTS_DIR
    vistas = UNREAL_VISTAS_DIR
    antes = os.path.join(PUB, 'fotos-antes')
    desp = os.path.join(PUB, 'fotos-despues')

    dur_vo03 = wav_dur(os.path.join(VO_DIR, 'vo_03_stats.wav'))
    dur_vo04 = wav_dur(os.path.join(VO_DIR, 'vo_04_interiors.wav'))
    dur_vo06 = wav_dur(os.path.join(VO_DIR, 'vo_06_cta.wav'))

    dur_datos = round(dur_vo03 + 1.2, 2)
    dur_int = round((dur_vo04 + 0.85) / 6.0 + XF, 2)
    dur_cierre = round(dur_vo06 + 1.8, 2)

    return [
        # 0: Acto 1a — Vuelo 3D Hero Unreal 5.8 (Shot0, 6.0s)
        Video3D(SHOT0_PATH, 6.0,
                'DAVID, CHIRIQUÍ · PANAMÁ',
                'Residencia Altos de San Cristóbal',
                'Propiedad de 2,500 m² lista para convertirse en residencia de retiro',
                tam=80, ancho=1240, retraso=0.55, gradiente=0.72,
                label='Acto 1: Vuelo 3D Hero Campus'),
        # 1: Acto 1b — Campus y Casa Amarilla (Shot1, 7.6s)
        Video3D(os.path.join(shots, 'Shot1_Campus_YellowHouse.mp4'), 7.6,
                None,
                'Casa amarilla, cochera en arco y estacionamiento lateral de grava',
                None,
                tam=48, etiqueta='VISTA DEL CAMPUS · VUELO 3D', ancho=1460, retraso=0.35,
                gradiente=0.68, label='Casa Amarilla y Estacionamiento Lateral'),
        # 2: Acto 1c — Render QHD Unreal 5.8 (ue_04_campus_golden.png, 4.0s para cubrir vo_01 de 15.1s sin estirar 3D)
        Foto(os.path.join(vistas, 'ue_04_campus_golden.png'), 4.0,
             None,
             'Dos edificios unidos por un jardín interior',
             None,
             z=(1.00, 1.07), p=(0.50, 0.50), q=(0.48, 0.50), tam=52,
             etiqueta='CONJUNTO COMPLETO · UNREAL 5.8', ancho=1360, retraso=0.25, gradiente=0.66,
             label='Campus Completo Dorado'),
        # 3: Acto 2a — Edificio Gris y Estacionamiento Accesible (Shot3, 7.8s)
        Video3D(os.path.join(shots, 'Shot3_GrayBuilding_Parking.mp4'), 7.8,
                None,
                'Acceso sin escalones, galería en L y estacionamientos accesibles',
                None,
                tam=48, etiqueta='EDIFICIO GRIS · ESTACIONAMIENTO ACCESIBLE', ancho=1500, retraso=0.35,
                gradiente=0.68, label='Acto 2: Recorrido 3D Edificio Gris'),
        # 4: Acto 2b — Render QHD Edificio Gris Jardín (ue_03_gray_garden.png, 5.4s)
        Foto(os.path.join(vistas, 'ue_03_gray_garden.png'), 5.4,
             None,
             'Fachada al jardín sin escalones y terraza superior',
             None,
             z=(1.00, 1.07), p=(0.50, 0.52), q=(0.52, 0.48), tam=52,
             etiqueta='EDIFICIO GRIS · ACCESO AL JARDÍN', ancho=1360, retraso=0.25, gradiente=0.66,
             label='Edificio Gris Fachada Jardín'),
        # 5: Acto 3 — Datos Clave de Inversión sobre render QHD dorado Unreal 5.8
        Datos(os.path.join(vistas, 'ue_04_campus_golden.png'), dur_datos,
              label='Acto 3: Datos clave de inversión'),
        # 6-11: Acto 4 — 6 escenas Antes -> Después sincronizadas con vo_04_interiors
        AntesDespues(os.path.join(antes, 'hospitalizacion.jpg'), os.path.join(desp, 'hospitalizacion.jpg'), dur_int,
                     'Personas encamadas', 'Antiguo salón de conferencias con estación de enfermería',
                     label='Acto 4: Hoy y después de adecuar'),
        AntesDespues(os.path.join(antes, 'recepcion.jpg'), os.path.join(desp, 'recepcion.jpg'), dur_int,
                     'Recepción 24 horas', 'Casa amarilla, planta baja'),
        AntesDespues(os.path.join(antes, 'comedor.jpg'), os.path.join(desp, 'comedor.jpg'), dur_int,
                     'Comedor y sala de TV', 'Casa amarilla, junto a la cocina principal'),
        AntesDespues(os.path.join(antes, 'bano-accesible.jpg'), os.path.join(desp, 'bano-accesible.jpg'), dur_int,
                     'Baño accesible', 'Para huéspedes, con ducha a ras de suelo y barras de apoyo'),
        AntesDespues(os.path.join(antes, 'terraza.jpg'), os.path.join(desp, 'terraza.jpg'), dur_int,
                     'Terraza al aire libre', 'Planta alta del edificio gris'),
        AntesDespues(os.path.join(antes, 'cuarto-vip.jpg'), os.path.join(desp, 'cuarto-vip.jpg'), dur_int,
                     'Cuartos privados', 'Cuatro en la casa amarilla, para estadías cortas o permanentes'),
        # 12: Acto 5a — Recorrido 3D Jardín Interior, Rampas, Tina de Hidroterapia y Gazebo (Shot2, 7.9s)
        Video3D(os.path.join(shots, 'Shot2_Garden_Ramps_Gazebo_Spa.mp4'), 7.9,
                'JARDÍN INTERNO · RECORRIDO 3D',
                'Rampas accesibles, tina de hidroterapia y gazebo techado',
                'Huertos elevados y circulación sin escalones entre ambos edificios',
                tam=54, ancho=1360, retraso=0.50, gradiente=0.70,
                label='Acto 5: Recorrido 3D Jardín, Rampas, Spa y Gazebo'),
        # 13: Acto 5b — Alejamiento Aéreo QHD (ue_01_aerial_overview.png, 4.8s)
        Foto(os.path.join(vistas, 'ue_01_aerial_overview.png'), 4.8,
             'CAMPUS COMPLETO · UNREAL 5.8',
             'Conexión total entre ambos edificios y cerca amarilla central',
             None,
             z=(1.08, 1.00), p=(0.50, 0.50), q=(0.50, 0.50), tam=54,
             etiqueta='VISTA AÉREA', ancho=1360, retraso=0.25, gradiente=0.68,
             label='Vista Aérea Campus'),
        # 14: Acto 6 — Cierre 3D Exclusivo en Reversa y CTA (Shot0, sin repetir Shot1)
        Cierre3D(SHOT0_PATH, dur_cierre,
                 u0=1.0, u1=0.05,
                 label='Acto 6: Solicita el expediente para inversionistas'),
    ]


def linea_tiempo(guion):
    t, out = 0.0, []
    for i, e in enumerate(guion):
        out.append((t, e))
        t += e.dur - (XF if i < len(guion) - 1 else 0)
    return out, t


def cuadro_en(T, lt):
    act = [(t0, e) for (t0, e) in lt if t0 <= T < t0 + e.dur]
    if not act:
        return np.zeros((H, W, 3), np.float32)
    if len(act) == 1:
        t0, e = act[0]
        return e.cuadro(T - t0)
    (ta, ea), (tb, eb) = act[-2], act[-1]
    k = ease((T - tb) / XF)
    return ea.cuadro(T - ta) * (1 - k) + eb.cuadro(T - tb) * k


# ---------------------------------------------------------------- audio mixing (48 kHz stereo)
def _load_wav_float(path):
    sr, data = wavfile.read(path)
    if sr != SR:
        raise ValueError(f'{path} tiene frecuencia {sr}, se esperaba {SR}')
    if data.dtype == np.int16:
        arr = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        arr = data.astype(np.float32) / 2147483648.0
    else:
        arr = data.astype(np.float32)
    if arr.ndim == 1:
        arr = np.column_stack([arr, arr])
    elif arr.shape[1] == 1:
        arr = np.repeat(arr, 2, axis=1)
    return arr[:, :2]


def mezclar_audio(lt, total):
    n_samples = int(round(total * SR))
    raw_music = _load_wav_float(MUSICA_WAV)
    if len(raw_music) >= n_samples:
        music = raw_music[:n_samples].copy()
    else:
        xf_n = min(int(4.0 * SR), len(raw_music) // 4)
        extra = n_samples - len(raw_music)
        loop_start = int(5.0 * SR)
        tail = raw_music[-xf_n:]
        head = raw_music[loop_start:loop_start + xf_n]
        u = np.linspace(0.0, 1.0, xf_n, dtype=np.float32)[:, None]
        blend = tail * (1.0 - u) + head * u
        rest = raw_music[loop_start + xf_n:loop_start + xf_n + extra]
        music = np.vstack([raw_music[:-xf_n], blend, rest])[:n_samples].copy()

    # Smooth fade-in (0.5s) and fade-out (2.0s) on music bed
    fi = min(int(0.5 * SR), n_samples)
    fo = min(int(2.0 * SR), n_samples)
    music[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    music[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    acto_bounds = [
        ('Acto 1', lt[0][0], lt[3][0]),
        ('Acto 2', lt[3][0], lt[5][0]),
        ('Acto 3', lt[5][0], lt[6][0]),
        ('Acto 4', lt[6][0], lt[12][0]),
        ('Acto 5', lt[12][0], lt[14][0]),
        ('Acto 6', lt[14][0], total),
    ]
    vo_schedule = [
        ('vo_01_intro.wav', lt[0][0] + 0.30),
        ('vo_02_gray.wav', lt[3][0] + 0.15),
        ('vo_03_stats.wav', lt[5][0] + 0.25),
        ('vo_04_interiors.wav', lt[6][0] + 0.25),
        ('vo_05_garden.wav', lt[12][0] + 0.30),
        ('vo_06_cta.wav', lt[14][0] + 0.40),
    ]

    env = np.full(n_samples, 0.85, dtype=np.float32)
    vo_mix = np.zeros((n_samples, 2), dtype=np.float32)
    ramp_n = int(round(0.35 * SR))

    prev_end = 0.0
    print('VO vs ACTO ALIGNMENT:', flush=True)
    for (acto_name, a0, a1), (fname, start_t) in zip(acto_bounds, vo_schedule):
        vo = _load_wav_float(os.path.join(VO_DIR, fname))
        i0 = max(0, int(round(start_t * SR)))
        i1 = min(n_samples, i0 + len(vo))
        end_t = start_t + len(vo) / SR
        if start_t < prev_end:
            raise RuntimeError(f'Solapamiento de VO detectado: {fname} inicia en {start_t:.2f}s < fin previo {prev_end:.2f}s')
        prev_end = end_t
        if i1 > i0:
            vo_mix[i0:i1] += vo[:i1 - i0]

        # Duck music to 0.28x across [i0, i1] with 0.35s cosine ramps
        seg_env = np.full(n_samples, 0.85, dtype=np.float32)
        seg_env[i0:i1] = 0.28
        r0 = max(0, i0 - ramp_n)
        if i0 > r0:
            u = np.linspace(0.0, 1.0, i0 - r0, dtype=np.float32)
            seg_env[r0:i0] = 0.85 - (0.85 - 0.28) * (0.5 - 0.5 * np.cos(np.pi * u))
        r1 = min(n_samples, i1 + ramp_n)
        if r1 > i1:
            u = np.linspace(0.0, 1.0, r1 - i1, dtype=np.float32)
            seg_env[i1:r1] = 0.28 + (0.85 - 0.28) * (0.5 - 0.5 * np.cos(np.pi * u))
        env = np.minimum(env, seg_env)
        print(f'  {fname:20s}: [{start_t:6.2f}s .. {end_t:6.2f}s] vs {acto_name}: [{a0:6.2f}s .. {a1:6.2f}s]', flush=True)

    vo_gain = 1.50
    master = music * env[:, None] + vo_mix * vo_gain
    peak = float(np.max(np.abs(master)))
    if peak > 0.88:
        master *= 0.88 / peak
        peak = float(np.max(np.abs(master)))

    rms_db = 20.0 * np.log10(float(np.sqrt(np.mean(master ** 2))) + 1e-12)
    os.makedirs(os.path.dirname(AUDIO_MASTER_WAV), exist_ok=True)
    pcm = np.clip(master * 32767.0, -32767.0, 32767.0).astype(np.int16)
    wavfile.write(AUDIO_MASTER_WAV, SR, pcm)
    print(f'Audio master saved: {AUDIO_MASTER_WAV} (peak={peak:.3f}, rms={rms_db:.2f} dBFS)', flush=True)
    return AUDIO_MASTER_WAV


def guardar_revision(lt):
    os.makedirs(REV_DIR, exist_ok=True)
    for fn in os.listdir(REV_DIR):
        if fn.startswith('rev_') and fn.endswith('.jpg'):
            os.remove(os.path.join(REV_DIR, fn))
    puntos = [
        ('rev_01_shot0_hero.jpg', lt[0][0] + 2.8),
        ('rev_02_shot1_campus.jpg', lt[1][0] + 3.5),
        ('rev_03_ue04_golden.jpg', lt[2][0] + 2.0),
        ('rev_04_shot3_gray_parking.jpg', lt[3][0] + 3.8),
        ('rev_05_ue03_gray_garden.jpg', lt[4][0] + 2.5),
        ('rev_06_stats.jpg', lt[5][0] + 4.5),
        ('rev_07_wipe.jpg', lt[6][0] + 0.45 * lt[6][1].dur),
        ('rev_08_shot2_garden_spa.jpg', lt[12][0] + 4.0),
        ('rev_09_ue01_aerial.jpg', lt[13][0] + 2.4),
        ('rev_10_cta_3d.jpg', lt[14][0] + 4.0),
    ]
    for nombre, T in puntos:
        img = Image.fromarray(np.clip(cuadro_en(T, lt), 0, 255).astype(np.uint8))
        out_p = os.path.join(REV_DIR, nombre)
        img.save(out_p, quality=90)
        print(f'  Revision frame {nombre} @ t={T:.2f}s', flush=True)

    # Save the 4 key v2 review frames directly in WORK as rev_v2_01..04.jpg
    claves_v2 = [
        ('rev_v2_01.jpg', lt[0][0] + 2.8),
        ('rev_v2_02.jpg', lt[3][0] + 3.8),
        ('rev_v2_03.jpg', lt[12][0] + 4.0),
        ('rev_v2_04.jpg', lt[14][0] + 4.0),
    ]
    for nombre, T in claves_v2:
        img = Image.fromarray(np.clip(cuadro_en(T, lt), 0, 255).astype(np.uint8))
        out_p = os.path.join(WORK, nombre)
        img.save(out_p, quality=92)
        print(f'  v2 key review frame {out_p} @ t={T:.2f}s', flush=True)


def fmt_ts(sec):
    s = int(round(sec))
    return f'{s // 60}:{s % 60:02d}'


def imprimir_capitulos(lt, total):
    indices = [0, 3, 5, 6, 12, 14]
    print('CHAPTER TIMESTAMPS:', flush=True)
    for idx in indices:
        t0, esc = lt[idx]
        print(f'  {fmt_ts(t0)} ({t0:6.2f}s) - {esc.label}', flush=True)
    print(f'  TOTAL: {total:.2f}s ({int(round(total * FPS))} frames)', flush=True)


def main():
    args = sys.argv[1:]
    guion = construir_guion()
    lt, total = linea_tiempo(guion)
    imprimir_capitulos(lt, total)
    guardar_revision(lt)

    if '--revision-only' in args:
        return

    audio_path = mezclar_audio(lt, total)
    out = args[0] if args and not args[0].startswith('--') else DEFAULT_OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out.replace('.mp4', '.tmp.mp4')

    cmd = [
        'ffmpeg', '-loglevel', 'error', '-y',
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-i', audio_path,
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-ac', '2',
        '-movflags', '+faststart', '-shortest', tmp
    ]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    for i in range(n):
        f = cuadro_en(i / FPS, lt)
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        if i % 300 == 0 or i == n - 1:
            print(f'  Rendering {i + 1}/{n} ({100 * (i + 1) / n:.0f}%)', flush=True)
    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f'ffmpeg failed with exit code {rc}')
    os.replace(tmp, out)
    print(f'Video ready: {out}', flush=True)


if __name__ == '__main__':
    main()