"""Imports the physics versions of the hunter's hair and outfit (Tools/blender/hunter_phys.py): same meshes plus bone
chains, on their own skeleton SK_HunterPhys (her body bones + hair/skirt chains; never the shared MetaHuman skeleton).
Materials are copied slot by slot from SKM_HunterHair / SKM_HunterOutfit. Run with the editor on /Engine/Maps/Entry.
Log: Saved/hunter_phys_ue.log"""
import traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_phys_ue.log'
ROOT = 'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/HunterHair/'
DM = '/Game/Library/Characters/HunterProps'
EAL = unreal.EditorAssetLibrary
out = []
def log(s): out.append(str(s))


def import_mesh(name, skel):
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True); ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_materials', False); ui.set_editor_property('import_textures', False)
    ui.set_editor_property('import_animations', False); ui.set_editor_property('create_physics_asset', False)
    if skel:
        ui.set_editor_property('skeleton', skel)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    sk = ui.get_editor_property('skeletal_mesh_import_data')
    sk.set_editor_property('import_morph_targets', False)
    sk.set_editor_property('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE)
    sk.set_editor_property('update_skeleton_reference_pose', True)   # our own skeleton (SK_HunterPhys), never the shared MetaHuman one
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', ROOT + name + '.fbx'); t.set_editor_property('destination_path', DM)
    t.set_editor_property('automated', True); t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', False); t.set_editor_property('options', ui)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return unreal.load_asset(DM + '/' + name)


def copy_mats(dst, src):
    sm = {str(m.get_editor_property('material_slot_name')): m.get_editor_property('material_interface')
          for m in src.get_editor_property('materials')}
    new = []
    for m in dst.get_editor_property('materials'):
        n = str(m.get_editor_property('material_slot_name'))
        x = unreal.SkeletalMaterial()
        x.set_editor_property('material_slot_name', n)
        x.set_editor_property('material_interface', sm.get(n) or list(sm.values())[0])
        new.append(x); log('  slot %s -> %s' % (n, (sm.get(n) or list(sm.values())[0]).get_name()))
    dst.set_editor_property('materials', new)


try:
    sp = DM + '/SK_HunterPhys'
    skel = unreal.load_asset(sp) if EAL.does_asset_exist(sp) else None
    hair = import_mesh('SKM_HunterHairPhys', skel)
    if skel is None:
        s = hair.get_editor_property('skeleton')
        log('new skeleton ' + s.get_path_name())
        EAL.rename_asset(s.get_path_name().split('.')[0], sp)
        skel = unreal.load_asset(sp)
    outfit = import_mesh('SKM_HunterOutfitPhys', skel)
    for m, src in ((hair, 'SKM_HunterHair'), (outfit, 'SKM_HunterOutfit')):
        log('%s skeleton %s' % (m.get_name(), m.get_editor_property('skeleton').get_path_name()))
        copy_mats(m, unreal.load_asset(DM + '/' + src))
    for p in (sp, DM + '/SKM_HunterHairPhys', DM + '/SKM_HunterOutfitPhys'):
        log('saved %s %s' % (p, EAL.save_asset(p, False)))
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
