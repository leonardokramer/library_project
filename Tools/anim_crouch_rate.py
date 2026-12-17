"""Andar agachado (2026-12-17): os clipes MM_Unarmed_Crouch_Walk_* do Lyra andam 300 cm/s; o jogador agachado anda
MaxWalkSpeedCrouched (110). Tocar na proporcao (110/300) faz os pes acompanharem o chao. Rodar pelo vigia."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\anim_crouch.log'
CLIP_SPEED = 300.0
ch = unreal.get_default_object(unreal.load_class(None, '/Game/Library/Blueprints/BP_LibraryCharacter.BP_LibraryCharacter_C'))
speed = ch.get_editor_property('character_movement').get_editor_property('max_walk_speed_crouched')
rate = round(speed / CLIP_SPEED, 3)
bp = unreal.load_asset('/Game/Library/Characters/ABP_Body_Library')
g = {x.get_name(): x for x in T.list_graphs(bp)}['AnimGraph']
out = ['speed=%s rate=%s' % (speed, rate)]
for n in T.find_nodes(g, '', None, False):
    if n.get_class().get_name() != 'AnimGraphNode_SequencePlayer':
        continue
    node = n.get_editor_property('node')
    seq = node.get_editor_property('sequence')
    if seq and 'Crouch_Walk' in seq.get_name():
        node.set_editor_property('play_rate', rate)
        n.set_editor_property('node', node)
        out.append('%s %s -> %s' % (n.get_name(), seq.get_name(), n.get_editor_property('node').get_editor_property('play_rate')))
T.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset('/Game/Library/Characters/ABP_Body_Library', False)
open(LOG, 'w').write('\n'.join(out))
