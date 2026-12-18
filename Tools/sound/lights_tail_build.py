"""Luz pisca ate o som da falha acabar (2026-12-17): BP_LightRig.ExtendFlicker + TailCheck no BP_Ambience.
Rodar pelo vigia. Idempotente (ExtendFlicker/TailCheck pulam se existirem; o resto e 'replace')."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
ROOT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project'
DSL_SPEC = ROOT + r'\Tools\sound\lights_tail_dsl.json'; DSL_BP = '/Game/Library/Blueprints/Horror/BP_LightRig'
exec(open(ROOT + r'\Tools\dsl_run.py', encoding='utf-8-sig').read())
unreal.EditorAssetLibrary.save_asset(DSL_BP, False)
bp = unreal.load_asset('/Game/Library/Blueprints/BP_Ambience')
have = {str(v) for v in T.list_variables(bp)}
for n in ('SndLeft', 'PitchV', 'QuietT'):
    if n not in have: T.add_variable(bp, n, 'float')
if 'bTail' not in have: T.add_variable(bp, 'bTail', 'bool')
if 'SndLen' not in have: T.add_variable(bp, 'SndLen', 'float'); T.set_variable_instance_editable(bp, 'SndLen', True)
T.compile_blueprint(bp)
DSL_SPEC = ROOT + r'\Tools\sound\ambience_dsl.json'; DSL_BP = '/Game/Library/Blueprints/BP_Ambience'
exec(open(ROOT + r'\Tools\dsl_run.py', encoding='utf-8-sig').read())
exec(open(ROOT + r'\Tools\sound\ambience_defaults.py', encoding='utf-8-sig').read())
es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in es.get_all_level_actors():
    if a.get_class().get_name() == 'BP_Ambience_C':
        for k, v in dict(HumVol=0.12, NightMul=0.45, SndLen=0.9).items(): a.set_editor_property(k, v)
        print('instancia', a.get_editor_property('HumVol'), a.get_editor_property('NightMul'), a.get_editor_property('SndLen'))
