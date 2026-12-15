"""Tileable textures for the hunter's robe (Blender python only for numpy; no scene).
  blender -b --python Tools/blender/hunter_robe_tex.py -- <out_folder>
Writes raw top-down RGB bytes (1024x1024); convert with Pillow:
  <out>/robe_mask.raw -> T_HunterRobeMask.png  R = weave height, G = tear field (low = hole), B = grime
  <out>/robe_n.raw    -> T_HunterRobeN.png     tangent-space normal of the weave (OpenGL->UE: green flipped)
The tear field: big soft blobs with fibrous, noisy edges; the material cuts a hole where G < 0.05 + 0.55 * vertexB.
"""
import sys, numpy as np

OUT = sys.argv[sys.argv.index('--') + 1]
S = 1024
rng = np.random.default_rng(5)


def blur_wrap(a, r):
    """Separable box blur x3 (≈ gaussian), wrapping (keeps it tileable)."""
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([a.take(range(-r - 1, 0), axis=ax), a, a.take(range(0, r), axis=ax)], axis=ax), axis=ax)
            hi = c.take(range(2 * r + 1, 2 * r + 1 + S), axis=ax)
            lo = c.take(range(0, S), axis=ax)
            a = (hi - lo) / (2 * r + 1)
    return a


def norm(a):
    return (a - a.min()) / (a.max() - a.min() + 1e-9)


def fbm(octaves):
    out = np.zeros((S, S))
    for r, w in octaves:
        out += norm(blur_wrap(rng.random((S, S)), r)) * w
    return norm(out)


y, x = np.mgrid[0:S, 0:S] / S
# weave: 96 threads each way, over/under, with thread thickness noise and slubs
T = 96
wx = np.abs(np.sin(np.pi * x * T)); wy = np.abs(np.sin(np.pi * y * T))
over = (np.floor(x * T) + np.floor(y * T)) % 2
slub = fbm([(2, 0.6), (6, 0.4)])
weave = np.where(over > 0, wy ** 0.6 * (0.75 + 0.25 * slub), wx ** 0.6 * (0.75 + 0.25 * slub))
weave = norm(weave * 0.8 + fbm([(3, 1.0)]) * 0.2)

# tear field: blobs + fibre noise stretched along the threads at the edges
blobs = fbm([(60, 0.7), (25, 0.3)])
fib = fbm([(1, 0.5), (3, 0.5)])
streak = norm(blur_wrap(rng.random((S, S)), 1).repeat(1, 0)[:, :S])
tear = norm(blobs * 0.8 + fib * 0.12 + weave * 0.08)
grime = fbm([(40, 0.5), (12, 0.3), (3, 0.2)])

rgb = np.stack([weave, tear, grime], 2)
open(OUT + '/robe_mask.raw', 'wb').write((rgb * 255).astype(np.uint8).tobytes())

# normal from weave height
h = weave * 0.6 + fib * 0.4
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 2.0
dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 2.0
n = np.stack([-dx, dy, np.ones_like(h)], 2)          # +dy: image rows go down; UE wants DirectX (green down)
n /= np.linalg.norm(n, axis=2, keepdims=True)
open(OUT + '/robe_n.raw', 'wb').write(((n * 0.5 + 0.5) * 255).astype(np.uint8).tobytes())
print('tex ok', float(tear.mean()), float((tear < 0.3).mean()))
