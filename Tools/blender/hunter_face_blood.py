"""Blood on the hunter's face, painted in the face UV (Blender headless, numpy rasterizer, no baking).
Bloody eye sockets, tears of blood running down the cheeks, mouth and chin soaked with drips to the neck.
Out: <out>.raw (top-down RGB bytes) -> PNG via Pillow:
  python -c "from PIL import Image; Image.frombytes('RGB',(2048,2048),open('<out>.raw','rb').read()).save('<out>')"
Channels: R = blood amount, G = thick/wet core (streak centres, drops), B = sockets (darker), A = 1.

  blender -b --python Tools/blender/hunter_face_blood.py -- <HunterFace.fbx> <out.png> [size] [seed]

Blender coords of the face mesh: metres, +X = her left, -Y = front, +Z = up. The streaks are defined on the
frontal (x, z) plane and only drawn on surface that faces forward-ish.
"""
import math, random, sys, collections
import bpy, numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
SIZE = int(argv[2]) if len(argv) > 2 else 2048
rnd = random.Random(int(argv[3]) if len(argv) > 3 else 11)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC, use_anim=False, ignore_leaf_bones=True, automatic_bone_orientation=False)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
face = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
me = face.data
mw = face.matrix_world


def J(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


eyeL, eyeR = J('FACIAL_L_Eye'), J('FACIAL_R_Eye')
lipL, lipR = J('FACIAL_L_LipCorner'), J('FACIAL_R_LipCorner')
mouth = (lipL + lipR) / 2
print('eyes', tuple(eyeL), tuple(eyeR), 'mouth', tuple(mouth))

# skin = material section with the most faces
cnt = collections.Counter(p.material_index for p in me.polygons)
skin = cnt.most_common(1)[0][0]
uv = me.uv_layers[0].data

# streak definitions on the (x, z) plane: start point, length, width, sway
STREAKS = []
for eye, sg in ((eyeL, 1), (eyeR, -1)):
    for k in range(rnd.randint(4, 6)):
        x0 = eye.x + sg * rnd.uniform(-0.012, 0.014)
        STREAKS.append((x0, eye.z - 0.011, rnd.uniform(0.04, 0.12), rnd.uniform(0.0018, 0.0038), rnd.uniform(-0.004, 0.004), rnd.random() * 6))
for k in range(rnd.randint(7, 10)):    # from the lower lip down the chin, some to the neck
    x0 = mouth.x + rnd.uniform(-0.022, 0.022)
    STREAKS.append((x0, mouth.z - 0.008, rnd.uniform(0.03, 0.14), rnd.uniform(0.0025, 0.005), rnd.uniform(-0.003, 0.003), rnd.random() * 6))
for k in range(3):                     # from the mouth corners
    for c, sg in ((lipL, 1), (lipR, -1)):
        STREAKS.append((c.x + sg * rnd.uniform(0, 0.004), c.z - 0.003, rnd.uniform(0.02, 0.07), rnd.uniform(0.0018, 0.003), sg * rnd.uniform(0, 0.004), rnd.random() * 6))


def blood(P, N):
    """P, N: (n,3) arrays -> (r, g, b) arrays."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    front = np.clip((-N[:, 1] - 0.15) / 0.4, 0, 1)
    r = np.zeros(len(P)); g = np.zeros(len(P)); b = np.zeros(len(P))
    for e in (eyeL, eyeR):         # sockets: an ellipse around the eye, stronger under it
        dx, dz = (x - e.x) / 0.024, (z - e.z + 0.002) / 0.016
        d = np.sqrt(dx * dx + dz * dz)
        sock = np.clip(1.3 - d, 0, 1) ** 0.8
        b = np.maximum(b, sock)
        r = np.maximum(r, np.clip(1.6 - d, 0, 1))
    md = np.sqrt(((x - mouth.x) / 0.03) ** 2 + ((z - mouth.z + 0.004) / 0.017) ** 2)   # mouth smear
    r = np.maximum(r, np.clip(1.25 - md, 0, 1) ** 0.7)
    g = np.maximum(g, np.clip(1.0 - md, 0, 1) * 0.6)
    for x0, z0, L, w, sway, ph in STREAKS:
        t = np.clip((z0 - z) / L, 0, None)
        inside = (z <= z0 + 0.002) & (t <= 1.08)
        cx = x0 + sway * t * t + 0.0012 * np.sin(t * 9 + ph)
        width = w * (1 - 0.55 * t) + 0.0006
        drop = np.where(t > 0.9, 1 + 0.9 * np.clip(1 - np.abs(t - 0.98) / 0.08, 0, 1), 1)   # bulb at the end
        d = np.abs(x - cx) / (width * drop)
        s = np.clip(1.0 - d, 0, 1) * inside * np.clip((1.08 - t) / 0.06, 0, 1)
        r = np.maximum(r, np.clip(s * 2.0, 0, 1))
        g = np.maximum(g, np.clip(s * 1.6 - 0.4, 0, 1))
    return r * front, g * front, b * front


img = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
verts = np.array([tuple(mw @ v.co) for v in me.vertices])
vnorm = np.array([tuple((mw.to_3x3() @ v.normal).normalized()) for v in me.vertices])
for poly in me.polygons:
    if poly.material_index != skin:
        continue
    li = list(poly.loop_indices)
    vi = [me.loops[l].vertex_index for l in li]
    for t0 in range(1, len(li) - 1):
        ids = (0, t0, t0 + 1)
        U = np.array([tuple(uv[li[i]].uv) for i in ids]) * SIZE
        Pv = verts[[vi[i] for i in ids]]
        Nv = vnorm[[vi[i] for i in ids]]
        # only triangles near the eyes / mouth / chin / neck front matter
        c = Pv.mean(0)
        if c[1] > 0.02 or c[2] < mouth.z - 0.2 or c[2] > eyeL.z + 0.04:
            continue
        x0, y0 = np.floor(U.min(0)).astype(int); x1, y1 = np.ceil(U.max(0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, SIZE - 1), min(y1, SIZE - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        a, b_, c_ = U
        den = (b_[1] - c_[1]) * (a[0] - c_[0]) + (c_[0] - b_[0]) * (a[1] - c_[1])
        if abs(den) < 1e-9:
            continue
        l1 = ((b_[1] - c_[1]) * (gx - c_[0]) + (c_[0] - b_[0]) * (gy - c_[1])) / den
        l2 = ((c_[1] - a[1]) * (gx - c_[0]) + (a[0] - c_[0]) * (gy - c_[1])) / den
        l3 = 1 - l1 - l2
        m = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
        if not m.any():
            continue
        L = np.stack([l1[m], l2[m], l3[m]], 1)
        P = L @ Pv
        N = L @ Nv
        r, g, b = blood(P, N)
        ys, xs = gy[m].astype(int), gx[m].astype(int)
        img[SIZE - 1 - ys, xs, 0] = np.maximum(img[SIZE - 1 - ys, xs, 0], r)
        img[SIZE - 1 - ys, xs, 1] = np.maximum(img[SIZE - 1 - ys, xs, 1], g)
        img[SIZE - 1 - ys, xs, 2] = np.maximum(img[SIZE - 1 - ys, xs, 2], b)

# raw bytes (top-down RGB); Pillow turns it into the PNG (Blender's image save wrote an empty file here)
open(OUT + '.raw', 'wb').write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
print('saved', OUT + '.raw', SIZE, 'max r', float(img[..., 0].max()))
