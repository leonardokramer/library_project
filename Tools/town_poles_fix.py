"""Postes de madeira da Main Street (2026-11-30, pedido do usuario):
- "a lampada parece que ta de ladinho": o braco SM_Light_Set_61b (Lighting VOL.5) e um pescoco de ganso de letreiro, com a
  cupula aberta para o lado. Troca pelo braco com luminaria cobra do mesmo pacote dos postes (King Wash,
  SM_Electric_Poles_Set_01aae: braco ao longo de +Y local, lente virada para baixo na ponta).
- "a luz nao parece que ta saindo da lampada": o SpotLight vai para logo abaixo da lente (LENS_LOCAL).
- "o poste parece um tico fora da calcada": o pe conico ficava inteiro acima da calcada (pivo em Z 26, ponta em Z 10) e
  perto da borda do meio-fio. O pe desce para a calcada (pivo em POLE_Z) e o poste recua RECUO cm da rua.
Depois rode Tools/town_wires.py (refaz os fios a partir da posicao dos postes). Idempotente: guarda a posicao original
do poste na tag 'pole0:x,y'.
"""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
ARM = unreal.load_asset('/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN/SM_Electric_Poles_Set_01aae')
POLE_Z = globals().get('POLE_Z', 6.0)     # pivo do poste: calcada no topo Z 10, ponta do pe conico 16 cm abaixo do pivo
RECUO = globals().get('RECUO', 15.0)      # meio-fio oeste X 1348-1364, leste 2164-2180; postes em 1325 / 2200
ARM_Z = globals().get('ARM_Z', 545.0)     # base do braco (topo dele no poste fica em ARM_Z + 65*AS)
AS = globals().get('AS', 1.25)            # escala do braco (lente ~55 cm)
R = 8.0                                   # raio do poste na altura do braco (medido: 8,5 cm); antes 14 deixava a chapa solta
LENS_LOCAL = (0.0, 195.0, -14.0)          # logo abaixo da lente, no espaco local do braco (medido na foto de baixo)

acts = eas.get_all_level_actors()
poles = [a for a in acts if a.get_actor_label().startswith('PR_Pole_')]
heads = [a for a in acts if a.get_actor_label().startswith('PR_StreetHead_')]
lights = [a for a in acts if a.get_actor_label().startswith('PR_StreetLight_')]


def orig(p):
    for t in p.tags:
        s = str(t)
        if s.startswith('pole0:'):
            x, y = s[6:].split(',')
            return float(x), float(y)
    l = p.get_actor_location()
    p.tags = list(p.tags) + [unreal.Name('pole0:%.1f,%.1f' % (l.x, l.y))]
    return l.x, l.y


# lente (slot 1 = MI_Electric_Poles_Set_01c, emissivo): copia quente para as luzes de sodio e apagada para a queimada
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
LENS = '/Game/MERIDIAN/VOL55_KingWashStrip/Materials/Instances/MI_Electric_Poles_Set_01c'


def lens_mi(name, color, power):
    path = '/Game/Library/Materials/Town/' + name
    if not EAL.does_asset_exist(path):
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, '/Game/Library/Materials/Town', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property('parent', unreal.load_asset(LENS))
    mi = unreal.load_asset(path)
    MEL.set_material_instance_vector_parameter_value(mi, 'Emissive Color Multi', unreal.LinearColor(*color))
    MEL.set_material_instance_scalar_parameter_value(mi, 'Emissive Power', power)
    MEL.update_material_instance(mi); EAL.save_asset(path, False)
    return mi


WARM = lens_mi('MI_Town_PoleLensWarm', (2.6, 1.75, 0.95, 1), 2.0)
DEAD = lens_mi('MI_Town_PoleLensDead', (0, 0, 0, 1), 0.0)
n = 0
for p in poles:
    x0, y0 = orig(p)
    yaw = p.get_actor_rotation().yaw
    d = 1.0 if abs(((yaw + 180) % 360) - 180) < 90 else -1.0   # yaw 0: lado oeste, rua em +X
    x = x0 - d * RECUO
    p.set_actor_location(unreal.Vector(x, y0, POLE_Z), False, False)
    # braco deste poste (o mais perto em Y, do mesmo lado)
    hs = [h for h in heads if abs(h.get_actor_location().y - y0) < 60 and abs(h.get_actor_location().x - x0) < 120]
    if not hs:
        continue
    h = hs[0]
    old = h.get_actor_location()
    lt = min(lights, key=lambda L: (L.get_actor_location() - old).length()) if lights else None
    if lt and (lt.get_actor_location() - old).length() > 400:
        lt = None
    c = h.static_mesh_component
    c.set_static_mesh(ARM)
    for i in range(c.get_num_materials()):
        c.set_material(i, None)
    h.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=-90.0 if d > 0 else 90.0), False)
    h.set_actor_scale3d(unreal.Vector(AS, AS, AS))
    h.set_actor_location(unreal.Vector(x + d * R, y0, ARM_Z), False, False)
    if not lt:
        c.set_material(1, DEAD)          # luminaria queimada (de proposito): sem luz e lente apagada
    else:
        col = lt.get_component_by_class(unreal.LightComponent).get_editor_property('light_color')
        if col.b < col.r * 0.8:
            c.set_material(1, WARM)      # sodio: lente alaranjada; as de mercurio ficam com a lente fria do pacote
    if lt:
        lt.set_actor_location(unreal.Vector(x + d * (R + LENS_LOCAL[1] * AS), y0, ARM_Z + LENS_LOCAL[2] * AS), False, False)
        lt.set_actor_rotation(unreal.Rotator(roll=0, pitch=-90, yaw=0), False)
    n += 1
print('postes', len(poles), 'bracos trocados', n)
