"""Darken the pale cloth of the hunter without rebuilding the materials (same values as hunter_outfit_ue.py)."""
import unreal
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
D = '/Game/Library/Materials/Hunter/'
out = []
for name, col in (('M_HunterCloth_Linen', (0.07, 0.06, 0.047, 1)), ('M_HunterCloth_Bandage', (0.11, 0.08, 0.055, 1))):
    m = unreal.load_asset(D + name)
    n = 0
    # find the 'Color' vector parameter through the asset's expression collection
    exprs = m.get_editor_property('editor_only_data').get_editor_property('expression_collection').get_editor_property('expressions')
    for e in exprs:
        if isinstance(e, unreal.MaterialExpressionVectorParameter) and str(e.get_editor_property('parameter_name')) == 'Color':
            e.set_editor_property('default_value', unreal.LinearColor(*col)); n += 1
    MEL.recompile_material(m); EAL.save_asset(D + name, False)
    out.append('%s %d' % (name, n))
open(unreal.Paths.project_saved_dir() + 'bq.txt', 'w').write('\n'.join(out))
