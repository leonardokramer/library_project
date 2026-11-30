"""Asfalto fosco com pocas de verdade e ferrugem (2026-11-30, pedido do usuario: "o asfalto parece plastico, uma camada
molhada em tudo; queria pocas aqui e ali"). Idempotente; atores WR_*.
1. MI_Town_Road (todas as ruas) fica fosco: o brilho molhado global sai.
2. Pocas: decalque nosso M_Town_PuddleDecal (escuro, quase espelho, borda irregular pela mascara de
   Tools/make_puddle_mask.py) nas sarjetas e em buracos da Main, perto dos postes, para refletir a luz deles.
3. Ferrugem: copias nossas dos materiais do hidrante e das lixeiras de rua, mais escuras e avermelhadas, com
   escorridos (decalques do DECALS VOL.5) no pe.
Rodar no editor (vigia). Antes, gere a mascara: python Tools/make_puddle_mask.py
"""
import unreal, random
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
T = '/Game/Library/Materials/Town/'
ROUGH = globals().get('ROUGH', 4.0)
done = []
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('WR_'):
        eas.destroy_actor(a)

# ---------------------------------------------------------------- 1. asfalto fosco
road = unreal.load_asset(T + 'MI_Town_Road')
MEL.set_material_instance_scalar_parameter_value(road, 'Roughness Multi', ROUGH)
MEL.set_material_instance_scalar_parameter_value(road, 'Roughness Power', 0.35)
# o pai (MI_Asphalt_09a) tem 'Metalness Map?' desligado e 'Metalness Value' 1.0: o asfalto inteiro era METAL, dai a
# camada de espelho "de plastico" em toda a rua. Metal 0 = asfalto de verdade.
MEL.set_material_instance_scalar_parameter_value(road, 'Metalness Value', 0.0)
# 2a versao (usuario: "o asfalto ainda ta todo molhado"): o mapa de rugosidade do pacote deixa manchas brilhantes;
# desligado, vale o 'Roughness' fixo = asfalto seco e fosco por igual
MEL.set_material_instance_static_switch_parameter_value(road, 'Roughness Map?', False)
MEL.set_material_instance_scalar_parameter_value(road, 'Roughness', 0.92)
MEL.update_material_instance(road); EAL.save_asset(T + 'MI_Town_Road', False)
done.append('asfalto fosco')

# ---------------------------------------------------------------- 2. pocas
TP = '/Game/Library/Textures/Town/T_Town_PuddleMask'
t = unreal.AssetImportTask()
t.set_editor_property('filename', r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownPlans/T_Town_PuddleMask.png')
t.set_editor_property('destination_path', '/Game/Library/Textures/Town'); t.set_editor_property('destination_name', 'T_Town_PuddleMask')
t.set_editor_property('replace_existing', True); t.set_editor_property('automated', True); t.set_editor_property('save', True)
if not EAL.does_asset_exist(TP):
    AT.import_asset_tasks([t])
tex = unreal.load_asset(TP)
tex.set_editor_property('srgb', False); tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE)
EAL.save_asset(TP, False)
MP = T + 'M_Town_PuddleDecal'
fresh = not EAL.does_asset_exist(MP)
if fresh or globals().get('REBUILD', False):
    if fresh:
        m = AT.create_asset('M_Town_PuddleDecal', T[:-1], unreal.Material, unreal.MaterialFactoryNew())
    else:          # refaz o grafo no mesmo asset (apagar um material em uso abre dialogo)
        m = unreal.load_asset(MP); MEL.delete_all_material_expressions(m)
    m.set_editor_property('material_domain', unreal.MaterialDomain.MD_DEFERRED_DECAL)
    # decalque so aceita TranslucentGreyTransmittance / ColorTransmittance / AlphaComposite
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_ALPHA_COMPOSITE)
    E = lambda cls, x, y: MEL.create_material_expression(m, cls, x, y)
    ts = E(unreal.MaterialExpressionTextureSampleParameter2D, -600, 200)
    ts.set_editor_property('parameter_name', 'Mask'); ts.set_editor_property('texture', tex)
    ts.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
    op = E(unreal.MaterialExpressionScalarParameter, -600, 400); op.set_editor_property('parameter_name', 'Opacity'); op.set_editor_property('default_value', 0.7)
    mul = E(unreal.MaterialExpressionMultiply, -300, 250)
    MEL.connect_material_expressions(ts, 'R', mul, 'A'); MEL.connect_material_expressions(op, '', mul, 'B')
    MEL.connect_material_property(mul, '', unreal.MaterialProperty.MP_OPACITY)
    bc = E(unreal.MaterialExpressionVectorParameter, -600, -200); bc.set_editor_property('parameter_name', 'Color')
    bc.set_editor_property('default_value', unreal.LinearColor(0.025, 0.024, 0.022, 1))
    bm = E(unreal.MaterialExpressionMultiply, -300, -150)    # AlphaComposite: cor pre-multiplicada pela opacidade
    MEL.connect_material_expressions(bc, '', bm, 'A'); MEL.connect_material_expressions(mul, '', bm, 'B')
    MEL.connect_material_property(bm, '', unreal.MaterialProperty.MP_BASE_COLOR)
    ro = E(unreal.MaterialExpressionScalarParameter, -600, 0); ro.set_editor_property('parameter_name', 'Roughness'); ro.set_editor_property('default_value', 0.3)
    MEL.connect_material_property(ro, '', unreal.MaterialProperty.MP_ROUGHNESS)
    # sem normal propria: o relevo do asfalto continua (com normal lisa + espelho perfeito o Lumen granulava)
    MEL.recompile_material(m); EAL.save_asset(MP, False)
pm = unreal.load_asset(MP)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def ground(x, y):
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, 300), unreal.Vector(x, y, -300),
                                               unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return h.to_tuple()[4].z if h else 0.0


# 3a versao (usuario: o plano de agua "voava" de longe e era uma mancha preta; o 1o decalque granulava e tinha a borda
# pontilhada): ASFALTO MOLHADO EM MANCHAS. Decalque que escurece o asfalto por baixo cobrindo ~70 % (a textura aparece),
# rugosidade 0,3 (brilho suave, sem espelho perfeito = sem granulado do Lumen), so nas sarjetas.
PUD = []   # 2026-11-30: o usuario reprovou as 3 versoes de poca; a rua fica sem poca (lista antiga abaixo, desligada)
_PUD_OLD = [(1425, -1480, 260, 110), (1420, -300, 190, 85), (1430, 1180, 280, 115), (1425, -2960, 230, 95),
       (2100, -1660, 270, 105), (2105, -230, 210, 90), (2095, 1130, 250, 105), (2100, 2520, 230, 95)]
rnd = random.Random(5)
for k, (x, y, ln, wd) in enumerate(PUD):
    z = ground(x, y)
    d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=-90, yaw=90 + rnd.uniform(-10, 10)))
    d.decal.set_decal_material(pm)
    d.decal.set_editor_property('decal_size', unreal.Vector(8, ln / 2, wd / 2))
    d.decal.set_editor_property('sort_order', 5)
    d.set_actor_label('WR_Puddle_%d' % (k + 1)); d.set_folder_path('Town/Street/Puddles')
done.append('%d pocas' % len(PUD))

# ---------------------------------------------------------------- 3. ferrugem
rust_done = []


def rusty(src):
    dst = T + 'Rust/' + src.get_name() + '_Rust'
    if not EAL.does_asset_exist(dst):
        EAL.duplicate_asset(src.get_path_name().split('.')[0], dst)
    m = unreal.load_asset(dst)
    names = []
    for x in m.get_editor_property('vector_parameter_values'):
        n = str(x.parameter_info.name); names.append(n)
        if any(k in n.lower() for k in ('color', 'tint', 'albedo', 'diffuse')) and 'emiss' not in n.lower():
            MEL.set_material_instance_vector_parameter_value(m, n, unreal.LinearColor(0.42, 0.25, 0.16, 1))
    for x in m.get_editor_property('scalar_parameter_values'):
        n = str(x.parameter_info.name); names.append(n)
        if 'rough' in n.lower():
            MEL.set_material_instance_scalar_parameter_value(m, n, min(1.0, x.parameter_value * 1.4 + 0.15))
    MEL.update_material_instance(m); EAL.save_asset(dst, False)
    rust_done.append((src.get_name(), names))
    return m


cache = {}
leak = [str(d.package_name) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/DECALS', recursive=True)
        if str(d.asset_name) in ('MI_DECAL_Leak_10a', 'MI_DECAL_Leak_03a')]
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if not (l.startswith(('PR_Hydrant', 'PR_Trash', 'CF_Trashcan')) and isinstance(a, unreal.StaticMeshActor)):
        continue
    c = a.static_mesh_component
    tg = [str(x) for x in a.tags]
    for i in range(c.get_num_materials()):
        m = c.get_material(i)
        if not m:
            continue
        if not m.get_name().endswith('_Rust'):
            a.tags = list(a.tags) + [unreal.Name('wr0:%d:%s' % (i, m.get_path_name()))]
            if m.get_name() not in cache:
                cache[m.get_name()] = rusty(m)
            c.set_material(i, cache[m.get_name()])
    if leak:   # escorrido de ferrugem no chao, em volta do pe
        o, e = a.get_actor_bounds(False)
        d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(o.x, o.y, o.z - e.z), unreal.Rotator(roll=0, pitch=-90, yaw=rnd.uniform(0, 360)))
        d.decal.set_decal_material(unreal.load_asset(leak[0])); d.decal.set_editor_property('decal_size', unreal.Vector(10, e.x + 25, e.y + 25))
        d.set_actor_label('WR_RustStain_' + l); d.set_folder_path('Town/Street/Puddles')
done.append('ferrugem %s' % [r[0] for r in rust_done])
print('wet_rust', done)
for r in rust_done:
    print('  params', r)
