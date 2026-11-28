"""Música ambiental original (síntesis propia, sin derechos de terceros) para el video de la residencia.
Pads cálidos + arpegio tipo piano suave + bajo, con reverberación. Salida: musica.wav (estéreo, 48 kHz)."""
import sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 84.0
BPM = 70.0
BEAT = 60.0 / BPM
rng = np.random.default_rng(7)
N = int(DUR * SR)
L = np.zeros(N); R = np.zeros(N)

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

# progresión en re mayor, 2 compases (8 tiempos) por acorde
PROG = [
    [50, 57, 62, 66, 69, 73],      # Dmaj9 (D A D F# A C#)
    [47, 54, 61, 62, 66, 69],      # Bm11
    [43, 50, 57, 59, 62, 66],      # Gmaj7
    [45, 52, 57, 61, 64, 66],      # A6/9
]

def env_adsr(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    na = min(na, n); nr = min(nr, n - na)
    e[:na] = np.linspace(0, 1, na) ** 1.6
    if nr > 0:
        e[n - nr:] *= np.linspace(1, 0, nr) ** 1.4
    return e

def add(sig, t0, pan=0.0, g=1.0):
    i0 = int(t0 * SR)
    if i0 >= N:
        return
    sig = sig[: N - i0]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    L[i0:i0 + len(sig)] += sig * l * g
    R[i0:i0 + len(sig)] += sig * r * g

def pad(m, t0, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for det in (-0.07, 0.0, 0.06):
        f = hz(m) * 2 ** (det / 12)
        ph = rng.random() * 2 * np.pi
        # onda suave: fundamental + armónicos que caen rápido
        s += np.sin(2 * np.pi * f * t + ph) + 0.28 * np.sin(4 * np.pi * f * t + ph) + 0.08 * np.sin(6 * np.pi * f * t)
    s *= env_adsr(n, min(2.6, dur * 0.4), min(3.2, dur * 0.5)) * (1 + 0.08 * np.sin(2 * np.pi * 0.17 * t))
    return s / 3

def piano(m, dur=3.2):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.42), (3, 0.18), (4, 0.09), (5, 0.04)):
        s += a * np.sin(2 * np.pi * f * k * t * (1 + 0.0004 * k * k)) * np.exp(-t * (1.6 + 0.9 * k))
    s *= np.minimum(1, t / 0.004)
    return s * 0.5

def bajo(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m - 12)
    s = np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)
    return s * env_adsr(n, 0.8, 1.6) * 0.5

compas = BEAT * 8
t = 0.0; k = 0
intro = BEAT * 4
while t < DUR - 2:
    ch = PROG[k % 4]
    dur = min(compas + 1.5, DUR - t)
    for j, m in enumerate(ch[1:]):
        add(pad(m, t, dur), t, pan=(-0.5 + j * 0.25), g=0.11)
    if t >= intro:
        add(bajo(ch[0], dur), t, 0.0, 0.32)
        # arpegio suave: sube y baja, con alguna nota ausente para respirar
        notas = [ch[2] + 12, ch[3] + 12, ch[4] + 12, ch[5] + 12, ch[4] + 12, ch[3] + 12, ch[2] + 24, ch[4] + 12]
        for i, nm in enumerate(notas):
            if (k + i) % 7 == 6:
                continue
            tt = t + i * BEAT * (1.0 if i % 2 == 0 else 0.98)
            if tt < DUR - 3:
                add(piano(nm), tt + rng.normal(0, 0.008), pan=rng.uniform(-0.35, 0.35), g=0.20 if t > intro + compas else 0.13)
    t += compas; k += 1

# acorde final de re mayor que se apaga
fin = DUR - 6.0
for j, m in enumerate([62, 66, 69, 74, 78]):
    add(piano(m, 6.0), fin + j * 0.05, pan=-0.3 + j * 0.15, g=0.22)

mix = np.stack([L, R])
# reverberación: respuesta al impulso sintética de sala grande
ir_n = int(3.8 * SR); ti = np.arange(ir_n) / SR
ir = np.stack([rng.normal(0, 1, ir_n) * np.exp(-ti * 1.9), rng.normal(0, 1, ir_n) * np.exp(-ti * 1.9)])
ir[:, : int(0.012 * SR)] = 0
sos = butter(2, 5500, 'lp', fs=SR, output='sos')
ir = sosfilt(sos, ir, axis=1)
wet = np.stack([fftconvolve(mix[c], ir[c])[:N] for c in range(2)])
wet /= np.max(np.abs(wet)) + 1e-9
dry = mix / (np.max(np.abs(mix)) + 1e-9)
out = 0.62 * dry + 0.55 * wet
out = sosfilt(butter(2, 9000, 'lp', fs=SR, output='sos'), out, axis=1)
out = sosfilt(butter(1, 45, 'hp', fs=SR, output='sos'), out, axis=1)
# fundidos de entrada y salida
fi = int(2.5 * SR); fo = int(4.0 * SR)
out[:, :fi] *= np.linspace(0, 1, fi) ** 2
out[:, -fo:] *= np.linspace(1, 0, fo) ** 1.5
out = np.tanh(out / np.max(np.abs(out)) * 1.2) * 0.8
import wave
w = wave.open(sys.argv[2] if len(sys.argv) > 2 else 'musica.wav', 'wb')
w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out.T * 32767).astype(np.int16).tobytes()); w.close()
print('ok', DUR)
