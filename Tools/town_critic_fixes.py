"""Correcoes da critica sem contexto de 2026-11-30 (nota 6,5/10 a noite). Rodar DEPOIS de town_props_rules,
town_night_fixes e town_alley (eles recriam NP_*/AL_*). Idempotente: apaga os CF_* e refaz.
1. Meio-fio: o amarelo da faixa toda era o mais claro do quadro. Cinza (MI_Town_CurbGray); amarelo so no trecho do hidrante.
2. Postes 99a (esquinas da Elm, estacionamento): material unico sem brilho, a noite so aparecia o fuste aceso pela
   propria luz. Viram o mesmo poste de madeira + braco cobra da Main (town_poles_fix.py), luz embaixo da lente.
3. Poste do estacionamento: ia no meio do lote; vai para a borda junto a calcada, braco para dentro do lote.
4. Passagem lateral: os primeiros metros eram pretos. Terceira arandela (com luminaria) perto da rua.
5. Rua com pouca coisa: mais carros estacionados (modelos diferentes, nos dois meios-fios), lixeiras e banco.
"""
import unreal, random
random.seed(1130)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
M55 = '/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN/'
V = '/Game/Vehicles/VOL4_RetroCars/Meshes/'
POLE = unreal.load_asset(M55 + 'SM_Electric_Poles_Set_01a')
ARM = unreal.load_asset(M55 + 'SM_Electric_Poles_Set_01aae')
WARM = unreal.load_asset('/Game/Library/Materials/Town/MI_Town_PoleLensWarm')
AS, ARM_Z, R, LENS = 1.25, 545.0, 14.0, (195.0, -14.0)
cnt = {}


def lab(k):
    cnt[k] = cnt.get(k, 0) + 1
    return 'CF_%s_%d' % (k, cnt[k])


def put(mesh, loc, yaw, kind, scale=1.0):
    m = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = eas.spawn_actor_from_object(m, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    a.set_actor_label(lab(kind)); a.set_folder_path('Town/CriticFixes')
    return a


acts = eas.get_all_level_actors()
for a in acts:
    if a.get_actor_label().startswith('CF_'):
        eas.destroy_actor(a)
acts = eas.get_all_level_actors()
byl = {a.get_actor_label(): a for a in acts}

# ---------------------------------------------------------------- 1. meio-fio
GP = '/Game/Library/Materials/Town/MI_Town_CurbGray'
if not EAL.does_asset_exist(GP):
    EAL.duplicate_asset('/Game/Library/Materials/Town/MI_Town_Sidewalk_c', GP)
g = unreal.load_asset(GP)
MEL.set_material_instance_vector_parameter_value(g, 'Base Color Tint (Mask)', unreal.LinearColor(0.60, 0.59, 0.56, 1))
MEL.update_material_instance(g); EAL.save_asset(GP, False)
yellow = unreal.load_asset('/Game/Library/Materials/Town/MI_Town_Sidewalk_c')
hyd = [a.get_actor_location() for a in acts if 'ydrant' in a.get_actor_label()]
nc = ny = 0
for a in acts:
    if 'Curb' not in a.get_actor_label() or not isinstance(a, unreal.StaticMeshActor):
        continue
    o, e = a.get_actor_bounds(False)
    near = any(abs(h.x - o.x) < 150 and abs(h.y - o.y) < e.y + 150 for h in hyd)
    a.static_mesh_component.set_material(0, yellow if near else g)
    ny += near; nc += 1

# ---------------------------------------------------------------- 2/3. postes 99a -> madeira + cobra
def wood_pole(label_old, x, y, yaw, light_label):
    old = byl.get(label_old)
    if old:
        eas.destroy_actor(old)
    p = put(POLE, (x, y, 6.0), yaw, 'Pole')
    import math
    dx, dy = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))     # +Y local do braco no mundo
    h = put(ARM, (x + dx * R, y + dy * R, ARM_Z), yaw, 'PoleArm', AS)
    h.static_mesh_component.set_material(1, WARM)
    lt = byl.get(light_label)
    if lt:
        d = R + LENS[0] * AS
        lt.set_actor_location(unreal.Vector(x + dx * d, y + dy * d, ARM_Z + LENS[1] * AS), False, False)
        lt.set_actor_rotation(unreal.Rotator(roll=0, pitch=-90, yaw=0), False)


# todos os NP_Fix_* de 99a (esquinas da Elm e da Church St, estacionamento); o do lote vai para a borda
MOVE = {'NP_Fix_LotPole': (2430, -3350, -90)}       # borda do lote junto a calcada, braco para +X (dentro do lote)
for l, a in list(byl.items()):
    if l.startswith('NP_Fix_') and isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh             and a.static_mesh_component.static_mesh.get_name() == 'SM_Light_Set_99a':
        p = a.get_actor_location()
        x, y, yaw = MOVE.get(l, (p.x, p.y, a.get_actor_rotation().yaw))
        wood_pole(l, x, y, yaw, l + 'Light')

# ---------------------------------------------------------------- 4. passagem: arandela perto da rua
src, srcl = byl.get('NP_Fix_PassageLamp'), byl.get('NP_Fix_PassageLampLight')
if src and srcl:
    X3 = 960.0
    a = put(src.static_mesh_component.static_mesh, (X3, src.get_actor_location().y, src.get_actor_location().z), src.get_actor_rotation().yaw, 'PassageLamp')
    l = eas.spawn_actor_from_class(type(srcl), unreal.Vector(X3, srcl.get_actor_location().y, srcl.get_actor_location().z), srcl.get_actor_rotation())
    l.set_actor_label(lab('PassageLampLight')); l.set_folder_path('Town/CriticFixes')
    c0, c1 = srcl.get_component_by_class(unreal.LightComponent), l.get_component_by_class(unreal.LightComponent)
    for k in ('intensity', 'light_color', 'attenuation_radius', 'cast_shadows', 'affect_translucent_lighting'):
        try: c1.set_editor_property(k, c0.get_editor_property(k))
        except Exception: pass
    c1.set_editor_property('intensity', 40.0)

# ---------------------------------------------------------------- 5. carros e mobiliario
def car(mesh, y, side):
    """side 'E': meio-fio leste (face X 2164), frente norte; 'W': meio-fio oeste (face X 1364), frente sul."""
    yaw = (0.0 if side == 'E' else 180.0) + random.uniform(-1.5, 1.5)
    a = put(V + mesh, (1760, y, -11), yaw, 'Car')
    o, e = a.get_actor_bounds(False)
    p = a.get_actor_location()
    x = (2164 - 10 - e.x) if side == 'E' else (1364 + 10 + e.x)
    a.set_actor_location(unreal.Vector(p.x + (x - o.x), p.y, p.z), False, False)


for mesh, y, side in (('SM_Wagon_01a', 1950, 'E'), ('SM_Tow_Truck_01a', -4200, 'E'),
                      ('SM_Car_24a', 2250, 'W'), ('SM_Van_02a', -2250, 'W')):
    car(mesh, y, side)
props = [('SM_Trashcan_Set_NN', 2300, -2600, 0), ('SM_Trashcan_Set_NN', 1300, -3900, 90), ('SM_Trashcan_Set_NN', 2300, 1500, 0),
         ('SM_Bench_Wooden_NN', 2330, -900, -90)]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
cache = {}
for name, x, y, yaw in props:
    if name not in cache:
        cache[name] = [str(d.package_name) for d in ar.get_assets_by_path('/Game/MERIDIAN', recursive=True) if str(d.asset_name).startswith(name) and str(d.asset_class_path.asset_name) == 'StaticMesh'][:1]
    if cache[name]:
        put(cache[name][0], (x, y, 10), yaw, name.split('_')[1])
print('meio-fio', nc, 'amarelo', ny, '| feitos', cnt)
