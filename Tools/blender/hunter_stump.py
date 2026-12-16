"""Neck stump for the headless Hunter (head carried in her hand). Static mesh, cm, origin = centre of the cut,
+Z = up the neck, +Y = FRONT of the neck in Blender (FBX import mirrors Y, so it becomes UE -Y: the attach
rotation in hunter_stump_ue.py accounts for it). Vertex colour = zone (RGB) + roughness hint (A):
  skin rim (pale, bloodied), flesh (dark wet red), vertebra (bone), trachea (pale cartilage), arteries (dark),
  plus a few torn skin flaps hanging over the collar.
Run: blender -b -P Tools/blender/hunter_stump.py  -> Saved/HunterStump/SM_HunterStump.fbx
"""
import bpy, bmesh, math, random
from mathutils import Vector, noise

OUT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\HunterStump\SM_HunterStump.fbx'
random.seed(7)
R = 5.2          # neck radius (cm) before scaling in UE
SKIN = (0.30, 0.17, 0.15, 0.45)        # bloodied grey skin (pale read as plastic)
SKIN_BLOOD = (0.30, 0.03, 0.03, 0.25)
FLESH = (0.22, 0.015, 0.02, 0.12)
FLESH_DARK = (0.07, 0.005, 0.008, 0.10)
BONE = (0.72, 0.66, 0.55, 0.45)
CART = (0.70, 0.52, 0.50, 0.30)
ART = (0.12, 0.0, 0.01, 0.08)

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new('SM_HunterStump'); ob = bpy.data.objects.new('SM_HunterStump', me)
bpy.context.scene.collection.objects.link(ob)
bm = bmesh.new()
col = bm.loops.layers.color.new('Col')


def paint(face, c):
    for l in face.loops: l[col] = c


def jag(a):   # torn-edge height offset around the rim
    return 1.3 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 0.3))) + 0.75 * math.sin(a * 7 + 1.3) * random.uniform(0.6, 1.0)


# --- outer skin tube with a jagged torn top edge -------------------------------------------------
N = 64; rings = [-3.2, -1.6, -0.4]
verts = []
for z in rings:
    verts.append([bm.verts.new((R * math.cos(2 * math.pi * i / N), R * math.sin(2 * math.pi * i / N), z)) for i in range(N)])
top = []
for i in range(N):
    a = 2 * math.pi * i / N; h = 0.55 + jag(a); r = R * (1.0 + 0.03 * noise.noise(Vector((a * 3, 0, 1))))
    top.append(bm.verts.new((r * math.cos(a), r * math.sin(a), h)))
verts.append(top)
for k in range(len(verts) - 1):
    for i in range(N):
        f = bm.faces.new((verts[k][i], verts[k][(i + 1) % N], verts[k + 1][(i + 1) % N], verts[k + 1][i]))
        paint(f, SKIN_BLOOD if k == len(verts) - 2 else SKIN)

# --- torn inner lip: skin edge folds inward, then the flesh surface -----------------------------
lip = []
for i in range(N):
    a = 2 * math.pi * i / N; p = top[i].co
    lip.append(bm.verts.new((p.x * 0.90, p.y * 0.90, p.z - 0.35)))
for i in range(N):
    f = bm.faces.new((top[i], top[(i + 1) % N], lip[(i + 1) % N], lip[i])); paint(f, FLESH)

# flesh cap: concentric rings, bumpy, slightly domed with ragged muscle lumps
prev = lip
for r_f, zc, c in ((0.72, 0.15, FLESH), (0.50, 0.35, FLESH), (0.28, 0.25, FLESH_DARK)):
    ring = []
    for i in range(N):
        a = 2 * math.pi * i / N
        n = noise.noise(Vector((math.cos(a) * 3.1, math.sin(a) * 3.1, r_f * 5)))
        ring.append(bm.verts.new((R * r_f * math.cos(a), R * r_f * math.sin(a), zc + 0.55 * n)))
    for i in range(N):
        f = bm.faces.new((prev[i], prev[(i + 1) % N], ring[(i + 1) % N], ring[i])); paint(f, c)
    prev = ring
cen = bm.verts.new((0, 0, 0.05))
for i in range(N):
    f = bm.faces.new((prev[i], prev[(i + 1) % N], cen)); paint(f, FLESH_DARK)


def tube(cx, cy, r, z0, z1, c_side, c_top, seg=16, hole=0.0, c_hole=FLESH_DARK, ragged=0.0):
    lo = [bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z0)) for i in range(seg)]
    hi = [bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg),
                        z1 + ragged * random.uniform(-1, 1))) for i in range(seg)]
    for i in range(seg):
        f = bm.faces.new((lo[i], lo[(i + 1) % seg], hi[(i + 1) % seg], hi[i])); paint(f, c_side)
    if hole > 0:
        inn = [bm.verts.new((cx + r * hole * math.cos(2 * math.pi * i / seg), cy + r * hole * math.sin(2 * math.pi * i / seg), z1 - 0.1)) for i in range(seg)]
        for i in range(seg):
            f = bm.faces.new((hi[i], hi[(i + 1) % seg], inn[(i + 1) % seg], inn[i])); paint(f, c_top)
        bot = bm.verts.new((cx, cy, z1 - 1.2))
        for i in range(seg):
            f = bm.faces.new((inn[i], inn[(i + 1) % seg], bot)); paint(f, c_hole)
    else:
        c = bm.verts.new((cx, cy, z1 + 0.15))
        for i in range(seg):
            f = bm.faces.new((hi[i], hi[(i + 1) % seg], c)); paint(f, c_top)


# vertebra at the back (Blender -Y = back), broken and sticking out; spinal canal as a dark hole
tube(0, -R * 0.42, 1.25, -0.5, 2.7, BONE, BONE, seg=14, hole=0.38, c_hole=FLESH_DARK, ragged=0.25)
# spinous process stub behind it
tube(0, -R * 0.68, 0.45, -0.3, 2.0, BONE, BONE, seg=8, ragged=0.15)
# trachea at the front: cartilage ring with an open dark lumen
tube(0, R * 0.50, 0.95, -0.4, 1.9, CART, CART, seg=16, hole=0.62, c_hole=(0.02, 0.0, 0.0, 0.05), ragged=0.12)
# carotid stumps on both sides
for sx in (-1, 1):
    tube(sx * R * 0.55, R * 0.22, 0.38, -0.2, 1.3, ART, ART, seg=10, hole=0.5, c_hole=(0.01, 0, 0, 0.05), ragged=0.1)

# --- torn skin flaps hanging over the collar ------------------------------------------------------
for k in range(6):
    a = random.uniform(0, 2 * math.pi); w = random.uniform(0.9, 1.6); L = random.uniform(1.8, 3.4)
    d = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-d.y, d.x, 0))
    base = d * R * 1.01 + Vector((0, 0, 0.5 + jag(a) * 0.6))
    rows = 4; pts = []
    for j in range(rows + 1):
        s = j / rows
        c = base + d * (0.25 + 0.9 * s * s) - Vector((0, 0, L * s))
        ww = w * (1 - 0.65 * s)
        pts.append([bm.verts.new(c - t * ww / 2), bm.verts.new(c + t * ww / 2)])
    for j in range(rows):
        f = bm.faces.new((pts[j][0], pts[j][1], pts[j + 1][1], pts[j + 1][0]))
        paint(f, SKIN_BLOOD if j < 2 else SKIN)

bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.is_valid])
bm.to_mesh(me); bm.free()
me.shade_smooth() if hasattr(me, 'shade_smooth') else None
mod = ob.modifiers.new('sub', 'SUBSURF'); mod.levels = 1; mod.render_levels = 1
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.modifier_apply(modifier='sub')
# cleanup for Unreal (an import without UVs / with degenerate faces gave "Bad MeshDescription"):
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=0.01); bpy.ops.mesh.dissolve_degenerate(threshold=0.01)
bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.mesh.quads_convert_to_tris()
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
bpy.ops.object.mode_set(mode='OBJECT')
mat = bpy.data.materials.new('Stump'); ob.data.materials.append(mat)
import os; os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, global_scale=1.0, apply_unit_scale=True,
                         mesh_smooth_type='FACE', colors_type='LINEAR', axis_forward='-Y', axis_up='Z')
print('WROTE', OUT, len(me.vertices))
