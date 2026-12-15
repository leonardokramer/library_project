"""Imports the hunter's hair cards and extra arms (Tools/blender/hunter_hair_arms.py). Run through the watcher with the
editor on /Engine/Maps/Entry (importing/compiling with L_Library open hung the GPU). Log: Saved/hunter_hair_arms_ue.log
  - SKM_HunterHair (skeleton metahuman_base_skel, leader Body) and SKM_HunterArmsFace (from SKM_HunterArms.fbx; Face_Archetype_Skeleton, leader Face: the
    game's long neck lives in the face's FACIAL neck bones) in /Game/Library/Characters/HunterProps; never regenerate a skeleton
  - T_HunterHair (strand atlas) and M_HunterHair (masked, two-sided) in /Game/Library/Materials/Hunter
  - the arms use MI_HunterArms, a greyer child of her body skin MI (MI_Body_Baked_VT: same UVs as the body)
"""
import traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_hair_arms_ue.log'
out = []
def log(s): out.append(str(s))
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
ROOT = 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterHair/'
DM = '/Game/Library/Characters/HunterProps'
DT = '/Game/Library/Materials/Hunter'
SKEL = '/MetaHumanCharacter/Female/Medium/NormalWeight/Body/metahuman_base_skel'
FACE_SKEL = '/MetaHumanCharacter/Face/Face_Archetype_Skeleton'   # the arms: hands skinned to the FACIAL neck bones
SKIN = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Body/Materials/MI_Body_Baked_VT'


def ex(m, cls, x, y): return MEL.create_material_expression(m, cls, x, y)
def con(a, ao, b, bi): MEL.connect_material_expressions(a, ao, b, bi)
def sp(m, n, v, x, y):
    e = ex(m, unreal.MaterialExpressionScalarParameter, x, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', v); return e
def vp(m, n, c, x, y):
    e = ex(m, unreal.MaterialExpressionVectorParameter, x, y); e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', unreal.LinearColor(*c)); return e


def import_mesh(name, skel=SKEL, dest=None):
    dest = dest or name
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True); ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_materials', False); ui.set_editor_property('import_textures', False)
    ui.set_editor_property('import_animations', False); ui.set_editor_property('create_physics_asset', False)
    ui.set_editor_property('skeleton', unreal.load_asset(skel))
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    sk = ui.get_editor_property('skeletal_mesh_import_data')
    sk.set_editor_property('import_morph_targets', False)
    sk.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)   # scar/blood mask of the arms
    sk.set_editor_property('update_skeleton_reference_pose', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + name + '.fbx'); t.set_editor_property('destination_path', DM)
    t.set_editor_property('destination_name', dest)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False); t.set_editor_property('options', ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    mesh = unreal.load_asset(DM + '/' + dest)
    log('%s skeleton %s' % (dest, mesh.get_editor_property('skeleton').get_path_name()))
    return mesh


def set_mat(mesh, mat):
    new = []
    for old in mesh.get_editor_property('materials'):
        sm = unreal.SkeletalMaterial()
        sm.set_editor_property('material_interface', mat)
        sm.set_editor_property('material_slot_name', old.get_editor_property('material_slot_name'))
        new.append(sm)
    mesh.set_editor_property('materials', new)


try:
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + 'T_HunterHair.png'); t.set_editor_property('destination_path', DT)
    t.set_editor_property('destination_name', 'T_HunterHair'); t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True); t.set_editor_property('save', False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    tex = unreal.load_asset(DT + '/T_HunterHair')
    EAL.save_asset(DT + '/T_HunterHair', False)
    mp = DT + '/M_HunterHair'
    if EAL.does_asset_exist(mp):
        m = unreal.load_asset(mp); MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterHair', DT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('dithered_lod_transition', False)
    m.set_editor_property('opacity_mask_clip_value', 0.33)
    ts = ex(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, 0)
    ts.set_editor_property('parameter_name', 'Strands'); ts.set_editor_property('texture', tex)
    dark = vp(m, 'RootColor', (0.003, 0.0026, 0.0025, 1), -700, 300)
    lite = vp(m, 'TipColor', (0.012, 0.010, 0.009, 1), -700, 450)
    lp = ex(m, unreal.MaterialExpressionLinearInterpolate, -350, 300)
    con(dark, '', lp, 'A'); con(lite, '', lp, 'B'); con(ts, 'R', lp, 'Alpha')
    MEL.connect_material_property(lp, '', unreal.MaterialProperty.MP_BASE_COLOR)
    # mips average the thin strands away: boost the coverage with distance so the hair keeps its mass far off
    cu = ex(m, unreal.MaterialExpressionCustom, -350, 120)
    cu.set_editor_property('code', 'return saturate(A * (Near + D / Dist));')
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    ins = []
    for nm in ('A', 'D', 'Near', 'Dist'):
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    pd = ex(m, unreal.MaterialExpressionPixelDepth, -700, 150)
    con(ts, 'A', cu, 'A'); con(pd, '', cu, 'D')
    con(sp(m, 'NearBoost', 1.15, -700, 200), '', cu, 'Near'); con(sp(m, 'BoostDist', 350.0, -700, 250), '', cu, 'Dist')
    MEL.connect_material_property(cu, '', unreal.MaterialProperty.MP_OPACITY_MASK)
    MEL.connect_material_property(sp(m, 'Roughness', 0.45, -350, 500), '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(sp(m, 'Specular', 0.4, -350, 600), '', unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m); EAL.save_asset(mp, False); log('hair material ok')

    hair = import_mesh('SKM_HunterHair'); set_mat(hair, m)
    log('saved hair %s' % EAL.save_asset(DM + '/SKM_HunterHair', False))
    # the body's baked colour is pinker than her face: a child MI makes the extra arms ashen grey, bruised and bloody
    ap = DT + '/MI_HunterArms'
    mi = unreal.load_asset(ap) if EAL.does_asset_exist(ap) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
        'MI_HunterArms', DT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, unreal.load_asset(SKIN))
    MEL.set_material_instance_vector_parameter_value(mi, 'SkinTint', unreal.LinearColor(0.36, 0.36, 0.38, 1))   # paler than the hair and dress: four arms read at 3 m
    for n, v in (('Desat', 0.9), ('BruiseStr', 0.95), ('BloodStr', 1.0), ('HaloStr', 0.7), ('WoundTile', 26.0), ('VColStr', 1.0)):
        MEL.set_material_instance_scalar_parameter_value(mi, n, v)
    EAL.save_asset(ap, False)
    arms = import_mesh('SKM_HunterArms', FACE_SKEL, 'SKM_HunterArmsFace')   # new asset: a reimport must not change a skeleton
    set_mat(arms, mi)
    log('saved arms %s' % EAL.save_asset(DM + '/SKM_HunterArmsFace', False))
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
