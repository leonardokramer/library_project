"""Creates /Game/Library/Characters/HunterProps/BP_LeaderFollower (parent SkeletalMeshActor).
At BeginPlay it copies the pose of the skinned mesh it is attached to (SetLeaderPoseComponent): the hunter's outfit,
hair and extra arms are placed attached to her Body. A leader pose set from the editor is not saved with the map."""
import unreal
P = '/Game/Library/Characters/HunterProps'
N = 'BP_LeaderFollower'
EAL = unreal.EditorAssetLibrary
if not EAL.does_asset_exist(P + '/' + N):
    f = unreal.BlueprintFactory(); f.set_editor_property('parent_class', unreal.SkeletalMeshActor)
    bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(N, P, unreal.Blueprint, f)
    EAL.save_asset(P + '/' + N, False)
print('ok', EAL.does_asset_exist(P + '/' + N))
