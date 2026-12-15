"""Pele da cacadora: M_HunterSkin (le as texturas baked do MetaHuman pelos MESMOS nomes de parametro dos MIs baked) +
feridas (T_HunterWounds) em triplanar na posicao pre-skinning (fica presa ao corpo animado, sem depender do UV).
Troca o pai dos MIs de pele do MH_Hunter para o M_HunterSkin (o MetaHuman reaplica os MIs em jogo; trocar o pai funciona).
Rodar pelo vigia; refazer o reparent depois de cada rebuild. Log em Saved/hunter_skin.log."""
import traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_skin.log'
out = []
def log(s): out.append(str(s))
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
B = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/'
D = '/Game/Library/Materials/Hunter'
NECK_CUT = 188.0   # head-in-hand prototype: cut height of the face mesh neck (pre-skinned cm); 0 = whole neck
CODE = '\n'.join([
    'float3 n = pow(abs(normalize(N)), 4); n /= (n.x + n.y + n.z + 1e-4);',
    'float3 p = P / Tile;',
    '#if RAYHITGROUPSHADER || RAYCALLABLESHADER || RAYMISSSHADER',
    'float4 a = Tex.SampleLevel(TexSampler, p.yz, 0);',
    'float4 b = Tex.SampleLevel(TexSampler, p.xz + 0.37, 0);',
    'float4 c = Tex.SampleLevel(TexSampler, p.xy + 0.71, 0);',
    '#else',
    'float4 a = Tex.Sample(TexSampler, p.yz);',
    'float4 b = Tex.Sample(TexSampler, p.xz + 0.37);',
    'float4 c = Tex.Sample(TexSampler, p.xy + 0.71);',
    '#endif',
    'return a * n.x + b * n.y + c * n.z;'])
def ex(m, cls, x, y): return MEL.create_material_expression(m, cls, x, y)
def con(a, ao, b, bi): MEL.connect_material_expressions(a, ao, b, bi)
def sparam(m, name, v, x, y):
    e = ex(m, unreal.MaterialExpressionScalarParameter, x, y); e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); return e
def vparam(m, name, c, x, y):
    e = ex(m, unreal.MaterialExpressionVectorParameter, x, y); e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', unreal.LinearColor(*c)); return e
def mask(m, src, ch, x, y):
    e = ex(m, unreal.MaterialExpressionComponentMask, x, y)
    for c in 'rgba': e.set_editor_property(c, c in ch)
    con(src, '', e, ''); return e
def lerp(m, a, b, alpha, x, y):
    e = ex(m, unreal.MaterialExpressionLinearInterpolate, x, y); con(a, '', e, 'A'); con(b, '', e, 'B'); con(alpha, '', e, 'Alpha'); return e
def mul(m, a, b, x, y):
    e = ex(m, unreal.MaterialExpressionMultiply, x, y); con(a, '', e, 'A'); con(b, '', e, 'B'); return e
try:
    tp = D + '/T_HunterWounds'
    if not EAL.does_asset_exist(tp):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\HunterTex\T_HunterWounds.png')
        t.set_editor_property('destination_path', D); t.set_editor_property('automated', True); t.set_editor_property('save', False)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = unreal.load_asset(tp)
    tex.set_editor_property('srgb', False); tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_DEFAULT)
    EAL.save_asset(tp, False); log('tex ok')
    bp_ = D + '/T_BlackLinear'          # linear black default for FaceBlood (the engine Black is sRGB: wrong sampler = default material)
    if not EAL.does_asset_exist(bp_):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterTex/T_BlackLinear.png')
        t.set_editor_property('destination_path', D); t.set_editor_property('automated', True); t.set_editor_property('save', False)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    black = unreal.load_asset(bp_); black.set_editor_property('srgb', False); EAL.save_asset(bp_, False)
    mp = D + '/M_HunterSkin'
    if EAL.does_asset_exist(mp):
        m = unreal.load_asset(mp); MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterSkin', D, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_skeletal_mesh', True)
    bct = unreal.load_asset(B + 'Body/Baked/T_Body_BC_VT'); nt = unreal.load_asset(B + 'Body/Baked/T_Body_N_VT')
    bc = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -1400, -400)
    bc.set_editor_property('parameter_name', 'Basecolor Baked VT'); bc.set_editor_property('texture', bct)
    bc.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_COLOR)
    nn = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -1400, 400)
    nn.set_editor_property('parameter_name', 'Normal Baked VT'); nn.set_editor_property('texture', nt)
    nn.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_VIRTUAL_NORMAL)
    MEL.connect_material_property(nn, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    ds = ex(m, unreal.MaterialExpressionDesaturation, -1150, -400); con(bc, 'RGB', ds, '')
    con(sparam(m, 'Desat', 0.65, -1350, -250), '', ds, 'Fraction')
    # the MetaHuman bakes gray underwear into the body colour (bra straps showed at her neckline): where the baked colour
    # is unsaturated, fill with a skin colour. CleanStr 0 by default; only the body MI sets it to 1.
    uw = ex(m, unreal.MaterialExpressionCustom, -1150, -600)
    uw.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    uw.set_editor_property('code', 'float mx = max(C.r, max(C.g, C.b)); float mn = min(C.r, min(C.g, C.b)); float s = (mx - mn) / max(mx, 0.001); return saturate((T - s) * K) * saturate((mx - 0.12) * 20.0);')
    uins = []
    for nm in ('C', 'T', 'K'):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); uins.append(ci)
    uw.set_editor_property('inputs', uins)
    con(bc, 'RGB', uw, 'C'); con(sparam(m, 'CleanSatT', 0.22, -1350, -650), '', uw, 'T'); con(sparam(m, 'CleanSatK', 12.0, -1350, -600), '', uw, 'K')
    dsc = lerp(m, ds, vparam(m, 'CleanFill', (0.34, 0.3, 0.28, 1), -1150, -700), mul(m, uw, sparam(m, 'CleanStr', 0.0, -1150, -520), -1050, -600), -1000, -500)
    base = mul(m, dsc, vparam(m, 'SkinTint', (0.5, 0.53, 0.56, 1), -1150, -250), -950, -400)
    ps = ex(m, unreal.MaterialExpressionPreSkinnedPosition, -1500, 100)
    pn = ex(m, unreal.MaterialExpressionPreSkinnedNormal, -1500, 200)
    vi = ex(m, unreal.MaterialExpressionVertexInterpolator, -1300, 100); con(ps, '', vi, '')
    vi2 = ex(m, unreal.MaterialExpressionVertexInterpolator, -1300, 200); con(pn, '', vi2, '')
    to = ex(m, unreal.MaterialExpressionTextureObjectParameter, -1300, 0)
    to.set_editor_property('parameter_name', 'WoundTex'); to.set_editor_property('texture', tex)
    to.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    tile = sparam(m, 'WoundTile', 45.0, -1300, 300)
    cu = ex(m, unreal.MaterialExpressionCustom, -1050, 100)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT4)
    cu.set_editor_property('code', CODE)
    ins = []
    for nm in ('Tex', 'P', 'N', 'Tile'):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    con(to, '', cu, 'Tex'); con(vi, '', cu, 'P'); con(vi2, '', cu, 'N'); con(tile, '', cu, 'Tile')
    wr = mask(m, cu, 'r', -850, 0); wg = mask(m, cu, 'g', -850, 80); wb = mask(m, cu, 'b', -850, 160); wa = mask(m, cu, 'a', -850, 240)
    c1 = lerp(m, base, vparam(m, 'BruiseColor', (0.16, 0.08, 0.15, 1), -750, -300), mul(m, wb, sparam(m, 'BruiseStr', 0.55, -750, 300), -650, 160), -550, -400)
    c2 = lerp(m, c1, vparam(m, 'HaloColor', (0.2, 0.035, 0.03, 1), -550, -300), mul(m, wg, sparam(m, 'HaloStr', 0.4, -550, 300), -450, 80), -350, -400)
    c3 = lerp(m, c2, vparam(m, 'BloodColor', (0.05, 0.004, 0.003, 1), -350, -300), mul(m, wa, sparam(m, 'BloodStr', 0.7, -350, 300), -250, 240), -150, -400)
    c4 = lerp(m, c3, vparam(m, 'CutColor', (0.02, 0.0, 0.0, 1), -150, -300), mul(m, wr, sparam(m, 'CutStr', 1.0, -150, 300), -50, 0), 50, -400)
    # face blood (UV0 mask, black by default: only the face MIs set FaceBlood): R blood, G wet core, B socket
    fb = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -150, 500)
    fb.set_editor_property('parameter_name', 'FaceBlood'); fb.set_editor_property('texture', black)
    fb.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    fr = mask(m, fb, 'r', 50, 500); fg = mask(m, fb, 'g', 50, 580); fbb = mask(m, fb, 'b', 50, 660)
    c5 = lerp(m, c4, vparam(m, 'FaceBloodColor', (0.055, 0.003, 0.002, 1), 150, 420), mul(m, fr, sparam(m, 'FaceBloodStr', 0.9, 150, 720), 250, 500), 350, -400)
    c6 = lerp(m, c5, vparam(m, 'FaceWetColor', (0.025, 0.001, 0.0005, 1), 350, 420), fg, 450, -400)
    c7 = lerp(m, c6, vparam(m, 'SocketColor', (0.025, 0.001, 0.001, 1), 450, 420), mul(m, fbb, sparam(m, 'SocketStr', 0.85, 450, 720), 550, 660), 600, -400)
    # vertex colour (only the extra arms paint it; VColStr 0 elsewhere because MetaHuman meshes carry their own colours):
    # R = dark scar ring at the root + grime, G = blood where the fingers dig
    vc = ex(m, unreal.MaterialExpressionVertexColor, 450, 800)
    vs = sparam(m, 'VColStr', 0.0, 450, 900)
    c8 = lerp(m, c7, vparam(m, 'ScarColor', (0.035, 0.022, 0.022, 1), 650, 800), mul(m, mask(m, vc, 'r', 550, 800), vs, 650, 900), 750, -400)
    c9 = lerp(m, c8, vparam(m, 'VBloodColor', (0.06, 0.004, 0.003, 1), 750, 800), mul(m, mask(m, vc, 'g', 650, 1000), vs, 750, 1000), 850, -400)
    # neck cut (head carried in the hand): NeckCut = pre-skinned height of the cut (0 = off; only the face MIs set it).
    # Irregular edge by angle noise, wet blood band above it, dark meat on the inside (two-sided, back faces).
    nk = ex(m, unreal.MaterialExpressionCustom, 650, 1200)
    nk.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    nk.set_editor_property('code', '\n'.join([
        'if (NeckCut <= 0) return float2(1, 0);',
        'float a = atan2(P.x, P.y - 2.0);',
        'float j = sin(a * 5.0 + 0.7) * 0.45 + sin(a * 11.0 + 1.9) * 0.3 + sin(a * 23.0 + 4.1) * 0.25;',
        'float h = NeckCut + j * Jag + saturate(-P.y * 0.15) * Slope;',
        'return float2(P.z > h ? 1 : 0, saturate(1 - (P.z - h) / RimW));']))
    nins = []
    for nm in ('P', 'NeckCut', 'Jag', 'Slope', 'RimW'):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); nins.append(ci)
    nk.set_editor_property('inputs', nins)
    con(vi, '', nk, 'P'); con(sparam(m, 'NeckCut', 0.0, 450, 1200), '', nk, 'NeckCut'); con(sparam(m, 'NeckJag', 2.2, 450, 1260), '', nk, 'Jag')
    con(sparam(m, 'NeckSlope', 1.5, 450, 1320), '', nk, 'Slope'); con(sparam(m, 'NeckRimW', 3.5, 450, 1380), '', nk, 'RimW')
    nclip = mask(m, nk, 'r', 850, 1200); nrim = mask(m, nk, 'g', 850, 1280)
    c10 = lerp(m, c9, vparam(m, 'NeckRimColor', (0.035, 0.001, 0.0008, 1), 850, 1100), nrim, 950, -400)
    tss = ex(m, unreal.MaterialExpressionTwoSidedSign, 950, 1300)
    sat = ex(m, unreal.MaterialExpressionSaturate, 1050, 1300); con(tss, '', sat, '')
    c11 = lerp(m, vparam(m, 'NeckInnerColor', (0.025, 0.002, 0.002, 1), 1050, 1100), c10, sat, 1150, -400)
    MEL.connect_material_property(c11, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(nclip, '', unreal.MaterialProperty.MP_OPACITY_MASK)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('two_sided', True)
    r1 = lerp(m, sparam(m, 'Roughness', 0.5, 50, 100), sparam(m, 'RoughBlood', 0.75, 50, 160), wa, 200, 100)
    r2 = lerp(m, r1, sparam(m, 'RoughCut', 0.2, 200, 200), wr, 350, 100)
    r3 = lerp(m, r2, sparam(m, 'RoughFaceWet', 0.18, 350, 200), fg, 500, 100)
    r3 = lerp(m, r3, sparam(m, 'RoughNeckRim', 0.15, 500, 200), nrim, 650, 100)
    MEL.connect_material_property(r3, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(sparam(m, 'Specular', 0.4, 350, 250), '', unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m); EAL.save_asset(mp, False); log('material ok')
    fp = D + '/T_HunterFaceBlood'
    if not EAL.does_asset_exist(fp):
        t = unreal.AssetImportTask()
        t.set_editor_property('filename', 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterTex/T_HunterFaceBlood.png')
        t.set_editor_property('destination_path', D); t.set_editor_property('automated', True); t.set_editor_property('save', False)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    ftex = unreal.load_asset(fp); ftex.set_editor_property('srgb', False)
    EAL.save_asset(fp, False)
    for p in (B + 'Face/Materials/MI_Face_Skin_Baked_LOD3_VT', B + 'Face/Materials/MI_Face_Skin_Baked_LOD5to7_VT', B + 'Body/Materials/MI_Body_Baked_VT'):
        mi = unreal.load_asset(p)
        log('old parent %s' % mi.get_editor_property('parent').get_path_name())
        MEL.set_material_instance_parent(mi, m)
        if '/Face/' in p:
            MEL.set_material_instance_texture_parameter_value(mi, 'FaceBlood', ftex)
            MEL.set_material_instance_scalar_parameter_value(mi, 'NeckCut', NECK_CUT)
        MEL.set_material_instance_scalar_parameter_value(mi, 'CleanStr', 1.0)   # the head mesh carries the neck and upper chest too
        MEL.update_material_instance(mi); EAL.save_asset(p, False); log('reparent ' + p)
        log('  bc ' + str(MEL.get_material_instance_texture_parameter_value(mi, 'Basecolor Baked VT')))
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
