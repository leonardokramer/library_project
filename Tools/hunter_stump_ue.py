"""Imports the Hunter's neck stump (Tools/blender/hunter_stump.py -> Saved/HunterStump/SM_HunterStump.fbx) as a static mesh
and builds M_HunterStump (vertex colour = zone colour, alpha = roughness; noise breaks it up; two-sided for the flaps).
Static mesh + small material: safe to run with L_Library open (no skeleton involved). Writes Saved/bq.txt.
  /Game/Library/Characters/HunterProps/SM_HunterStump
  /Game/Library/Materials/Hunter/M_HunterStump
"""
import unreal
S = unreal.Paths.project_saved_dir()
MEL = unreal.MaterialEditingLibrary
FBX = S + 'HunterStump/SM_HunterStump.fbx'
DM = '/Game/Library/Characters/HunterProps'
DT = '/Game/Library/Materials/Hunter'
out = []


def ex(m, cls, x, y): return MEL.create_material_expression(m, cls, x, y)


def build_material():
    path = DT + '/M_HunterStump'
    m = unreal.load_asset(path)   # does_asset_exist missed it once and create_asset opened a blocking Overwrite dialog
    if m:
        MEL.delete_all_material_expressions(m)
    else:
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterStump', DT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True)
    P = unreal.MaterialProperty
    vc = ex(m, unreal.MaterialExpressionVertexColor, -900, 0)
    # breakup noise in local space (stable on the moving neck)
    lp = ex(m, unreal.MaterialExpressionLocalPosition, -1300, 300)
    nz = ex(m, unreal.MaterialExpressionNoise, -1050, 300)
    nz.set_editor_property('scale', 0.6); nz.set_editor_property('levels', 4)
    nz.set_editor_property('output_min', 0.55); nz.set_editor_property('output_max', 1.15)
    MEL.connect_material_expressions(lp, '', nz, 'Position')
    mul = ex(m, unreal.MaterialExpressionMultiply, -600, 0)
    MEL.connect_material_expressions(vc, '', mul, 'A'); MEL.connect_material_expressions(nz, '', mul, 'B')
    bright = ex(m, unreal.MaterialExpressionScalarParameter, -600, 150)
    bright.set_editor_property('parameter_name', 'Brightness'); bright.set_editor_property('default_value', 0.45)
    mb = ex(m, unreal.MaterialExpressionMultiply, -400, 0)
    MEL.connect_material_expressions(mul, '', mb, 'A'); MEL.connect_material_expressions(bright, '', mb, 'B')
    MEL.connect_material_property(mb, '', P.MP_BASE_COLOR)
    # roughness from alpha, wet flesh slightly glossier where noise is low
    rm = ex(m, unreal.MaterialExpressionMultiply, -600, 400)
    MEL.connect_material_expressions(vc, 'A', rm, 'A'); MEL.connect_material_expressions(nz, '', rm, 'B')
    MEL.connect_material_property(rm, '', P.MP_ROUGHNESS)
    sp = ex(m, unreal.MaterialExpressionConstant, -400, 550); sp.set_editor_property('r', 0.6)
    MEL.connect_material_property(sp, '', P.MP_SPECULAR)
    MEL.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def import_mesh():
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True); ui.set_editor_property('import_as_skeletal', False)
    ui.set_editor_property('import_materials', False); ui.set_editor_property('import_textures', False)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)
    sm = ui.get_editor_property('static_mesh_import_data')
    sm.set_editor_property('import_uniform_scale', 0.01)          # Blender script models in cm as metres
    sm.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    sm.set_editor_property('combine_meshes', True)
    sm.set_editor_property('auto_generate_collision', False)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', FBX); t.set_editor_property('destination_path', DM)
    t.set_editor_property('destination_name', 'SM_HunterStump')
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False); t.set_editor_property('options', ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return unreal.load_asset(DM + '/SM_HunterStump')


try:
    mat = build_material(); mesh = import_mesh()
    mesh.set_material(0, mat)
    for a in unreal.EditorAssetLibrary.list_assets(DM, recursive=False):
        if a.split('/')[-1].split('.')[0] in ('Stump',):
            unreal.EditorAssetLibrary.delete_asset(a)
    unreal.EditorAssetLibrary.save_loaded_asset(mesh)
    bb = mesh.get_bounding_box()
    out.append('ok mesh %s bbox %s %s' % (mesh.get_path_name(), bb.min, bb.max))
except Exception as e:
    import traceback; out.append(traceback.format_exc())
open(S + 'bq.txt', 'w').write('\n'.join(out))
