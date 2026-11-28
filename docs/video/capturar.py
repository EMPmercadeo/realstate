"""Captura cuadro a cuadro el sobrevuelo 3D de la portada (three.js) y lo codifica en mp4.
Uso: python3 capturar.py <nombre> <u0> <u1> <segundos> [ancho alto]"""
import sys, asyncio, base64, subprocess, os, time
from playwright.async_api import async_playwright

nombre, u0, u1, seg = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
W, H = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1920, 1080)
FPS = 30
n = int(round(seg * FPS))
OUT = f'/home/claude/video/clips/{nombre}.mp4'
os.makedirs('/home/claude/video/clips', exist_ok=True)


def suave(x):  # entrada y salida suaves
    return x * x * (3 - 2 * x)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width': W, 'height': H}, reduced_motion='reduce')
        pg = await ctx.new_page()
        await pg.goto('http://localhost:4321/?video', wait_until='load', timeout=180000)
        await pg.wait_for_function('typeof window.__snap === "function" && typeof window.__setProgreso === "function"', timeout=240000)
        await pg.wait_for_timeout(15000)        # modelo, texturas y HDR
        ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT + '.tmp.mp4'], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(n):
            u = u0 + (u1 - u0) * (suave(i / max(1, n - 1)) * 0.25 + (i / max(1, n - 1)) * 0.75)
            url = await pg.evaluate("""async (u) => { window.__setProgreso(u, true);
                await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                return window.__snap(); }""", u)
            ff.stdin.write(base64.b64decode(url.split(',', 1)[1]))
            if i % 30 == 0:
                print(nombre, i, n, f'{time.time() - t0:.0f}s', flush=True)
        ff.stdin.close(); ff.wait()
        os.replace(OUT + '.tmp.mp4', OUT)
        await b.close()

asyncio.run(main())
