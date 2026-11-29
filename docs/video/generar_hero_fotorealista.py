"""Genera la secuencia 1080p 100% fotorealista del Hero con Scroll (120 cuadros d/ + 120 m/).

Lee las 6 escenas fieles aprobadas en build/photoreal_hero/, aplica coreografia
sub-pixel con cv2.warpAffine (INTER_LANCZOS4) con scroll siempre descendente
(cy_start < cy_end) y avance progresivo (zoom_start < zoom_end), y cross-dissolve
smoothstep de 6 cuadros entre escenas alineado con los 4 capitulos de HeroScroll.astro.

Salida:
  web/public/hero/d/000.webp..119.webp  (1920x1080, WebP q=88, method=5)
  web/public/hero/m/000.webp..119.webp  (900x1200,  WebP q=85, method=5)
"""

from __future__ import annotations

import glob
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageFilter

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC_DIR = os.path.join(BASE_DIR, "build", "photoreal_hero")
OUT_D = os.path.join(BASE_DIR, "web", "public", "hero", "d")
OUT_M = os.path.join(BASE_DIR, "web", "public", "hero", "m")

N_FRAMES = 120
BLEND_FRAMES = 6
OVERSCAN = 1.12

SIZE_D = (1920, 1080)
SIZE_M = (900, 1200)

SHARPEN = ImageFilter.UnsharpMask(radius=0.8, percent=28, threshold=3)


@dataclass(frozen=True)
class Tramo:
    filename: str
    u_start: float
    u_end: float
    zoom_start: float
    zoom_end: float
    d_center_start: Tuple[float, float]
    d_center_end: Tuple[float, float]
    m_center_start: Tuple[float, float]
    m_center_end: Tuple[float, float]


TRAMOS: Tuple[Tramo, ...] = (
    Tramo(
        filename="fiel_01_casa_amarilla_frontal.jpg",
        u_start=0.00,
        u_end=0.17,
        zoom_start=1.00,
        zoom_end=1.11,
        d_center_start=(0.49, 0.46),
        d_center_end=(0.51, 0.53),
        m_center_start=(0.46, 0.46),
        m_center_end=(0.49, 0.53),
    ),
    Tramo(
        filename="fiel_02_casa_amarilla_grava.jpg",
        u_start=0.17,
        u_end=0.34,
        zoom_start=1.00,
        zoom_end=1.11,
        d_center_start=(0.49, 0.46),
        d_center_end=(0.51, 0.54),
        m_center_start=(0.49, 0.46),
        m_center_end=(0.51, 0.54),
    ),
    Tramo(
        filename="fiel_03_jardin_gazebo.jpg",
        u_start=0.34,
        u_end=0.52,
        zoom_start=1.00,
        zoom_end=1.12,
        d_center_start=(0.48, 0.46),
        d_center_end=(0.52, 0.53),
        m_center_start=(0.54, 0.46),
        m_center_end=(0.59, 0.53),
    ),
    Tramo(
        filename="fiel_04_tina_hidroterapia.jpg",
        u_start=0.52,
        u_end=0.68,
        zoom_start=1.00,
        zoom_end=1.10,
        d_center_start=(0.50, 0.46),
        d_center_end=(0.50, 0.53),
        m_center_start=(0.56, 0.46),
        m_center_end=(0.59, 0.53),
    ),
    Tramo(
        filename="fiel_05_edificio_gris_jardin.jpg",
        u_start=0.68,
        u_end=0.84,
        zoom_start=1.00,
        zoom_end=1.10,
        d_center_start=(0.50, 0.45),
        d_center_end=(0.50, 0.53),
        m_center_start=(0.50, 0.45),
        m_center_end=(0.53, 0.53),
    ),
    Tramo(
        filename="fiel_06_edificio_gris_parqueo.jpg",
        u_start=0.84,
        u_end=1.00,
        zoom_start=1.00,
        zoom_end=1.09,
        d_center_start=(0.50, 0.46),
        d_center_end=(0.49, 0.52),
        m_center_start=(0.50, 0.46),
        m_center_end=(0.49, 0.52),
    ),
)


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def cargar_escenas() -> list[np.ndarray]:
    escenas: list[np.ndarray] = []
    for tr in TRAMOS:
        path = os.path.join(SRC_DIR, tr.filename)
        bgr = cv2.imread(path, cv2.IMREAD_COLOR)
        if bgr is None:
            raise FileNotFoundError(f"No se pudo leer la escena: {path}")
        h, w = bgr.shape[:2]
        if abs((w / float(h)) - (16.0 / 9.0)) > 0.05:
            raise ValueError(f"Escena no 16:9 ({w}x{h}): {path}")
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        escenas.append(rgb)
    return escenas


def render_vista(
    img: np.ndarray,
    tramo: Tramo,
    u: float,
    half_blend_u: float,
    out_size: Tuple[int, int],
    mobile: bool,
) -> np.ndarray:
    h_src, w_src = img.shape[:2]
    w_out, h_out = out_size

    u_ext_start = max(0.0, tramo.u_start - half_blend_u)
    u_ext_end = min(1.0, tramo.u_end + half_blend_u)
    t = max(0.0, min(1.0, (u - u_ext_start) / (u_ext_end - u_ext_start)))

    zoom = lerp(tramo.zoom_start, tramo.zoom_end, t)
    c0 = tramo.m_center_start if mobile else tramo.d_center_start
    c1 = tramo.m_center_end if mobile else tramo.d_center_end
    cx = lerp(c0[0], c1[0], t)
    cy = lerp(c0[1], c1[1], t)

    scale = (h_out / float(h_src)) * OVERSCAN * zoom
    src_cx = cx * float(w_src)
    src_cy = cy * float(h_src)
    dst_cx = (w_out - 1) * 0.5
    dst_cy = (h_out - 1) * 0.5

    mat = np.array(
        [
            [scale, 0.0, dst_cx - scale * src_cx],
            [0.0, scale, dst_cy - scale * src_cy],
        ],
        dtype=np.float64,
    )

    warped = cv2.warpAffine(
        img,
        mat,
        (w_out, h_out),
        flags=cv2.INTER_LANCZOS4,
        borderMode=cv2.BORDER_REFLECT_101,
    )
    return np.clip(warped, 0.0, 1.0)


def componer_cuadro(
    escenas: list[np.ndarray],
    u: float,
    half_blend_u: float,
    out_size: Tuple[int, int],
    mobile: bool,
) -> Image.Image:
    # Determinar si u cae dentro de alguna ventana de cross-dissolve
    for idx in range(len(TRAMOS) - 1):
        boundary = TRAMOS[idx].u_end
        b0 = boundary - half_blend_u
        b1 = boundary + half_blend_u
        if b0 < u < b1:
            alpha = smoothstep(b0, b1, u)
            frame_a = render_vista(escenas[idx], TRAMOS[idx], u, half_blend_u, out_size, mobile)
            frame_b = render_vista(escenas[idx + 1], TRAMOS[idx + 1], u, half_blend_u, out_size, mobile)
            blended = frame_a * (1.0 - alpha) + frame_b * alpha
            uint8 = np.clip(np.rint(blended * 255.0), 0, 255).astype(np.uint8)
            return Image.fromarray(uint8).filter(SHARPEN)

    # Tramo unico
    active_idx = len(TRAMOS) - 1
    for idx, tr in enumerate(TRAMOS):
        if u <= tr.u_end or idx == len(TRAMOS) - 1:
            active_idx = idx
            break

    frame = render_vista(escenas[active_idx], TRAMOS[active_idx], u, half_blend_u, out_size, mobile)
    uint8 = np.clip(np.rint(frame * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(uint8).filter(SHARPEN)


def limpiar_directorio(carpeta: str) -> None:
    os.makedirs(carpeta, exist_ok=True)
    for f in glob.glob(os.path.join(carpeta, "*.webp")):
        os.remove(f)


def verificar_salida(carpeta: str, expected_size: Tuple[int, int], count: int) -> None:
    files = sorted(glob.glob(os.path.join(carpeta, "*.webp")))
    if len(files) != count:
        raise RuntimeError(f"Se esperaban {count} archivos en {carpeta}, encontrados: {len(files)}")
    for i in range(count):
        path = os.path.join(carpeta, f"{i:03d}.webp")
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Falta cuadro: {path}")
        with Image.open(path) as im:
            im.load()
            if im.size != expected_size:
                raise RuntimeError(f"Dimension invalida en {path}: {im.size} != {expected_size}")


def main() -> None:
    escenas = cargar_escenas()
    limpiar_directorio(OUT_D)
    limpiar_directorio(OUT_M)

    half_blend_u = (BLEND_FRAMES * 0.5) / float(N_FRAMES - 1)

    def generar_par(i: int) -> None:
        u = i / float(N_FRAMES - 1)
        im_d = componer_cuadro(escenas, u, half_blend_u, SIZE_D, mobile=False)
        im_d.save(os.path.join(OUT_D, f"{i:03d}.webp"), format="WEBP", quality=88, method=5)

        im_m = componer_cuadro(escenas, u, half_blend_u, SIZE_M, mobile=True)
        im_m.save(os.path.join(OUT_M, f"{i:03d}.webp"), format="WEBP", quality=85, method=5)

    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as pool:
        list(pool.map(generar_par, range(N_FRAMES)))

    verificar_salida(OUT_D, SIZE_D, N_FRAMES)
    verificar_salida(OUT_M, SIZE_M, N_FRAMES)
    print(f"OK: {N_FRAMES} cuadros desktop {SIZE_D} en {OUT_D}")
    print(f"OK: {N_FRAMES} cuadros movil {SIZE_M} en {OUT_M}")


if __name__ == "__main__":
    main()
