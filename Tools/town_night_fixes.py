"""Acabamento noturno da rua (2026-11-29, fase 0 v2). Idempotente (rotulos NP_Fix_*). Rodar pelo vigia com o Simulate DESLIGADO,
DEPOIS de town_props_rules.py (que apaga todo NP_) e de town_variety.py.
1 puddles removidos; 2 desgaste do asfalto com MI de opacidade pela metade; 3 lampada industrial na passagem de servico;
4 poste de madeira no estacionamento E3 + poste fino no caminho da igreja; 5 holofotes da fachada -40 %; 6 uma janela acesa fraca em E2.
Toda luz tem luminaria visivel."""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
LP = '/Game/LIGHTING/VOL5_Exterior/Meshes/LP/'
FOLDER = 'Town/StreetProps'
CAND = unreal.LightUnits.CANDELAS
les.set_current_level_by_name('L_Library_Street')
FOG = [a for a in eas.get_all_level_actors() if 'Fog' in a.get_class().get_name()]
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('NP_Fix_') or 'Puddle' in a.get_actor_label():
        eas.destroy_actor(a)


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 80), unreal.Vector(x, y, -100),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, list(FOG),
                                                 unreal.DrawDebugTrace.NONE, True)
    if hit:
        t = hit.to_tuple()
        if t[0]:
            return t[4].z
    return None


def mesh(name, label, x, y, yaw, gz=None, z=None):
    a = eas.spawn_actor_from_object(unreal.load_asset(name if name.startswith('/') else LP + name), unreal.Vector(x, y, gz if z is None else z), unreal.Rotator(0, 0, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def light(cls, label, x, y, z, color, cd, radius, pitch=0.0, yaw=0.0, cone=None):
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z), unreal.Rotator(0, pitch, yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    c = a.get_component_by_class(unreal.LocalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units', CAND)
    c.set_editor_property('intensity', cd)
    c.set_editor_property('light_color', unreal.Color(r=255, g=int(color[1] * 255), b=int(color[2] * 255)))
    c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('cast_shadows', False)
    if cone:
        c.set_editor_property('outer_cone_angle', cone)
        c.set_editor_property('inner_cone_angle', cone * 0.3)
    return a


WARM = (1.0, 0.72, 0.45)
# rodada B (2026-11-29): o critico viu os postes de madeira acendendo so a si mesmos (200 cd contra 900 dos da Main)
POLE_CD = 550

# 2. desgaste do asfalto: REMOVIDO. Apaga qualquer decal NP_* com MI_NP_Wear_* / DamagedRoad
n = 0
for a in list(eas.get_all_level_actors()):
    if isinstance(a, unreal.DecalActor) and a.get_actor_label().startswith('NP_'):
        m = a.decal.get_decal_material()
        nm = m.get_name() if m else ''
        if nm.startswith('MI_NP_Wear_') or 'DamagedRoad' in nm or a.get_actor_label().startswith('NP_Wear_'):
            eas.destroy_actor(a)
            n += 1
print('decals de desgaste removidos', n)

# 3. lampada industrial na parede sul de W1 (passagem de servico), virada para o sul
mesh('SM_Light_Set_21b', 'NP_Fix_PassageLamp', 300, 850, 180, z=290)
light(unreal.PointLight, 'NP_Fix_PassageLampLight', 300, 832, 282, WARM, 28, 900)

# 4a. poste de madeira no E3 (braco para +X: o braco da malha vai para +Y local, entao yaw -90)
gz = ground(2650, -3350)
print('chao E3', gz)
p = mesh('SM_Light_Set_99a', 'NP_Fix_LotPole', 2650, -3350, -90, gz=gz)
# bounds locais da malha: x -19..20, y -22..79, z -15..433 -> o abajur fica na ponta do braco (+Y local = +X mundo), perto do topo
print('poste', p.get_actor_location())
light(unreal.SpotLight, 'NP_Fix_LotPoleLight', 2650 + 62, -3350, gz + 392, WARM, POLE_CD, 2300, pitch=-90, cone=65)

# 4b. poste fino no caminho da igreja
gz2 = ground(5150, -3500)
print('chao igreja', gz2)
if gz2 is not None:
    mesh('SM_Light_Outdoor_18a', 'NP_Fix_ChurchPost', 5150, -3500, 0, gz=gz2)
    light(unreal.PointLight, 'NP_Fix_ChurchPostLight', 5150, -3500, gz2 + 172, WARM, 14, 800)

# 7. lampada de parede na porta da igreja (parede oeste, virada para o estacionamento: yaw 180 para a 21d)
mesh('/Game/LIGHTING/VOL5_Exterior/Meshes/NN/SM_Light_Set_NN_21d', 'NP_Fix_ChurchDoorLamp', 6788, -3358, 180, z=190)
light(unreal.PointLight, 'NP_Fix_ChurchDoorLampLight', 6768, -3358, 200, WARM, 16, 900)

# 8. segunda lampada engradada no fundo da passagem (parede sul de W1)
mesh('SM_Light_Set_21b', 'NP_Fix_PassageLamp2', -700, 850, 180, z=290)
light(unreal.PointLight, 'NP_Fix_PassageLamp2Light', -700, 832, 282, WARM, 22, 800)

# 5. holofotes da fachada -40 % (valor absoluto, idempotente)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ('PR_SignLampLight_06', 'PR_SignLampLight_08', 'PR_SignLampLight_10'):
        a.get_component_by_class(unreal.SpotLightComponent).set_editor_property('intensity', 54.0)

# 6. janelas de cima acesas fracas, esparsas (5 no total na rua, 1 no hotel N1)
LITW = ('DB_N1_Building_01_A_0081', 'DB_W4_Building_05_A_0093', 'DB_W4_Building_05_A_0094', 'DB_E2_Building_05_B_0091', 'DB_W6_Building_01_A_0099', 'DB_W6_Building_01_A_0115', 'DB_E2_Building_05_B_0094', 'DB_E2_Building_05_B_0096', 'DB_E4_Building_05_C_0092', 'DB_E4_Building_05_C_0095')
lit = unreal.load_asset('/Game/Library/Materials/Town/MI_MS_WinLit_Dim')
for a in eas.get_all_level_actors():
    if a.get_actor_label() in LITW:
        c = a.static_mesh_component
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if m and m.get_name() in ('M_Town_WindowDark', 'MI_MS_WinLit_Dim'):
                c.set_material(i, lit)
                print('janela acesa', a.get_actor_label(), i)
# 10. holofotes de chao na frente da igreja (fachada X 6803), um de cada lado do portico, apontando para cima/para a fachada e a torre
import math
for k, (fy, fyaw) in enumerate([(-3830, 14), (-3270, -14)]):
    fx, fz = 6450, -12 + 12
    mesh('SM_Light_Set_61d', 'NP_Fix_ChurchFlood_%d' % k, fx, fy, fyaw, z=fz).set_actor_rotation(unreal.Rotator(0, 70, fyaw), False)
    light(unreal.SpotLight, 'NP_Fix_ChurchFloodLight_%d' % k, fx + 8, fy, fz + 12, (1.0, 0.88, 0.7), 800, 2800, pitch=70, yaw=fyaw, cone=32)

# 11. postes de madeira nas esquinas da Elm (braco para o centro do cruzamento 1764,3700)
for lbl, px, py, th in (('ElmNE', 2300, 3150, 44), ('ElmNW', 1250, 4250, -137)):
    g = ground(px, py)
    print('chao', lbl, g)
    if g is None:
        g = 10.0
    mesh('SM_Light_Set_99a', 'NP_Fix_%sPole' % lbl, px, py, th, gz=g)
    lx = px + 62 * (-math.sin(math.radians(th)))
    ly = py + 62 * math.cos(math.radians(th))
    light(unreal.SpotLight, 'NP_Fix_%sPoleLight' % lbl, lx, ly, g + 392, WARM, POLE_CD, 2300, pitch=-90, cone=65)

# 12. lanterna de parede na porta do hotel N1 (porta store_front_door em X~524, fachada virada para +X em X~580)
mesh('/Game/LIGHTING/VOL5_Exterior/Meshes/NN/SM_Light_Set_NN_21d', 'NP_Fix_HotelLantern', 582, 5059, 0, z=320)
light(unreal.PointLight, 'NP_Fix_HotelLanternLight', 596, 5059, 337, WARM, 16, 800)

les.set_current_level_by_name('L_Library')


# 13. esquinas da Church St (cruzamento 1764,-7100): poste de madeira com braco para o centro
for lbl, px, py in (('ChurchNW', 1250, -6600), ('ChurchSE', 2300, -7600)):
    th = math.degrees(math.atan2(-7100 - py, 1764 - px)) - 90  # braco (local +Y) aponta para o centro
    g = ground(px, py)
    print('chao', lbl, g)
    if g is None:
        g = 10.0
    mesh('SM_Light_Set_99a', 'NP_Fix_%sPole' % lbl, px, py, th, gz=g)
    lx = px + 62 * (-math.sin(math.radians(th)))
    ly = py + 62 * math.cos(math.radians(th))
    light(unreal.SpotLight, 'NP_Fix_%sPoleLight' % lbl, lx, ly, g + 392, WARM, POLE_CD, 2300, pitch=-90, cone=65)

# 14. variedade nos 9 postes da Main St: 3 vapor de mercurio, 1 morto (fora de Y -1500..1500), resto sodio
SL = sorted([a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('PR_StreetLight_')], key=lambda a: a.get_actor_label())
print('PR_StreetLight', [(a.get_actor_label(), round(a.get_actor_location().x), round(a.get_actor_location().y)) for a in SL])
far = [a for a in SL if abs(a.get_actor_location().y) > 1500]
dead = far[0] if far else None
import random as _r
_r.seed(7)
coolset = _r.sample([a for a in SL if a is not dead], 3)
for a in SL:
    c = a.get_component_by_class(unreal.SpotLightComponent) or a.get_component_by_class(unreal.LightComponent)
    if a is dead:
        c.set_editor_property('intensity', 0.0)
        print('MORTO', a.get_actor_label())
    elif a in coolset:
        c.set_editor_property('light_color', unreal.Color(191, 217, 255, 255))
        print('FRIO', a.get_actor_label())
