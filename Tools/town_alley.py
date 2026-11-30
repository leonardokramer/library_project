"""Fase A (2026-11-29): fim da passagem de servico e beco dos fundos. Idempotente (rotulos AL_), pasta Town/Alley, nivel L_Library_Street.
Rodar pelo vigia com o Simulate DESLIGADO. Cerca com portao fechado e corrente fechando a passagem (X -795, Y 440..857: encosta no canto NO da
livraria e na parede sul do W1, senao o jogador contornaria pela lateral da livraria), asfalto velho, cacamba, sacos, poste de madeira com
lampada dim e cerca de madeira dos quintais em X -2250."""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
les.set_current_level_by_name('L_Library_Street')
FOLDER = 'Town/Alley'
GZ = -12.0
M = '/Game/MERIDIAN/'
FM = '/Game/FENCES/VOL4_OldFences/Meshes/NN/SM_Fence_Metal_NN_'
FW = M + 'VOL31_14WidowSt/Meshes/NN/SM_Fence_Set_NN_'
BAG = M + 'VOL55_KingWashStrip/Meshes/NN/SM_Trashbags_NN_'
DUMP = M + 'VOL55_KingWashStrip/Meshes/NN/SM_Trash_Plastic_Dumpster_NN_01a'
POLE = '/Game/LIGHTING/VOL5_Exterior/Meshes/LP/SM_Light_Set_99a'
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith(('AL_', 'ALG_')):
        eas.destroy_actor(a)
FOG = [a for a in eas.get_all_level_actors() if 'Fog' in a.get_class().get_name()]


def put(path, label, x, y, yaw=0.0, z=GZ, scale=(1, 1, 1), center=False, roll=0.0):
    """center=True: (x, y) e o centro da caixa em planta (pivo das cercas e na ponta)."""
    a = eas.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, z), unreal.Rotator(roll, 0, yaw))
    a.set_actor_scale3d(unreal.Vector(*scale))
    if center:
        o, e = a.get_actor_bounds(True)
        a.set_actor_location(unreal.Vector(x + (x - o.x), y + (y - o.y), z), False, False)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


# 1. cerca com portao fechando a passagem (arame/ripas metalicas FENCES; colisao da malha ligada)
FX = -795
put(FM + '14e', 'AL_Gate_S', FX, 544, 90, scale=(1.03, 1, 1), center=True)
put(FM + '14e', 'AL_Gate_N', FX, 753, 90, scale=(1.03, 1, 1), center=True)
for i, y in enumerate((444, 648, 853)):
    put(FM + '14h', 'AL_GatePost_%d' % i, FX, y, 0)
# volume invisivel de seguranca (a malha ja tem colisao, mas a cerca e vazada)
bv = eas.spawn_actor_from_class(unreal.BlockingVolume, unreal.Vector(FX, 648, 125), unreal.Rotator(0, 0, 0))
bv.set_actor_label('AL_Block'); bv.set_folder_path(FOLDER)
bv.set_actor_scale3d(unreal.Vector(0.1, 4.2, 2.5))

# 2. asfalto velho do beco (ladrilhos de 4 m, 1 cm acima do terreno), sem invadir o W4 (X > -1414 e Y < -474)
plane = '/Engine/BasicShapes/Plane'
road = unreal.load_asset('/Game/Library/Materials/Town/MI_Town_Road')
n = 0
for xi in range(-2250, -940, 400):
    for yi in range(-600, 1600, 400):
        cx, cy = xi + 200, yi + 200
        if cx > -1414 and cy < -474:
            continue
        if cx > -940:
            continue
        t = put(plane, 'AL_Asph_%d' % n, cx, cy, 0, z=GZ + 1, scale=(4, 4, 1))
        t.static_mesh_component.set_material(0, road)
        n += 1

# 3. cacamba junto aos fundos do W1 (parede oeste, X -940) e sacos ao redor
put(DUMP, 'AL_Dumpster', -975, 1010, 0)
put(BAG + '03d', 'AL_Bag_1', -992, 1075, 20)
put(BAG + '03g', 'AL_Bag_2', -1010, 945, 80)
put(BAG + '03g', 'AL_Bag_3', -1035, 1030, 200)

# 4. poste de madeira com braco e lampada dim no beco
px, py = -1700, 650
put(POLE, 'AL_Pole', px, py, -90)
sp = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(px + 62, py, GZ + 392), unreal.Rotator(0, -90, 0))
sp.set_actor_label('AL_PoleLight'); sp.set_folder_path(FOLDER)
c = sp.get_component_by_class(unreal.LocalLightComponent)
c.set_mobility(unreal.ComponentMobility.MOVABLE)
c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
c.set_editor_property('intensity', 350)   # rodada B: 120 nao chegava ao chao
c.set_editor_property('light_color', unreal.Color(r=255, g=184, b=115))
c.set_editor_property('attenuation_radius', 1800)
c.set_editor_property('cast_shadows', False)
c.set_editor_property('outer_cone_angle', 60)
c.set_editor_property('inner_cone_angle', 18)

# 5. cerca de madeira velha dos quintais (X -2250, Y -600..1600), pecas de ~6 m
y = -600
i = 0
pieces = ['14h', '14i', '14h', '14i']
while y < 1600:
    nm = pieces[i % 4]
    f = put(FW + nm, 'AL_Yard_%d' % i, -2250, y, 90 + (1.2 if i % 2 else -0.8))
    o, e = f.get_actor_bounds(True)
    f.set_actor_location(f.get_actor_location() + unreal.Vector(0, y - (o.y - e.y), 0), False, False)
    y += 2 * e.y - 4
    i += 1
print('AL feito: asfalto', n, 'cercas quintal', i)
