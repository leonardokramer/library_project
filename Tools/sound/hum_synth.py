"""Zumbido de luminaria fluorescente (rede de 60 Hz, EUA): 120 Hz + harmonicos + chiado fraco
modulado. 8 s em laco perfeito (960 ciclos; ruido periodico pela FFT). Saida: RawAudio/Ambience/S_LightHum.wav
Uso: python Tools/sound/hum_synth.py"""
import numpy as np, wave, os
SR, DUR = 44100, 8.0
n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(7)
s = np.zeros(n)
for k in range(1, 40):
    a = 1.0 / k ** 1.25
    if k % 2 == 0: a *= 0.7
    s += a * np.sin(2 * np.pi * 120 * k * t + rng.uniform(0, 2 * np.pi))
s += 0.25 * np.sin(2 * np.pi * 60 * t)            # um pouco da rede
# chiado periodico (FFT) em faixa 2-6 kHz, modulado a 120 Hz (o reator "chia" em cada meio ciclo)
F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
F[(f < 2000) | (f > 6000)] = 0
noise = np.fft.irfft(F, n); noise /= np.abs(noise).max()
s += 0.12 * noise * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 60 * t)))
# respiracao lenta (periodica em 8 s)
s *= 1.0 + 0.06 * np.sin(2 * np.pi * t / 4.0)
s = s / np.abs(s).max() * 0.5
out = os.path.join(os.path.dirname(__file__), '..', '..', 'RawAudio', 'Ambience', 'S_LightHum.wav')
w = wave.open(os.path.abspath(out), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((s * 32767).astype('<i2').tobytes()); w.close()
print('ok', os.path.abspath(out))
