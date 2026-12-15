"""Duplicate the long-body post-process ABP for the hunter (pose: hunch, head tilt, claws) and point her body mesh to it.
Run with the editor on /Engine/Maps/Entry."""
import unreal
EAL = unreal.EditorAssetLibrary
SRC = '/Game/Library/Characters/Metahumans/Variants/ABP_LongMonster_PostProcess'
DST = '/Game/Library/Characters/Metahumans/ABP_HunterPostProcess'
out = []
if not EAL.does_asset_exist(DST):
    EAL.duplicate_asset(SRC, DST); out.append('dup')
EAL.save_asset(DST, False)
bm = unreal.load_asset('/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Body/SKM_MHC_Hunter_BodyMesh')
lp = unreal.load_class(None, DST + '.ABP_HunterPostProcess_C')
bm.set_editor_property('post_process_anim_blueprint', lp)
EAL.save_asset(bm.get_path_name().split('.')[0], False); out.append('pp ' + str(lp))
open(unreal.Paths.project_saved_dir() + 'bq.txt', 'w').write('\n'.join(out))
