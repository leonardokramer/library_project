import math
# Hunter: tuft of her own MetaHuman hair cards pulled up from the crown into the fist (head carried by the hair).
# Input: Saved/HunterTuft/Hair_L_StraightBangs_CardsMesh_Group1_LOD0.fbx (exported from UE, cards in groom-local cm)
#        Saved/HunterTuft/hand_local.json (fist joints in the Hair component's local space, UE coords, from Saved/hk_local.py)
# Output: Saved/HunterTuft/SM_HunterTuft.fbx (same frame as the cards mesh: attach to the Hair component with identity)
# Run: blender -b -P Tools/blender/hunter_tuft.py
import bpy, bmesh, json, math, random
from mathutils import Vector

D = r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterTuft'
P = json.load(open(D + '/hand_local.json'))
random.seed(7)

# Blender local mesh coords = (ue_x, -ue_y, ue_z) in cm
def L(v): return Vector((v[0], -v[1], v[2]))

SKULL = L((0.4, 2.7, 204.7))          # skull centre (face C mapped to hair-local)
fing = ['index', 'middle', 'ring', 'pinky']
ring = {}
for f in fing:
    c = (L(P[f + '_01']) + L(P[f + '_02']) + L(P[f + '_03']) + L(P[f + '_tip'])) / 4
    mc = L(P[f + '_metacarpal_r'])
    ring[f] = c.lerp(mc, 0.3)
AX = (ring['index'] - ring['pinky']).normalized()          # up through the fist
if AX.z < 0: AX = -AX
lo = min(ring.values(), key=lambda v: v.dot(AX)); hi = max(ring.values(), key=lambda v: v.dot(AX))
FBOT = lo - AX * 1.5
FTOP = hi + AX * 0.8
R_IN = 1.1                          # bundle radius inside the fist
DOWN = -L(P['world_up']).normalized()
BACK = L((0, -1, 0)); BACK -= AX * BACK.dot(AX); BACK.normalize()
FARM = (L(P['lowerarm_r']) - L(P['hand_r'])); FARM -= AX * FARM.dot(AX); FARM.normalize()   # toward the elbow, across the fist axis
print('AX', AX, 'FBOT', FBOT, 'FTOP', FTOP, 'FARM', FARM)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=D + '/Hair_L_StraightBangs_CardsMesh_Group1_LOD0.fbx')
for o in list(bpy.context.scene.objects):
    if o.name.startswith('UCX'): bpy.data.objects.remove(o)
ob = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
me = ob.data
bm = bmesh.new(); bm.from_mesh(me)
uvl = bm.loops.layers.uv[0]
bm.verts.ensure_lookup_table()

def vuv(v):
    return v.link_loops[0][uvl].uv.copy()

# cards = connected components
seen = set(); cards = []
for v in bm.verts:
    if v.index in seen: continue
    st = [v]; c = []
    while st:
        x = st.pop()
        if x.index in seen: continue
        seen.add(x.index); c.append(x)
        for e in x.link_edges: st.append(e.other_vert(x))
    cards.append(c)

crown_top = Vector((0, 0, 0)); n = 0
for c in cards:
    for v in c:
        if v.co.z > 213.0: crown_top += v.co; n += 1
crown_top /= max(n, 1)
print('cards', len(cards), 'crown top', crown_top)

def rows_of(c):
    rows = {}
    for v in c:
        k = round(vuv(v).y, 4); rows.setdefault(k, []).append(v)
    ks = sorted(rows, reverse=True)          # V=1 at the root
    return [rows[k] for k in ks]

def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3

keep = set(); used = 0
for c in cards:
    rows = rows_of(c)
    if len(rows) < 8: continue
    R = sum((v.co for v in rows[0]), Vector()) / len(rows[0])
    # root on the top cap, behind the bangs, not too far from the crown
    if R.z < 205.5: continue
    if (R - crown_top).length > 12.0: continue
    used += 1
    rad = R - crown_top; rad -= AX * rad.dot(AX)
    rad = rad.normalized() if rad.length > 1e-3 else Vector((1, 0, 0))
    nrm = (R - SKULL).normalized()
    jit = Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)) * 0.25
    p0 = R
    p1 = R + nrm * 1.2
    p3 = FBOT + rad * (R_IN * 1.1) + jit
    p2 = p3 - AX * 1.8
    # dense polyline: bezier -> straight through the fist -> flared tail
    pts = [bez(p0, p1, p2, p3, i / 40) for i in range(41)]
    top = FTOP + rad * R_IN * 0.9 + jit
    for i in range(1, 11): pts.append(p3.lerp(top, i / 10))
    # over the top of the fist, then most fall behind the hand (ponytail), a few short ones over the fingers
    front = random.random() < 0.15
    phase = random.uniform(0, 6.283)
    if front:
        rd = (rad * 0.8 - BACK * 0.6 + Vector((random.uniform(-.3, .3), random.uniform(-.3, .3), 0)))
    else:
        rd = (BACK + rad * 0.45 + Vector((random.uniform(-.25, .25), random.uniform(-.25, .25), 0)))
    rd -= AX * rd.dot(AX)
    if rd.dot(FARM) > 0.1: rd -= FARM * (rd.dot(FARM) + 0.25)
    rd.normalize()
    R_OUT = random.uniform(4.6, 6.2)
    q0 = top; q1 = top + AX * 1.2; q2 = top + AX * 1.0 + rd * R_OUT; q3 = top + AX * 0.0 + rd * (R_OUT + 0.8)
    for i in range(1, 13): pts.append(bez(q0, q1, q2, q3, i / 12))
    hang = random.uniform(4.0, 9.0) if front else random.uniform(12.0, 26.0)
    end = q3 + DOWN * hang + rd * random.uniform(0.5, 2.5)
    mid = q3 + DOWN * (hang * 0.5) + rd * 0.7
    for i in range(1, 7): pts.append(q3.lerp(mid, i / 6))
    for i in range(1, 7): pts.append(mid.lerp(end, i / 6))
    acc = [0.0]
    for i in range(1, len(pts)): acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    Ltot = acc[-1]; Lb = acc[40]; Lt = acc[50]
    def at(s):
        s = max(0.0, min(s, Ltot))
        for i in range(1, len(acc)):
            if acc[i] >= s:
                f = (s - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-6)
                return pts[i - 1].lerp(pts[i], f), (pts[i] - pts[i - 1]).normalized()
        return pts[-1], (pts[-1] - pts[-2]).normalized()
    # arc length of the original card rows from the root
    cen = [sum((v.co for v in r), Vector()) / len(r) for r in rows]
    s = [0.0]
    for i in range(1, len(cen)): s.append(s[-1] + (cen[i] - cen[i - 1]).length)
    k = Ltot / max(s[-1], 1e-3)
    s = [x * k for x in s]
    for i, r in enumerate(rows):
        if s[i] > Ltot + 1e-3:
            for v in r: v.co.z = -9999          # marked for deletion
            continue
        p, t = at(s[i])
        w = t.cross(rad)
        w = w.normalized() if w.length > 1e-4 else Vector((0, 0, 1))
        if s[i] < Lt:
            ang = phase + s[i] * 0.55
            w = (w * math.cos(ang) + t.cross(w) * math.sin(ang)).normalized()
        if s[i] < Lb: tp = 1.0 - 0.7 * (s[i] / Lb)
        elif s[i] < Lt: tp = 0.3
        else: tp = 0.3 + 0.65 * min(1.0, (s[i] - Lt) / 6.0)
        for v in r:
            half = (v.co - cen[i]).length * tp
            sign = 1 if vuv(v).x > 0.06 or (vuv(v).x > 0.5) else -1
            sign = 1 if vuv(v).x == max(vuv(x).x for x in r) else -1
            v.co = p + w * half * sign
    keep.update(v.index for v in c)

dele = [v for v in bm.verts if v.index not in keep or v.co.z < -9000]
bmesh.ops.delete(bm, geom=dele, context='VERTS')
bm.to_mesh(me); bm.free()
print('used cards', used, 'verts', len(me.vertices), 'faces', len(me.polygons))
ob.name = 'SM_HunterTuft'; me.name = 'SM_HunterTuft'
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=D + '/SM_HunterTuft.fbx', use_selection=True, mesh_smooth_type='FACE', add_leaf_bones=False)
print('WROTE', D + '/SM_HunterTuft.fbx')
