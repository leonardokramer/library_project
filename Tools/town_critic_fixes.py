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
# recria os NP_Fix_* (postes 99a e luzes) antes de converter: sem isso, rodar este script de novo apagava os CF_Pole
# e nao os refazia (os 99a ja tinham saido na rodada anterior)
exec(open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Tools/town_night_fixes.py', encoding='utf-8').read(), {})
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
AS, ARM_Z, R, LENS = 1.25, 545.0, 8.0, (195.0, -14.0)   # R: raio do poste na altura do braco (8,5 cm)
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
def wood_pole(label_old, x, y, yaw, light_label, make_pole=True):
    old = byl.get(label_old)
    if old:
        eas.destroy_actor(old)
    if make_pole:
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
MOVE = {'NP_Fix_LotPole': (2430, -3350, -90)}
SNAP = {'NP_Fix_ElmNEPole': 'TR_SpanPoleE'}       # borda do lote junto a calcada, braco para +X (dentro do lote)
for l, a in list(byl.items()):
    if l.startswith('NP_Fix_') and isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh             and a.static_mesh_component.static_mesh.get_name() == 'SM_Light_Set_99a':
        p = a.get_actor_location()
        x, y, yaw = MOVE.get(l, (p.x, p.y, a.get_actor_rotation().yaw))
        # 2026-12-01 (usuario: 'juncao de dois postes na esquina do sinaleiro'): na esquina NE da Elm o braco vai no
        # proprio poste do semaforo (TR_SpanPoleE, mesma malha), sem um segundo poste a 75 cm dele
        sp = byl.get(SNAP.get(l, ''))
        if sp:
            x, y = sp.get_actor_location().x, sp.get_actor_location().y
        wood_pole(l, x, y, yaw, l + 'Light', make_pole=not sp)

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


# 2026-11-30: sem carros extras (usuario: 'muito carro estacionado'); a rua ganha objetos no lugar (town_shops.py, 'Rua')
for nm in [a.get_actor_label() for a in eas.get_all_level_actors() if a.get_actor_label().startswith('NP_Car_')]:
    a = [x for x in eas.get_all_level_actors() if x.get_actor_label() == nm][0]
    p = a.get_actor_location()
    if 1364 < p.x < 2164 and abs(p.y + 2950) < 300:      # a van do meio-fio leste (Main St, Y -2950) sai
        eas.destroy_actor(a); print('carro tirado', nm)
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

# ================================================================ 2a rodada (2026-11-30)
# 6. barreiras e cones no fim das ruas (pareciam fim de fase): saem; a rua some na nevoa e o limite do jogador e o
#    das caixas invisiveis do BP_OutsideFog (BlockEast/North/South).
nb = 0
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(('SX_Block_', 'SX_Cone_')):
        eas.destroy_actor(a); nb += 1
# 7. calcada da Main terminando "seca" nas ruas transversais: meio-fio de retorno na face do fim (mesma peca, girada)
CURB = unreal.load_asset('/Game/BUILDINGS/VOL13_Sidewalks/Meshes/SM_GS_Sidewalk_400_05a') or \
    [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('ST_CurbA_')][0].static_mesh_component.static_mesh
ENDS = [(-6700, -1), (3300, 1), (4100, -1)]      # (Y da ponta da calcada, lado da rua: -1 = rua em -Y)
for ye, sd in ENDS:
    for x0, x1 in ((1047, 1364), (2164, 2481)):
        a = put(CURB, ((x0 + x1) / 2.0, ye + sd * 8, 0), 90.0, 'CurbReturn')
        # 2026-11-30: com yaw 90 o comprimento (400) ficava em Y e a peca FECHAVA a boca da rua transversal.
        # Escolhe o yaw em que a peca fica comprida em X e escala o eixo local que cai em X.
        a.set_actor_scale3d(unreal.Vector(1, 1, 1))
        o, e = a.get_actor_bounds(False)
        yaw = 90.0 if e.x > e.y else 0.0
        a.set_actor_rotation(unreal.Rotator(0, 0, yaw), False)
        o, e = a.get_actor_bounds(False)
        k = (x1 - x0) / (2 * e.x)
        a.set_actor_scale3d(unreal.Vector(1, k, 1) if yaw == 90.0 else unreal.Vector(k, 1, 1))
        a.static_mesh_component.set_material(0, g)
        o, e = a.get_actor_bounds(False); p = a.get_actor_location()
        # encosta na ponta da calcada (sem sobrepor) e alinha o topo com a calcada (Z 10)
        a.set_actor_location(unreal.Vector(p.x + ((x0 + x1) / 2.0 - o.x), p.y + (ye + sd * e.y - o.y), p.z + (10 - (o.z + e.z))), False, False)
# 8. fachadas em volta escuras: mais janelas de cima acesas, fracas e esparsas (o vidro e a luminaria)
# o brilho chapado bege (0,6) virava "retangulo solto" na critica: mais fraco e mais quente, como abajur atras de cortina,
# em 3 tons; o MI_MS_WinLit_Dim (usado tambem pelo town_night_fixes) entra como um deles
def win_mi(name, col, inten):
    path = '/Game/Library/Materials/Town/' + name
    if not EAL.does_asset_exist(path):
        EAL.duplicate_asset('/Game/Library/Materials/Town/MI_MS_WinLit_Dim', path)
    m = unreal.load_asset(path)
    MEL.set_material_instance_vector_parameter_value(m, 'Color', unreal.LinearColor(*col))
    MEL.set_material_instance_scalar_parameter_value(m, 'Intensity', inten)
    MEL.update_material_instance(m); EAL.save_asset(path, False)
    return m


TONES = [win_mi('MI_MS_WinLit_Warm', (1.0, 0.50, 0.20, 1), 0.14), win_mi('MI_MS_WinLit_Amber', (0.95, 0.66, 0.32, 1), 0.10)]
lit = unreal.load_asset('/Game/Library/Materials/Town/MI_MS_WinLit_Dim')
MEL.set_material_instance_vector_parameter_value(lit, 'Color', unreal.LinearColor(0.95, 0.58, 0.30, 1))
MEL.set_material_instance_scalar_parameter_value(lit, 'Intensity', 0.12)
MEL.update_material_instance(lit); EAL.save_asset('/Game/Library/Materials/Town/MI_MS_WinLit_Dim', False)
TONES.append(lit)
cand = []
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if not l.startswith('DB_') or not isinstance(a, unreal.StaticMeshActor):
        continue
    o, e = a.get_actor_bounds(False)
    if o.z < 380 or abs(o.y) > 3200:
        continue
    c = a.static_mesh_component
    idx = [i for i in range(c.get_num_materials()) if c.get_material(i) and c.get_material(i).get_name() in ('M_Town_WindowDark', 'MI_MS_WinLit_Dim', 'MI_MS_WinLit_Warm', 'MI_MS_WinLit_Amber')]
    if idx:
        cand.append((l, a, idx))
cand.sort(key=lambda t: t[0])
rnd = random.Random(1996)
import re
LITW_KEEP = re.findall(r"'(DB_[^']+)'", re.search(r"LITW = \(([^)]*)\)", open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Tools/town_night_fixes.py', encoding='utf-8').read()).group(1))
DARK = unreal.load_asset('/Game/Library/Materials/Town/M_Town_WindowDark')
nw = 0
for l, a, idx in cand:
    r1, r2 = rnd.random(), rnd.random()          # sempre os dois sorteios: a escolha nao depende de rodadas anteriores
    if r1 < 0.15:
        tone = TONES[int(r2 * len(TONES))]
        for i in idx:
            a.static_mesh_component.set_material(i, tone)
        nw += 1
    elif l not in LITW_KEEP:
        for i in idx:
            a.static_mesh_component.set_material(i, DARK)
print('2a rodada: barreiras', nb, '| janelas acesas', nw, 'de', len(cand), '| feitos', cnt)
# 9. (3a rodada) fachadas pretas: o cone das luzes de poste abre um pouco para a luz rasante pegar o tijolo das fachadas
#    (a mesma luz da luminaria, sem luz de preenchimento). Antes 35/65 graus.
nl = 0
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if (l.startswith('PR_StreetLight_') or (l.startswith('NP_Fix_') and l.endswith('PoleLight'))) and isinstance(a, unreal.SpotLight):
        c = a.get_component_by_class(unreal.SpotLightComponent)
        c.set_editor_property('inner_cone_angle', 38.0); c.set_editor_property('outer_cone_angle', 70.0)
        # usuario (2026-11-30): "a rua muito clara, os postes muito fortes": 55 % da intensidade do town_night_fixes
        # PR_StreetLight: 900 cd no town_props (o town_night_fixes nao refaz a intensidade deles), entao valor ABSOLUTO;
        # multiplicar aqui escurecia a rua a cada execucao. NP_Fix_*PoleLight o night_fixes refaz (550), entao x0,55.
        if l.startswith('PR_StreetLight_'):
            c.set_editor_property('intensity', 900.0 * 0.55)
            if a.get_actor_location().x < 1764 and abs(a.get_actor_location().y + 1500) < 200:
                c.set_editor_property('intensity', 900.0 * 0.55 * 0.35)   # um poste fraco, morrendo
        else:
            c.set_editor_property('intensity', c.get_editor_property('intensity') * 0.55)
        # reflexo da lente no asfalto molhado virava uma estrela pontual (3a critica): fonte maior e especular mais fraco
        c.set_editor_property('source_radius', 22.0); c.set_editor_property('specular_scale', 0.45)
        nl += 1
print('3a rodada: cones abertos', nl)
# 10. (lojas, 2026-11-30) a luminaria queimada estava bem na frente do diner (leste, Y -1650) e a vitrine ficava
#     preta. A queimada passa para o poste de Y -3000 (mais ao sul): a luz desse poste vai para o da frente do diner.
#     Depois rodar o town_poles_fix.py (acerta as lentes pela presenca da luz).
sl = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('PR_StreetLight_')]
near = lambda y: [a for a in sl if abs(a.get_actor_location().y - y) < 120 and a.get_actor_location().x > 1764]
if not near(-1650) and near(-3000):
    a = near(-3000)[0]; p = a.get_actor_location()
    a.set_actor_location(unreal.Vector(p.x, -1650, p.z), False, False)
    print('luminaria queimada agora em Y -3000; luz', a.get_actor_label(), 'foi para Y -1650')
