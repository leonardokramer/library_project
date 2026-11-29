"""Acabamento de fora do diner Double Triangle (lote E2, colocado por Tools/demo_place.py).
O salao vem pronto; por fora o pacote so tem cubos cinza de bloqueio. Aqui:
  - cubos de parede/topo -> tijolo do Modular Building Set alinhado ao mundo (M_Town_WorldBrick: nao estica);
  - cubo da marquise -> metal pintado (MI_Town_Trim);
  - vidros do diner -> M_Town_GlassClear (translucido escuro; os do pacote ficavam brancos dentro da nevoa).
Rodar depois do demo_place: py "<projeto>/Tools/town_diner.py"
"""
import unreal

MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
MAT = '/Game/Library/Materials/Town'
TEX = '/Game/ModularBuildingSet/Textures/'
WAT = '/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedTexture'
WAN = '/Engine/Functions/Engine_MaterialFunctions01/Texturing/WorldAlignedNormal'


def world_brick():
    path = MAT + '/M_Town_WorldBrick'
    if EAL.does_asset_exist(path):
        return unreal.load_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Town_WorldBrick', MAT, unreal.Material, unreal.MaterialFactoryNew())
    size = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -900, 200)
    size.set_editor_property('constant', unreal.LinearColor(300, 300, 300, 1))   # 3 m por repeticao (tijolo em escala real)
    for i, (tex, fn, prop) in enumerate(((TEX + 'brick_wall_tiling_c_dark_red', WAT, unreal.MaterialProperty.MP_BASE_COLOR),
                                         (TEX + 'brick_wall_tiling_n', WAN, unreal.MaterialProperty.MP_NORMAL))):
        t = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObject, -900, -200 + i * 300)
        t.set_editor_property('texture', unreal.load_asset(tex))
        f = MEL.create_material_expression(m, unreal.MaterialExpressionMaterialFunctionCall, -500, -200 + i * 300)
        f.set_editor_property('material_function', unreal.load_asset(fn))
        MEL.connect_material_expressions(t, '', f, 'TextureObject')
        MEL.connect_material_expressions(size, '', f, 'TextureSize')
        MEL.connect_material_property(f, 'XYZ Texture', prop)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 500)
    r.set_editor_property('r', 0.85)
    MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_asset(path, False)
    return m


def clear_glass():
    path = MAT + '/M_Town_GlassClear'
    if EAL.does_asset_exist(path):
        return unreal.load_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Town_GlassClear', MAT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    for prop_name in ('use_translucency_vertex_fog', 'apply_fogging'):
        try:
            m.set_editor_property(prop_name, False)
        except Exception:
            pass
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property('constant', unreal.LinearColor(0.02, 0.025, 0.03, 1))
    o = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200)
    o.set_editor_property('r', 0.22)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 300)
    r.set_editor_property('r', 0.05)
    MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(o, '', unreal.MaterialProperty.MP_OPACITY)
    MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m)
    EAL.save_asset(path, False)
    return m


def run():
    brick, glass = world_brick(), clear_glass()
    trim = unreal.load_asset(MAT + '/MI_Town_Trim')
    nb = ng = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not a.get_actor_label().startswith('DB_E2_') or not isinstance(a, unreal.StaticMeshActor):
            continue
        c = a.static_mesh_component
        sm = c.static_mesh
        if sm and sm.get_name() == 'Cube':
            s = a.get_actor_scale3d()
            loc = a.get_actor_location()
            if loc.z < 50 and s.z > 30:      # piso de bloqueio (fica como esta)
                continue
            c.set_material(0, trim if s.z < 1 else brick)   # placa fina horizontal = marquise
            nb += 1
            continue
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if m and 'Glass' in m.get_name():
                c.set_material(i, glass)
                ng += 1
    print('cubos', nb, 'vidros', ng)


run()
