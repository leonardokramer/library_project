"""Bone chains for the hunter's hair and skirts, so the game can swing them with physics (RigidBody in the AnimBP).

  blender -b --python Tools/blender/hunter_phys.py -- <HunterBody.fbx> <SKM_HunterHair.fbx> <SKM_HunterOutfit.fbx> <out_folder>
  -> SKM_HunterHairPhys.fbx, SKM_HunterOutfitPhys.fbx (one armature: her body bones + the chains), phys_chains.json,
     phys_*.png previews (bones over the meshes).
Run after hunter_hair_arms.py / hunter_outfit.py. The hair cards keep their old weights at the roots (head, neck) and
hand over to the chain bones down the strand (t from the card UV: v = 1 - t). The skirts (verts below the hips that are
not on the arms) hand over from the legs/pelvis to skirt chains around the hips. In the game a SkeletalMeshComponent
attached to the Body copies its pose (Copy Pose From Mesh, attached parent) and the RigidBody node simulates the chains.
"""
import json, math, sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
BODY, HAIR, OUTF, OUT = argv[:4]
bpy.ops.wm.read_factory_settings(use_empty=True)


def imp(f):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f, use_anim=False, ignore_leaf_bones=False, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before]


ob = imp(BODY)
arm = [o for o in ob if o.type == 'ARMATURE'][0]
for o in ob:
    if o.type == 'MESH':
        bpy.data.objects.remove(o)


def take_mesh(f):
    ob = imp(f)
    m = [o for o in ob if o.type == 'MESH'][0]
    mw = m.matrix_world.copy(); m.parent = None; m.matrix_world = mw
    for o in ob:
        if o is not m:
            bpy.data.objects.remove(o)
    for md in list(m.modifiers):
        m.modifiers.remove(md)
    return m


hair = take_mesh(HAIR)
outfit = take_mesh(OUTF)
AW = arm.matrix_world


def J(n):
    return AW @ arm.data.bones[n].head_local


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def islands(me):
    par = list(range(len(me.vertices)))
    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for p in me.polygons:
        vs = list(p.vertices)
        for v in vs[1:]:
            a, b = f(vs[0]), f(v)
            if a != b:
                par[a] = b
    out = {}
    for i in range(len(me.vertices)):
        out.setdefault(f(i), []).append(i)
    return list(out.values())


chains = []          # (name list, parent, joint points)


def add_chain(prefix, k, parent, pts):
    names = ['%s_%02d_%d' % (prefix, k, j + 1) for j in range(len(pts) - 1)]
    chains.append((names, parent, pts))
    return names


# ------------------------------------------------------------------ hair
HC = J('head') + Vector((0, 0, 0.08))
hm = hair.data
uv = hm.uv_layers[0].data
tv = [0.0] * len(hm.vertices)
for lp in hm.loops:
    tv[lp.vertex_index] = 1.0 - uv[lp.index].uv[1]
HP = hair.matrix_world
hv = [HP @ v.co for v in hm.vertices]
isl = islands(hm)
NH = 12
LEV = (0.14, 0.40, 0.66, 0.93)
sect = {}
for s in isl:
    root = min(s, key=lambda i: tv[i])
    r = hv[root] - HC
    ang = math.atan2(r.x, -r.y)                          # 0 = front (-Y)
    k = int(((ang + math.pi) / (2 * math.pi)) * NH + 0.5) % NH
    sect.setdefault(k, []).append(s)
hair_bones = {}
for k, ss in sorted(sect.items()):
    pts = []
    for L in LEV:
        acc = [hv[i] for s in ss for i in s if abs(tv[i] - L) < 0.05]
        if not acc:
            break
        pts.append(sum(acc, Vector()) / len(acc))
    if len(pts) < 4:
        print('hair sector', k, 'too few', len(ss)); continue
    hair_bones[k] = add_chain('hair', k, 'head', pts)
    print('hair chain', k, 'strands', len(ss), 'len %.2f' % sum((pts[j + 1] - pts[j]).length for j in range(3)))

# ------------------------------------------------------------------ skirts
om = outfit.data
OP = outfit.matrix_world
ov = [OP @ v.co for v in om.vertices]
ogn = {g.index: g.name for g in outfit.vertex_groups}
ARMW = ('clavicle', 'upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'spine_0')
ZT = (J('thigh_l').z + J('thigh_r').z) / 2 - 0.02
PC = J('pelvis')
skirt = []
for v in om.vertices:
    p = ov[v.index]
    if p.z > ZT:
        continue
    wa = sum(g.weight for g in v.groups if any(x in ogn[g.group] for x in ARMW))
    if wa > 0.3:
        continue
    skirt.append(v.index)
ZB = min(ov[i].z for i in skirt) + 0.04
print('skirt verts', len(skirt), 'zt %.3f zb %.3f' % (ZT, ZB))
NS = 10
SL = [ZT - (ZT - ZB) * f for f in (0.0, 0.3, 0.62, 1.0)]
ssect = {}
for i in skirt:
    r = ov[i] - PC
    ang = math.atan2(r.x, -r.y)
    k = int(((ang + math.pi) / (2 * math.pi)) * NS + 0.5) % NS
    ssect.setdefault(k, []).append(i)
skirt_bones = {}
for k, ii in sorted(ssect.items()):
    pts = []
    for z in SL:
        acc = [ov[i] for i in ii if abs(ov[i].z - z) < 0.05]
        if not acc:
            a0 = 2 * math.pi * k / NS - math.pi
            acc = [PC + Vector((math.sin(a0) * 0.16, -math.cos(a0) * 0.16, 0))]
            acc[0].z = z
        pts.append(sum(acc, Vector()) / len(acc))
    pts[0] = pts[0].lerp(Vector((PC.x, PC.y, pts[0].z)), 0.35)      # the chain hangs from inside the hip
    skirt_bones[k] = add_chain('skirt', k, 'pelvis', pts)

# ------------------------------------------------------------------ bones
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
inv = AW.inverted()
# fan chains: the 3 bones of a chain share one pivot (the root point) and one orientation, so the game's default
# joint frames (at the body origins, identity rotation) already match the reference pose: locked linear joints keep
# each segment hinged at the root, angular limits and an orientation drive spring it back to its rest shape.
# The skinning still splits the strand/skirt in thirds (weights below); each segment swings like a pendulum.
FAN = {}
for names, parent, pts in chains:
    prev = eb[parent]
    R = pts[0]; Dn = (pts[-1] - pts[0]).normalized()
    FAN[names[0]] = [round(((pts[j] + pts[j + 1]) / 2 - R).dot(Dn) * 100, 1) for j in range(len(names))]
    for j, n in enumerate(names):
        b = eb.new(n)
        b.head = inv @ R; b.tail = inv @ (R + Dn * 0.1); b.roll = 0.0
        b.parent = prev; b.use_connect = False
        prev = b
bpy.ops.object.mode_set(mode='OBJECT')


def chain_w(names, c):
    """c in [0, 3): position along a 3-bone chain -> weights (blend across joints)."""
    c = max(0.0, min(2.999, c)); j = int(c); fr = c - j
    w = {names[j]: 1.0}
    if j + 1 < len(names) and fr > 0.75:
        b = smooth(0.75, 1.0, fr) * 0.5
        w[names[j]] = 1 - b; w[names[j + 1]] = b
    if j > 0 and fr < 0.25:
        b = smooth(0.25, 0.0, fr) * 0.5
        w[names[j]] = 1 - b; w[names[j - 1]] = b
    return w


def reweight(o, idx_w):
    gi = {g.index: g.name for g in o.vertex_groups}
    for i, (s, cw) in idx_w.items():
        old = {gi[g.group]: g.weight for g in o.data.vertices[i].groups}
        tot = sum(old.values()) or 1.0
        new = {k: w / tot * (1 - s) for k, w in old.items()}
        for k, w in cw.items():
            new[k] = new.get(k, 0) + w * s
        for k in old:
            o.vertex_groups[k].remove([i])
        for k, w in new.items():
            if w > 1e-4:
                g = o.vertex_groups.get(k) or o.vertex_groups.new(name=k)
                g.add([i], w, 'REPLACE')


hw = {}
for k, ss in sect.items():
    if k not in hair_bones:
        continue
    for s in ss:
        for i in s:
            t = tv[i]
            sv = smooth(LEV[0] - 0.02, LEV[0] + 0.12, t)
            if sv <= 0:
                continue
            # smooth along the whole lock (the 3 bones pivot at the root): a quadratic blend bends the lock as one
            # curve; per-segment weights tore the cards apart at the joints (spikes that jumped)
            u = max(0.0, min(1.0, (t - LEV[0]) / (LEV[3] - LEV[0])))
            nb = hair_bones[k]
            hw[i] = (sv, {nb[0]: (1 - u) ** 2, nb[1]: 2 * u * (1 - u), nb[2]: u * u})
reweight(hair, hw)
sw = {}
for k, ii in ssect.items():
    for i in ii:
        z = ov[i].z
        sv = 0.92 * smooth(ZT, ZT - 0.16, z)
        if sv <= 0:
            continue
        # blended around (between the two nearest sector chains) and along (quadratic over the 3 fan bones): hard
        # per-sector, per-segment weights split the skirt into flaps that floated apart
        r = ov[i] - PC
        f = ((math.atan2(r.x, -r.y) + math.pi) / (2 * math.pi)) * NS
        k0 = int(math.floor(f)) % NS; k1 = (k0 + 1) % NS; a = f - math.floor(f)
        u = max(0.0, min(1.0, (ZT - z) / (ZT - ZB)))
        cw = {}
        for kk, wk in ((k0, 1 - a), (k1, a)):
            if kk not in skirt_bones:
                continue
            nb = skirt_bones[kk]
            for bn, wb in ((nb[0], (1 - u) ** 2), (nb[1], 2 * u * (1 - u)), (nb[2], u * u)):
                cw[bn] = cw.get(bn, 0) + wk * wb
        tot = sum(cw.values()) or 1.0
        sw[i] = (sv, {kk: w / tot for kk, w in cw.items()})
reweight(outfit, sw)
print('reweighted hair', len(hw), 'skirt', len(sw))

json.dump({'chains': [{'bones': n, 'parent': p, 'len_cm': [round((pts[j + 1] - pts[j]).length * 100, 1) for j in range(len(n))],
                        'mid_cm': FAN[n[0]]}
                      for n, p, pts in chains]}, open(OUT + '/phys_chains.json', 'w'), indent=1)

# ------------------------------------------------------------------ previews
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.color_type = 'SINGLE'
scene.render.resolution_x, scene.render.resolution_y = 700, 1000
cam_d = bpy.data.cameras.new('C'); cam_d.lens = 50
cam = bpy.data.objects.new('C', cam_d); scene.collection.objects.link(cam); scene.camera = cam
mk = bpy.data.materials.new('B'); mk.diffuse_color = (1, 0.2, 0.1, 1)
for names, parent, pts in chains:                 # little rods on the chains
    for j in range(len(pts) - 1):
        a, b = pts[j], pts[j + 1]
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=(b - a).length, location=(a + b) / 2)
        c = bpy.context.active_object
        c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = (b - a).to_track_quat('Z', 'Y')
        c.data.materials.append(mk)
scene.display.shading.color_type = 'MATERIAL'
SAVED = {}
for o in (hair, outfit):
    SAVED[o.name] = ([m for m in o.data.materials], [pl.material_index for pl in o.data.polygons])
    for m in o.data.materials:
        m.diffuse_color = (0.5, 0.5, 0.5, 0.35)
scene.display.shading.show_xray = True
for nm, ang in (('front', 0), ('side', 90), ('back', 180)):
    a = math.radians(ang)
    cam.location = Vector((math.sin(a) * 5.5, -math.cos(a) * 5.5, 1.2))
    cam.rotation_euler = (math.radians(90), 0, a)
    scene.render.filepath = OUT + '/phys_%s.png' % nm
    bpy.ops.render.render(write_still=True)
for o in list(bpy.data.objects):
    if o.name.startswith('Cylinder') or o is cam:
        bpy.data.objects.remove(o)

# ------------------------------------------------------------------ export
arm.name = 'root'
for o, slots in ((hair, ['Hair']), (outfit, None)):
    pass
for o in (hair, outfit):                        # material indices back (the slots keep their names)
    mats, idx = SAVED[o.name]
    for pl, k in zip(o.data.polygons, idx):
        pl.material_index = k
    print('slots', o.name, [m.name for m in o.data.materials], 'used', sorted(set(idx)))
arm.name = 'root'
for o, nm in ((hair, 'SKM_HunterHairPhys'), (outfit, 'SKM_HunterOutfitPhys')):
    o.name = nm
    mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw
    am = o.modifiers.new('Armature', 'ARMATURE'); am.object = arm
    for x in bpy.data.objects:
        x.select_set(False)
    o.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=OUT + '/' + nm + '.fbx', use_selection=True, object_types={'ARMATURE', 'MESH'},
                             add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False, mesh_smooth_type='FACE',
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', armature_nodetype='ROOT', colors_type='LINEAR')
    print('exported', nm)
