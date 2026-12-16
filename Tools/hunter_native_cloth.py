"""Cacadora nativa (2026-12-14): cabelo preto e roupa nativa envelhecida (escura, suja, com sangue escorrido).
- Cabelo: hairMelanin 1, pouca vermelhidao, mais desgrenhado, nos MI_WI_Hair_* da montagem.
- Roupa: os mestres da Fab sao DUPLICADOS para /Game/Library/Materials/Hunter/Native/ (o pacote da Fab nao e tocado) e
  ganham um no Custom "Age" antes do BaseColor e do Roughness: sujeira por ruido na posicao pre-skinning (mais forte embaixo),
  sangue em escorridos verticais que descem de BloodTop e respingos. Os MIs da montagem (MI_WI_*) passam a usar a copia,
  com os valores efetivos copiados antes (o pai intermediario da Fab nao e perdido) e as cores escurecidas.
Rodar com o editor no /Engine/Maps/Entry (compilar material com a L_Library aberta ja travou a GPU). Log em Saved/bq.txt.
Depois de um rebuild do MetaHuman, rode de novo (os MIs sao recriados)."""
import traceback, unreal
M = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
D = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/'
ND = '/Game/Library/Materials/Hunter/Native/'
out = []
def log(s): out.append(str(s))
LC = unreal.LinearColor

HAIR = {'hairMelanin': 1.0, 'hairRedness': 0.04, 'MelaninVariationFine': 0.2, 'MelaninVariationRough': 0.15,
        'Scraggle': 0.35, 'RoughnessOverall': 0.42}
# MI -> (vector colors, scalars, age params)
CLOTH = {
    'Clothing/MI_WI_SleevelessTurtleneck_SleevelessTurtleneck': (
        {'BaseColor_Tint': LC(0.30, 0.27, 0.24, 1)},
        {'BaseColor_Saturation': 0.12, 'BaseColor_Brightness': 0.32, 'Wrinkle_Color_Strength': 0.45, 'Macro_Strength': 0.35,
         'Fuzz_Rim_Amount': 0.05},
        {'DirtAmt': 0.9, 'BloodAmt': 1.0, 'BloodTop': 200.0, 'BloodBottom': 110.0, 'DirtTop': 160.0}),
    'Clothing/MI_WI_OA_Cargopants_M_btm_cargopants': (
        {'diffuse_color_1': LC(0.018, 0.016, 0.014, 1), 'diffuse_color_2': LC(0.014, 0.013, 0.012, 1),
         'B_diffuse_color_1': LC(0.018, 0.016, 0.014, 1), 'C_color': LC(0.015, 0.015, 0.015, 1)},
        {'WearMaskStrength': 0.6, 'B_WearMaskStrength': 0.8},
        {'DirtAmt': 1.0, 'BloodAmt': 0.9, 'BloodTop': 140.0, 'BloodBottom': 20.0, 'DirtTop': 75.0, 'ClipZ': 133.0}),
    'Clothing/MI_WI_OA_Boots_M_shs_boots': (
        {'diffuse_color_1': LC(0.025, 0.021, 0.018, 1), 'diffuse_color_2': LC(0.02, 0.018, 0.016, 1),
         'B_diffuse_color_1': LC(0.025, 0.021, 0.018, 1), 'C_color': LC(0.02, 0.02, 0.02, 1)},
        {},
        {'DirtAmt': 1.0, 'BloodAmt': 0.2, 'BloodTop': 30.0, 'BloodBottom': 0.0, 'DirtTop': 30.0}),
}

# value noise fbm on a float3, written inline (Custom nodes cannot declare functions)
def fbm(var, expr, octaves):
    return f"""
    float {var} = 0; {{ float3 q = {expr}; float a = 0.5;
    for (int i = 0; i < {octaves}; i++) {{
        float3 c = floor(q); float3 f = frac(q); f = f * f * (3 - 2 * f);
        float n000 = frac(sin(dot(c + float3(0,0,0), float3(127.1,311.7,74.7))) * 43758.5453);
        float n100 = frac(sin(dot(c + float3(1,0,0), float3(127.1,311.7,74.7))) * 43758.5453);
        float n010 = frac(sin(dot(c + float3(0,1,0), float3(127.1,311.7,74.7))) * 43758.5453);
        float n110 = frac(sin(dot(c + float3(1,1,0), float3(127.1,311.7,74.7))) * 43758.5453);
        float n001 = frac(sin(dot(c + float3(0,0,1), float3(127.1,311.7,74.7))) * 43758.5453);
        float n101 = frac(sin(dot(c + float3(1,0,1), float3(127.1,311.7,74.7))) * 43758.5453);
        float n011 = frac(sin(dot(c + float3(0,1,1), float3(127.1,311.7,74.7))) * 43758.5453);
        float n111 = frac(sin(dot(c + float3(1,1,1), float3(127.1,311.7,74.7))) * 43758.5453);
        float v = lerp(lerp(lerp(n000,n100,f.x), lerp(n010,n110,f.x), f.y), lerp(lerp(n001,n101,f.x), lerp(n011,n111,f.x), f.y), f.z);
        {var} += a * v; q = q * 2.03 + 17.1; a *= 0.5; }} }}"""

CODE = ("float3 p = P;" + fbm('dn', 'p * 0.06', 4) + fbm('gn', 'p * 0.6', 3)
        + fbm('dr', 'float3(p.x * 0.35, p.y * 0.35, p.z * 0.035)', 3)
        + fbm('dl', 'float3(p.x * 0.12, p.y * 0.12, p.z * 0.01) + 5.3', 3)
        + fbm('sp', 'p * 0.22 + 9.7', 3) + """
    // dirt: grime everywhere, heavier below DirtTop
    float low = saturate((DirtTop - p.z) / max(DirtTop, 1.0));
    float dirt = saturate((dn - 0.45 + low * 0.45) * 2.2) * DirtAmt;
    dirt = max(dirt, saturate((gn - 0.55) * 3.0) * 0.35 * DirtAmt);
    // blood: vertical drips from BloodTop (column chosen by dl, length by dr), plus a few splatters
    float t = saturate((p.z - BloodBottom) / max(BloodTop - BloodBottom, 1.0));
    float col = saturate((dl - 0.47) * 5.0);
    float drip = col * saturate((dr - 0.58 + t * 0.6) * 4.0);
    float spl = saturate((sp - 0.70) * 8.0) * 0.8;
    float blood = saturate(max(drip, spl)) * BloodAmt;
    // neck stump (head carried in her hand): the collar top is soaked, with a ragged lower edge and heavy runs below it.
    // Only on the top (BloodTop > 180): soaked from ~26 cm below BloodTop up, runs reach ~60 cm below it.
    if (BloodTop > 180) {
        float edge = BloodTop - 26.0 + (dl - 0.5) * 10.0 + (gn - 0.5) * 3.0;
        float soak = saturate((p.z - edge) / 3.0);
        float run = col * saturate((dr - 0.45) * 3.0) * saturate((p.z - (BloodTop - 60.0)) / 25.0);
        blood = max(blood, max(soak, run) * BloodAmt);
    }
    float3 c = BC;
    c = lerp(c, c * float3(0.55, 0.47, 0.38), dirt);
    float wet = saturate((dr - 0.75) * 5.0);
    float3 bcol = lerp(float3(0.10, 0.012, 0.008), float3(0.20, 0.008, 0.004), wet);
    c = lerp(c, bcol, blood);
    Rough = lerp(lerp(R, 0.92, dirt * 0.6), lerp(0.55, 0.32, wet), blood);
    Clip = (ClipZ <= 0 || p.z < ClipZ) ? 1.0 : 0.0;
    return c;""")

# the Fab master each MI really sits on (fixed, so a rerun never copies one of our own copies)
SRC = {'Clothing/MI_WI_SleevelessTurtleneck_SleevelessTurtleneck': '/Game/Fab/MetaHuman/SleevelessTurtleneck/Materials/M_SleevelessTurtleneck_Master',
       'Clothing/MI_WI_OA_Cargopants_M_btm_cargopants': '/Game/Fab/MetaHuman/Cargopants/Materials/M_fabric_simpler',
       'Clothing/MI_WI_OA_Boots_M_shs_boots': '/Game/Fab/MetaHuman/Boots/Materials/M_fabric_simpler'}

KEEP_PARENT = {'Clothing/MI_WI_OA_Boots_M_shs_boots': '/Game/Fab/MetaHuman/Boots/Materials/Boots/M_shs_boots'}

BREAK = [('MP_METALLIC', 'Metallic'), ('MP_SPECULAR', 'Specular'), ('MP_NORMAL', 'Normal'), ('MP_EMISSIVE_COLOR', 'EmissiveColor'),
         ('MP_AMBIENT_OCCLUSION', 'AmbientOcclusion'), ('MP_SUBSURFACE_COLOR', 'SubsurfaceColor'), ('MP_CUSTOM_DATA0', 'ClearCoat'),
         ('MP_CUSTOM_DATA1', 'ClearCoatRoughness'), ('MP_SHADING_MODEL', 'ShadingModel'), ('MP_ANISOTROPY', 'Anisotropy'), ('MP_TANGENT', 'Tangent')]

def unattr(mat):
    """If the material feeds a MakeMaterialAttributes, break it and wire each pin directly. Returns (bc_node, bc_out, r_node, r_out)."""
    an = M.get_material_property_input_node(mat, unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    ao = M.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_MATERIAL_ATTRIBUTES)
    br = M.create_material_expression(mat, unreal.MaterialExpressionBreakMaterialAttributes, -1100, -600)
    log('  break %s' % M.connect_material_expressions(an, ao or '', br, ''))
    mat.set_editor_property('use_material_attributes', False)
    for prop, pin in BREAK:
        try:
            M.connect_material_property(br, pin, getattr(unreal.MaterialProperty, prop))
        except Exception as e:
            log('  ! %s %s' % (pin, e))
    return br, 'BaseColor', br, 'Roughness'

def scalar(mat, name, val, x, y):
    e = M.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', val)
    return e

def age_master(src_path, clip=False):
    # unique per source (Cargopants and Boots both have an M_fabric_simpler); '_Age' marks our copies
    parts = src_path.split('.')[0].split('/')
    name = parts[4] + '_' + parts[-1] + '_Age'
    dst = ND + name
    if EAL.does_asset_exist(dst):
        mat = unreal.load_asset(dst)
        cu = M.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
        if mat.get_editor_property('use_material_attributes') and isinstance(cu, unreal.MaterialExpressionCustom):
            br, bo, rn, ro = unattr(mat)
            log('  rewire BC %s R %s' % (M.connect_material_expressions(br, bo, cu, 'BC'), M.connect_material_expressions(rn, ro, cu, 'R')))
            M.connect_material_property(cu, '', unreal.MaterialProperty.MP_BASE_COLOR)
            M.connect_material_property(cu, 'Rough', unreal.MaterialProperty.MP_ROUGHNESS)
            if clip:
                M.connect_material_property(cu, 'Clip', unreal.MaterialProperty.MP_OPACITY_MASK)
            M.recompile_material(mat); EAL.save_asset(dst, False); log('repaired attrs ' + dst)
        if isinstance(cu, unreal.MaterialExpressionCustom) and cu.get_editor_property('code') != CODE:
            cu.set_editor_property('code', CODE); M.recompile_material(mat); EAL.save_asset(dst, False); log('code updated ' + dst)
        return mat
    src = unreal.load_asset(src_path.split('.')[0])
    mat = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(name, ND.rstrip('/'), src)
    if mat is None:
        raise RuntimeError('duplicate failed ' + src_path)
    if mat.get_editor_property('use_material_attributes'):
        bc_node, bc_out, r_node, r_out = unattr(mat)
    else:
        bc_node = M.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
        bc_out = M.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_BASE_COLOR)
        r_node = M.get_material_property_input_node(mat, unreal.MaterialProperty.MP_ROUGHNESS)
        r_out = M.get_material_property_input_node_output_name(mat, unreal.MaterialProperty.MP_ROUGHNESS)
    cu = M.create_material_expression(mat, unreal.MaterialExpressionCustom, -400, -600)
    cu.set_editor_property('code', CODE)
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    cu.set_editor_property('description', 'Age')
    ins = []
    for n in ('BC', 'R', 'P', 'DirtAmt', 'BloodAmt', 'BloodTop', 'BloodBottom', 'DirtTop', 'ClipZ'):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    ao = unreal.CustomOutput(); ao.set_editor_property('output_name', 'Rough')
    ao.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    co = unreal.CustomOutput(); co.set_editor_property('output_name', 'Clip')
    co.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    cu.set_editor_property('additional_outputs', [ao, co])
    M.connect_material_expressions(bc_node, bc_out or '', cu, 'BC')
    if r_node:
        M.connect_material_expressions(r_node, r_out or '', cu, 'R')
    else:
        M.connect_material_expressions(scalar(mat, 'AgeBaseRoughness', 0.8, -700, -500), '', cu, 'R')
    # PreSkinnedPosition only exists in the vertex shader: pass it through a VertexInterpolator
    pp = M.create_material_expression(mat, unreal.MaterialExpressionPreSkinnedPosition, -900, -450)
    vi = M.create_material_expression(mat, unreal.MaterialExpressionVertexInterpolator, -700, -450)
    M.connect_material_expressions(pp, '', vi, '')
    M.connect_material_expressions(vi, '', cu, 'P')
    for i, (n, v) in enumerate((('DirtAmt', 0.7), ('BloodAmt', 0.8), ('BloodTop', 170.0), ('BloodBottom', 90.0), ('DirtTop', 60.0), ('ClipZ', 0.0))):
        M.connect_material_expressions(scalar(mat, n, v, -700, -400 + i * 60), '', cu, n)
    M.connect_material_property(cu, '', unreal.MaterialProperty.MP_BASE_COLOR)
    M.connect_material_property(cu, 'Rough', unreal.MaterialProperty.MP_ROUGHNESS)
    if clip:
        # the pants waist pokes through the top's hem: cut the hidden part (ClipZ set on the MI)
        mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
        M.connect_material_property(cu, 'Clip', unreal.MaterialProperty.MP_OPACITY_MASK)
    M.recompile_material(mat)
    EAL.save_asset(dst, False)
    log('aged master ' + dst)
    return mat

def root_material(mi):
    p = mi
    while isinstance(p, unreal.MaterialInstance):
        p = p.get_editor_property('parent')
    return p

try:
    for mi_path in EAL.list_assets(D + 'Grooms', False, False):
        if '/MI_WI_Hair_' in mi_path:
            mi = unreal.load_asset(mi_path)
            for k, v in HAIR.items():
                M.set_material_instance_scalar_parameter_value(mi, k, v)
            EAL.save_asset(mi_path, False); log('hair ' + mi_path)
    for rel, (cols, scal, age) in CLOTH.items():
        mi = unreal.load_asset(D + rel)
        if rel in KEEP_PARENT:
            M.set_material_instance_parent(mi, unreal.load_asset(KEEP_PARENT[rel]))
            for n, v in cols.items(): M.set_material_instance_vector_parameter_value(mi, n, v)
            M.update_material_instance(mi); EAL.save_asset(D + rel, False); log('kept parent ' + rel)
            continue
        master = root_material(mi)
        src_master = SRC[rel]
        if master.get_name().endswith('_Age'):
            age_master(src_master, 'ClipZ' in age)   # refresh the Age code if it changed
        else:
            # keep the effective values (some come from the Fab intermediate MI) before reparenting
            sv = {n: M.get_material_instance_scalar_parameter_value(mi, n) for n in M.get_scalar_parameter_names(mi)}
            vv = {n: M.get_material_instance_vector_parameter_value(mi, n) for n in M.get_vector_parameter_names(mi)}
            tv = {n: M.get_material_instance_texture_parameter_value(mi, n) for n in M.get_texture_parameter_names(mi)}
            aged = age_master(src_master, 'ClipZ' in age)
            M.set_material_instance_parent(mi, aged)
            for n, v in sv.items(): M.set_material_instance_scalar_parameter_value(mi, n, v)
            for n, v in vv.items(): M.set_material_instance_vector_parameter_value(mi, n, v)
            for n, v in tv.items():
                if v: M.set_material_instance_texture_parameter_value(mi, n, v)
            log('reparented %s -> %s' % (rel, aged.get_name()))
        for n, v in cols.items(): M.set_material_instance_vector_parameter_value(mi, n, v)
        for n, v in scal.items(): M.set_material_instance_scalar_parameter_value(mi, n, v)
        for n, v in age.items(): M.set_material_instance_scalar_parameter_value(mi, n, v)
        M.update_material_instance(mi)
        EAL.save_asset(D + rel, False); log('cloth ' + rel)
except Exception:
    log('ERROR ' + traceback.format_exc())
open(unreal.Paths.project_saved_dir() + 'bq.txt', 'w').write('\n'.join(out))
