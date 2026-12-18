"""Leitura/escrita simples de WAV e AIFF (PCM) com numpy, sem ffmpeg. Saida float64 em [-1, 1], forma (n, canais)."""
import numpy as np, struct, wave
def _ext80(b):
    e = struct.unpack('>H', b[:2])[0] & 0x7FFF; m = struct.unpack('>Q', b[2:10])[0]
    return m * 2.0 ** (e - 16383 - 63)
def read(path):
    d = open(path, 'rb').read()
    if d[:4] == b'FORM':
        i = 12; ch = bits = sr = None; data = None
        while i < len(d) - 8:
            cid = d[i:i+4]; sz = struct.unpack('>I', d[i+4:i+8])[0]; body = d[i+8:i+8+sz]
            if cid == b'COMM':
                ch, nf, bits = struct.unpack('>hIh', body[:8]); sr = _ext80(body[8:18])
            elif cid == b'SSND':
                off = struct.unpack('>I', body[:4])[0]; data = body[8+off:]
            i += 8 + sz + (sz & 1)
        bps = bits // 8; big = True
    else:
        w = wave.open(path, 'rb'); ch, bps, sr = w.getnchannels(), w.getsampwidth(), w.getframerate()
        data = w.readframes(w.getnframes()); big = False
    raw = np.frombuffer(data, dtype=np.uint8)
    n = len(raw) // bps
    raw = raw[:n * bps].reshape(n, bps)
    if big: raw = raw[:, ::-1]
    if bps == 3:
        v = (raw[:, 0].astype(np.int32) | (raw[:, 1].astype(np.int32) << 8) | (raw[:, 2].astype(np.int32) << 16))
        v = np.where(v >= 1 << 23, v - (1 << 24), v) / float(1 << 23)
    elif bps == 2:
        v = raw.copy().view('<i2').reshape(-1) / 32768.0
    elif bps == 4:
        v = raw.copy().view('<i4').reshape(-1) / float(1 << 31)
    return v.reshape(-1, ch), int(round(sr))
def to_mono(x): return x.mean(axis=1)
def resample(x, sr, tsr):
    """Reamostragem por FFT (passa-baixa implicito). x mono."""
    n = int(round(len(x) * tsr / sr)); F = np.fft.rfft(x)
    m = n // 2 + 1; G = np.zeros(m, complex); k = min(m, len(F)); G[:k] = F[:k]
    return np.fft.irfft(G, n) * (n / len(x))
def write(path, x, sr):
    x = np.clip(x, -1, 1); w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
