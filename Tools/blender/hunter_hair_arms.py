"""Long messy hair (cards) and two extra arms strangling her, for the hunter (Blender, headless).

  blender -b --python Tools/blender/hunter_hair_arms.py -- <HunterBody.fbx> <HunterFace.fbx> <SKM_HunterOutfit.fbx> <out_folder> [seed]
  -> SKM_HunterArms.fbx (copies of her own arms, ~12 % longer, coming out of her upper back, over the shoulders, hands
     closed on her throat; body UVs, slot Skin -> MI_Body_Baked_VT), SKM_HunterHair.fbx (~470 cards, slot Hair),
     T_HunterHair.png (strand atlas, 8 columns: RGB tone, A coverage; root at the top), hair_*.png previews.
Both are skinned to metahuman_base_skel bones only (head, neck_01/02, spine_04/05): in the game they copy the Body's
pose with SetLeaderPoseComponent (BP_LeaderFollower), so the long-neck post-process moves them too.
Export the inputs with Tools/ue_export_body.py (body and face mesh) and Tools/blender/hunter_outfit.py.
"""
import math, random, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
BODY, FACE, OUTF, OUT = argv[:4]
SEED = int(argv[4]) if len(argv) > 4 else 11
rnd = random.Random(SEED)

bpy.ops.wm.read_factory_settings(use_empty=True)


def imp(f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f, use_anim=False, ignore_leaf_bones=False, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]


ob = imp(BODY)
arm = [o for o in ob if o.type == 'ARMATURE'][0]
body = [o for o in ob if o.type == 'MESH'][0]
ob = imp(FACE)
farm = [o for o in ob if o.type == 'ARMATURE'][0]
face = [o for o in ob if o.type == 'MESH'][0]
ob = imp(OUTF)
outfit = [o for o in ob if o.type == 'MESH'][0]
for o in bpy.data.objects:
    if o.type == 'ARMATURE' and o not in (arm,):
        o.hide_render = True


def J(name):
    a = arm if name in arm.data.bones else farm
    return a.matrix_world @ a.data.bones[name].head_local


def JT(name):
    a = arm if name in arm.data.bones else farm
    return a.matrix_world @ a.data.bones[name].tail_local


print('JOINTS', [(n, tuple(round(x, 3) for x in J(n))) for n in ('neck_01', 'neck_02', 'head')])
print('head in body skel', 'head' in arm.data.bones, 'bones', len(arm.data.bones))
for o in (body, face, outfit):
    ws = [o.matrix_world @ v.co for v in list(o.data.vertices)[::7]]
    print('bbox', o.name, [round(min(p[i] for p in ws), 3) for i in range(3)], [round(max(p[i] for p in ws), 3) for i in range(3)])

# ---------------------------------------------------------------- colliders
ARMWORDS = ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
gidx = {g.index: g.name for g in body.vertex_groups}
armw = [sum(g.weight for g in v.groups if any(x in gidx[g.group] for x in ARMWORDS)) for v in body.data.vertices]


def world_geo(o, keep_poly=None, keep_vert=None):
    mw = o.matrix_world
    vs = [mw @ v.co for v in o.data.vertices]
    ps = [list(p.vertices) for p in o.data.polygons
          if (keep_poly is None or keep_poly(p)) and (keep_vert is None or all(keep_vert(i) for i in p.vertices))]
    return vs, ps


def bvh_from(geos):
    V, P = [], []
    for vs, ps in geos:
        off = len(V); V += vs; P += [[i + off for i in p] for p in ps]
    return BVHTree.FromPolygons(V, P)


# the exported head LOD comes with its material indices scrambled (teeth cover the skull): use every polygon;
# the teeth and eyes sit inside or on the surface, so they do not change the outer shell
G_face = world_geo(face)
G_torso = world_geo(body, keep_vert=lambda i: armw[i] < 0.4)
G_outfit = world_geo(outfit)
bvh_skin = bvh_from([G_face, G_torso])
bvh_all = bvh_from([G_face, G_torso, G_outfit])


def sdist(bvh, p):
    loc, n, i, d = bvh.find_nearest(p)
    if loc is None:
        return 1.0, p, Vector((0, 0, 1))
    return (p - loc).dot(n), loc, n


def collide(bvh, p, off, it=3):
    for _ in range(it):
        s, loc, n = sdist(bvh, p)
        if s >= off:
            break
        p = p + n * (off - s)
    return p


def neck_center(z):
    pts = [p for p in G_face[0] if abs(p.z - z) < 0.006]
    pts += [p for p in G_torso[0] if abs(p.z - z) < 0.006]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    return Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, z))


def radial(phi):
    return Vector((math.sin(phi), -math.cos(phi), 0.0))   # phi 0 = front (-Y), + toward her left (+X)


def neck_r(c, phi):
    d = radial(phi)
    hit = bvh_from([G_face]).ray_cast(c + d * 0.3, -d, 0.3)      # the neck only (the trapezius sits at the same height)
    r = (hit[0] - c).length if hit[0] else 0.06
    lim = 0.11 if c.z > 1.93 else 0.085          # the face (cheek/jaw) is wider than the neck
    return r if r < lim else 0.062


def frame(x, yh):
    x = x.normalized(); y = (yh - x * yh.dot(x)).normalized(); z = x.cross(y)
    return Matrix((x, y, z)).transposed()


# ================================================================ extra arms
FING = ('thumb', 'index', 'middle', 'ring', 'pinky')
K_ARM, K_HAND, CUT = 1.3, 2.1, 0.32
K_UP = 1.55                      # upper arm much longer: the elbows frame the head from the front
THIN = 0.78                      # thinner than her own arms (radial scale around the bone axis)
CURL = {'thumb': (10, 26, 30), 'index': (40, 54, 42), 'middle': (42, 56, 44), 'ring': (44, 58, 44), 'pinky': (48, 60, 46)}
KF, TF = 1.22, 0.68               # fingers: longer and thinner (bony knuckles, dark gaps between them)
ROOT_THIN, WRIST_THIN = 0.72, 0.4   # the upper arm thinner at the root; the forearm tapers to a thin wrist
Z_N1, Z_N2 = J('neck_01').z, J('neck_02').z


def gkey(name, s):
    if not name.endswith('_' + s):
        return None
    for f in FING:
        if name.startswith(f + '_'):          # 'f_' : indextoe_01_l, ringtoe_02_l... are toes
            if 'metacarpal' in name:
                return 'hand'
            for sg in ('01', '02', '03'):
                if name.startswith(f + '_' + sg):
                    return (f, sg)
            return 'hand'
    for k, w in (('hand', 'hand'), ('wrist', 'lower'), ('lowerarm', 'lower'), ('upperarm', 'upper')):   # wrist_inner/outer: correctives
        if name.startswith(k):
            return w
    return None


bw = body.matrix_world
BV = [bw @ v.co for v in body.data.vertices]


def hand_v(v, Fh0):
    v = v * K_HAND; ac = (Fh0 @ Vector((0, 0, 1))).normalized()
    return v - ac * (v.dot(ac) * 0.18)


def fing_v(v, d):
    a = v.dot(d)
    return d * (a * KF) + (v - d * a) * TF


class ArmRig:
    def __init__(self, s):
        self.s = s
        self.S0, self.E0, self.W0 = J('upperarm_' + s), J('lowerarm_' + s), J('hand_' + s)
        self.kup = ARMP[s].get('kup', K_UP)
        self.L1 = (self.E0 - self.S0).length * self.kup
        self.L2 = (self.W0 - self.E0).length * K_ARM
        self.d10 = (self.E0 - self.S0).normalized(); self.d20 = (self.W0 - self.E0).normalized()
        self.n0 = (self.E0 - self.S0).cross(self.W0 - self.E0).normalized()
        mid, i1, p1, t3 = J('middle_01_' + s), J('index_01_' + s), J('pinky_01_' + s), J('thumb_03_' + s)
        self.hx0 = (mid - self.W0).normalized()
        hp = self.hx0.cross((i1 - p1).normalized()).normalized()
        if (t3 - self.W0).dot(hp) < 0:
            hp = -hp
        self.hp0 = hp
        self.Fh0 = frame(self.hx0, self.hp0)
        self.fj = {}
        for f in FING:
            hs = [J('%s_%s_%s' % (f, sg, s)) for sg in ('01', '02', '03')] + [JT('%s_03_%s' % (f, s))]
            a0 = (hs[1] - hs[0]).normalized().cross(self.hp0).normalized()
            self.fj[f] = (hs, a0)
        # vertices: weights per key
        self.verts = {}
        for v in body.data.vertices:
            ws = {}
            for g in v.groups:
                k = gkey(gidx[g.group], s)
                if k is not None and g.weight > 0:
                    ws[k] = ws.get(k, 0) + g.weight
            tot = sum(ws.values())
            if tot < 0.5:
                continue
            p = BV[v.index]
            t1 = (p - self.S0).dot(self.d10) / (self.E0 - self.S0).length
            if t1 < CUT:
                continue
            self.verts[v.index] = ({k: w / tot for k, w in ws.items()}, t1)
        print('arm', s, 'verts', len(self.verts))

    def pose(self, S, W, pole, hx, hp):
        dv = W - S; dist = min(dv.length, self.L1 + self.L2 - 1e-4); dn = dv.normalized()
        a = (self.L1 ** 2 - self.L2 ** 2 + dist ** 2) / (2 * dist)
        h = math.sqrt(max(self.L1 ** 2 - a * a, 0.0))
        pp = (pole - S); pp = (pp - dn * pp.dot(dn)).normalized()
        E = S + dn * a + pp * h
        W = S + dn * dist
        n = (E - S).cross(W - E).normalized()
        R1 = frame(E - S, n) @ frame(self.d10, self.n0).transposed()
        Rh = frame(hx, hp) @ self.Fh0.transposed()
        R2a = frame(W - E, n) @ frame(self.d20, self.n0).transposed()
        R2b = frame(W - E, Rh @ self.hp0) @ frame(self.d20, self.hp0).transposed()
        q2a, q2b = R2a.to_quaternion(), R2b.to_quaternion()
        T = {}
        S0, E0, W0 = self.S0, self.E0, self.W0
        def upper(p, t):
            v = p - S0; a = v.dot(self.d10)
            th = ROOT_THIN + (THIN - ROOT_THIN) * smooth(CUT, 0.75, t)
            r = v - self.d10 * a
            knob = 0.8 * smooth(0.82, 0.97, t) * max(0.0, r.normalized().dot(-self.n0.cross(self.d10)))   # olecranon
            return S + R1 @ (self.d10 * (a * self.kup) + r * (th + knob))
        T['upper'] = upper
        def lower(p, t):
            u = max(0.0, min(1.0, (p - E0).dot(self.d20) / (W0 - E0).length))
            R = q2a.slerp(q2b, u * u * (3 - 2 * u)).to_matrix()
            th = THIN + (WRIST_THIN - THIN) * smooth(0.05, 0.75, u)      # taper to a thin wrist...
            th = th + (K_HAND * 0.82 - th) * smooth(0.82, 1.0, u)          # ...that meets the (narrowed) hand
            v = p - E0; a = v.dot(self.d20)
            r = v - self.d20 * a
            knob = 0.8 * smooth(0.12, 0.0, u) * max(0.0, r.normalized().dot(-self.n0.cross(self.d10)))
            return E + R @ (self.d20 * (a * K_ARM) + r * (th + knob))
        T['lower'] = lower
        def hand(p, t):          # narrower palm: squeeze across the knuckle line
            v = (p - W0) * K_HAND; ac = (self.Fh0 @ Vector((0, 0, 1))).normalized()
            v = v - ac * (v.dot(ac) * 0.18)
            return W + Rh @ v
        T['hand'] = hand
        ax = Rh @ Vector((0, 0, 0))
        for f in FING:
            hs, a0 = self.fj[f]
            ax = (Rh @ a0).normalized()
            hp_ = W + Rh @ hand_v(hs[0] - W0, self.Fh0)
            cum = 0.0
            for j, sg in enumerate(('01', '02', '03')):
                cum += math.radians(CURL[f][j])
                Rf = Matrix.Rotation(cum, 3, ax) @ Rh
                dseg = (hs[j + 1] - hs[j]).normalized()
                T[(f, sg)] = (lambda hp0_, h0_, Rf_, d_: (lambda p, t: hp0_ + Rf_ @ fing_v(p - h0_, d_)))(hp_, hs[j], Rf, dseg)
                hp_ = hp_ + Rf @ ((hs[j + 1] - hs[j]) * KF)
        out = {}
        for i, (ws, t1) in self.verts.items():
            p = BV[i]
            q = Vector()
            for k, w in ws.items():
                q += T[k](p, t1) * w
            out[i] = q
        self.E = E; self.W = W
        return out

    def handish(self, i):
        ws = self.verts[i][0]
        return sum(w for k, w in ws.items() if k == 'hand' or isinstance(k, tuple))


ZEL = 2.08          # elbows above the shoulder line, out to the sides: a 'wing' either side of the head from the front
EXW = 0.46
# the neck in the game is thicker than the exported face mesh (LOD + correctives): the hands sit this far off the skin
GAP = 0.035
FWD = 0.0         # no forward offset: the hands copy the neck skin's bone weights, so they already follow the game's
                  # long, leaning neck; an offset measured in Simulate got added twice and left them floating off it
FGAP = 0.022      # fingers off the exported skin (the game's throat bulges forward when the long neck leans)


# asymmetric: the left hand strangles the throat (elbow high, a 'wing' beside the head); the right claws at her own face
# (hand over the right cheek, fingers up across the eye, elbow lower and wide)
# fwd: the game's face sits further forward than the exported mesh (measured in Simulate: 3 cm at the throat, ~9 at the cheek)
ARMP = {'l': {'up': -0.22, 'zel': ZEL, 'exw': EXW, 'fwd': FWD, 'zmax': 9.0}, 'r': {'up': -0.12, 'zel': 2.1, 'exw': 0.5, 'fwd': FWD, 'zmax': 9.0, 'kup': 1.5}}


def solve(rig, sgn, phi_w, phi_p, zw, pole0, cpt):
    c = neck_center(zw)
    phw, php = sgn * phi_w, sgn * phi_p
    W = c + radial(phw) * (neck_r(c, phw) + 0.022) + Vector((0, -ARMP[rig.s]['fwd'], 0))
    tan = Vector((math.cos(php), math.sin(php), 0)) * (-sgn)
    hx = (tan + Vector((0, 0, ARMP[rig.s]['up']))).normalized()
    hp = -radial(php)
    # stump: the cut point sits ~3 cm inside her back (through the cloth)
    hit = bvh_all.ray_cast(Vector((cpt[0] * sgn, 1.0, cpt[1])), Vector((0, -1, 0)), 2.0)
    C = hit[0] + Vector((0, -0.03, 0))
    best = None
    W0_ = W.copy()
    for it in range(3):          # palm on the throat: move the wrist out until the palm just presses the skin
        S = C - Vector((0, 1, 1)).normalized() * CUT * rig.L1
        pv = rig.pose(S, W, pole0, hx, hp)
        hs = [sdist(bvh_skin, pv[i])[0] for i in pv if rig.handish(i) > 0.8 and rig.verts[i][0].get('hand', 0) > 0.7]
        mn = min(hs) if hs else 0.0
        W = W + radial(phw) * max(-0.004, min(0.04, GAP - mn))
        if (W - W0_).length > 0.045:
            W = W0_ + (W - W0_).normalized() * 0.045
        print('wrist', rig.s, it, 'mn %.3f' % mn, 'W', tuple(round(x, 3) for x in W), 'dist %.3f / %.3f' % ((W - S).length, rig.L1 + rig.L2))
    for dx in (-0.12, 0.0, 0.12, 0.24):
        for dy in (-0.15, 0.0, 0.15, 0.3):
            for dz in (-0.15, 0.0, 0.15, 0.3):
                pole = pole0 + Vector((dx * sgn, dy, dz))
                S = C - Vector((0, 1, 1)).normalized() * CUT * rig.L1
                for _ in range(4):
                    pv = rig.pose(S, W, pole, hx, hp)
                    d1 = (rig.E - S).normalized()
                    S = C - d1 * CUT * rig.L1
                pv = rig.pose(S, W, pole, hx, hp)
                pen = 0.0
                for i, (ws, t1) in rig.verts.items():
                    if rig.handish(i) > 0.5 or t1 < CUT + 0.18:
                        continue
                    sd = sdist(bvh_all, pv[i])[0]
                    if sd < 0.004:
                        pen += 0.004 - sd
                ap = ARMP[rig.s]
                pen += 0.04 * max(0.0, ap['zel'] - rig.E.z) + 0.02 * max(0.0, 0.0 - rig.E.y) + 0.04 * max(0.0, ap['exw'] - abs(rig.E.x)) + 0.3 * max(0.0, rig.E.z - ap['zmax'])   # elbows up and out (the right one trails low)
                if best is None or pen < best[0]:
                    best = (pen, pole, S, pv)
    print('arm', rig.s, 'penetration %.4f' % best[0], 'pole', tuple(round(x, 3) for x in best[1]), 'E', tuple(round(x, 3) for x in rig.E))
    pv = best[3]
    for i in pv:                 # fingers and palm squeeze on the skin instead of going through it
        if rig.handish(i) > 0.5:
            tip = sum(w for k, w in rig.verts[i][0].items() if isinstance(k, tuple) and k[1] == '03')
            q = collide(bvh_skin, pv[i], FGAP * (1 - 0.6 * tip))
            if (q - pv[i]).length < 0.035:
                pv[i] = q
    return pv


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


GN = ['neck_01', 'neck_02', 'spine_05', 'spine_04', 'head']

# the hands copy the bone weights of the neck skin they squeeze (face mesh: it carries the neck), so they move with the
# throat in every pose (the idle leans the neck forward; weights by height left the hands inside the neck)
from mathutils.kdtree import KDTree
fgi = {g.index: g.name for g in face.vertex_groups}
FW, fpts = [], []
for v in face.data.vertices:
    p = face.matrix_world @ v.co
    if p.z > 2.14 or p.z < 1.70:
        continue
    ws = {fgi[g.group]: g.weight for g in v.groups if g.weight > 0.01 and fgi[g.group] in farm.data.bones
          and not any(x in fgi[g.group] for x in ('Teeth', 'Tongue', 'Lip', 'Mouth'))}
    t = sum(ws.values())
    if t > 0.5:
        FW.append({k: w / t for k, w in ws.items()}); fpts.append(p)
fkd = KDTree(len(fpts))
for i, q in enumerate(fpts):
    fkd.insert(q, i)
fkd.balance()
print('face neck verts', len(fpts), 'spine in face skel', 'spine_05' in farm.data.bones, 'spine_04' in farm.data.bones)


# in the game the FACIAL_ neck bones stay put while the idle sways the neck (measured in Play: FACIAL_C_AdamsApple did
# not move while neck_02/head did), so a hand skinned to them stood still and the neck went through it: each FACIAL_
# weight goes to its nearest body ancestor (neck_01/neck_02/head)
BODYB = ('neck_01', 'neck_02', 'head', 'spine_05', 'spine_04')


def body_anc(k):
    b = farm.data.bones.get(k)
    while b is not None and b.name not in BODYB:
        b = b.parent
    return b.name if b is not None else 'neck_02'


def skin_weights(p):
    acc, tw = {}, 0.0
    for q, i, d in fkd.find_n(p, 6):
        w = 1.0 / (d + 0.005); tw += w
        for k, x in FW[i].items():
            k = body_anc(k)
            acc[k] = acc.get(k, 0) + x * w
    return {k: x / tw for k, x in acc.items()}


def arm_weights(rig, i, p):
    ws, t1 = rig.verts[i]
    neck = skin_weights(arms_pos[i])
    if ws.get('upper', 0) > 0.5:
        u = smooth(CUT, 1.0, t1)
        return {'spine_05': 0.5 + 0.5 * u, 'spine_04': 0.5 - 0.5 * u}
    E0, W0 = rig.E0, rig.W0
    u = max(0.0, min(1.0, (BV[i] - E0).dot(rig.d20) / (W0 - E0).length))
    if rig.handish(i) > 0.5:
        u = 1.0
    wn = smooth(0.35, 0.95, u)
    out = {'spine_05': 1 - wn}
    for k, w in neck.items():
        out[k] = out.get(k, 0) + w * wn
    return out


arms_pos, arms_w, arms_col = {}, {}, {}
# hands in FRONT of the throat (seen from the front): wrists at the sides, palms and fingers across the front; the forearms
# come over her shoulders from elbows raised high behind her head
for s, sgn, phw, php, zw, pole, cpt in (('l', 1, math.radians(64), math.radians(24), Z_N1 + 0.06, Vector((0.45, 0.15, 2.45)), (0.15, 1.58)),
                                         ('r', -1, math.radians(62), math.radians(20), Z_N1 - 0.008, Vector((-0.55, 0.3, 2.2)), (0.13, 1.52))):   # both strangle: left high under the jaw, right low on the throat   # asymmetric: left elbow high, right low and wide
    rig = ArmRig(s)
    pv = solve(rig, sgn, phw, php, zw, pole, cpt)
    from collections import Counter
    far = Counter()
    for i, p in pv.items():
        arms_pos[i] = p; arms_w[i] = arm_weights(rig, i, p)
        # vertex colour for MI_HunterArms (M_HunterSkin, VColStr): R = dark scar ring at the root + grime, G = blood
        ws, t1 = rig.verts[i]
        tip = sum(w for k, w in ws.items() if isinstance(k, tuple) and k[1] in ('02', '03'))
        nz = noise.noise(p * 40.0) * 0.5 + 0.5
        scar = smooth(CUT + 0.09, CUT + 0.015, t1) if ws.get('upper', 0) > 0.5 else 0.0
        grime = 0.35 * nz * (1 - rig.handish(i) * 0.5)
        blood = min(1.0, tip * (0.25 + 0.35 * nz) + scar * 0.8 + rig.handish(i) * 0.15 * nz)
        arms_col[i] = (min(1.0, scar + grime), blood)
        if abs(p.x) > 0.3 or p.z < 1.3:
            far[tuple(sorted(str(k) for k in rig.verts[i][0]))] += 1
    print('FAR', s, sum(far.values()), far.most_common(8))


def build_arms():
    me = body.data.copy(); me.name = 'SKM_HunterArms'
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(bw); bm.verts.ensure_lookup_table()
    kept = [arms_col[v.index] for v in bm.verts if v.index in arms_pos]
    dl = bm.verts.layers.deform.verify()
    names = sorted({k for ws in arms_w.values() for k in ws})
    nid = {n: j for j, n in enumerate(names)}
    kill = []
    for v in bm.verts:
        if v.index in arms_pos:
            v.co = arms_pos[v.index]
            d = v[dl]; d.clear()
            for k, w in arms_w[v.index].items():
                if w > 1e-4:
                    d[nid[k]] = w
        else:
            kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(me); bm.free()
    for ca in list(me.color_attributes):
        me.color_attributes.remove(ca)
    ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT')
    for v in me.vertices:                       # bmesh delete keeps the order of the kept vertices
        r, g = kept[v.index]
        ca.data[v.index].color = (r, g, 0.0, 1.0)
    o = bpy.data.objects.new('SKM_HunterArms', me)
    bpy.context.scene.collection.objects.link(o)
    o.vertex_groups.clear()
    for nm in names:
        o.vertex_groups.new(name=nm)
    print('arm bones', names)
    me.materials.clear()
    m = bpy.data.materials.get('Skin') or bpy.data.materials.new('Skin'); me.materials.append(m)
    for pl in me.polygons:
        pl.material_index = 0
    return o


arms = build_arms()
print('arms verts', len(arms.data.vertices), 'faces', len(arms.data.polygons))
G_arms = world_geo(arms)
bvh_hair = bvh_from([G_face, G_torso, G_outfit, G_arms])

# ================================================================ hair texture (8 columns of strand clumps)
TW, TH, NC = 1024, 2048, 8
rs = np.random.RandomState(SEED)
A = np.zeros((TH, TW), np.float32); C = np.zeros((TH, TW), np.float32)
vv = np.arange(TH, dtype=np.float32) / TH
for col in range(NC):
    x0, cw = col * (TW // NC), TW // NC
    for k in range(34):
        cx = x0 + 6 + rs.rand() * (cw - 12)
        edge = abs(cx - (x0 + cw / 2)) / (cw / 2)
        if edge > 0.75 and rs.rand() < 0.5:
            continue
        L = 0.45 + 0.55 * rs.rand() if edge < 0.6 else 0.25 + 0.5 * rs.rand()
        start = rs.rand() * 0.08
        xs = cx + rs.randn() * 2.0 * np.sin(vv * (3 + rs.rand() * 9) + rs.rand() * 6.28) + (rs.rand() - 0.5) * 18 * vv ** 1.5
        wid = 0.6 + rs.rand() * 0.6
        tone = 0.45 + 0.55 * rs.rand()
        along = np.clip((vv - start) / 0.03, 0, 1) * np.clip((start + L - vv) / (0.18 * L), 0, 1)
        for dx in range(-4, 5):
            xi = np.clip(np.round(xs).astype(np.int32) + dx, x0, x0 + cw - 1)
            a = np.exp(-((xi - xs) / wid) ** 2) * along * (0.75 + 0.25 * rs.rand())
            rows = np.arange(TH)
            old = A[rows, xi]
            C[rows, xi] = np.where(a > old, tone, C[rows, xi])
            A[rows, xi] = np.maximum(old, a)
img = bpy.data.images.new('T_HunterHair', TW, TH, alpha=True)
px = np.zeros((TH, TW, 4), np.float32)
px[..., 0] = C; px[..., 1] = C * 0.96; px[..., 2] = C * 0.92; px[..., 3] = np.clip(A * 1.1, 0, 1)
img.pixels.foreach_set(px[::-1].ravel())         # Blender rows go bottom-up: the root row ends on top (UV v = 1)
img.filepath_raw = OUT + '/T_HunterHair.png'; img.file_format = 'PNG'; img.save()
print('hair texture saved')

# ================================================================ hair strands
HC = Vector((0.0, -0.02, 2.03))
LEYE, REYE = J('FACIAL_L_Eye'), J('FACIAL_R_Eye')
scalp = []                       # roots spread evenly: random directions, ray from outside onto the skull
while len(scalp) < 1500:
    dn = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); f = -dn.y
    if dn.z <= 0.3 + (0.55 if f > 0 else 0.9) * f:
        continue
    hit = bvh_skin.ray_cast(HC + dn * 0.3, -dn, 0.3)
    if hit[0] is not None:
        scalp.append(hit[0])
print('scalp verts', len(scalp))
NP = 18


def strand(root, front, lock=0.0):
    s, loc, n = sdist(bvh_skin, root)
    p = loc + n * 0.004
    down = Vector((0, 0, -1))
    if front:
        L = rnd.uniform(0.5, 0.78)
        d = (Vector((0, -0.75, -0.55)) + n * 0.2).normalized()
    else:
        f = -(root - HC).normalized().y
        L = rnd.uniform(0.62, 0.98) if f < 0.2 else rnd.uniform(0.5, 0.85)
        tang = down - n * down.dot(n)
        if tang.length < 0.25:      # crown: fall away from a crooked parting
            part = 0.012 + 0.02 * math.sin(root.y * 40)
            tang = Vector((1 if root.x > part else -1, 0.35, 0)) + tang
        d = (tang.normalized() * 0.9 + n * (0.08 if n.z < 0.75 else -0.04)).normalized()
    stray = rnd.random() < 0.18
    if stray:
        L *= rnd.uniform(0.55, 0.85)
    seg = L / (NP - 1)
    off0 = rnd.uniform(0.002, 0.007)
    vol = rnd.uniform(0.008, 0.03)
    if n.z > 0.75:                  # crown: wet hair lies flat on the skull (no stiff tuft)
        vol = rnd.uniform(0.002, 0.007); off0 = min(off0, 0.003)
    fo = rnd.uniform(0.02, 0.042) if front else 0.0
    ns = Vector((rnd.uniform(-50, 50), rnd.uniform(-50, 50), rnd.uniform(-50, 50)))
    mess0 = rnd.uniform(0.12, 0.3)
    keep = rnd.random() < 0.1           # a few strands still cross the throat
    lof = (rnd.gauss(0, 0.012), rnd.gauss(0, 0.012))
    if lock:
        vol *= 0.4; mess0 *= 0.5
    side = 1.0 if (root.x > 0 or (root.x == 0 and rnd.random() < 0.5)) else -1.0
    pts = [p]
    for i in range(1, NP):
        t = i / (NP - 1)
        g = 0.25 + 0.6 * t
        nv = noise.noise_vector(p * 9.0 + ns)
        mess = mess0 * min(1.0, 0.3 + t * 2.0) * (2.2 if stray and t > 0.4 else 1.0)   # calm at the roots
        d = (d + down * g + nv * mess).normalized()
        q = p + d * seg
        off = off0 + vol * min(1.0, t * 2.5)
        if front or (q.y < -0.04 and q.z > 1.86):
            off += fo if front else 0.012
        if lock:                           # heavy wet lock in front of the shoulder (neck and hand stay open)
            lw = smooth(2.03, 1.90, q.z) * 0.95
            lc = Vector((lock * (0.20 + lof[0]), -0.085 + lof[1], q.z))
            q = q.lerp(lc, lw * min(1.0, t * 3))
        elif not keep and q.y < -0.005:      # part the curtain at the throat so the strangling hands show
            w = smooth(2.03, 1.93, q.z) * smooth(1.45, 1.55, q.z)     # the head bows ~14 deg in game (ABP_HunterPostProcess)
            tgt = 0.21
            if w > 0 and side * q.x < tgt:
                q = Vector((q.x + side * (tgt - side * q.x) * w, q.y, q.z))
        q = collide(bvh_hair, q, off)
        q = p + (q - p).normalized() * seg
        q = collide(bvh_hair, q, off * 0.8, 2)
        d = (q - p).normalized()
        p = q; pts.append(p)
    return pts


strands = []
for k in range(560):
    r = scalp[k]
    strands.append((strand(r, False), False))
front_roots = [p for p in scalp if p.y < HC.y - 0.035 and p.z > 2.07]
nf = 0
while nf < 16:
    r = front_roots[rnd.randrange(len(front_roots))]
    if abs(r.x - LEYE.x - 0.006 * math.sin(r.z * 300)) < 0.03:      # an irregular gap over her left eye: the red glow shows through
        continue
    if abs(r.x - REYE.x) < 0.016 and rnd.random() < 0.6:
        continue
    strands.append((strand(r + Vector((rnd.uniform(-0.004, 0.004), 0, 0)), True), True))
    nf += 1
for side in (1.0, -1.0):          # two heavy locks, one in front of each shoulder
    lr = [p for p in scalp if side * p.x > 0.045 and side * p.x < 0.085 and p.y < HC.y + 0.02 and p.z > 1.99]
    for k in range(55):
        strands.append((strand(lr[rnd.randrange(len(lr))], False, side), False))
print('strands', len(strands))

# wet hair: the strands gather in thick locks. Guides spread over the scalp (farthest point); every other strand is pulled
# toward its nearest guide more and more down its length (loose at the roots, clumped at the tips). The physics chains
# (Tools/blender/hunter_phys.py) then move whole locks, so nothing fans out into single wires.
back = [st for st in strands if not st[1]]
guides = [back[0][0]]
while len(guides) < 22:
    guides.append(max((st[0] for st in back), key=lambda q: min((q[0] - g[0]).length for g in guides)))
CL = []
for pts, front in strands:
    g = min(guides, key=lambda gg: (gg[0] - pts[0]).length)
    if g is pts:
        CL.append((pts, front)); continue
    amt = (0.55 if front else 0.8) * (0.35 if rnd.random() < 0.2 else 1.0)   # a few loose locks break the edge
    out = [pts[0]]
    for i in range(1, NP):
        t = i / (NP - 1)
        c = amt * smooth(0.08, 0.7, t)
        tgt = g[i] + (pts[0] - g[0]) * (1 - c) * 0.6 + (pts[i] - g[i]) * 0.4 * (1 - c)
        q = pts[i].lerp(tgt, c)
        out.append(collide(bvh_hair, q, 0.006))
    CL.append((out, front))
strands = CL
print('clumped on', len(guides), 'guides')
# the clumping closed the throat parting again: open a window in front of the throat (both strangling hands show),
# sending each strand to its own side as two heavy locks over the shoulders
PW = 0.2
OPEN = []
for pts, front in strands:
    side = 1.0 if pts[0].x >= 0 else -1.0
    out = [pts[0]]
    for i in range(1, NP):
        q = pts[i]
        w = smooth(2.02, 1.94, q.z) * smooth(1.40, 1.52, q.z) * smooth(0.05, -0.01, q.y)
        if w > 0 and side * q.x < PW:
            q = Vector((q.x + side * (PW - side * q.x) * w, q.y, q.z))
            q = collide(bvh_hair, q, 0.006)
        out.append(q)
    OPEN.append((out, front))
strands = OPEN


def hair_weights(p):
    # the game stretches her neck (ABP_LongMonster_PostProcess): the hair at the throat follows neck_02 like the hands,
    # so the parting stays over them
    wh = smooth(1.80, 1.93, p.z)
    rest = 1 - wh
    wn = smooth(1.60, 1.74, p.z) * rest
    rest2 = rest - wn
    w4 = smooth(1.62, 1.45, p.z) * rest2
    return {4: wh, 1: wn, 2: rest2 - w4, 3: w4}


hv, hf, huv, hw = [], [], [], []
for pts, front in strands:
    col = rnd.randrange(NC)
    u0, cw = col / NC, 1.0 / NC
    w0 = rnd.uniform(0.02, 0.034) if not front else rnd.uniform(0.014, 0.024)
    curl = rnd.uniform(0.1, 0.25)
    base = len(hv)
    for i, p in enumerate(pts):
        t = i / (NP - 1)
        T = (pts[min(i + 1, NP - 1)] - pts[max(i - 1, 0)]).normalized()
        s_, loc, n = sdist(bvh_hair, p)
        O = (n - T * n.dot(T)).normalized()
        Sd = T.cross(O).normalized()
        w = w0 * (0.55 + 0.45 * min(1, t * 8)) * (1 - 0.55 * t ** 1.4)
        for j, (a, du) in enumerate(((-1, 0.0), (0, 0.5), (1, 1.0))):
            q = p + Sd * (a * w * 0.5) - O * (abs(a) * w * curl)
            hv.append(q); huv.append((u0 + 0.04 * cw + du * 0.92 * cw, 1.0 - t)); hw.append(hair_weights(q))
    for i in range(NP - 1):
        for j in range(2):
            a = base + i * 3 + j
            hf.append((a, a + 1, a + 4, a + 3))
hme = bpy.data.meshes.new('SKM_HunterHair')
hme.from_pydata(hv, [], hf)
uvl = hme.uv_layers.new(name='UVMap')
for pl in hme.polygons:
    for li in pl.loop_indices:
        uvl.data[li].uv = huv[hme.loops[li].vertex_index]
hm = bpy.data.materials.new('Hair'); hme.materials.append(hm)
hair = bpy.data.objects.new('SKM_HunterHair', hme)
bpy.context.scene.collection.objects.link(hair)
for nm in GN:
    hair.vertex_groups.new(name=nm)
for i, ws in enumerate(hw):
    for k, w in ws.items():
        if w > 1e-4:
            hair.vertex_groups[k].add([i], w, 'REPLACE')
print('hair verts', len(hv), 'faces', len(hf))

# ================================================================ previews
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_cavity = True
scene.display.shading.show_shadows = True
for o, c in ((body, (0.6, 0.6, 0.65, 1)), (face, (0.6, 0.6, 0.65, 1)), (outfit, (0.35, 0.25, 0.2, 1)), (arms, (0.75, 0.5, 0.5, 1)), (hair, (0.03, 0.03, 0.03, 1))):
    m = bpy.data.materials.new('P_' + o.name); m.diffuse_color = c
    o.data.materials.clear() if o not in (arms, hair) else None
    if o in (arms, hair):
        o.active_material.diffuse_color = c
    else:
        o.data.materials.append(m)
scene.render.resolution_x, scene.render.resolution_y = 900, 1200
cam_d = bpy.data.cameras.new('C'); cam_d.lens = 70
cam = bpy.data.objects.new('C', cam_d); scene.collection.objects.link(cam); scene.camera = cam
for nm, ang, dist, z in (('front', 0, 6.0, 1.3), ('side', 70, 6.0, 1.3), ('back', 180, 6.0, 1.3),
                         ('head', 0, 1.6, 1.95), ('head34', 35, 1.6, 1.95), ('headback', 150, 1.6, 1.9)):
    a = math.radians(ang)
    cam.location = Vector((math.sin(a) * dist, -math.cos(a) * dist, z))
    cam.rotation_euler = (math.radians(90), 0, a)
    scene.render.filepath = OUT + '/hair_%s.png' % nm
    bpy.ops.render.render(write_still=True)

hair.hide_render = True
for nm, ang in (('neck_front', 0), ('neck_side', 80), ('neck_back', 180), ('neck_34', 35)):
    a = math.radians(ang)
    cam.location = Vector((math.sin(a) * 1.3, -math.cos(a) * 1.3, 1.86))
    cam.rotation_euler = (math.radians(90), 0, a)
    scene.render.filepath = OUT + '/hair_%s.png' % nm
    bpy.ops.render.render(write_still=True)
hair.hide_render = False

# ================================================================ export (same armature setup as hunter_outfit.py)
for a_ in (arm, farm):
    if a_.parent:
        mw = a_.matrix_world.copy(); a_.parent = None; a_.matrix_world = mw
# the hair rides the body skeleton (leader Body); the arms ride the FACE skeleton (leader Face): their hands are skinned
# to the face's FACIAL neck bones, which carry the long neck of the game
for o, a_ in ((arms, farm), (hair, arm)):
    for x in (arm, farm):
        x.name = 'other_' + x.name
    a_.name = 'root'
    o.data.materials[0].name = 'Skin' if o is arms else 'Hair'
    mw = o.matrix_world.copy(); o.parent = a_; o.matrix_world = mw
    am = o.modifiers.new('Armature', 'ARMATURE'); am.object = a_
    for x in bpy.data.objects:
        x.select_set(False)
    o.select_set(True); a_.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + '/' + o.name + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'},
                             add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False, mesh_smooth_type='FACE',
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', armature_nodetype='ROOT')
    print('exported', o.name)
