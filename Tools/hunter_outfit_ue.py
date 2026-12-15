"""Imports the hunter's layered outfit (Tools/blender/hunter_outfit.py) and builds one material per piece.
Run through the watcher (outside Simulate/PIE). Log: Saved/hunter_outfit_ue.log.
  - SKM_HunterOutfit in /Game/Library/Characters/HunterProps (skeleton metahuman_base_skel; never regenerate it)
  - T_HunterOutfitFX (UV1: R blood, G dark blood, B seam groove, A stitch), T_HunterOutfitFXN, T_HunterDamask
  - M_HunterCloth_<Slot>: fabric from the MetaHuman clothing packs in /Game/Fab/MetaHuman (referenced, never edited:
    linen macro, plain weave, heather, leather, knit normals) + damask on the bodice + the FX atlas + vertex colour
    (G dirt, B how much it may tear; holes from T_HunterRobeMask).
"""
import traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_outfit_ue.log'
out = []
def log(s): out.append(str(s))
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
ROOT = 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterRobe/'
DM = '/Game/Library/Characters/HunterProps'
DT = '/Game/Library/Materials/Hunter'
SKEL = '/MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel'
F = '/Game/Fab/MetaHuman/'
TX = {
    'linen': F + 'Cargopants/Materials/Textures/Clothing/Macros/macro_linen_rbess3s_2K',
    'weave_n': F + 'Jeans/Materials/Textures/Clothing/Micros/micro_weave_plain_normal',
    'heather': F + 'Boots/Materials/Textures/Clothing/Macros/macro_heather_04',
    'heather_n': F + 'Boots/Materials/Textures/Clothing/Macros/macro_heather_04_normal',
    'leather_c': F + 'Loafers/Materials/Textures/Clothing/Micros/micro_leather_Color',
    'leather_n': F + 'Hightop/Materials/Textures/Clothing/Micros/micro_leather2_N',
    'fuzz_n': F + 'Sweater/Materials/Textures/Clothing/Macros/macro_fuzz_Normal',
    'poplin_n': F + 'OA_Crewneckt/Materials/Textures/Clothing/Micros/micro_poplin_N',
    'knit_n': F + 'Sweater/Materials/Textures/Clothing/Micros/micro_double_knit_N',
    'pilling': F + 'Boots/Materials/Textures/Clothing/Macros/macro_pilling_A',
    'wrinkle_n': F + 'Boots/Materials/Textures/Clothing/Wrinkles/memory_wrinkles_normal',
}
NORMCODE = 'float3 n = float3(A.xy * SA + B.xy * SB + C.xy * SC, 1.0); return normalize(n);'


def ex(m, cls, x, y): return MEL.create_material_expression(m, cls, x, y)
def con(a, ao, b, bi): MEL.connect_material_expressions(a, ao, b, bi)
def sp(m, n, v, x, y):
    e = ex(m, unreal.MaterialExpressionScalarParameter, x, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', v); return e
def vp(m, n, c, x, y):
    e = ex(m, unreal.MaterialExpressionVectorParameter, x, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', unreal.LinearColor(*c)); return e
def msk(m, src, ch, x, y):
    e = ex(m, unreal.MaterialExpressionComponentMask, x, y)
    for c in 'rgba': e.set_editor_property(c, c in ch)
    # the first output of a TextureSample / VertexColor is RGB (float3): alpha needs the RGBA output
    con(src, 'RGBA' if 'a' in ch else '', e, ''); return e
def op(m, cls, a, b, x, y):
    e = ex(m, cls, x, y); con(a, '', e, 'A'); con(b, '', e, 'B'); return e
def mul(m, a, b, x, y): return op(m, unreal.MaterialExpressionMultiply, a, b, x, y)
def add(m, a, b, x, y): return op(m, unreal.MaterialExpressionAdd, a, b, x, y)
def lerp(m, a, b, al, x, y):
    e = ex(m, unreal.MaterialExpressionLinearInterpolate, x, y); con(a, '', e, 'A'); con(b, '', e, 'B'); con(al, '', e, 'Alpha'); return e
def sat(m, a, x, y):
    e = ex(m, unreal.MaterialExpressionSaturate, x, y); con(a, '', e, ''); return e


def sampler_for(t):
    cs = t.get_editor_property('compression_settings')
    vt = t.get_editor_property('virtual_texture_streaming')
    S = unreal.MaterialSamplerType
    if cs == unreal.TextureCompressionSettings.TC_NORMALMAP:
        return S.SAMPLERTYPE_VIRTUAL_NORMAL if vt else S.SAMPLERTYPE_NORMAL
    if cs == unreal.TextureCompressionSettings.TC_MASKS:
        return S.SAMPLERTYPE_VIRTUAL_MASKS if vt else S.SAMPLERTYPE_MASKS
    if cs in (unreal.TextureCompressionSettings.TC_GRAYSCALE, unreal.TextureCompressionSettings.TC_ALPHA):
        if t.get_editor_property('srgb'):
            return S.SAMPLERTYPE_VIRTUAL_GRAYSCALE if vt else S.SAMPLERTYPE_GRAYSCALE
        return S.SAMPLERTYPE_VIRTUAL_LINEAR_GRAYSCALE if vt else S.SAMPLERTYPE_LINEAR_GRAYSCALE
    if t.get_editor_property('srgb'):
        return S.SAMPLERTYPE_VIRTUAL_COLOR if vt else S.SAMPLERTYPE_COLOR
    return S.SAMPLERTYPE_VIRTUAL_LINEAR_COLOR if vt else S.SAMPLERTYPE_LINEAR_COLOR


def tsamp(m, name, tex, uv, x, y):
    e = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, x, y)
    e.set_editor_property('parameter_name', name); e.set_editor_property('texture', tex)
    e.set_editor_property('sampler_type', sampler_for(tex))
    if uv is not None:
        con(uv, '', e, 'UVs')
    return e


def tex_import(png, name, normal, srgb=False):
    p = DT + '/' + name
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + png); t.set_editor_property('destination_path', DT)
    t.set_editor_property('destination_name', name); t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tx = unreal.load_asset(p)
    if normal:
        tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
    tx.set_editor_property('srgb', srgb)
    EAL.save_asset(p, False)
    return tx


def cloth(name, base_col, macro, macro_str, n1, t1, n2, t2, rough, macro_tile, damask=None, sheen=0.0):
    mp = DT + '/' + name
    if EAL.does_asset_exist(mp):
        m = unreal.load_asset(mp); MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_skeletal_mesh', True)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    uv0 = ex(m, unreal.MaterialExpressionTextureCoordinate, -2200, 0)
    uv1 = ex(m, unreal.MaterialExpressionTextureCoordinate, -2200, 900); uv1.set_editor_property('coordinate_index', 1)
    uvM = mul(m, uv0, sp(m, 'MacroTile', macro_tile, -2200, 100), -2050, 0)
    uvA = mul(m, uv0, sp(m, 'MicroTileA', t1, -2200, 200), -2050, 200)
    uvB = mul(m, uv0, sp(m, 'MicroTileB', t2, -2200, 300), -2050, 300)
    vc = ex(m, unreal.MaterialExpressionVertexColor, -2200, 1300)
    vg = msk(m, vc, 'g', -2000, 1300); vb = msk(m, vc, 'b', -2000, 1360)
    fx = tsamp(m, 'FX', fxt, uv1, -1800, 900)
    fxn = tsamp(m, 'FXN', fxnt, uv1, -1800, 1100)
    fr, fg, fb, fa = (msk(m, fx, c, -1550, 860 + i * 60) for i, c in enumerate('rgba'))
    # --- base colour
    col = vp(m, 'Color', base_col, -1600, -500)
    if macro:
        mt = tsamp(m, 'Macro', unreal.load_asset(TX[macro]), uvM, -1800, -300)
        mv = msk(m, mt, 'r', -1550, -300)
        var = add(m, mul(m, op(m, unreal.MaterialExpressionSubtract, mv, sp(m, 'MacroMid', 0.5, -1550, -200), -1450, -300), sp(m, 'MacroStr', macro_str, -1450, -200), -1350, -300), sp(m, 'One', 1.0, -1350, -200), -1250, -300)
        col = mul(m, col, var, -1150, -500)
    if damask:
        dm = tsamp(m, 'Damask', dmt, mul(m, uv0, sp(m, 'DamaskTile', 2.5, -2200, -600), -2050, -600), -1800, -600)
        dv = msk(m, dm, 'r', -1550, -600)
        col = lerp(m, col, vp(m, 'DamaskColor', damask, -1150, -650), mul(m, dv, sp(m, 'DamaskStr', 0.45, -1250, -560), -1100, -580), -1000, -500)
    col = lerp(m, col, vp(m, 'Dirt', (0.04, 0.032, 0.022, 1), -950, -400), mul(m, vg, sp(m, 'DirtStr', 0.85, -1050, 1300), -950, 1300), -850, -500)
    # worn pale patches where the cloth frays (round 9: separates the silhouette from the street)
    wn = msk(m, tsamp(m, 'WornNoise', unreal.load_asset(TX['heather']), mul(m, uv0, sp(m, 'WornTile', 0.6, -2200, 1500), -2050, 1500), -1800, 1500), 'r', -1550, 1500)
    wm = sat(m, mul(m, op(m, unreal.MaterialExpressionSubtract, wn, sp(m, 'WornCut', 0.52, -1550, 1560), -1450, 1500), sp(m, 'WornSharp', 5.0, -1450, 1560), -1350, 1500), -1250, 1500)
    wm = mul(m, wm, sat(m, mul(m, vb, sp(m, 'WornByTear', 2.2, -1350, 1620), -1250, 1620), -1150, 1620), -1050, 1500)
    col = lerp(m, col, vp(m, 'Worn', (0.2, 0.17, 0.13, 1), -950, -300), mul(m, wm, sp(m, 'WornStr', 0.8, -1050, 1560), -950, 1560), -800, -450)
    # caked blood at the hem (dirtiest part)
    hm = sat(m, mul(m, op(m, unreal.MaterialExpressionSubtract, vg, sp(m, 'HemCut', 0.78, -1550, 1700), -1450, 1700), sp(m, 'HemSharp', 4.0, -1450, 1760), -1350, 1700), -1250, 1700)
    hm = mul(m, hm, sat(m, mul(m, wn, sp(m, 'HemNoise', 1.6, -1350, 1820), -1250, 1820), -1150, 1820), -1050, 1700)
    col = lerp(m, col, vp(m, 'HemBlood', (0.03, 0.002, 0.002, 1), -950, -200), mul(m, hm, sp(m, 'HemStr', 0.85, -1050, 1760), -950, 1760), -780, -400)
    col = mul(m, col, op(m, unreal.MaterialExpressionSubtract, sp(m, 'One2', 1.0, -850, 1000), mul(m, fb, sp(m, 'SeamAO', 0.45, -950, 1060), -850, 1060), -750, 1000), -700, -500)
    col = lerp(m, col, vp(m, 'Thread', (0.18, 0.16, 0.13, 1), -700, -400), mul(m, fa, sp(m, 'ThreadStr', 0.55, -750, 1120), -650, 1120), -600, -500)
    col = lerp(m, col, vp(m, 'Blood', (0.06, 0.003, 0.003, 1), -600, -400), fr, -500, -500)
    col = lerp(m, col, vp(m, 'BloodDark', (0.022, 0.001, 0.001, 1), -500, -400), mul(m, fg, fr, -500, 900), -400, -500)
    MEL.connect_material_property(col, '', unreal.MaterialProperty.MP_BASE_COLOR)
    r = lerp(m, sp(m, 'Rough', rough, -400, 0), sp(m, 'RoughBlood', 0.38, -400, 60), fr, -250, 0)
    r = lerp(m, r, sp(m, 'RoughDark', 0.6, -250, 60), mul(m, fg, fr, -350, 120), -150, 0)
    MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(sp(m, 'Specular', 0.35 + sheen, -150, 100), '', unreal.MaterialProperty.MP_SPECULAR)
    # --- normal: micro A + micro B + FX (seams, stitches)
    na = tsamp(m, 'MicroN_A', unreal.load_asset(TX[n1]), uvA, -1800, 200)
    nb = tsamp(m, 'MicroN_B', unreal.load_asset(TX[n2]), uvB, -1800, 400)
    cu = ex(m, unreal.MaterialExpressionCustom, -1300, 300)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    cu.set_editor_property('code', NORMCODE)
    ins = []
    for nm in ('A', 'B', 'C', 'SA', 'SB', 'SC'):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    con(na, 'RGB', cu, 'A'); con(nb, 'RGB', cu, 'B'); con(fxn, 'RGB', cu, 'C')
    con(sp(m, 'MicroStrA', 0.8, -1500, 500), '', cu, 'SA'); con(sp(m, 'MicroStrB', 0.6, -1500, 560), '', cu, 'SB'); con(sp(m, 'FXNStr', 1.6, -1500, 620), '', cu, 'SC')
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_NORMAL)
    # --- holes (frayed): tear field from T_HunterRobeMask
    tm = tsamp(m, 'TearMask', unreal.load_asset(DT + '/T_HunterRobeMask'), mul(m, uv0, sp(m, 'TearTile', 1.0, -2200, 1500), -2050, 1500), -1800, 1500)
    tear = msk(m, tm, 'g', -1550, 1500); weave = msk(m, tm, 'r', -1550, 1560)
    thr = add(m, sp(m, 'TearBase', 0.05, -1400, 1600), mul(m, vb, sp(m, 'TearAmount', 0.55, -1500, 1660), -1400, 1660), -1300, 1600)
    tf = add(m, tear, mul(m, weave, sp(m, 'Fray', 0.06, -1500, 1720), -1400, 1720), -1300, 1500)
    om = add(m, mul(m, op(m, unreal.MaterialExpressionSubtract, tf, thr, -1150, 1550), sp(m, 'TearEdge', 25.0, -1150, 1650), -1000, 1550), sp(m, 'Half', 0.5, -1000, 1650), -850, 1550)
    MEL.connect_material_property(om, '', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.recompile_material(m); EAL.save_asset(mp, False)
    st = MEL.get_statistics(m)
    log('%s ps %d' % (name, st.num_pixel_shader_instructions))
    return m


try:
    from PIL import Image  # noqa (not in the editor python: the PNGs are made outside)
except Exception:
    pass
try:
    fxt = tex_import('T_HunterOutfitFX.png', 'T_HunterOutfitFX', False)
    fxnt = tex_import('T_HunterOutfitFXN.png', 'T_HunterOutfitFXN', True)
    dmt = tex_import('T_HunterDamask.png', 'T_HunterDamask', False)
    for k, p in TX.items():
        if not EAL.does_asset_exist(p):
            log('MISSING ' + p)
    log('textures ok')
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True); ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_materials', False); ui.set_editor_property('import_textures', False)
    ui.set_editor_property('import_animations', False); ui.set_editor_property('create_physics_asset', False)
    ui.set_editor_property('skeleton', unreal.load_asset(SKEL))
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    sk = ui.get_editor_property('skeletal_mesh_import_data')
    sk.set_editor_property('import_morph_targets', False)
    sk.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    sk.set_editor_property('update_skeleton_reference_pose', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + 'SKM_HunterOutfit.fbx'); t.set_editor_property('destination_path', DM)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False); t.set_editor_property('options', ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    mesh = unreal.load_asset(DM + '/SKM_HunterOutfit')
    log('mesh skeleton %s' % mesh.get_editor_property('skeleton').get_path_name())
    MATS = {
        'Linen': cloth('M_HunterCloth_Linen', (0.105, 0.09, 0.07, 1), 'linen', 0.6, 'weave_n', 110.0, 'poplin_n', 18.0, 0.88, 2.0),
        'Bodice': cloth('M_HunterCloth_Bodice', (0.03, 0.006, 0.005, 1), 'heather', 0.35, 'weave_n', 60.0, 'wrinkle_n', 1.5, 0.7, 2.0, damask=(0.05, 0.018, 0.01, 1), sheen=0.1),
        'Wool': cloth('M_HunterCloth_Wool', (0.03, 0.032, 0.036, 1), 'heather', 0.8, 'knit_n', 30.0, 'fuzz_n', 3.0, 0.95, 1.5),
        'Leather': cloth('M_HunterCloth_Leather', (0.09, 0.05, 0.03, 1), 'leather_c', 0.6, 'leather_n', 8.0, 'wrinkle_n', 2.0, 0.55, 4.0),
        'Bandage': cloth('M_HunterCloth_Bandage', (0.11, 0.08, 0.055, 1), 'linen', 0.6, 'weave_n', 30.0, 'poplin_n', 12.0, 0.9, 3.0),
    }
    new = []
    for old in mesh.get_editor_property('materials'):
        sn = str(old.get_editor_property('material_slot_name'))
        key = next((k for k in MATS if sn.startswith(k)), None)
        sm = unreal.SkeletalMaterial()
        sm.set_editor_property('material_interface', MATS[key] if key else None)
        sm.set_editor_property('material_slot_name', old.get_editor_property('material_slot_name'))
        new.append(sm); log('slot %s -> %s' % (sn, key))
    mesh.set_editor_property('materials', new)
    body = unreal.load_asset('/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Body/SKM_MHC_Hunter_BodyMesh')
    mesh.set_editor_property('post_process_anim_blueprint', body.get_editor_property('post_process_anim_blueprint'))
    log('saved %s' % EAL.save_asset(DM + '/SKM_HunterOutfit', False))
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
