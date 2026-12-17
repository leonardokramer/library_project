"""Decoracao da fachada da livraria SEM mudar o predio (as 10 ideias aprovadas em 2026-11-28).
A livraria fica do tamanho e com as janelas que tem; tudo aqui e acabamento por cima. Rotulos 'LD_' no
subnivel L_Library_Street; idempotente (apaga os LD_ e recoloca). Cada secao so roda se os assets existem.
  1 parede: copia fina (5,7 cm) das paredes da Stationer, 3,5 cm a frente, com reboco creme envelhecido
    (MI nosso filho do MI_Plaster_Texture_01; o interior nao muda)
Rodar: py "<projeto>/Tools/town_libdecor.py"
"""
import unreal

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAL = unreal.EditorAssetLibrary
MAT_DIR = '/Game/Library/Materials/Town'


def exists(p):
    return EAL.does_asset_exist(p)


def mi(name, parent, vectors=None, scalars=None):
    path = MAT_DIR + '/' + name
    if exists(path):
        m = unreal.load_asset(path)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, MAT_DIR, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    m.set_editor_property('parent', unreal.load_asset(parent))
    for k, v in (vectors or {}).items():
        unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(m, k, unreal.LinearColor(*v))
    for k, v in (scalars or {}).items():
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m, k, v)
    EAL.save_asset(path, False)
    return m


def put(label, mesh, loc, rot=(0, 0, 0), scale=(1, 1, 1), mats=None):
    a = eas.spawn_actor_from_object(unreal.load_asset(mesh), unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label('LD_' + label)
    a.set_folder_path('Town/LibraryDecor')
    for i, m in (mats or {}).items():
        a.static_mesh_component.set_material(i, m)
    return a


def wall():
    plaster = mi('MI_Town_LibPlaster', '/Game/Stationer/Materials/MaterialInstances/Plaster/MI_Plaster_Texture_01',
                 vectors={'Color Tint': (0.47, 0.45, 0.41, 1)})   # creme acinzentado (o ocre ficou amarelo demais na luz da rua)
    src = {}
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        if l in ('WallBiggerwWindow', 'WallBiggerwWindow2', 'WallBiggerwWindow3', 'Wall_Small13', 'Wall_Small14', 'Wall_Small15'):
            src[l] = a
    for l, a in src.items():
        p = a.get_actor_location()
        r = a.get_actor_rotation()
        put('Wall_' + l, a.static_mesh_component.static_mesh.get_path_name(), (p.x + 13.5, p.y, p.z),
            (r.roll, r.pitch, r.yaw), (1, 0.3, 1), {0: plaster})
    return len(src)


TEX_SRC = 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownTex'
TEX_DIR = '/Game/Library/Textures/Town'
MEL = unreal.MaterialEditingLibrary


def tex(name):
    """Importa (uma vez) uma textura gerada em Saved/TownTex."""
    path = TEX_DIR + '/' + name
    if not exists(path):
        t = unreal.AssetImportTask()
        t.filename = TEX_SRC + '/' + name + '.png'
        t.destination_path = TEX_DIR
        t.automated = True
        t.save = True
        t.replace_existing = True
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return unreal.load_asset(path)


def gold_master():
    """Material de letra dourada pintada no vidro: mascara pelo alfa, metalico."""
    path = MAT_DIR + '/M_Town_GoldLeaf'
    if exists(path):
        return unreal.load_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Town_GoldLeaf', MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    t = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0)
    t.set_editor_property('parameter_name', 'Letters')
    met = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300)
    met.set_editor_property('r', 0.85)
    rough = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 400)
    rough.set_editor_property('r', 0.38)
    MEL.connect_material_property(t, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(t, 'A', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.connect_material_property(met, '', unreal.MaterialProperty.MP_METALLIC)
    MEL.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_asset(path, False)
    return m


def glass_letters():
    """Ideia 2: letreiro dourado pintado nas duas vitrines grandes."""
    gm = gold_master()
    n = 0
    for name, y in (('T_Lib_Glass_Books', -299), ('T_Lib_Glass_Est', 0)):
        t = tex(name)
        m = mi('MI_' + name[2:], gm.get_path_name())
        MEL.set_material_instance_texture_parameter_value(m, 'Letters', t)
        EAL.save_asset(m.get_path_name(), False)
        # plano do motor: X local = largura do texto, Z local = normal. Texto correndo para -Y (leitura de quem
        # olha da rua para -X), face para +X.
        r = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(0, -1, 0), unreal.Vector(1, 0, 0))
        put('Glass_' + name[6:], '/Engine/BasicShapes/Plane', (1048.5, y, 185), (r.roll, r.pitch, r.yaw), (2.0, 1.0, 1.0), {0: m})
        n += 1
    return n


def awning():
    """Ideia 4: o mesmo toldo, com a lona do Modular Building Set em verde-escuro."""
    canvas = mi('MI_Town_AwningCanvas', '/Game/ModularBuildingSet/materials/Cloth/cloth_awning_intact__default',
                vectors={'Color_cloth1': (0.010, 0.032, 0.020, 0)})
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == 'FC_SM_Lib_Awning':
            a.static_mesh_component.set_material(0, canvas)
            return 1
    return 0


def sign_master():
    """Material de placa/papel: mascara pelo alfa, fosco, nao metalico."""
    path = MAT_DIR + '/M_Town_SignTex'
    if exists(path):
        return unreal.load_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Town_SignTex', MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    t = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -500, 0)
    t.set_editor_property('parameter_name', 'Tex')
    rough = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 300)
    rough.set_editor_property('r', 0.65)
    MEL.connect_material_property(t, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(t, 'A', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_asset(path, False)
    return m


def face_x(label, texname, loc, w, h):
    """Plano com textura virado para a rua (+X), texto correndo para -Y."""
    m = mi('MI_' + texname[2:], sign_master().get_path_name())
    MEL.set_material_instance_texture_parameter_value(m, 'Tex', tex(texname))
    EAL.save_asset(m.get_path_name(), False)
    r = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(0, -1, 0), unreal.Vector(1, 0, 0))
    return put(label, '/Engine/BasicShapes/Plane', loc, (r.roll, r.pitch, r.yaw), (w / 100.0, h / 100.0, 1.0), {0: m})


def door_details():
    """Ideia 6: placa esmaltada com o numero no pilar norte, ao lado da porta, e o cartao de horario colado no
    vidro ao lado da porta (nada preso na folha da porta, que abre)."""
    face_x('Number', 'T_Lib_Number', (1063.6, 450, 205), 36, 18)
    # 2026-12-17: o cartao de horario saiu (ficava atras do caixilho; Tools/facade_declutter.py)
    return 1


def downspouts():
    """Ideia 9: calha de descida em cada quina, da cornija ate a calcada, com a curva de saida para a rua."""
    if not exists('/Game/BUILDINGS/VOL9_PipesDrainage/Meshes/NN/SM_Gutters_Modular_NN_01k'):
        base = None
        for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/BUILDINGS/VOL9_PipesDrainage', recursive=True):
            if str(a.asset_name) == 'SM_Gutters_Modular_NN_01k' and '/LP/' not in str(a.package_name):
                base = str(a.package_name).rsplit('/', 1)[0]
        if not base:
            return 0
    else:
        base = '/Game/BUILDINGS/VOL9_PipesDrainage/Meshes/NN'
    # 2026-11-28: a frente vai so ate as pilastras (Y +-474); as paredes laterais ficam em Y +-450 (medido por raio).
    # O cano desce pela parede LATERAL, 6 cm fora dela, logo atras da quina (X 1030); curva de cima entra na parede,
    # curva de baixo sai para longe dela.
    n = 0
    for side, y, top_yaw, foot_yaw in (('N', 456, 180, 0), ('S', -456, 0, 180)):
        put('Spout_top_' + side, base + '/SM_Gutters_Modular_NN_01m', (1030, y, 760), (0, 0, top_yaw))
        for z in range(730, 129, -100):
            put('Spout_%s_%d' % (side, z), base + '/SM_Gutters_Modular_NN_01k', (1030, y, z))
            n += 1
        put('Spout_foot_' + side, base + '/SM_Gutters_Modular_NN_01n', (1030, y, 30), (0, 0, foot_yaw))
    return n


def decal(label, mi_src, loc, size, opacity):
    """Decalque da Dekogon numa copia nossa (os originais saem pretos e opacos; Opacity Multi reduzido).
    Projeta para -X (na fachada virada para a rua)."""
    name = 'MI_Town_' + mi_src.split('/')[-1].replace('MI_DECAL_', 'Dec_') + '_%02d' % int(opacity * 100)
    m = mi(name, mi_src, scalars={'Opacity Multi': opacity})
    a = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(*loc), unreal.Rotator(0, 0, 180))
    a.decal.set_decal_material(m)
    a.decal.set_editor_property('decal_size', unreal.Vector(*size))
    a.set_actor_label('LD_' + label)
    a.set_folder_path('Town/LibraryDecor')
    return a


def weathering():
    """Ideia 1 (desgaste): escorridos sob a cornija entre as janelas, sujeira no pe das pilastras,
    um remendo de reboco caido entre a janela sul e a pilastra."""
    G = '/Game/DECALS/VOL5_Grunge/'
    D = '/Game/DECALS/VOL4_Decay/'
    if not exists(G + 'Materials/MI_DECAL_Leak_03a'):
        found = {}
        for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/DECALS', recursive=True):
            found[str(a.asset_name)] = str(a.package_name)
        P = lambda n: found.get(n)
    else:
        P = lambda n: (G if 'Leak' in n or 'Dirt' in n or 'Grunge' in n else D) + 'Materials/' + n
    n = 0
    for k, (y, src) in enumerate(((-155, 'MI_DECAL_Leak_03a'), (140, 'MI_DECAL_Leak_07a'), (-390, 'MI_DECAL_Leak_10a'))):
        if P(src):
            decal('Leak_%d' % k, P(src), (1058, y, 640), (20, 45, 170), 0.55)
            n += 1
    for k, y in enumerate((-450, 450)):
        if P('MI_DECAL_Dirt_06a'):
            decal('Dirt_%d' % k, P('MI_DECAL_Dirt_06a'), (1066, y, 45), (30, 70, 90), 0.6)
            n += 1
    if P('MI_DECAL_Damage_Wall_05a'):
        decal('Patch', P('MI_DECAL_Damage_Wall_05a'), (1058, -385, 470), (20, 70, 80), 0.9)
        n += 1
    return n


def blade_sign():
    """Ideia 3: placa pendurada de lado, presa num braco de ferro no pilar norte (ao lado da porta), acima do
    letreiro. Tabua fina pintada dos dois lados (textura nossa, nome trocavel)."""
    m = mi('MI_Lib_BladeSign', sign_master().get_path_name())
    MEL.set_material_instance_texture_parameter_value(m, 'Tex', tex('T_Lib_BladeSign'))
    EAL.save_asset(m.get_path_name(), False)
    paint = unreal.load_asset(MAT_DIR + '/MI_Town_Band')
    metal = unreal.load_asset(MAT_DIR + '/MI_Town_Metal')
    Y, X0 = 452, 1078          # plano da placa e onde ela comeca (frente do pilar = 1063)
    W, H, ZC = 90.0, 60.0, 392  # tabua 90 x 60, centro em Z 392 (acima do letreiro, abaixo das janelas)
    XC = X0 + W / 2
    put('Blade_Board', '/Engine/BasicShapes/Cube', (XC, Y, ZC), scale=(W / 100.0, 0.03, H / 100.0), mats={0: paint})
    for side, ny in (('N', 1), ('S', -1)):
        # quem olha do lado +Y tem a direita em +X; do lado -Y, em -X
        r = unreal.MathLibrary.make_rot_from_xz(unreal.Vector(ny, 0, 0), unreal.Vector(0, ny, 0))
        put('Blade_Face' + side, '/Engine/BasicShapes/Plane', (XC, Y + ny * 1.7, ZC), (r.roll, r.pitch, r.yaw),
            (W / 100.0, H / 100.0, 1.0), {0: m})
    # braco horizontal e mao-francesa (cilindros de ferro pintado)
    put('Blade_Arm', '/Engine/BasicShapes/Cylinder', (1063 + 57, Y, ZC + H / 2 + 12), (0, 90, 0), (0.03, 0.03, 1.14), {0: metal})
    ang = 28.0
    put('Blade_Brace', '/Engine/BasicShapes/Cylinder', (1063 + 34, Y, ZC + H / 2 - 6), (0, 90 - ang, 0), (0.022, 0.022, 0.78), {0: metal})
    for x in (X0 + 8, X0 + W - 8):
        put('Blade_Hook_%d' % x, '/Engine/BasicShapes/Cylinder', (x, Y, ZC + H / 2 + 6), (0, 0, 0), (0.012, 0.012, 0.12), {0: metal})
    return 1


def bargain_crates():
    """Ideia 7: dois caixotes de livros baratos em cima do banco da frente (PR_Bench_41, Y -380..-220,
    tampo em Z 50), com os nossos livros em pe (lombada para a rua) e um cartao "$1 each" preso no caixote."""
    import random
    random.seed(1952)
    crate = '/Game/MERIDIAN/VOL12_HolyPinesChurch/Meshes/NN/SM_Record_Crate_NN_01c'
    if not exists(crate):
        return 0
    books = sorted(str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Library/Meshes/Books', recursive=True)
                   if str(a.asset_class_path.asset_name) == 'StaticMesh')
    n = 0
    for k, cy in enumerate((-338, -260)):
        put('Crate_%d' % k, crate, (1109, cy, 50))
        y = cy - 19
        while y < cy + 18:
            b = unreal.load_asset(random.choice(books))
            bb = b.get_bounding_box()
            t = bb.max.x - bb.min.x
            tilt = random.uniform(-6, 6)
            # yaw 90: Y local (largura da capa, lombada em y=0) vai para -X; a lombada fica do lado da rua
            put('CrateBook_%d_%d' % (k, n), b.get_path_name(), (1109 + 8.5, y + t / 2, 53), (tilt, 0, 90))
            y += t + 0.4
            n += 1
    # 2026-12-17: o adesivo de preco saiu (flutuava sem os caixotes; Tools/facade_declutter.py)
    return n


def door_lanterns():
    """Ideia 5: as duas arandelas da porta (PR_DoorLantern_01/03, com as luzes PR_DoorLanternLight_02/04)
    viram lanternas de carruagem de ferro do Lighting VOL.5. So troca a malha; a luz continua a mesma.
    (Se o script das pecas da rua rodar de novo, as arandelas antigas voltam: rode este depois.)"""
    lantern = '/Game/LIGHTING/VOL5_Exterior/Meshes/NN/SM_Light_Set_NN_21d'
    if not exists(lantern):
        return 0
    m = unreal.load_asset(lantern)
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label() in ('PR_DoorLantern_01', 'PR_DoorLantern_03'):
            a.static_mesh_component.set_static_mesh(m)
            a.set_actor_scale3d(unreal.Vector(1.4, 1.4, 1.4))
            n += 1
    return n


def run():
    n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('LD_'):
            eas.destroy_actor(a)
            n += 1
    les.set_current_level_by_name('L_Library_Street')
    log = ['apagados %d' % n, 'parede %d' % wall(), 'toldo %d' % awning(),
           'porta %d' % door_details(), 'calhas %d' % downspouts(), 'desgaste %d' % weathering(), 'placa %d' % blade_sign(), 'caixotes %d' % bargain_crates()]  # 2026-12-17: sem letreiro no vidro e sem arandelas (facade_declutter.py)
    les.set_current_level_by_name('L_Library')
    print('; '.join(log))


run()
