"""Widow St (2026-11-29, Fase C): rua residencial no oeste da cidade. Idempotente (rotulos 'WD_'), no subnivel L_Library_Street.
Leito X -7000..-6200 (8 m), Y -6700..3300; calcada de 1,5 m e faixa de grama de 1,5 m de cada lado (meio-fio, grama, calcada);
gramado dos lotes leste (R1.1..R1.4) ate X -2300; extensoes da Church St (Y -7500..-6700) e da Elm St (Y 3300..4100) ate o oeste;
2 postes de madeira com luminaria e spot. Estilo igual ao town_street.py (MI_Town_Road, pecas SM_GS_Sidewalk).
Rodar: py "<caminho>/town_widow.py"  (com o Simulate DESLIGADO)
"""
import unreal, traceback
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\town_widow.log'
MAT_DIR = '/Game/Library/Materials/Town'
SW = '/Game/BUILDINGS/VOL13_Sidewalks/Meshes/'
PLANE = '/Engine/BasicShapes/Plane'
LP = '/Game/LIGHTING/VOL5_Exterior/Meshes/LP/'
SOIL = '/Game/MERIDIAN/VOL21_55ElmStreet/Materials/Instances/MI_Ground_Dirt_Soil_01a'
ROAD_X0, ROAD_X1 = -7000, -6200
Y0, Y1 = -6700, 3300
SIDE_Z = -11
FOLDER = 'Town/Widow'
POLES_Y = (-4200, 600)

def log(*a):
    with open(LOG, 'a') as f:
        f.write(' '.join(str(x) for x in a) + '\n')

def mi_lawn():
    path = MAT_DIR + '/MI_Widow_Lawn'
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_Widow_Lawn', MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    m.set_editor_property('parent', unreal.load_asset(SOIL))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(m, 'Albedo Color Tint (Base)', unreal.LinearColor(0.16, 0.24, 0.06, 1))
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(m, 'Base Color Tint (Mask)', unreal.LinearColor(0.35, 0.45, 0.12, 1))
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m, 'Texture Coord', 9.0)
    unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m, 'Normal Intensity', 0.25)
    unreal.EditorAssetLibrary.save_asset(path, False)
    return m

def run():
    open(LOG, 'w').close()
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    les.set_current_level_by_name('L_Library_Street')
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('WD_'):
            eas.destroy_actor(a)
    road = unreal.load_asset(MAT_DIR + '/MI_Town_Road')
    yellow = unreal.load_asset(MAT_DIR + '/MI_Town_Yellow')
    lawn = mi_lawn()
    n = [0]
    FIND = {}
    for root in ('/Game/BUILDINGS/VOL13_Sidewalks', '/Game/LIGHTING/VOL5_Exterior'):
        for ad in ar.get_assets_by_path(root, recursive=True):
            FIND.setdefault(str(ad.asset_name), str(ad.package_name))
    def put(obj, loc, yaw=0.0, scale=(1, 1, 1), label='x', mat=None):
        o = unreal.load_asset(obj if obj.startswith('/Engine') else FIND[obj.split('/')[-1]])
        a = eas.spawn_actor_from_object(o, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        a.set_actor_scale3d(unreal.Vector(*scale))
        n[0] += 1
        a.set_actor_label('WD_%s_%03d' % (label, n[0]))
        a.set_folder_path(FOLDER)
        if mat:
            a.static_mesh_component.set_material(0, mat)
        return a
    # leito de asfalto, placas de 8 m (a ultima mais curta)
    y = Y0
    while y < Y1:
        h = min(800, Y1 - y)
        put(PLANE, ((ROAD_X0 + ROAD_X1) / 2.0, y + h / 2.0, SIDE_Z), 0, (8.0, h / 100.0, 1), 'Road', road)
        y += h
    # faixa dupla amarela no meio
    cx = (ROAD_X0 + ROAD_X1) / 2.0
    for dx in (-9, 9):
        put(PLANE, (cx + dx, (Y0 + Y1) / 2.0, SIDE_Z + 0.4), 0, (0.10, (Y1 - Y0) / 100.0, 1), 'CenterLine', yellow)
    # extensoes das ruas transversais ate o oeste (mesmo material e cotas das existentes)
    for x in range(-7800, -3600, 800):
        w = min(800, -3600 - x)
        put(PLANE, (x + w / 2.0, -7100, SIDE_Z), 0, (w / 100.0, 8.0, 1), 'ChurchExt', road)
    for x in range(-7800, -2400, 800):
        w = min(800, -2400 - x)
        put(PLANE, (x + w / 2.0, 3700, -10.9), 0, (w / 100.0, 8.0, 1), 'ElmExt', road)
    # lado leste: meio-fio, calcada (04a escalada a 150 cm); oeste espelhado
    for y0 in range(Y0, Y1, 400):
        put(SW + 'SM_GS_Sidewalk_400_05a', (ROAD_X1 + 15, y0, SIDE_Z), -90, label='CurbE')
        put(SW + 'SM_GS_Sidewalk_400_04a', (-5900, y0, SIDE_Z), -90, (1, 0.746, 1), 'SideE')
    for y0 in range(Y0 + 400, Y1 + 1, 400):
        put(SW + 'SM_GS_Sidewalk_400_05a', (ROAD_X0 - 15, y0, SIDE_Z), 90, label='CurbW')
        put(SW + 'SM_GS_Sidewalk_400_04a', (-7315, y0, SIDE_Z), 90, (1, 0.746, 1), 'SideW')
    # gramado: faixa leste + sob a calcada + lotes ate X -2300 (3 colunas); oeste (faixa + terreno ate -7900)
    rows = 9
    rh = (Y1 - Y0) / float(rows)
    for r in range(rows):
        yc = Y0 + rh * (r + 0.5)
        for c in range(3):
            w = (-2300 - (ROAD_X1 + 15)) / 3.0
            put(PLANE, (ROAD_X1 + 15 + w * (c + 0.5), yc, 0), 0, (w / 100.0, rh / 100.0, 1), 'LawnE', lawn)
        w = (ROAD_X0 - 15) - (-7900)
        put(PLANE, (-7900 + w / 2.0, yc, 0), 0, (w / 100.0, rh / 100.0, 1), 'LawnW', lawn)
    # postes de madeira com luminaria na faixa de grama leste (braco para o leito: yaw 90)
    for py in POLES_Y:
        px = -6118
        put(LP + 'SM_Light_Set_99a', (px, py, 0), 90, label='Pole')
        a = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(px - 62, py, 392), unreal.Rotator(0, -90, 0))
        a.set_actor_label('WD_PoleLight_%d' % py); a.set_folder_path(FOLDER)
        c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        c.set_editor_property('intensity', 550.0)
        c.set_editor_property('light_color', unreal.Color(r=255, g=184, b=115))
        c.set_editor_property('attenuation_radius', 2300.0)
        c.set_editor_property('cast_shadows', False)
        c.set_editor_property('outer_cone_angle', 65.0)
        c.set_editor_property('inner_cone_angle', 65.0 * 0.3)
    les.set_current_level_by_name('L_Library')
    log('spawned', n[0])

try:
    run()
except Exception:
    log(traceback.format_exc())
