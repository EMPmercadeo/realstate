"""Cuadros del video de portada (scroll) a partir de un render de Twinmotion 1080p.
Gradúa el color (grade_twinmotion.py), y escribe dos juegos en WebP:
  web/public/hero/d/NNN.webp  1920x1080 (escritorio)
  web/public/hero/m/NNN.webp  900x1200  (celular, recorte 3:4 al centro)
Uso: python3 frames_hero.py video.mp4 inicio fin cuadros
"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grade_twinmotion import grade
src, a, b, n = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'web', 'public', 'hero'))
for sub in ('d', 'm'):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)
SHARPEN = ImageFilter.UnsharpMask(radius=1.0, percent=45, threshold=2)
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30
H = 1080
yy = np.linspace(0, 1, H)[:, None]
CIELO_Y = np.clip(1 - yy / 0.16, 0, 1) ** 1.5
AZUL = np.array([150, 186, 222], np.float32)
def cielo(f):
    g = f.astype(np.float32); mx = g.max(-1); mn = g.min(-1)
    m = (np.clip((mx - 185) / 40, 0, 1) * np.clip(1 - (mx - mn) / 40, 0, 1) * CIELO_Y)[..., None] * 0.55
    return np.clip(g * (1 - m) + AZUL * m, 0, 255).astype(np.uint8)
objetivos = [int(round((a + (b - a) * i / (n - 1)) * fps)) for i in range(n)]
k = 0; idx = -1; f = None
cap.set(cv2.CAP_PROP_POS_FRAMES, objetivos[0]); idx = objetivos[0] - 1
for i, t in enumerate(objetivos):
    while idx < t:
        ok, f = cap.read(); idx += 1
        if not ok: break
    rgb = cielo(grade(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)))
    im = Image.fromarray(rgb)
    if im.size != (1920, 1080):
        im = im.resize((1920, 1080), Image.LANCZOS)
    im.filter(SHARPEN).save(os.path.join(OUT, 'd', f'{i:03d}.webp'), quality=84, method=5)
    w = int(1080 * 3 / 4); x0 = (1920 - w) // 2
    im.crop((x0, 0, x0 + w, 1080)).resize((900, 1200), Image.LANCZOS).filter(SHARPEN).save(
        os.path.join(OUT, 'm', f'{i:03d}.webp'), quality=82, method=5
    )
print('cuadros', n, OUT)
