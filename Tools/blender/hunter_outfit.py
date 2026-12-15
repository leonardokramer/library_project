"""Layered outfit for the hunter (Blender, headless): linen underdress with gathered neckline and short sleeves,
boned bodice laced at the front (real cords), wool overskirt open at her right front, leather belt with buckle and
tail, bandages on her left forearm and right shin. Built from the body shape (see hunter_robe.py, same body field).
Also paints the FX atlas (UV1 "Layout"): R blood, G dark blood, B seam groove, A stitch thread, from 3D sprays
(arterial cones, satellites, mist, drips, a 4-finger hand wipe, soaked hems and cuffs) and seams per piece.

  blender -b --python Tools/blender/hunter_outfit.py -- <HunterBody.fbx> <out_folder> [seed]
  -> SKM_HunterOutfit.fbx, outfit_fx.raw / outfit_fxn.raw (4096 RGBA / RGB, top-down; Pillow -> PNG),
     outfit_front/side/back.png previews.
Slots: Linen, Bodice, Wool, Leather, Bandage. Import with skeleton metahuman_base_skel (never regenerate it).
"""
import math, random, sys
import bpy, bmesh
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = argv[0], argv[1]
SEED = int(argv[2]) if len(argv) > 2 else 7
rnd = random.Random(SEED)
NAME = 'SKM_HunterRobe'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC, use_anim=False, ignore_leaf_bones=True, automatic_bone_orientation=False)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH'][0]


def J(name):
    return arm.matrix_world @ arm.data.bones[name].head_local


ARMWORDS = ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
gidx = {g.index: g.name for g in body.vertex_groups}
bm_all = bmesh.new(); bm_all.from_mesh(body.data); bm_all.transform(body.matrix_world)
def seg_d(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); return (p - (a + ab * t)).length
ARMSEG = []
for sd in ('l', 'r'):
    sh, el, wr = J('upperarm_' + sd), J('lowerarm_' + sd), J('hand_' + sd)
    ARMSEG += [(sh + (el - sh) * 0.35, el, 0.075), (el, wr, 0.07), (wr, wr + (wr - el).normalized() * 0.24, 0.09)]
armw = []
for v in body.data.vertices:
    w = sum(g.weight for g in v.groups if any(x in gidx[g.group] for x in ARMWORDS))
    p = body.matrix_world @ v.co
    if any(seg_d(p, a, b) < r for a, b, r in ARMSEG):
        w = 1.0
    armw.append(w)
bvh_all = BVHTree.FromBMesh(bm_all)
bm_t = bmesh.new(); bm_t.from_mesh(body.data); bm_t.transform(body.matrix_world)
bm_t.verts.ensure_lookup_table()
bmesh.ops.delete(bm_t, geom=[v for v in bm_t.verts if armw[v.index] > 0.4], context='VERTS')
bvh_torso = BVHTree.FromBMesh(bm_t)
tverts = [v.co.copy() for v in bm_t.verts]

z_neck = J('neck_01').z - 0.035          # the body mesh ends just above neck_01 (the face mesh has the rest)
z_arm = J('upperarm_l').z - 0.09          # just under the armpit: from here down the cloth only hangs
z_hip = J('thigh_l').z + 0.02
z_crotch = J('thigh_l').z - 0.09
z_knee = J('calf_l').z
z_hem = J('foot_l').z + 0.03              # hem a little above the ankle joint (it almost touches the floor)
print('levels neck %.3f arm %.3f hip %.3f knee %.3f hem %.3f' % (z_neck, z_arm, z_hip, z_knee, z_hem))

NA = 112                                   # angles around
NZ = 240                                   # sample levels for the radius field
zs = [z_neck + (z_hem - 0.4 - z_neck) * k / (NZ - 1) for k in range(NZ)]


def axis_at(z):
    zz = max(z, z_hip)
    pts = [p for p in tverts if abs(p.z - zz) < 0.025]
    if not pts:
        return Vector((0, 0, zz))
    c = sum(pts, Vector()) / len(pts)
    return Vector((c.x, c.y, z))


axes = [axis_at(z) for z in zs]
# smooth the axis
for _ in range(6):
    axes = [axes[0]] + [(axes[i - 1] + axes[i] * 2 + axes[i + 1]) / 4 for i in range(1, NZ - 1)] + [axes[-1]]
hip_axis = axis_at(z_hip)


def dirv(a):
    t = 2 * math.pi * a / NA
    return Vector((math.sin(t), -math.cos(t), 0))   # a = 0 -> front (-Y), increases toward her left (+X)


R = [[None] * NA for _ in range(NZ)]
# radius field straight from the skin vertices (no rays): per level, per angle bin, the farthest torso/leg vertex
body_pts = [(body.matrix_world @ v.co) for v in body.data.vertices]
# dense samples on the skin triangles (the exported LOD is coarse: ~7.5k verts)
torso_pts = []
for poly in body.data.polygons:
    vs = list(poly.vertices)
    if sum(armw[i] for i in vs) / len(vs) >= 0.5:
        continue
    P = [body_pts[i] for i in vs]
    for t0 in range(1, len(P) - 1):
        A, B, C = P[0], P[t0], P[t0 + 1]
        n = max(1, int(max((B - A).length, (C - A).length) / 0.008))
        for i in range(n + 1):
            for j in range(n + 1 - i):
                u, v = i / n, j / n
                torso_pts.append(A + (B - A) * u + (C - A) * v)
bands = {}
print('pts', len(body_pts), 'torso', len(torso_pts), 'z', min(q.z for q in body_pts), max(q.z for q in body_pts), 'x', min(q.x for q in body_pts), max(q.x for q in body_pts), 'y', min(q.y for q in body_pts), max(q.y for q in body_pts))
for p in torso_pts:
    k = int(round((z_neck - p.z) / (z_neck - zs[-1]) * (NZ - 1)))
    for kk in (k - 1, k, k + 1):
        if 0 <= kk < NZ:
            bands.setdefault(kk, []).append(p)
for k, z in enumerate(zs):
    c = axes[k] if z > z_hip else Vector((hip_axis.x, hip_axis.y, z))
    for p in bands.get(k, []):
        dx, dy = p.x - c.x, p.y - c.y
        th = math.atan2(dx, -dy) % (2 * math.pi)
        a = int(th / (2 * math.pi) * NA) % NA
        r = math.hypot(dx, dy)
        if R[k][a] is None or r > R[k][a]:
            R[k][a] = r
    row = R[k]
    known = [a for a in range(NA) if row[a] is not None]
    if not known:
        R[k] = None; continue
    for a in range(NA):           # fill misses from the circular neighbours
        if row[a] is None:
            b = min(known, key=lambda q: min(abs(q - a), NA - abs(q - a)))
            row[a] = row[b]
    m = [max(row[(a + o) % NA] for o in range(-5, 6)) for a in range(NA)]   # wrap (convex-ish)
    for _ in range(4):
        m = [(m[(a - 1) % NA] + 2 * m[a] + m[(a + 1) % NA]) / 4 for a in range(NA)]
    R[k] = m

# levels without any hit copy the nearest level that has one
good = [k for k in range(NZ) if R[k] is not None]
print('empty at z', [round(zs[k],2) for k in range(NZ) if R[k] is None][::5])
print('empty levels', NZ - len(good))
for k in range(NZ):
    if R[k] is None:
        R[k] = list(R[min(good, key=lambda q: abs(q - k))])

FLARE = 0.035                              # column skirt (was 0.12: a bell that hid her height)
# ease + hang: below the armpit the cloth never goes back in; below the hips it flares
for k, z in enumerate(zs):
    ease = 0.012 if z > z_neck - 0.05 else (0.016 if z > z_hip else 0.02)     # fitted: close to the body down to the hips
    for a in range(NA):
        r = R[k][a] + ease
        if z < z_hip and k > 0:          # only the skirt hangs (never goes back in); the bodice follows the waist
            r = max(r, R[k - 1][a] * 0.997)
        if z < z_hip:
            r += (zs[k - 1] - z) * FLARE
        R[k][a] = r
# the drape is fuller at the back and sides than at the chest front
for k, z in enumerate(zs):
    if z < z_arm:
        f = min(1.0, (z_arm - z) / 0.5)
        R[k] = [R[k][a] + f * 0.0 * (1 - math.cos(2 * math.pi * a / NA)) / 2 for a in range(NA)]   # (fuller back: off, fitted)


def radius(a, z):
    if z <= zs[-1]:
        k = NZ - 1
        return R[k][a] + (zs[-1] - z) * FLARE
    t = (z_neck - z) / (z_neck - zs[-1]) * (NZ - 1)
    k = min(NZ - 2, max(0, int(t))); f = t - k
    return R[k][a] * (1 - f) + R[k + 1][a] * f


def axis(z):
    if z <= z_hip:
        return Vector((hip_axis.x, hip_axis.y, z))
    t = (z_neck - z) / (z_neck - zs[-1]) * (NZ - 1)
    k = min(NZ - 2, max(0, int(t))); f = t - k
    c = axes[k] * (1 - f) + axes[k + 1] * f
    return Vector((c.x, c.y, z))


# folds: a few families of sinusoids around, twisting with height, amplitude growing toward the hem
FOLDS = [(rnd.randint(7, 9), rnd.uniform(0, 6.3), rnd.uniform(-1.4, 1.4), 1.0),
         (rnd.randint(12, 15), rnd.uniform(0, 6.3), rnd.uniform(-2.5, 2.5), 0.55),
         (rnd.randint(19, 23), rnd.uniform(0, 6.3), rnd.uniform(-3, 3), 0.3)]


def fold(th, z):
    s = 0
    for n, ph, tw, amp in FOLDS:
        s += amp * math.sin(n * th + ph + tw * z + 0.6 * noise.noise(Vector((th * 1.3, z * 2.0, 3.1))))
    s /= 1.85
    s = math.copysign(abs(s) ** 0.75, s)          # rounder ridges, deeper valleys
    hang = max(0.0, min(1.0, (z_hip + 0.05 - z) / (z_hip + 0.05 - z_hem)))      # folds grow from the hips down
    chest = max(0.0, 1 - abs(z - (z_neck - 0.12)) / 0.12) * 0.25   # light drag wrinkles under the collar
    return s * (0.0025 + 0.042 * hang ** 1.3) + chest * 0.006 * math.sin(th * 26 + z * 40)


# hem: ragged, with a few deep V rips
rips = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.12, 0.42), rnd.uniform(0.05, 0.12)) for _ in range(6)]
# long narrow vertical shreds (lengthen the legs)
rips += [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.15, 0.5), rnd.uniform(0.022, 0.05)) for _ in range(14)]


def hem(th):
    h = z_hem + 0.05 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, 0.5))) + 0.03 * abs(noise.noise(Vector((math.cos(th) * 9, math.sin(th) * 9, 1.7))))
    h += 0.018 * abs(math.sin(th * 37 + 1.1)) ** 3
    for c, depth, w in rips:
        d = abs((th - c + math.pi) % (2 * math.pi) - math.pi)
        if d < w:
            h += depth * (1 - d / w) ** 1.6
    return h


def sleeve(side):
    sh, el, wr = J('upperarm_' + side), J('lowerarm_' + side), J('hand_' + side)
    pts = [sh + (sh - el).normalized() * 0.04, sh, el, el.lerp(wr, 0.2)]      # ends just below the elbow
    L = [0]
    for k in range(1, 4):
        L.append(L[-1] + (pts[k] - pts[k - 1]).length)
    NS, NRING = 48, 44
    sg = 1 if side == 'l' else -1
    arm_pts = [q for q, w in zip(body_pts, armw) if w > 0.5 and q.x * sg > 0.1]
    sv, sf, suv = [], [], []
    up = Vector((0, 0, 1))
    # soft ragged hem: smooth noise + 2 rounded notches (per-column random offsets made stiff spikes)
    notches = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.018, 0.035), rnd.uniform(0.3, 0.55)) for _ in range(2)]
    sd = rnd.uniform(0, 50)
    tears = []
    for j in range(NS + 1):
        ph = 2 * math.pi * j / NS
        t_ = 0.006 + 0.007 * (noise.noise(Vector((math.cos(ph) * 1.6, math.sin(ph) * 1.6, sd))) + 1) + 0.003 * (noise.noise(Vector((math.cos(ph) * 5, math.sin(ph) * 5, sd + 3))) + 1)
        for c, depth, w in notches:
            d = abs((ph - c + math.pi) % (2 * math.pi) - math.pi)
            if d < w:
                t_ += depth * (0.5 + 0.5 * math.cos(math.pi * d / w))
        tears.append(t_)
    tears[NS] = tears[0]
    for i in range(NRING + 1):
        s = i / NRING * L[-1]
        k = 1 if s <= L[1] else (2 if s <= L[2] else 3)
        f = (s - L[k - 1]) / (L[k] - L[k - 1])
        c = pts[k - 1].lerp(pts[k], f)
        ax = (pts[k] - pts[k - 1]).normalized()
        b1 = ax.cross(up).normalized(); b2 = b1.cross(ax).normalized()
        u = s / L[-1]
        near = [((q - c) - ax * (q - c).dot(ax)).length for q in arm_pts if abs((q - c).dot(ax)) < 0.02]
        ring_r = max(near) if near else 0.05
        for j in range(NS + 1):
            ph = 2 * math.pi * j / NS
            d = b1 * math.cos(ph) + b2 * math.sin(ph)
            r = min(ring_r, 0.09)
            r += 0.012 + 0.008 * u ** 1.6
            fz = 0.6 * math.sin(ph * 9 + u * 6 + (0 if side == 'l' else 2)) + 0.4 * math.sin(ph * 15 + u * 11 + 1.3)
            fz += 0.5 * noise.noise(Vector((math.cos(ph) * 2, math.sin(ph) * 2, u * 4 + (0 if side == 'l' else 7))))
            r += (0.002 + 0.012 * u ** 1.5) * fz
            sag = Vector((0, 0, -0.012 * u ** 2)) * max(0.0, -math.sin(ph))
            uu = min(1.0, u + (tears[j] / L[-1] if i == NRING else 0)) if False else u
            p = c + d * r + sag
            if i == NRING:
                p -= ax * tears[j]
            sv.append(p)
            suv.append((ph / (2 * math.pi), s / 0.6))
    for i in range(NRING):
        for j in range(NS):
            v0 = i * (NS + 1) + j
            sf.append((v0, v0 + 1, v0 + NS + 2, v0 + NS + 1) if side == 'l' else (v0, v0 + NS + 1, v0 + NS + 2, v0 + 1))
    m = bpy.data.meshes.new('Sleeve_' + side)
    m.from_pydata([tuple(v) for v in sv], [], sf)
    o = bpy.data.objects.new('Sleeve_' + side, m)
    bpy.context.scene.collection.objects.link(o)
    o['uvs'] = [x for uvp in suv for x in uvp]
    return o, suv


# ===================== layered outfit (appended after the body field of hunter_robe.py) =====================
# Pieces (material slots): 0 Linen (underdress + sleeves), 1 Bodice, 2 Wool (overskirt), 3 Leather (belt, buckle, laces),
# 4 Bandage. UV0 = tiling (u = angle * k, v = metres / 0.6); UV1 = layout atlas for blood + seams (T_HunterOutfitFX).
import numpy as np
SLOTS = ['Linen', 'Bodice', 'Wool', 'Leather', 'Bandage']
z_bust = J('spine_04').z - 0.03            # top of the bodice (under the bust)
z_waist = z_hip + 0.05                     # overskirt waist / belt
print('bust %.3f waist %.3f' % (z_bust, z_waist))
pieces = []                                # (object, piece name)


def radius_th(th, z):
    a = (th % (2 * math.pi)) / (2 * math.pi) * NA
    a0 = int(a) % NA; f = a - int(a)
    return radius(a0, z) * (1 - f) + radius((a0 + 1) % NA, z) * f


def mk(name, verts, faces, uv0, uv1, slot, piece):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    l0 = me.uv_layers.new(name='UVMap'); l1 = me.uv_layers.new(name='Layout')
    for poly in me.polygons:
        poly.use_smooth = True
        poly.material_index = slot
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            l0.data[li].uv = uv0[vi]; l1.data[li].uv = uv1[vi]
    for s in SLOTS:
        me.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
    pieces.append((o, piece))
    return o


def grid(name, NU, NV, fn, slot, piece, rect, closed, skip=None):
    """fn(i/NU, j/NV) -> (point, uv0). rect = layout (u0, v0, u1, v1). closed: last column = first."""
    V, U0, U1, F = [], [], [], []
    for j in range(NV + 1):
        for i in range(NU + 1):
            if closed and i == NU:
                p, uv = fn(1.0, j / NV)
                p = V[j * (NU + 1)].copy()
            else:
                p, uv = fn(i / NU, j / NV)
            V.append(p); U0.append(uv)
            U1.append((rect[0] + (rect[2] - rect[0]) * i / NU, rect[3] - (rect[3] - rect[1]) * j / NV))
    for j in range(NV):
        for i in range(NU):
            if skip and skip(i, j):
                continue
            v0 = j * (NU + 1) + i
            F.append((v0, v0 + NU + 1, v0 + NU + 2, v0 + 1))
    return mk(name, V, F, U0, U1, slot, piece)


def bvh_of(objs):
    bm_ = bmesh.new()
    for o in objs:
        bm_.from_mesh(o.data)
    return BVHTree.FromBMesh(bm_)


def outer_r(bvh, th, z, far=0.7):
    """Distance from the axis to the outermost surface of bvh along angle th at height z (None if missed)."""
    c = axis(z); d = Vector((math.sin(th), -math.cos(th), 0))
    hit = bvh.ray_cast(c + d * far, -d, far)
    return (hit[0] - c).length if hit[0] is not None else None


def push_out(p, min_d, bvh=None):
    near = (bvh or bvh_torso).find_nearest(p)
    if near[0] is not None:
        q, nrm = near[0], near[1]
        if (p - q).dot(nrm) < min_d:
            return q + nrm * min_d
    return p


# ---------- 1. underdress (linen): the fitted robe, with gathers at the neckline
NR, NAU = 150, NA


def under_fn(u, t):
    th = 2 * math.pi * u
    zb = hem(th)
    z = z_neck + (zb - z_neck) * t
    neck = max(0.0, 1 - (z_neck - z) / 0.11)
    r = radius_th(th, z) + fold(th, z) + neck * 0.0035 * math.sin(th * 72) - neck * 0.004
    p = axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r
    if z > z_crotch:
        p = push_out(p, 0.008)
    return p, (u * 3.0, (z_neck - z) / 0.6)


def under_skip(i, j):
    th = 2 * math.pi * (i + 0.5) / NAU
    z = z_neck + (z_hem - z_neck) * (j / NR)
    for c, sz, w in SLASHES:
        if abs(z - sz) < 0.006 and abs((th - c + math.pi) % (2 * math.pi) - math.pi) * 0.3 < w:
            return j > 2
    return False


SLASHES = [(rnd.uniform(0.3, 1.0) * math.pi * (1 if i % 2 else -1), rnd.uniform(z_bust + 0.02, z_arm - 0.03), rnd.uniform(0.05, 0.1)) for i in range(3)]
under = grid('Under', NAU, NR, under_fn, 0, 'under', (0.0, 0.0, 0.6, 1.0), True, under_skip)

# ---------- 2. sleeves (linen), as before, with their own layout rects
for side, rect in (('l', (0.6, 0.0, 0.7, 0.35)), ('r', (0.7, 0.0, 0.8, 0.35))):
    o, suv = sleeve(side)
    me_ = o.data
    l0 = me_.uv_layers.new(name='UVMap'); l1 = me_.uv_layers.new(name='Layout')
    NS_, NRING_ = 48, 44
    for poly in me_.polygons:
        poly.use_smooth = True; poly.material_index = 0
        for li in poly.loop_indices:
            vi = me_.loops[li].vertex_index
            jj, ii = divmod(vi, NS_ + 1)
            l0.data[li].uv = suv[vi]
            l1.data[li].uv = (rect[0] + (rect[2] - rect[0]) * ii / NS_, rect[3] - (rect[3] - rect[1]) * jj / NRING_)
    for s in SLOTS:
        me_.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
    pieces.append((o, 'sleeve_' + side))

# ---------- 3. bodice: stiff, boned, open at the front with a laced gap; pointed at the front bottom
GAP = 0.11                                  # half-angle of the front opening (rad)


def bod_bottom(th):
    d = abs((th + math.pi) % (2 * math.pi) - math.pi)          # 0 at front
    return z_hip - 0.01 - 0.06 * max(0.0, 1 - d / 0.9) ** 1.5


def bod_fn(u, t):
    th = GAP + (2 * math.pi - 2 * GAP) * u
    z = z_bust + (bod_bottom(th) - z_bust) * t
    bone = 0.0016 * abs(math.sin(th * 7)) ** 6
    r = radius_th(th, z) - fold(th, z) * 0 + 0.006 + bone
    p = axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r
    p = push_out(p, 0.014)
    return p, (th / (2 * math.pi) * 2.0, (z_bust - z) / 0.6)


bodice = grid('Bodice', 90, 26, bod_fn, 1, 'bodice', (0.8, 0.0, 1.0, 0.2), False)

# laces: crossing cords between eyelets on the two front edges
lace_v, lace_f, lace_u0, lace_u1 = [], [], [], []


def tube(a, b, r, n=5):
    ax = (b - a).normalized()
    t1 = ax.cross(Vector((0, 0, 1)))
    if t1.length < 1e-4:
        t1 = ax.cross(Vector((1, 0, 0)))
    t1.normalize(); t2 = ax.cross(t1)
    base = len(lace_v)
    for end in (a, b):
        for k in range(n):
            ang = 2 * math.pi * k / n
            lace_v.append(end + (t1 * math.cos(ang) + t2 * math.sin(ang)) * r)
            lace_u0.append((k / n, 0)); lace_u1.append((0.81, 0.96))
    for k in range(n):
        k2 = (k + 1) % n
        lace_f.append((base + k, base + k2, base + n + k2, base + n + k))


def edge_pt(side, z):
    th = GAP * side if side > 0 else 2 * math.pi - GAP
    th_ = GAP + 0.03 if side > 0 else 2 * math.pi - GAP - 0.03
    r = radius_th(th_, z) + 0.009
    return push_out(axis(z) + Vector((math.sin(th_), -math.cos(th_), 0)) * r, 0.016)


zz = z_bust - 0.02
eyes = []
while zz > bod_bottom(0) + 0.025:
    eyes.append(zz); zz -= 0.032
for k in range(len(eyes) - 1):
    a1, b1 = edge_pt(1, eyes[k]), edge_pt(-1, eyes[k + 1])
    a2, b2 = edge_pt(-1, eyes[k]), edge_pt(1, eyes[k + 1])
    mid = (a1 + b1) / 2; mid2 = (a2 + b2) / 2
    out = Vector((mid.x, mid.y, 0)) - Vector((axis(mid.z).x, axis(mid.z).y, 0))
    bump = out.normalized() * 0.003
    tube(a1, mid + bump, 0.0022); tube(mid + bump, b1, 0.0022)
    tube(a2, mid2 - bump * 0.3, 0.0022); tube(mid2 - bump * 0.3, b2, 0.0022)
# the loose ends hanging from the bottom eyelets
bot = edge_pt(1, eyes[-1])
tube(bot, bot + Vector((0.01, -0.012, -0.14)), 0.0022); tube(edge_pt(-1, eyes[-1]), edge_pt(-1, eyes[-1]) + Vector((-0.02, -0.01, -0.17)), 0.0022)
mk('Laces', lace_v, lace_f, lace_u0, lace_u1, 3, 'laces')

# ---------- 4. overskirt (wool): from the waist, open at her right front, short in front, long at the back
OPEN0, OPEN1 = -1.55, -0.2                 # opening (her right front)
FOLDS2 = [(rnd.randint(6, 8), rnd.uniform(0, 6.3), rnd.uniform(-1, 1), 1.0), (rnd.randint(11, 14), rnd.uniform(0, 6.3), rnd.uniform(-2, 2), 0.5)]
orips = [(rnd.uniform(0, 2 * math.pi), rnd.uniform(0.1, 0.3), rnd.uniform(0.05, 0.1)) for _ in range(5)]


def over_hem(th):
    d = abs((th + math.pi) % (2 * math.pi) - math.pi)            # 0 front .. pi back
    h = z_knee - 0.12 + (z_hem + 0.08 - (z_knee - 0.12)) * (d / math.pi) ** 0.8
    h += 0.035 * noise.noise(Vector((math.cos(th) * 3, math.sin(th) * 3, 4.2))) + 0.015 * abs(math.sin(th * 41))
    for c, depth, w in orips:
        dd = abs((th - c + math.pi) % (2 * math.pi) - math.pi)
        if dd < w:
            h += depth * (1 - dd / w) ** 1.5
    return h


def over_fn(u, t):
    th = OPEN1 + (2 * math.pi - (OPEN1 - OPEN0)) * u
    z = z_waist + (over_hem(th) - z_waist) * t
    s = sum(amp * math.sin(n * th + ph + tw * z) for n, ph, tw, amp in FOLDS2) / 1.5
    s = math.copysign(abs(s) ** 0.7, s)
    hang = max(0.0, min(1.0, (z_waist - z) / (z_waist - z_hem)))
    pleat = max(0.0, 1 - (z_waist - z) / 0.14) * 0.005 * math.sin(th * 46)
    r = radius_th(th, max(z, z_hip - 0.02)) + 0.016 + (z_hip - z) * 0.05 * (z < z_hip) + s * (0.004 + 0.05 * hang ** 1.2) + pleat
    # the free edges at the opening fall a little forward and curl
    edge = min(u, 1 - u)
    r += 0.012 * max(0.0, 1 - edge / 0.03)
    p = axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r
    if z > z_crotch:
        p = push_out(p, 0.022)
    return p, (u * 3.5, (z_waist - z) / 0.6)


bvh_under = bvh_of([under])
_over_fn0 = over_fn


def over_fn(u, t):                          # keep the wool at least 6 mm outside the underdress folds
    p, uv = _over_fn0(u, t)
    c = axis(p.z); d = Vector((p.x - c.x, p.y - c.y, 0))
    th = math.atan2(d.x, -d.y)
    ru = outer_r(bvh_under, th, p.z)
    if ru is not None and d.length < ru + 0.006:
        p = c + d.normalized() * (ru + 0.006) + Vector((0, 0, 0))
        p.z = c.z
    return p, uv


overskirt = grid('Overskirt', 110, 90, over_fn, 2, 'overskirt', (0.8, 0.2, 1.0, 0.85), False)
bvh_layers = bvh_of([under, bodice, overskirt, bpy.data.objects['Laces']])


def belt_r(th, z):                          # rests on the outermost layer (max over a small arc: no dips into pleats)
    rs = [outer_r(bvh_layers, th + k * 0.025, z) for k in (-2, -1, 0, 1, 2)]
    rs = [r for r in rs if r is not None]
    return (max(rs) if rs else radius_th(th, z) + 0.03) + 0.004

# ---------- 5. belt (leather), slightly lower on her left hip, with a buckle and a hanging tail
BW = 0.05


def belt_z(th):
    return z_waist + 0.005 - 0.022 * math.sin(th) * 0.5 - 0.012


def belt_fn(u, t):
    th = 2 * math.pi * u
    z = belt_z(th) - BW * t
    r = max(belt_r(th, belt_z(th)), belt_r(th, belt_z(th) - BW))      # one radius across the width: a flat strap
    p = axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r
    return p, (u * 4.0, t * BW / 0.6)


belt = grid('Belt', 96, 3, belt_fn, 3, 'belt', (0.8, 0.85, 1.0, 0.9), True)
# buckle: a square ring (4 thin boxes) on the front left
bk_v, bk_f, bk_u0, bk_u1 = [], [], [], []
thb = 0.32
cb = axis(belt_z(thb) - BW / 2) + Vector((math.sin(thb), -math.cos(thb), 0)) * (max(belt_r(thb, belt_z(thb)), belt_r(thb, belt_z(thb) - BW)) + 0.006)
nb = Vector((math.sin(thb), -math.cos(thb), 0)); tb = Vector((math.cos(thb), math.sin(thb), 0)); ub = Vector((0, 0, 1))


def box(c, sx, sy, sz):
    base = len(bk_v)
    for dx in (-1, 1):
        for dy in (-1, 1):
            for dz in (-1, 1):
                bk_v.append(c + tb * dx * sx + ub * dy * sy + nb * dz * sz); bk_u0.append((0.5 + dx * 0.5, 0.5 + dy * 0.5)); bk_u1.append((0.85, 0.875))
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bk_f.append(tuple(base + i for i in f))


W, H, T = 0.034, 0.034, 0.004
box(cb + ub * (H - T), W, T, T); box(cb - ub * (H - T), W, T, T); box(cb + tb * (W - T), T, H, T); box(cb - tb * (W - T), T, H, T)
box(cb, 0.002, H * 0.9, T * 1.4)            # prong
mk('Buckle', bk_v, bk_f, bk_u0, bk_u1, 3, 'buckle')


def tail_fn(u, t):
    th = thb + 0.12 + 0.05 * u
    z = belt_z(thb) - 0.004 - 0.2 * t
    r0 = outer_r(bvh_layers, th, z)
    r = (r0 if r0 is not None else radius_th(th, max(z, z_hip - 0.05)) + 0.03) + 0.007 + 0.006 * t
    p = axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r + Vector((0, 0, 0))
    return p, (u * 0.2, t * 0.2 / 0.6)


grid('BeltTail', 3, 10, tail_fn, 3, 'belt', (0.8, 0.9, 0.82, 0.95), False)

# ---------- 6. bandages: helix strips around her left forearm and her right shin, one loose tail each
leg_pts = [q for q, w in zip(body_pts, armw) if w < 0.5]


def bandage(name, a, b, pts, turns, width, rect):
    ax = (b - a).normalized(); L = (b - a).length
    t1 = ax.cross(Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))).normalized(); t2 = ax.cross(t1)
    NU, NV = int(turns * 40), 3
    near_r = {}

    def lim_r(s):
        k = round(s * 20)
        if k not in near_r:
            c = a + ax * (L * k / 20)
            ds = [((q - c) - ax * (q - c).dot(ax)).length for q in pts if abs((q - c).dot(ax)) < 0.015 and (q - c).length < 0.12]
            near_r[k] = max(ds) if ds else 0.045
        return near_r[k]

    def fn(u, t):
        ang = 2 * math.pi * turns * u
        s = u * (1 - width / L) + t * width / L * 0.95
        c = a + ax * (L * s)
        d = t1 * math.cos(ang) + t2 * math.sin(ang)
        r = lim_r(s) + 0.004 + 0.0025 * u + 0.0015 * math.sin(ang * 3 + u * 9)
        return c + d * r, (u * turns * 0.4, t)
    grid(name, NU, NV, fn, 4, 'bandage', rect, False)
    # loose tail hanging from the last turn
    end_ang = 2 * math.pi * turns
    p0 = a + ax * (L * (1 - width / L)) + (t1 * math.cos(end_ang) + t2 * math.sin(end_ang)) * (lim_r(1.0) + 0.006)

    def tail(u, t):
        return p0 + Vector((0, 0, -0.13 * t)) + (t1 * math.cos(end_ang) + t2 * math.sin(end_ang)) * (0.01 * t) + ax * (width * (u - 0.5) * 0.8) + Vector((0.006 * math.sin(t * 7), 0, 0)), (u, t)
    grid(name + 'Tail', 2, 8, tail, 4, 'bandage', (rect[0], rect[1], rect[0] + 0.01, rect[3]), False)


wr_l, el_l = J('hand_l'), J('lowerarm_l')
arm_l_pts = [q for q, w in zip(body_pts, armw) if w > 0.5 and q.x > 0.1]
bandage('BandArm', wr_l + (el_l - wr_l).normalized() * 0.015, wr_l + (el_l - wr_l).normalized() * 0.17, arm_l_pts, 4.5, 0.04, (0.8, 0.95, 0.9, 1.0))
an_r, kn_r = J('foot_r'), J('calf_r')
bandage('BandLeg', an_r + (kn_r - an_r).normalized() * 0.06, an_r + (kn_r - an_r).normalized() * 0.26, [q for q in leg_pts if q.x < 0], 5, 0.045, (0.9, 0.95, 1.0, 1.0))
print('pieces', [p for _, p in pieces])

# ===================== weights, FX texture (blood + seams), colours, thickness, export =====================
OUTFIT = 'SKM_HunterOutfit'
FX = 4096


def transfer(o, src):
    for x in bpy.data.objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new('wt', 'DATA_TRANSFER')
    mod.object = src
    mod.use_object_transform = True
    mod.use_vert_data = True
    mod.data_types_verts = {'VGROUP_WEIGHTS'}
    mod.vert_mapping = 'POLYINTERP_NEAREST'
    mod.layers_vgroup_select_src = 'ALL'
    mod.layers_vgroup_select_dst = 'NAME'
    bpy.ops.object.datalayout_transfer(modifier='wt')
    bpy.ops.object.modifier_apply(modifier='wt')


torso_me = bpy.data.meshes.new('TorsoSrc')
bm_t2 = bmesh.new(); bm_t2.from_mesh(body.data)
bm_t2.verts.ensure_lookup_table()
bmesh.ops.delete(bm_t2, geom=[v for v in bm_t2.verts if armw[v.index] > 0.4], context='VERTS')
bm_t2.to_mesh(torso_me)
torso_src = bpy.data.objects.new('TorsoSrc', torso_me)
torso_src.matrix_world = body.matrix_world
bpy.context.scene.collection.objects.link(torso_src)
for g in body.vertex_groups:
    torso_src.vertex_groups.new(name=g.name)
bpy.context.view_layer.update()


def skirt_weights(ob):
    names = [g.name for g in ob.vertex_groups]
    for nm in ('pelvis', 'thigh_l', 'thigh_r'):
        if nm not in names:
            ob.vertex_groups.new(name=nm)
    for v in ob.data.vertices:
        z = v.co.z
        if z > z_hip + 0.08:
            continue
        blend = min(1.0, (z_hip + 0.08 - z) / 0.16)
        s = min(0.55, max(0.0, (z_hip - z) / (z_hip - z_knee)) * 0.55)
        wl = 0.5 + 0.5 * math.tanh((v.co.x - hip_axis.x) / 0.07)
        proc = {'pelvis': 1 - s, 'thigh_l': s * wl, 'thigh_r': s * (1 - wl)}
        old = {ob.vertex_groups[g.group].name: g.weight for g in v.groups}
        for g in list(v.groups):
            ob.vertex_groups[g.group].remove([v.index])
        for k in set(old) | set(proc):
            w = old.get(k, 0) * (1 - blend) + proc.get(k, 0) * blend
            if w > 0.001:
                ob.vertex_groups[k].add([v.index], w, 'REPLACE')


for o, pc in pieces:
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=0.0002)
    bm_.to_mesh(o.data); bm_.free()
    if pc.startswith('sleeve') or pc == 'bandage':
        transfer(o, body)
    else:
        transfer(o, torso_src)
    if pc in ('under', 'overskirt'):
        skirt_weights(o)

# ---------- FX texture in the Layout UV: R blood, G dark blood (rims, thick), B seam groove, A stitch thread
rng = np.random.default_rng(SEED)


def vnoise(P, scale, seed=0):
    """3D value noise (numpy), P (n,3) metres."""
    Q = P * scale + seed * 17.13
    i = np.floor(Q); f = Q - i
    f = f * f * (3 - 2 * f)

    def h(ix, iy, iz):
        n = np.sin(ix * 127.1 + iy * 311.7 + iz * 74.7 + seed) * 43758.5453
        return n - np.floor(n)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * h(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz)
    return out


def fbm(P, scale, seed=0):
    return (vnoise(P, scale, seed) * 0.55 + vnoise(P, scale * 2.3, seed + 1) * 0.3 + vnoise(P, scale * 5.1, seed + 2) * 0.15)


# outfit BVH for the spray
bm_o = bmesh.new()
for o, pc in pieces:
    if pc in ('laces', 'buckle'):
        continue
    tmp = bmesh.new(); tmp.from_mesh(o.data)
    me_tmp = bpy.data.meshes.new('tmp'); tmp.to_mesh(me_tmp); tmp.free()
    bm_o.from_mesh(me_tmp)
bvh_o = BVHTree.FromBMesh(bm_o)

drops = []      # (centre, axis, r, elong)
drips = []      # (top, length, width, wobble seed)
# arterial sprays from victims in front of her: each a cone of drops hitting her front
EVENTS = [((-0.5, -0.75, 1.42), (0.4, 1.0, -0.05), 0.16, 420), ((0.02, -0.9, 1.38), (0.0, 1.0, 0.02), 0.13, 380),
          ((0.25, -0.9, 1.45), (-0.05, 1.0, -0.15), 0.22, 260), ((-0.3, -0.8, 1.05), (0.25, 1.0, 0.1), 0.25, 220),
          ((0.1, -0.7, 0.55), (-0.1, 1.0, 0.25), 0.3, 160), ((0.6, -0.4, 1.25), (-1.0, 0.6, -0.05), 0.18, 140)]
for (ox, oy, oz), dvec, cone, n in EVENTS:
    O = Vector((ox, oy, oz)); D0 = Vector(dvec).normalized()
    for k in range(n):
        D = (D0 + Vector(rng.normal(0, cone, 3))).normalized()
        hit, nrm, idx, dist = bvh_o.ray_cast(O, D, 3.0)
        if hit is None:
            continue
        if nrm.dot(D) > 0:
            nrm = -nrm
        r = float(np.clip(0.0008 * rng.pareto(1.5) + 0.0005, 0.0005, 0.016))
        cosang = max(0.25, -nrm.dot(D))
        tang = (D - nrm * D.dot(nrm))
        ax = tang.normalized() if tang.length > 1e-4 else Vector((0, 0, -1))
        drops.append((hit, ax, r, min(4.0, 1 / cosang)))
        for s_ in range(int(rng.integers(0, 4))):                    # satellites thrown ahead of the drop
            off = ax * (r * rng.uniform(2, 6)) + nrm.cross(ax) * (r * rng.normal(0, 1.2))
            drops.append((hit + off, ax, r * rng.uniform(0.15, 0.35), 1.5))
        if r > 0.0032 and abs(nrm.z) < 0.6 and rng.random() < 0.65:
            drips.append((hit, float(rng.uniform(0.03, 0.16)), r * 0.55, float(rng.random() * 9)))
# fine mist
for k in range(900):
    D = (Vector((0, 1, 0)) + Vector(rng.normal(0, 0.5, 3))).normalized()
    O = Vector((rng.uniform(-0.3, 0.3), -0.8, rng.uniform(0.4, 1.6)))
    hit, nrm, idx, dist = bvh_o.ray_cast(O, D, 3.0)
    if hit is not None:
        drops.append((hit, Vector((0, 0, -1)), float(rng.uniform(0.00025, 0.0007)), 1.2))
# hand wipe on the overskirt, front left thigh: 4 fingers dragged down and toward the side
wipes = []
for f_ in range(4):
    th0 = 0.28 + f_ * 0.095
    z0 = z_hip - 0.04 - f_ * 0.01
    pts_ = []
    for s in np.linspace(0, 1, 14):
        th = th0 + 0.18 * s; z = z0 - 0.2 * s - 0.03 * s * s
        r = radius_th(th, max(z, z_hip - 0.02)) + 0.03
        pts_.append(axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r)
    wipes.append((pts_, 0.0065 - f_ * 0.0006))
uwipes = []                                 # her right hand pressed on the right thigh (underdress, in the opening), dragged down
for f_ in range(4):
    th0 = -0.62 + f_ * 0.085
    z0 = z_hip - 0.08 - abs(f_ - 1.5) * 0.012
    pts_ = []
    for s in np.linspace(0, 1, 16):
        th = th0 - 0.05 * s; z = z0 - 0.32 * s
        r = radius_th(th, max(z, z_hip - 0.02)) + 0.02
        pts_.append(axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r)
    uwipes.append((pts_, 0.0075 - abs(f_ - 1.5) * 0.0008))
for th0 in (0.9, 2.3, -2.5):                # drag streaks: broad, long, fading toward the hem
    pts_ = []
    for s in np.linspace(0, 1, 20):
        th = th0 + 0.06 * math.sin(s * 3); z = z_hip - 0.1 - 0.6 * s
        r = radius_th(th, max(z, z_hip - 0.02)) + 0.04
        pts_.append(axis(z) + Vector((math.sin(th), -math.cos(th), 0)) * r)
    wipes.append((pts_, 0.014))
print('drops', len(drops), 'drips', len(drips))
DC = np.array([tuple(d[0]) for d in drops]); DA = np.array([tuple(d[1]) for d in drops])
DR = np.array([d[2] for d in drops]); DE = np.array([d[3] for d in drops])
DRP = [(np.array(tuple(t)), L, w, sd) for t, L, w, sd in drips]


def seam_line(dist, w=0.0014):
    return np.exp(-(dist / w) ** 2)


def stitch(dist, along, off=0.004, pitch=0.0055):
    dash = ((along / pitch) % 1.0) < 0.62
    return np.exp(-((np.abs(dist) - off) / 0.0006) ** 2) * dash


img = np.zeros((FX, FX, 4), dtype=np.float32)
# per-piece data for evaluation
NB = len(pieces)
for o, pc in pieces:
    me_ = o.data
    l0 = me_.uv_layers['UVMap'].data; l1 = me_.uv_layers['Layout'].data
    V = np.array([tuple(v.co) for v in me_.vertices]); Nn = np.array([tuple(v.normal) for v in me_.vertices])
    for poly in me_.polygons:
        li = list(poly.loop_indices); vi = [me_.loops[l].vertex_index for l in li]
        for t0 in range(1, len(li) - 1):
            ids = (0, t0, t0 + 1)
            U = np.array([tuple(l1[li[i]].uv) for i in ids]) * FX
            U0 = np.array([tuple(l0[li[i]].uv) for i in ids])
            Pv = V[[vi[i] for i in ids]]; Nv = Nn[[vi[i] for i in ids]]
            x0, y0 = np.floor(U.min(0)).astype(int); x1, y1 = np.ceil(U.max(0)).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, FX - 1), min(y1, FX - 1)
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            a_, b_, c_ = U
            den = (b_[1] - c_[1]) * (a_[0] - c_[0]) + (c_[0] - b_[0]) * (a_[1] - c_[1])
            if abs(den) < 1e-9:
                continue
            w1 = ((b_[1] - c_[1]) * (gx - c_[0]) + (c_[0] - b_[0]) * (gy - c_[1])) / den
            w2 = ((c_[1] - a_[1]) * (gx - c_[0]) + (a_[0] - c_[0]) * (gy - c_[1])) / den
            w3 = 1 - w1 - w2
            m = (w1 >= -0.03) & (w2 >= -0.03) & (w3 >= -0.03)
            if not m.any():
                continue
            Wt = np.stack([w1[m], w2[m], w3[m]], 1)
            P = Wt @ Pv; N = Wt @ Nv; UV0 = Wt @ U0
            n = len(P)
            blood = np.zeros(n); dark = np.zeros(n); seam = np.zeros(n); st = np.zeros(n)
            # --- drops near this triangle
            cen = Pv.mean(0); ext = np.abs(Pv - cen).max() + 0.05
            sel = np.where(np.abs(DC - cen).max(1) < ext + DR * DE * 1.2)[0]
            for k in sel:
                d = P - DC[k]
                al = d @ DA[k]
                perp = np.linalg.norm(d - np.outer(al, DA[k]), axis=1)
                dist = np.sqrt((al / (DR[k] * DE[k])) ** 2 + (perp / DR[k]) ** 2)
                cov = np.clip((1 - dist) * DR[k] / 0.00035, 0, 1)
                blood = np.maximum(blood, cov)
                if DR[k] > 0.0012:
                    dark = np.maximum(dark, cov * (0.35 + 0.65 * np.exp(-((dist - 0.88) / 0.1) ** 2)))
            for top, L, w, sd in DRP:
                if abs(top[0] - cen[0]) > ext + 0.02 or abs(top[1] - cen[1]) > ext + 0.02 or cen[2] > top[2] + ext or cen[2] < top[2] - L - ext:
                    continue
                t = (top[2] - P[:, 2]) / L
                cx = top[0] + 0.0015 * np.sin(t * 7 + sd); cy = top[1]
                lat = np.hypot(P[:, 0] - cx, P[:, 1] - cy)
                ww = w * (1 - 0.6 * np.clip(t, 0, 1)) + 0.0004
                bulb = np.where(t > 0.92, 1.0 + 0.8 * np.clip(1 - np.abs(t - 0.98) / 0.06, 0, 1), 1.0)
                s_ = np.clip((1 - lat / (ww * bulb)) * 3, 0, 1) * (t >= 0) * (t <= 1.03)
                blood = np.maximum(blood, s_); dark = np.maximum(dark, s_ * 0.5)
            if pc in ('overskirt', 'under'):
                for pts_, w in (wipes if pc == 'overskirt' else uwipes):
                    for qa, qb in zip(pts_[:-1], pts_[1:]):
                        qa_, qb_ = np.array(tuple(qa)), np.array(tuple(qb))
                        ab = qb_ - qa_
                        tt = np.clip(((P - qa_) @ ab) / (ab @ ab), 0, 1)
                        dd = np.linalg.norm(P - (qa_ + np.outer(tt, ab)), axis=1)
                        fade = 1 - 0.7 * (pts_.index(qa) / len(pts_))
                        streak = np.clip((1 - dd / w) * 2.5, 0, 1) * fade * (0.6 + 0.4 * fbm(P, 180, 3))
                        blood = np.maximum(blood, streak); dark = np.maximum(dark, streak * 0.3)
            # --- soaks
            nz = fbm(P, 9, 1)
            if pc in ('under', 'overskirt'):
                hz = z_hem + 0.2 if pc == 'under' else None
                if pc == 'overskirt':
                    th_ = OPEN1 + (2 * math.pi - (OPEN1 - OPEN0)) * (UV0[:, 0] / 3.5)
                    hz = np.array([over_hem(t_) for t_ in th_]) + 0.16
                hz = hz + 0.35 * (fbm(P, 4, 8) - 0.5)                      # irregular tide line, not a band
                soak = np.clip((hz + 0.12 * (nz - 0.5) - P[:, 2]) / 0.05, 0, 1) * (0.55 + 0.45 * fbm(P, 30, 4))
                soak *= np.clip((fbm(P, 6, 7) - 0.35) * 3.0, 0, 1)        # whole stretches of hem stay dry
                blood = np.maximum(blood, soak); dark = np.maximum(dark, soak * 0.55)
            if pc.startswith('sleeve'):
                v1 = (Wt @ np.array([tuple(l1[li[i]].uv) for i in ids]))[:, 1]
                cuff = np.clip((0.05 + 0.03 * (nz - 0.5) - v1) / 0.02, 0, 1) * (0.6 + 0.4 * fbm(P, 30, 5))
                blood = np.maximum(blood, cuff); dark = np.maximum(dark, cuff * 0.5)
            if pc == 'bandage':
                bl = np.clip((fbm(P, 40, 6) - 0.45) * 4, 0, 1)
                blood = np.maximum(blood, bl * 0.8); dark = np.maximum(dark, bl * 0.25)
            # --- seams and stitches (from the tiling UV: angle and height)
            rad = np.hypot(P[:, 0] - hip_axis.x, P[:, 1] - hip_axis.y)
            if pc == 'under':
                th_ = UV0[:, 0] / 3.0 * 2 * math.pi; z_ = P[:, 2]
                for sth in (math.pi / 2, -math.pi / 2, math.pi, 0.5, -0.5, 2.6, -2.6):
                    dth = (th_ - sth + math.pi) % (2 * math.pi) - math.pi
                    dist = dth * rad
                    seam = np.maximum(seam, seam_line(dist)); st = np.maximum(st, stitch(dist, z_))
                dn = (z_neck - z_) - 0.022
                seam = np.maximum(seam, seam_line(dn, 0.0012)); st = np.maximum(st, stitch(dn, th_ * rad, 0.004))
            elif pc == 'bodice':
                th_ = UV0[:, 0] / 2.0 * 2 * math.pi; z_ = P[:, 2]
                for k in range(13):
                    sth = GAP + k * (2 * math.pi - 2 * GAP) / 12
                    dist = ((th_ - sth + math.pi) % (2 * math.pi) - math.pi) * rad
                    seam = np.maximum(seam, seam_line(dist, 0.0011)); st = np.maximum(st, stitch(dist, z_, 0.005, 0.005))
                dt = z_bust - z_; db = z_ - np.array([bod_bottom(t_) for t_ in th_])
                for dd in (dt, db):
                    seam = np.maximum(seam, seam_line(dd - 0.012, 0.0012) * 0.8); st = np.maximum(st, stitch(dd, th_ * rad, 0.007, 0.0045))
                for edge in (GAP, 2 * math.pi - GAP):            # eyelet facing along the front edges
                    dist = np.abs((th_ - edge + math.pi) % (2 * math.pi) - math.pi) * rad
                    st = np.maximum(st, stitch(dist, z_, 0.006, 0.0045))
            elif pc == 'overskirt':
                u = UV0[:, 0] / 3.5; z_ = P[:, 2]
                th_ = OPEN1 + (2 * math.pi - (OPEN1 - OPEN0)) * u
                for k in range(1, 7):
                    dist = (u - k / 7) * (2 * math.pi - (OPEN1 - OPEN0)) * rad
                    seam = np.maximum(seam, seam_line(dist)); st = np.maximum(st, stitch(dist, z_))
                dw = (z_waist - z_) - 0.03
                seam = np.maximum(seam, seam_line(dw, 0.0013)); st = np.maximum(st, stitch(dw, th_ * rad, 0.005))
                de = np.minimum(u, 1 - u) * (2 * math.pi - (OPEN1 - OPEN0)) * rad - 0.012      # hemmed front edges
                st = np.maximum(st, stitch(de, z_, 0.0, 0.006))
            elif pc == 'belt':
                tt = UV0[:, 1] * 0.6 / BW
                for e in (0.12, 0.88):
                    st = np.maximum(st, stitch((tt - e) * BW, UV0[:, 0] * 0.6 / 4 * 2 * math.pi * 0.2, 0.0, 0.006))
            elif pc.startswith('sleeve'):
                u = UV0[:, 0]; z_ = UV0[:, 1] * 0.6
                dist = ((u - 0.75 + 0.5) % 1.0 - 0.5) * 2 * math.pi * 0.06
                seam = np.maximum(seam, seam_line(dist)); st = np.maximum(st, stitch(dist, z_))
            ys, xs = gy[m].astype(int), gx[m].astype(int)
            rows = FX - 1 - ys
            for ch, val in enumerate((blood, dark, seam, st)):
                img[rows, xs, ch] = np.maximum(img[rows, xs, ch], val)
print('fx raster done')
open(OUT + '/outfit_fx.raw', 'wb').write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
# normal map from the seam groove (down) and the stitch thread (up)
H = -img[..., 2] * 1.0 + img[..., 3] * 0.7
dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * 3.0
dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * 3.0
Nm = np.stack([-dx, dy, np.ones_like(H)], 2); Nm /= np.linalg.norm(Nm, axis=2, keepdims=True)
open(OUT + '/outfit_fxn.raw', 'wb').write(((Nm * 0.5 + 0.5) * 255).astype(np.uint8).tobytes())

# ---------- vertex colours: G dirt, B how much the material may tear
TEAR = {'under': 0.12, 'overskirt': 0.15, 'bodice': 0.04, 'laces': 0.0, 'belt': 0.0, 'buckle': 0.0, 'bandage': 0.3}
for o, pc in pieces:
    me_ = o.data
    ca = me_.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    for poly in me_.polygons:
        for li in poly.loop_indices:
            p = me_.vertices[me_.loops[li].vertex_index].co
            n1 = noise.noise(p * 7.0)
            dirt = max(0.0, min(1.0, (z_knee + 0.2 - p.z) / 0.6 + 0.3 * n1 + 0.15))
            tear = TEAR.get(pc, 0.2)
            if pc == 'under':
                tear = max(tear, max(0.0, min(1.0, (z_knee + 0.1 - p.z) / 0.45)) * 0.75)
            if pc == 'overskirt':
                tear = max(tear, max(0.0, min(1.0, (z_knee - 0.05 - p.z) / 0.4)) * 0.8)
            if pc.startswith('sleeve'):
                tear = 0.35
            ca.data[li].color = (0.0, dirt, tear, 1.0)

THICK = {'under': 0.003, 'sleeve_l': 0.003, 'sleeve_r': 0.003, 'bodice': 0.006, 'overskirt': 0.005, 'belt': 0.005, 'bandage': 0.002}
for o, pc in pieces:
    t = THICK.get(pc)
    if not t:
        continue
    for x in bpy.data.objects:
        x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = t; sol.offset = -1.0; sol.use_rim = True; sol.use_even_offset = False
    bpy.ops.object.modifier_apply(modifier='thick')

for x in bpy.data.objects:
    x.select_set(False)
for o, pc in pieces:
    o.select_set(True)
ob = pieces[0][0]
bpy.context.view_layer.objects.active = ob
bpy.ops.object.join()
bpy.ops.object.vertex_group_limit_total(limit=8)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
ob.name = OUTFIT; ob.data.name = OUTFIT
print('outfit verts', len(ob.data.vertices), 'faces', len(ob.data.polygons), 'slots', [m.name for m in ob.data.materials])

# ---------- preview renders
COL = {'Linen': (0.55, 0.5, 0.42, 1), 'Bodice': (0.22, 0.06, 0.05, 1), 'Wool': (0.12, 0.13, 0.15, 1), 'Leather': (0.16, 0.09, 0.05, 1), 'Bandage': (0.6, 0.55, 0.45, 1)}
for mname, c in COL.items():
    mm = bpy.data.materials.get(mname)
    if mm:
        mm.diffuse_color = c
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.display.shading.show_shadows = True
mb = bpy.data.materials.new('BodyPrev'); mb.diffuse_color = (0.6, 0.6, 0.65, 1)
body.data.materials.clear(); body.data.materials.append(mb)
torso_src.hide_render = True
scene.render.resolution_x, scene.render.resolution_y = 900, 1400
cam_d = bpy.data.cameras.new('C'); cam_d.lens = 70
cam = bpy.data.objects.new('C', cam_d); scene.collection.objects.link(cam); scene.camera = cam
for nm, ang in (('front', 0), ('side', 70), ('back', 180)):
    a = math.radians(ang)
    cam.location = Vector((math.sin(a) * 6.5, -math.cos(a) * 6.5, 1.15))
    cam.rotation_euler = (math.radians(90), 0, a)
    scene.render.filepath = OUT + '/outfit_%s.png' % nm
    bpy.ops.render.render(write_still=True)

mw = ob.matrix_world.copy(); ob.parent = arm; ob.matrix_world = mw
am = ob.modifiers.new('Armature', 'ARMATURE'); am.object = arm
if arm.parent:
    mw = arm.matrix_world.copy(); arm.parent = None; arm.matrix_world = mw
arm.name = 'root'
for x in bpy.data.objects:
    x.select_set(False)
ob.select_set(True); arm.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT + '/' + OUTFIT + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'},
                         add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False, mesh_smooth_type='FACE',
                         apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', armature_nodetype='ROOT',
                         colors_type='LINEAR')
print('exported outfit')
