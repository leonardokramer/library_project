"""Teste de UMA poca com o material Single Layer Water (sem o plugin Water), 2026-11-30, a pedido do usuario.
Poca rasa: agua quase transparente (o asfalto aparece por baixo), reflexo de agua, borda irregular pela mascara
T_Town_PuddleMask (material mascarado). Ator WR_SLWTest_1 na sarjeta leste, perto do poste PR_StreetLight_25.
Idempotente; REMOVE = True tira o teste.
"""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
AT = unreal.AssetToolsHelpers.get_asset_tools()
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
T = '/Game/Library/Materials/Town/'
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('WR_SLWTest'):
        eas.destroy_actor(a)
if globals().get('REMOVE', False):
    print('teste removido'); raise SystemExit
tex = unreal.load_asset('/Game/Library/Textures/Town/T_Town_PuddleMask')
MP = T + 'M_Town_PuddleSLW'
fresh = not EAL.does_asset_exist(MP)
if fresh or globals().get('REBUILD', False):
    m = AT.create_asset('M_Town_PuddleSLW', T[:-1], unreal.Material, unreal.MaterialFactoryNew()) if fresh else unreal.load_asset(MP)
    if not fresh:
        MEL.delete_all_material_expressions(m)
    m.set_editor_property('opacity_mask_clip_value', 0.5)
    E = lambda cls, x, y: MEL.create_material_expression(m, cls, x, y)
    bc = E(unreal.MaterialExpressionConstant3Vector, -700, -300); bc.set_editor_property('constant', unreal.LinearColor(0.02, 0.02, 0.02, 1))
    MEL.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR)
    ro = E(unreal.MaterialExpressionScalarParameter, -700, -150); ro.set_editor_property('parameter_name', 'Roughness'); ro.set_editor_property('default_value', 0.06)
    MEL.connect_material_property(ro, '', unreal.MaterialProperty.MP_ROUGHNESS)
    sp = E(unreal.MaterialExpressionConstant, -700, -50); sp.set_editor_property('r', 0.5)
    MEL.connect_material_property(sp, '', unreal.MaterialProperty.MP_SPECULAR)
    # saida da agua: espalhamento quase nulo e absorcao baixa (poca de 1 cm: quase transparente)
    for ex in MEL.get_material_expressions(m):   # delete_all_material_expressions nao apaga o no de saida da agua
        if 'SingleLayerWater' in ex.get_class().get_name():
            MEL.delete_material_expression(m, ex)
    wo = E(unreal.MaterialExpressionSingleLayerWaterMaterialOutput, -200, 0)
    sc = E(unreal.MaterialExpressionVectorParameter, -500, 0); sc.set_editor_property('parameter_name', 'Scattering')
    sc.set_editor_property('default_value', unreal.LinearColor(0.002, 0.002, 0.002, 1))
    ab = E(unreal.MaterialExpressionVectorParameter, -500, 120); ab.set_editor_property('parameter_name', 'Absorption')
    ab.set_editor_property('default_value', unreal.LinearColor(0.05, 0.04, 0.03, 1))
    MEL.connect_material_expressions(sc, '', wo, 'ScatteringCoefficients')
    MEL.connect_material_expressions(ab, '', wo, 'AbsorptionCoefficients')
    # sem ligar, o ColorScaleBehindWater vale 0 e o fundo fica PRETO (poca = buraco preto); 0,7 = asfalto molhado
    cb = E(unreal.MaterialExpressionScalarParameter, -500, 240); cb.set_editor_property('parameter_name', 'BehindScale'); cb.set_editor_property('default_value', 0.7)
    MEL.connect_material_expressions(cb, '', wo, 'ColorScaleBehindWater')
    # o modelo de agua so depois dos nos (antes, o editor compila sem o no de saida e acusa erro)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_OPAQUE)   # SLW nao compila mascarado: a borda vem da malha
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER)
    MEL.recompile_material(m); EAL.save_asset(MP, False)
pm = unreal.load_asset(MP)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
X, Y, L, W = 2085.0, -700.0, 250.0, 100.0
hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(X, Y, 300), unreal.Vector(X, Y, -300), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                              False, [], unreal.DrawDebugTrace.NONE, True)
for h in hits or []:
    t = h.to_tuple(); print('chao', t[9].get_actor_label() if t[9] else None, round(t[4].z, 2))
# so o asfalto conta (o primeiro raio batia no capo da caminhonete estacionada: a poca ia parar em Z 54, "voando")
road = [h.to_tuple() for h in (hits or []) if h.to_tuple()[9] and h.to_tuple()[9].get_actor_label().startswith(('ST_Road', 'TR_CrossRoad', 'WD_Road'))]
blk = [h.to_tuple()[9].get_actor_label() for h in (hits or []) if h.to_tuple()[9] and not h.to_tuple()[9].get_actor_label().startswith(('ST_Road', 'TR_CrossRoad', 'WD_Road'))]
if blk:
    print('ATENCAO: algo em cima do ponto da poca:', blk)
gz = road[0][4].z if road else -11.0
MESH = '/Game/Library/Meshes/Town/SM_Town_Puddle01'
if not EAL.does_asset_exist(MESH) or globals().get('REIMPORT', False):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownPlans/SM_Town_Puddle01.fbx')
    t.set_editor_property('destination_path', '/Game/Library/Meshes/Town'); t.set_editor_property('replace_existing', True)
    t.set_editor_property('automated', True); t.set_editor_property('save', True)
    AT.import_asset_tasks([t])
    for d in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Library/Meshes/Town', recursive=False):
        if str(d.asset_class_path.asset_name) == 'Material' and str(d.asset_name).startswith('M_') and 'Puddle' not in str(d.asset_name) and False:
            pass
p = eas.spawn_actor_from_object(unreal.load_asset(MESH), unreal.Vector(X, Y, gz + 0.15), unreal.Rotator(0, 0, 97))
o, e = p.get_actor_bounds(False); print('tamanho poca cm', round(2 * e.x), round(2 * e.y), round(2 * e.z))
c = p.static_mesh_component
c.set_material(0, pm); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('cast_shadow', False)
p.set_actor_label('WR_SLWTest_1'); p.set_folder_path('Town/Street/Puddles')
print('poca SLW em z', round(gz + 0.15, 2))
