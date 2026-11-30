"""Material de tecido (lona) nosso: M_Town_Fabric + MI_Town_LibAwningFabric no toldo da livraria (2026-11-29).
Trama: micro_weave_denim_N (roupas MetaHuman, copiada para /Game/Library/Textures/Town); variacao de fio: macro_linen.
Parametros: Color, WeaveTiling (repeticoes por unidade de UV), WeaveStrength, LinenTiling, LinenAmount, Fade (desbotado), Roughness.
"""
import unreal
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
SRC = '/Game/Fab/MetaHuman/Boots/Materials/Textures/Clothing/'
TD = '/Game/Library/Textures/Town/'
MD = '/Game/Library/Materials/Town/'
for s, d in (('Micros/micro_weave_denim_N', 'T_Town_Weave_N'), ('Macros/macro_linen_rbess3s_4K', 'T_Town_Linen')):
    if not EAL.does_asset_exist(TD + d):
        EAL.duplicate_asset(SRC + s, TD + d)
weave = unreal.load_asset(TD + 'T_Town_Weave_N')
linen = unreal.load_asset(TD + 'T_Town_Linen')

if EAL.does_asset_exist(MD + 'M_Town_Fabric'):
    m = unreal.load_asset(MD + 'M_Town_Fabric')
    MEL.delete_all_material_expressions(m)
else:
    m = at.create_asset('M_Town_Fabric', MD[:-1], unreal.Material, unreal.MaterialFactoryNew())


def E(cls, x, y):
    return MEL.create_material_expression(m, cls, x, y)


def P(name, v, x, y, vec=False):
    e = E(unreal.MaterialExpressionVectorParameter if vec else unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('default_value', unreal.LinearColor(*v) if vec else v)
    return e


uv = E(unreal.MaterialExpressionTextureCoordinate, -1400, 0)
wt = P('WeaveTiling', 600.0, -1400, 120)
uvw = E(unreal.MaterialExpressionMultiply, -1200, 60); MEL.connect_material_expressions(uv, '', uvw, 'A'); MEL.connect_material_expressions(wt, '', uvw, 'B')
tn = E(unreal.MaterialExpressionTextureSample, -1000, 60); tn.set_editor_property('texture', weave); tn.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
MEL.connect_material_expressions(uvw, '', tn, 'UVs')
ws = P('WeaveStrength', 0.8, -1000, 260)
flat = E(unreal.MaterialExpressionConstant3Vector, -1000, 360); flat.set_editor_property('constant', unreal.LinearColor(0, 0, 1, 1))
nl = E(unreal.MaterialExpressionLinearInterpolate, -700, 200)
MEL.connect_material_expressions(flat, '', nl, 'A'); MEL.connect_material_expressions(tn, 'RGB', nl, 'B'); MEL.connect_material_expressions(ws, '', nl, 'Alpha')
lt = P('LinenTiling', 24.0, -1400, -260)
uvl = E(unreal.MaterialExpressionMultiply, -1200, -220); MEL.connect_material_expressions(uv, '', uvl, 'A'); MEL.connect_material_expressions(lt, '', uvl, 'B')
tl = E(unreal.MaterialExpressionTextureSample, -1000, -220); tl.set_editor_property('texture', linen)
MEL.connect_material_expressions(uvl, '', tl, 'UVs')
la = P('LinenAmount', 0.6, -1000, -60)
one = E(unreal.MaterialExpressionConstant, -800, -300); one.set_editor_property('r', 1.0)
var = E(unreal.MaterialExpressionLinearInterpolate, -700, -220)   # 1 -> fio do linho (variacao de tom)
MEL.connect_material_expressions(one, '', var, 'A'); MEL.connect_material_expressions(tl, 'R', var, 'B'); MEL.connect_material_expressions(la, '', var, 'Alpha')
col = P('Color', (0.035, 0.085, 0.05, 1), -700, -420, vec=True)
col2 = P('Color2', (0.55, 0.52, 0.44, 1), -700, -560, vec=True)
# listras: frac(U*StripeCount) < 0.5 -> Color2 (StripeAmount 0 = lona lisa); StripeAxis 0 = U, 1 = V
sa = P('StripeAxis', 0.0, -1400, -560)
mu = E(unreal.MaterialExpressionComponentMask, -1250, -640); mu.set_editor_property('r', True); mu.set_editor_property('g', False); MEL.connect_material_expressions(uv, '', mu, '')
mv = E(unreal.MaterialExpressionComponentMask, -1250, -560); mv.set_editor_property('r', False); mv.set_editor_property('g', True); MEL.connect_material_expressions(uv, '', mv, '')
ax = E(unreal.MaterialExpressionLinearInterpolate, -1100, -600); MEL.connect_material_expressions(mu, '', ax, 'A'); MEL.connect_material_expressions(mv, '', ax, 'B'); MEL.connect_material_expressions(sa, '', ax, 'Alpha')
sc = P('StripeCount', 40.0, -1100, -460)
smul = E(unreal.MaterialExpressionMultiply, -950, -600); MEL.connect_material_expressions(ax, '', smul, 'A'); MEL.connect_material_expressions(sc, '', smul, 'B')
sfr = E(unreal.MaterialExpressionFrac, -820, -600); MEL.connect_material_expressions(smul, '', sfr, '')
half = E(unreal.MaterialExpressionConstant, -820, -520); half.set_editor_property('r', 0.5)
stp = E(unreal.MaterialExpressionStep, -700, -620); MEL.connect_material_expressions(half, '', stp, 'Y'); MEL.connect_material_expressions(sfr, '', stp, 'X')
samt = P('StripeAmount', 0.0, -700, -700)
sm = E(unreal.MaterialExpressionMultiply, -560, -640); MEL.connect_material_expressions(stp, '', sm, 'A'); MEL.connect_material_expressions(samt, '', sm, 'B')
colmix = E(unreal.MaterialExpressionLinearInterpolate, -450, -480); MEL.connect_material_expressions(col, '', colmix, 'A'); MEL.connect_material_expressions(col2, '', colmix, 'B'); MEL.connect_material_expressions(sm, '', colmix, 'Alpha')
cm = E(unreal.MaterialExpressionMultiply, -450, -300); MEL.connect_material_expressions(colmix, '', cm, 'A'); MEL.connect_material_expressions(var, '', cm, 'B')
fade = P('Fade', 0.12, -450, -140)
grey = E(unreal.MaterialExpressionConstant3Vector, -450, -40); grey.set_editor_property('constant', unreal.LinearColor(0.32, 0.33, 0.30, 1))
fl = E(unreal.MaterialExpressionLinearInterpolate, -200, -220)   # desbotado de sol: puxa para cinza
MEL.connect_material_expressions(cm, '', fl, 'A'); MEL.connect_material_expressions(grey, '', fl, 'B'); MEL.connect_material_expressions(fade, '', fl, 'Alpha')
rough = P('Roughness', 0.88, -200, 0)
MEL.connect_material_property(fl, '', unreal.MaterialProperty.MP_BASE_COLOR)
MEL.connect_material_property(nl, '', unreal.MaterialProperty.MP_NORMAL)
MEL.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
m.set_editor_property('two_sided', True)
MEL.recompile_material(m)
EAL.save_asset(MD + 'M_Town_Fabric', False)

if not EAL.does_asset_exist(MD + 'MI_Town_LibAwningFabric'):
    mi = at.create_asset('MI_Town_LibAwningFabric', MD[:-1], unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
else:
    mi = unreal.load_asset(MD + 'MI_Town_LibAwningFabric')
MEL.set_material_instance_parent(mi, m)
MEL.set_material_instance_vector_parameter_value(mi, 'Color', unreal.LinearColor(*globals().get('COLOR', (0.035, 0.085, 0.05)), 1))
for k, v in globals().get('SCALARS', {}).items():
    MEL.set_material_instance_scalar_parameter_value(mi, k, v)
MEL.update_material_instance(mi)
EAL.save_asset(MD + 'MI_Town_LibAwningFabric', False)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'FC_SM_Lib_Awning':
        a.static_mesh_component.set_material(0, mi); print('toldo com tecido')
