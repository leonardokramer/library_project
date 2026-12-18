"""Cortes dos sons de luz (2026-12-17). Fontes em RawAudio/Lights/src (fora do git), cortes em RawAudio/Lights.
- S_LightHum2.wav: zumbido do ftpalad (119910), mono, 20 s em laco (crossfade de 0,6 s), RMS igual ao S_LightHum sintetico.
- S_LightFlicker.wav: mmaruska (232447) 1,55-2,45 s, os estalos da falha, mono 48 kHz.
- S_LightPop.wav: mmaruska 1,99-2,09 s, um estalo seco (apagao).
Uso: python Tools/sound/lights_cut.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import audio_io as A
R = os.path.join(os.path.dirname(__file__), '..', '..', 'RawAudio')
SRC = os.path.join(R, 'Lights', 'src'); OUT = os.path.join(R, 'Lights')
SR = 48000
def rms(x): return np.sqrt((x ** 2).mean())
def fade(x, fi, fo):
    x = x.copy(); a = int(fi * SR); b = int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a) ** 2
    if b: x[-b:] *= np.linspace(1, 0, b) ** 2
    return x
ref, rsr = A.read(os.path.join(R, 'Ambience', 'S_LightHum.wav')); ref_rms = rms(A.to_mono(ref))
# zumbido em laco
h, sr = A.read(os.path.join(SRC, '119910__ftpalad__fluorescent-lightbulb-hum.aiff')); h = A.to_mono(h)
h = h - h.mean()
L, X = 20.0, 0.6
seg = h[int(1.0 * sr): int((1.0 + L + X) * sr)]
n, x = int(L * sr), int(X * sr)
loop = seg[:n].copy()
t = np.linspace(0, 1, x)
loop[:x] = seg[:x] * np.sqrt(t) + seg[n:n + x] * np.sqrt(1 - t)   # o fim do trecho entra no inicio: emenda continua
loop *= ref_rms / rms(loop)
print('hum peak', abs(loop).max(), 'rms', rms(loop))
A.write(os.path.join(OUT, 'S_LightHum2.wav'), loop, sr)
# falha
f, fsr = A.read(os.path.join(SRC, '232447__mmaruska__lights-flicker-on.wav')); f = A.resample(A.to_mono(f), fsr, SR)
f = f - f.mean()
def cut(a, b, fi, fo, peak):
    s = fade(f[int(a * SR): int(b * SR)], fi, fo); return s * (peak / abs(s).max())
A.write(os.path.join(OUT, 'S_LightFlicker.wav'), cut(1.55, 2.45, 0.02, 0.06, 0.7), SR)
A.write(os.path.join(OUT, 'S_LightPop.wav'), cut(1.99, 2.09, 0.003, 0.03, 0.8), SR)
print('ok')
