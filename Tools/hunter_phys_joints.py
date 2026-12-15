"""Hunter hair/skirt chain joints, after Tools/hunter_phys_bodies (PhysicsAssetToolset). The chains are fans
(Tools/blender/hunter_phys.py): the bones of a chain share the pivot and the rest orientation, so the default joint
frames match the reference pose. Linear: locked (default). Angular: limited swing/twist and a slerp orientation drive
that springs each segment back to its rest shape (the A-line skirt, the hair over the face), plus velocity damping.
Run through the watcher (ConstraintInstanceBlueprintLibrary is not in the MCP toolset)."""
import json, unreal
CL = unreal.ConstraintInstanceBlueprintLibrary
D = '/Game/Library/Characters/HunterProps/'
ch = json.load(open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\HunterHair\phys_chains.json'))['chains']
LIM = unreal.AngularConstraintMotion.ACM_LIMITED
out = []
#            mesh                  prefix   swing twist stiffness damping
for mesh, pre, sw, tw, k, d in (('SKM_HunterHairPhys', 'hair', 18.0, 8.0, 180.0, 12.0),
                                ('SKM_HunterOutfitPhys', 'skirt', 18.0, 6.0, 220.0, 14.0)):
    pa = unreal.load_asset(D + mesh + '_PhysicsAsset')
    n = 0
    for c in ch:
        if not c['bones'][0].startswith(pre):
            continue
        prev = c['bones'][0]
        for b in c['bones'][1:]:
            a = pa.get_constraint_by_bone_names(b, prev)
            CL.set_angular_limits(a, LIM, sw, LIM, sw, LIM, tw)
            CL.set_angular_drive_mode(a, unreal.AngularDriveMode.SLERP)
            CL.set_orientation_drive_slerp(a, True)
            CL.set_angular_velocity_drive_slerp(a, True)
            CL.set_angular_drive_params(a, k, d, 0.0)
            prev = b; n += 1
    out.append('%s %d %s' % (mesh, n, unreal.EditorAssetLibrary.save_asset(D + mesh + '_PhysicsAsset', False)))
open(unreal.Paths.project_saved_dir() + 'bq.txt', 'w').write('\n'.join(out))
