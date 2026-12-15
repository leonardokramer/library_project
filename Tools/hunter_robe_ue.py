"""Imports the hunter's robe (Tools/blender/hunter_robe.py output) and builds M_HunterRobe.
Run through the watcher. Log: Saved/hunter_robe_ue.log.
  - SKM_HunterRobe in /Game/Library/Characters/HunterProps (skeleton metahuman_base_skel; NEVER regenerate it)
  - T_HunterRobeMask (R weave, G tear field, B grime) and T_HunterRobeN in /Game/Library/Materials/Hunter
  - M_HunterRobe: masked, two-sided. Vertex colour R = blood, G = dirt, B = how much it may tear.
    Holes where tear field < 0.05 + 0.55 * B (frayed by the weave). Dark ash wool, blood darker and wetter.
  - same post-process AnimBP as the body (long limbs) so it follows the same bones.
"""
import traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_robe_ue.log'
out = []
def log(s): out.append(str(s))
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
ROOT = 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterRobe/'
DM = '/Game/Library/Characters/HunterProps'
DT = '/Game/Library/Materials/Hunter'
SKEL = '/MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel'


def ex(m, cls, x, y): return MEL.create_material_expression(m, cls, x, y)
def con(a, ao, b, bi): MEL.connect_material_expressions(a, ao, b, bi)
def sp(m, n, v, x, y):
    e = ex(m, unreal.MaterialExpressionScalarParameter, x, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', v); return e
def vp(m, n, c, x, y):
    e = ex(m, unreal.MaterialExpressionVectorParameter, x, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', unreal.LinearColor(*c)); return e
def msk(m, src, ch, x, y, out_name=''):
    e = ex(m, unreal.MaterialExpressionComponentMask, x, y)
    for c in 'rgba': e.set_editor_property(c, c in ch)
    con(src, out_name, e, ''); return e
def op(m, cls, a, b, x, y):
    e = ex(m, cls, x, y); con(a, '', e, 'A'); con(b, '', e, 'B'); return e
def lerp(m, a, b, al, x, y):
    e = ex(m, unreal.MaterialExpressionLinearInterpolate, x, y); con(a, '', e, 'A'); con(b, '', e, 'B'); con(al, '', e, 'Alpha'); return e
def sat(m, a, x, y):
    e = ex(m, unreal.MaterialExpressionSaturate, x, y); con(a, '', e, ''); return e
def tex_import(png, name, normal):
    p = DT + '/' + name
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + png); t.set_editor_property('destination_path', DT)
    t.set_editor_property('destination_name', name); t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tx = unreal.load_asset(p)
    if normal:
        tx.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
    tx.set_editor_property('srgb', False)
    EAL.save_asset(p, False)
    return tx


try:
    tm = tex_import('T_HunterRobeMask.png', 'T_HunterRobeMask', False)
    tn = tex_import('T_HunterRobeN.png', 'T_HunterRobeN', True)
    log('textures ok')

    # ---- mesh
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True)
    ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_materials', False)
    ui.set_editor_property('import_textures', False)
    ui.set_editor_property('import_animations', False)
    ui.set_editor_property('create_physics_asset', False)
    ui.set_editor_property('skeleton', unreal.load_asset(SKEL))
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    sk = ui.get_editor_property('skeletal_mesh_import_data')
    sk.set_editor_property('import_morph_targets', False)
    sk.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    sk.set_editor_property('update_skeleton_reference_pose', False)
    sk.set_editor_property('use_t0_as_ref_pose', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + 'SKM_HunterRobe.fbx'); t.set_editor_property('destination_path', DM)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False); t.set_editor_property('options', ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    log('imported %s' % list(t.get_editor_property('imported_object_paths')))
    mesh = unreal.load_asset(DM + '/SKM_HunterRobe')
    log('skeleton %s' % mesh.get_editor_property('skeleton').get_path_name())

    # ---- material
    mp = DT + '/M_HunterRobe'
    if EAL.does_asset_exist(mp):
        m = unreal.load_asset(mp); MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterRobe', DT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('used_with_skeletal_mesh', True)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('opacity_mask_clip_value', 0.5)
    uv = ex(m, unreal.MaterialExpressionTextureCoordinate, -1800, 0)
    fine = op(m, unreal.MaterialExpressionMultiply, uv, sp(m, 'WeaveTile', 4.0, -1800, 100), -1650, 0)
    s_w = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -1450, -200)
    s_w.set_editor_property('parameter_name', 'RobeMaskFine'); s_w.set_editor_property('texture', tm)
    s_w.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); con(fine, '', s_w, 'UVs')
    s_t = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -1450, 100)
    s_t.set_editor_property('parameter_name', 'RobeMask'); s_t.set_editor_property('texture', tm)
    s_t.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); con(uv, '', s_t, 'UVs')
    s_n = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -1450, 400)
    s_n.set_editor_property('parameter_name', 'RobeNormal'); s_n.set_editor_property('texture', tn)
    s_n.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); con(fine, '', s_n, 'UVs')
    vc = ex(m, unreal.MaterialExpressionVertexColor, -1450, 700)
    weave = msk(m, s_w, 'r', -1200, -200)
    tear = msk(m, s_t, 'g', -1200, 100)
    grime = msk(m, s_t, 'b', -1200, 160)
    # base fabric: dark ash wool, weave and grime variation
    base = op(m, unreal.MaterialExpressionMultiply, vp(m, 'Fabric', (0.075, 0.07, 0.066, 1), -1000, -400),
              op(m, unreal.MaterialExpressionAdd, op(m, unreal.MaterialExpressionMultiply, weave, sp(m, 'WeaveContrast', 0.45, -1100, -100), -950, -200), sp(m, 'WeaveBase', 0.75, -1100, -50), -850, -200), -700, -400)
    c1 = lerp(m, base, vp(m, 'Grime', (0.035, 0.03, 0.024, 1), -700, -300), op(m, unreal.MaterialExpressionMultiply, grime, sp(m, 'GrimeStr', 0.5, -800, 250), -650, 160), -550, -400)
    dirt = msk(m, vc, 'g', -1200, 700, 'RGBA') if False else None
    vr = ex(m, unreal.MaterialExpressionComponentMask, -1200, 700); [vr.set_editor_property(c, c == 'r') for c in 'rgba']; con(vc, '', vr, '')
    vg = ex(m, unreal.MaterialExpressionComponentMask, -1200, 760); [vg.set_editor_property(c, c == 'g') for c in 'rgba']; con(vc, '', vg, '')
    vb = ex(m, unreal.MaterialExpressionComponentMask, -1200, 820); [vb.set_editor_property(c, c == 'b') for c in 'rgba']; con(vc, '', vb, '')
    c2 = lerp(m, c1, vp(m, 'Dirt', (0.045, 0.035, 0.025, 1), -550, -300), op(m, unreal.MaterialExpressionMultiply, vg, sp(m, 'DirtStr', 0.7, -650, 700), -500, 700), -400, -400)
    # blood: vertex R broken up by the grime noise, wet and darker at the core
    bl = sat(m, op(m, unreal.MaterialExpressionMultiply, op(m, unreal.MaterialExpressionSubtract, vr, op(m, unreal.MaterialExpressionMultiply, grime, sp(m, 'BloodBreak', 0.45, -700, 900), -600, 850), -450, 800), sp(m, 'BloodSharp', 3.0, -450, 900), -350, 800), -250, 800)
    c3 = lerp(m, c2, vp(m, 'Blood', (0.075, 0.004, 0.003, 1), -250, -300), bl, -150, -400)
    MEL.connect_material_property(c3, '', unreal.MaterialProperty.MP_BASE_COLOR)
    rough = lerp(m, sp(m, 'RoughFabric', 0.92, -150, 300), sp(m, 'RoughBlood', 0.42, -150, 360), bl, 0, 300)
    MEL.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(sp(m, 'Specular', 0.35, 0, 420), '', unreal.MaterialProperty.MP_SPECULAR)
    up = ex(m, unreal.MaterialExpressionConstant3Vector, -1250, 540); up.set_editor_property('constant', unreal.LinearColor(0, 0, 1, 1))
    nf = lerp(m, msk(m, s_n, 'rgb', -1250, 400), up, sp(m, 'NormalFlat', 0.4, -1250, 600), -1100, 400)
    MEL.connect_material_property(nf, '', unreal.MaterialProperty.MP_NORMAL)
    # holes: visible where tear - (0.05 + 0.55 * B) > 0, frayed by the weave
    thr = op(m, unreal.MaterialExpressionAdd, sp(m, 'TearBase', 0.05, -900, 1000), op(m, unreal.MaterialExpressionMultiply, vb, sp(m, 'TearAmount', 0.55, -1000, 1060), -900, 1060), -800, 1000)
    tf = op(m, unreal.MaterialExpressionAdd, tear, op(m, unreal.MaterialExpressionMultiply, weave, sp(m, 'Fray', 0.06, -1000, 1150), -900, 1150), -800, 1100)
    om = op(m, unreal.MaterialExpressionAdd, op(m, unreal.MaterialExpressionMultiply, op(m, unreal.MaterialExpressionSubtract, tf, thr, -650, 1050), sp(m, 'TearEdge', 25.0, -650, 1150), -500, 1050), sp(m, 'Half', 0.5, -500, 1150), -350, 1050)
    MEL.connect_material_property(om, '', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.recompile_material(m); EAL.save_asset(mp, False); log('material ok')

    mats = []     # (editing the structs in the returned list does not stick: build new ones)
    for old in mesh.get_editor_property('materials'):
        sm = unreal.SkeletalMaterial()
        sm.set_editor_property('material_interface', m)
        sm.set_editor_property('material_slot_name', old.get_editor_property('material_slot_name'))
        mats.append(sm)
    mesh.set_editor_property('materials', mats)
    body = unreal.load_asset('/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Body/SKM_MHC_Hunter_BodyMesh')
    pp = body.get_editor_property('post_process_anim_blueprint')
    mesh.set_editor_property('post_process_anim_blueprint', pp)
    log('post process %s' % (pp.get_name() if pp else None))
    EAL.save_asset(DM + '/SKM_HunterRobe', False); log('mesh saved, slots %d' % len(mats))
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
