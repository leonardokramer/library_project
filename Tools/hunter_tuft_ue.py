# Hunter: import Saved/HunterTuft/SM_HunterTuft.fbx (Tools/blender/hunter_tuft.py) as a static mesh with her hair cards material.
# The mesh is in the Hair groom component's local frame: attach it to the Hair component with an identity transform.
# Stop PIE before running (re-import during PIE opens blocking dialogs).
import unreal
S = unreal.Paths.project_saved_dir(); out = []
DST = '/Game/Library/Characters/HunterProps'
ATLAS = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Grooms/Textures/Hair_L_StraightBangs_CardsAtlas_Attribute'
MDIR = '/Game/Library/Materials/Hunter'
# The MetaHuman cards material reads groom attributes and renders nothing on a static mesh: own masked material
# with the same atlas (R = strand coverage).
def build_material():
    ML = unreal.MaterialEditingLibrary
    p = MDIR + '/M_HunterTuft'
    m = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else None
    if m is None:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterTuft', MDIR, unreal.Material, unreal.MaterialFactoryNew())
    ML.delete_all_material_expressions(m)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED)
    m.set_editor_property('two_sided', True)
    m.set_editor_property('opacity_mask_clip_value', 0.28)
    tx = ML.create_material_expression(m, unreal.MaterialExpressionTextureSample, -700, 0)
    tx.set_editor_property('texture', unreal.load_asset(ATLAS)); tx.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS)
    dark = ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 250)
    dark.set_editor_property('parameter_name', 'HairDark'); dark.set_editor_property('default_value', unreal.LinearColor(0.004, 0.0032, 0.0028, 1))
    lite = ML.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, 400)
    lite.set_editor_property('parameter_name', 'HairLite'); lite.set_editor_property('default_value', unreal.LinearColor(0.0065, 0.0052, 0.0045, 1))
    lp = ML.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -350, 250)
    ML.connect_material_expressions(dark, '', lp, 'A'); ML.connect_material_expressions(lite, '', lp, 'B'); ML.connect_material_expressions(tx, 'R', lp, 'Alpha')
    ML.connect_material_property(lp, '', unreal.MaterialProperty.MP_BASE_COLOR)
    ML.connect_material_property(tx, 'R', unreal.MaterialProperty.MP_OPACITY_MASK)
    rg = ML.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -350, 450)
    rg.set_editor_property('parameter_name', 'Roughness'); rg.set_editor_property('default_value', 0.75)
    ML.connect_material_property(rg, '', unreal.MaterialProperty.MP_ROUGHNESS)
    sp = ML.create_material_expression(m, unreal.MaterialExpressionConstant, -350, 550); sp.set_editor_property('r', 0.12)
    ML.connect_material_property(sp, '', unreal.MaterialProperty.MP_SPECULAR)
    ML.recompile_material(m); unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)
    return m
try:
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True); ui.set_editor_property('import_as_skeletal', False)
    ui.set_editor_property('import_materials', False); ui.set_editor_property('import_textures', False)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = ui.get_editor_property('static_mesh_import_data')
    sm.set_editor_property('combine_meshes', True); sm.set_editor_property('auto_generate_collision', False)
    sm.set_editor_property('generate_lightmap_u_vs', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', S + 'HunterTuft/SM_HunterTuft.fbx'); t.set_editor_property('destination_path', DST)
    t.set_editor_property('destination_name', 'SM_HunterTuft'); t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True); t.set_editor_property('save', False); t.set_editor_property('options', ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    m = unreal.load_asset(DST + '/SM_HunterTuft')
    m.set_material(0, build_material())
    b = m.get_bounding_box(); out.append('ok bbox %s %s tris %s' % (b.min, b.max, m.get_num_triangles(0) if hasattr(m, 'get_num_triangles') else '?'))
    unreal.EditorAssetLibrary.save_asset(DST + '/SM_HunterTuft', only_if_is_dirty=False)
except Exception:
    import traceback; out.append(traceback.format_exc())
open(S + 'bq.txt', 'w').write('\n'.join(map(str, out)))
