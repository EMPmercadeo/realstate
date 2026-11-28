"""Corta y gradúa los tramos del render de Twinmotion (1080p30) en clips listos para montar.py."""
import sys, subprocess, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from grade_twinmotion import grade
SRC = '/mnt/user-data/uploads/realstate/build/twinmotion/Video1.mp4'
W, H, FPS = 1920, 1080, 30
yy = np.linspace(0, 1, H)[:, None]
CIELO_Y = np.clip(1 - yy / 0.16, 0, 1) ** 1.5           # solo la franja de arriba
AZUL = np.array([150, 186, 222], np.float32)
def cielo(f):
    g = f.astype(np.float32)
    mx = g.max(-1); mn = g.min(-1)
    m = (np.clip((mx - 185) / 40, 0, 1) * np.clip(1 - (mx - mn) / 40, 0, 1) * CIELO_Y)[..., None] * 0.55
    return np.clip(g * (1 - m) + AZUL * m, 0, 255).astype(np.uint8)
TRAMOS = {'tm_llegada': (0.4, 10.4), 'tm_jardin': (12.0, 23.0), 'tm_final': (24.6, 36.0)}
cap = cv2.VideoCapture(SRC)
for nombre, (a, b) in TRAMOS.items():
    out = f'/home/claude/video/clips/{nombre}.mp4'; tmp = out.replace('.mp4', '.tmp.mp4')
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(a * FPS))
    for i in range(int(round((b - a) * FPS))):
        ok, f = cap.read()
        if not ok: break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        ff.stdin.write(cielo(grade(f)).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out)
    print(nombre, 'ok', flush=True)
