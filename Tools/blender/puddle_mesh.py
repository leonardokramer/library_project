"""Malha plana de poca (2026-11-30) para o material Single Layer Water (que so compila opaco: a borda irregular tem
que estar na malha). Contorno organico por senos; 1 poca grande + 2 pocinhas. Saida: Saved/TownPlans/SM_Town_Puddle01.fbx
Rodar: blender -b -P Tools/blender/puddle_mesh.py"""
import bpy, bmesh, math, random
bpy.ops.wm.read_factory_settings(use_empty=True)
r = random.Random(7)
bm = bmesh.new()
uv = bm.loops.layers.uv.new('UV')


def blob(cx, cy, ax, ay, n=72, wob=0.16):
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1 + wob * (0.55 * math.sin(2 * t + ph[0]) + 0.3 * math.sin(3 * t + ph[1]) + 0.2 * math.sin(5 * t + ph[2]) + 0.12 * math.sin(9 * t + ph[3]))
        pts.append((cx + ax * k * math.cos(t), cy + ay * k * math.sin(t)))
    c = bm.verts.new((cx, cy, 0))
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    for i in range(n):
        f = bm.faces.new((c, vs[i], vs[(i + 1) % n]))
        for lp in f.loops:
            co = lp.vert.co
            lp[uv].uv = (co.x / 2.4 + 0.5, co.y / 2.4 + 0.5)


blob(0, 0, 1.2, 0.48)
blob(1.45, 0.25, 0.16, 0.10, 32, 0.2)
blob(-1.35, -0.32, 0.12, 0.08, 32, 0.2)
me = bpy.data.meshes.new('SM_Town_Puddle01'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('SM_Town_Puddle01', me); bpy.context.collection.objects.link(ob)
bpy.ops.export_scene.fbx(filepath=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownPlans/SM_Town_Puddle01.fbx',
                         use_selection=False, apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE')
print('ok')
