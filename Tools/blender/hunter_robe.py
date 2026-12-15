"""Long torn robe for the hunter (Blender, headless). Built from the body shape, not a flat tube:
the cloth hangs from the shoulders (never goes back in below the chest), flares below the hips, has vertical
folds that twist and grow toward the hem, a torn hem with deep rips, holes, knife slashes, bell sleeves with
torn ends, real thickness (solidify) and vertex colours with blood/dirt (R = blood, G = dirt, B = rip edge).

  1. In Unreal export the body: Saved/HunterTex/HunterBody.fbx (AssetExportTask, see Tools/ue_export_body.py)
  2. blender -b --python Tools/blender/hunter_robe.py -- <HunterBody.fbx> <out_folder> [seed]
     -> <out_folder>/SKM_HunterRobe.fbx and robe_front.png / robe_side.png / robe_back.png (preview renders)
  3. Import as SkeletalMesh with skeleton /MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel
     (never accept a skeleton regeneration) and make the component follow the Body (SetLeaderPoseComponent).

Blender coords of the imported body: metres, +X = her left, -Y = front, +Z = up, feet at Z 0.
Skirt weights are procedural (pelvis + a bit of each thigh, so it swings but does not split between the legs);
torso and sleeves copy the body weights (nearest face).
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

# ease + hang: below the armpit the cloth never goes back in; below the hips it flares
for k, z in enumerate(zs):
    ease = 0.012 if z > z_neck - 0.05 else (0.016 if z > z_hip else 0.02)     # fitted: close to the body down to the hips
    for a in range(NA):
        r = R[k][a] + ease
        if z < z_hip and k > 0:          # only the skirt hangs (never goes back in); the bodice follows the waist
            r = max(r, R[k - 1][a] * 0.997)
        if z < z_hip:
            r += (zs[k - 1] - z) * 0.12
        R[k][a] = r
# the drape is fuller at the back and sides than at the chest front
for k, z in enumerate(zs):
    if z < z_arm:
        f = min(1.0, (z_arm - z) / 0.5)
        R[k] = [R[k][a] + f * 0.0 * (1 - math.cos(2 * math.pi * a / NA)) / 2 for a in range(NA)]   # (fuller back: off, fitted)


def radius(a, z):
    if z <= zs[-1]:
        k = NZ - 1
        return R[k][a] + (zs[-1] - z) * 0.12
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


def hem(th):
    h = z_hem + 0.05 * noise.noise(Vector((math.cos(th) * 2, math.sin(th) * 2, 0.5))) + 0.03 * abs(noise.noise(Vector((math.cos(th) * 9, math.sin(th) * 9, 1.7))))
    h += 0.018 * abs(math.sin(th * 37 + 1.1)) ** 3
    for c, depth, w in rips:
        d = abs((th - c + math.pi) % (2 * math.pi) - math.pi)
        if d < w:
            h += depth * (1 - d / w) ** 1.6
    return h


NR = 150
verts, faces, uvs, cols, rowz = [], [], [], [], []
holes = set()
# holes: noise blobs on the skirt and a couple on the back; knife slashes: thin horizontal rows of faces
SLASHES = [(rnd.uniform(0.2, 1.0) * math.pi * (1 if i % 2 else -1), rnd.uniform(z_hip - 0.1, z_arm - 0.05), rnd.uniform(0.06, 0.13)) for i in range(5)]
for i in range(NR + 1):
    t = i / NR
    for a in range(NA + 1):
        th = 2 * math.pi * a / NA
        aa = a % NA
        zb = hem(th)
        z = z_neck + (zb - z_neck) * t
        c = axis(z)
        d = Vector((math.sin(th), -math.cos(th), 0))
        r = radius(aa, z) + fold(th, z)
        p = c + d * r
        if z > z_crotch:   # keep the cloth outside the skin (fold valleys)
            near = bvh_torso.find_nearest(p)
            if near[0] is not None:
                q, nrm = near[0], near[1]
                if (p - q).dot(nrm) < 0.01:
                    p = q + nrm * 0.01
        if a == NA:                      # close the ring exactly (same point as angle 0)
            p = verts[i * (NA + 1)].copy()
        verts.append(p)
        uvs.append((th / (2 * math.pi) * 3.0, (z_neck - z) / 0.6))
        rowz.append(z)
for i in range(NR):
    for a in range(NA):
        v0 = i * (NA + 1) + a
        q = (v0, v0 + NA + 1, v0 + NA + 2, v0 + 1)
        th = 2 * math.pi * (a + 0.5) / NA
        z = rowz[v0]
        hn = noise.noise(Vector((math.cos(th) * 3.0, math.sin(th) * 3.0, z * 6.0 + 9)))
        hole = False
        for c, sz, w in SLASHES:
            dth = abs((th - c + math.pi) % (2 * math.pi) - math.pi) * 0.3
            if abs(z - sz) < 0.006 and dth < w:
                hole = True
        if i >= NR - 2 or i < 2:
            hole = False
        if not hole:
            faces.append(q)
# side slit rip from the hem up to the knee (her right, toward the back)
print('faces', len(faces))

me = bpy.data.meshes.new(NAME)
me.from_pydata([tuple(v) for v in verts], [], faces)
ob = bpy.data.objects.new(NAME, me)
bpy.context.scene.collection.objects.link(ob)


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
    tears = [rnd.uniform(0, 0.06) + (0.12 if rnd.random() < 0.15 else 0) for _ in range(NS + 1)]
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
            r += 0.012 + 0.022 * u ** 1.6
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


def set_uv(o, per_vertex):
    m = o.data
    uvl = m.uv_layers.new(name='UVMap')
    for poly in m.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            uvl.data[li].uv = per_vertex[m.loops[li].vertex_index]


set_uv(ob, uvs)
sl, suv_l = sleeve('l'); set_uv(sl, suv_l)
sr, suv_r = sleeve('r'); set_uv(sr, suv_r)


# ---------- weights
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


# torso source without arms (so the robe sides never follow the arms)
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
# bmesh drops the deform layer names but keeps the layer: copy the groups by index
dl = bm_t2.verts.layers.deform.active
bpy.context.view_layer.update()
transfer(ob, torso_src)
transfer(sl, body)
transfer(sr, body)

# procedural skirt weights
names = [g.name for g in ob.vertex_groups]
for nm in ('pelvis', 'thigh_l', 'thigh_r', 'spine_01'):
    if nm not in names:
        ob.vertex_groups.new(name=nm)
gp, gl, gr = ob.vertex_groups['pelvis'], ob.vertex_groups['thigh_l'], ob.vertex_groups['thigh_r']
for v in ob.data.vertices:
    z = v.co.z
    if z > z_hip + 0.08:
        continue
    blend = min(1.0, (z_hip + 0.08 - z) / 0.16)     # 0 at hip+8cm (body weights) .. 1 at hip-8cm (procedural)
    s = min(0.55, max(0.0, (z_hip - z) / (z_hip - z_knee)) * 0.55)
    wl = 0.5 + 0.5 * math.tanh((v.co.x - hip_axis.x) / 0.07)
    proc = {'pelvis': 1 - s, 'thigh_l': s * wl, 'thigh_r': s * (1 - wl)}
    old = {ob.vertex_groups[g.group].name: g.weight for g in v.groups}
    for g in list(v.groups):
        ob.vertex_groups[g.group].remove([v.index])
    allk = set(old) | set(proc)
    for k in allk:
        w = old.get(k, 0) * (1 - blend) + proc.get(k, 0) * blend
        if w > 0.001:
            ob.vertex_groups[k].add([v.index], w, 'REPLACE')

# ---------- join, thickness, colours
for x in bpy.data.objects:
    x.select_set(False)
for o in (ob, sl, sr):
    o.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.object.join()
bm_j = bmesh.new(); bm_j.from_mesh(ob.data)
bmesh.ops.remove_doubles(bm_j, verts=bm_j.verts, dist=0.0002)
bm_j.to_mesh(ob.data); bm_j.free()
bpy.ops.object.vertex_group_limit_total(limit=8)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)

# vertex colours (before solidify: it copies them)
me = ob.data
ca = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
SPL = [(Vector((rnd.uniform(-0.15, 0.15), -0.2, rnd.uniform(z_hip, z_arm))), rnd.uniform(0.05, 0.11)) for _ in range(5)]
for poly in me.polygons:
    for li in poly.loop_indices:
        p = me.vertices[me.loops[li].vertex_index].co
        n1 = noise.noise(p * 7.0)
        n2 = noise.noise(p * 23.0 + Vector((4, 1, 2)))
        streak = noise.noise(Vector((p.x * 14, p.y * 14, p.z * 1.5)))
        soak = max(0.0, min(1.0, (z_hem + 0.38 + 0.15 * n1 - p.z) / 0.25))           # hem soaked
        drip = max(0.0, streak - 0.35) * 2.5 * (1 if p.z < z_hip + 0.2 else 0.3)
        spl = 0
        for c, rr in SPL:
            d = (p - c).length
            if p.y < 0.05:
                spl = max(spl, max(0.0, 1 - d / rr) * (0.7 + 0.6 * n2))
        sleeve_end = 0
        if abs(p.x) > 0.25 and p.z < J('lowerarm_l').z:
            sleeve_end = max(0.0, min(1.0, (J('lowerarm_l').z - p.z) / 0.25)) * (0.7 + 0.4 * n1)
        blood = max(0.0, min(1.0, max(soak * (0.75 + 0.35 * n2), drip, spl, sleeve_end)))
        dirt = max(0.0, min(1.0, (z_knee + 0.2 - p.z) / 0.6 + 0.3 * n1 + 0.15))
        tear = max(0.0, min(1.0, (z_knee + 0.25 - p.z) / 0.45)) * 0.9
        tear = max(tear, 0.35 if p.y > 0.0 and p.z < z_hip else 0.12)
        if abs(p.x) > 0.25 and p.z < J('lowerarm_l').z + 0.05:
            tear = max(tear, 0.6)
        ca.data[li].color = (blood, dirt, tear, 1.0)

sol = ob.modifiers.new('thick', 'SOLIDIFY')
sol.thickness = 0.0045
sol.offset = -1.0
sol.use_rim = True
sol.use_even_offset = False
bpy.ops.object.modifier_apply(modifier='thick')
ob.data.materials.append(bpy.data.materials.new('Robe'))
ob.name = NAME
ob.data.name = NAME
print('robe verts', len(ob.data.vertices), 'faces', len(ob.data.polygons))

# ---------- preview renders (body + robe)
mat_b = bpy.data.materials.new('B'); mat_b.diffuse_color = (0.55, 0.55, 0.6, 1)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'OBJECT'
scene.display.shading.show_cavity = True
scene.display.shading.show_shadows = True
body.color = (0.6, 0.6, 0.65, 1)
ob.color = (0.32, 0.28, 0.26, 1)
torso_src.hide_render = True
scene.render.resolution_x, scene.render.resolution_y = 900, 1400
cam_d = bpy.data.cameras.new('C'); cam_d.lens = 70
cam = bpy.data.objects.new('C', cam_d); scene.collection.objects.link(cam); scene.camera = cam
for nm, ang in (('front', 0), ('side', 70), ('back', 180)):
    a = math.radians(ang)
    cam.location = Vector((math.sin(a) * 6.5, -math.cos(a) * 6.5, 1.15))
    cam.rotation_euler = (math.radians(90), 0, a)
    scene.render.filepath = OUT + '/robe_%s.png' % nm
    bpy.ops.render.render(write_still=True)

# ---------- parent + export (root conventions as in monster_flaps.py)
mw = ob.matrix_world.copy(); ob.parent = arm; ob.matrix_world = mw
am = ob.modifiers.new('Armature', 'ARMATURE'); am.object = arm
if arm.parent:
    mw = arm.matrix_world.copy(); arm.parent = None; arm.matrix_world = mw
arm.name = 'root'
for x in bpy.data.objects:
    x.select_set(False)
ob.select_set(True); arm.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT + '/' + NAME + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'},
                         add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False, mesh_smooth_type='FACE',
                         apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', armature_nodetype='ROOT',
                         colors_type='LINEAR')
print('exported')
