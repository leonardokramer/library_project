"""Debug: BP_FlickerTest (/Game/Library/Debug) faz as luzes do terreo piscarem em rajadas
(LightRig.FlickerZone a cada Every s, Chance de apagar por passo). So para teste: ator TEMP, tire no fim."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P = '/Game/Library/Debug/BP_FlickerTest'
if not unreal.EditorAssetLibrary.does_asset_exist(P):
    T.create('/Game/Library/Debug', 'BP_FlickerTest', unreal.Actor.static_class())
bp = unreal.load_asset(P)
have = {str(v) for v in T.list_variables(bp)}
if 'Rig' not in have: T.add_object_variable(bp, 'Rig', unreal.load_class(None, '/Game/Library/Blueprints/Horror/BP_LightRig.BP_LightRig_C'))
for n in ('Every', 'Chance'):
    if n not in have:
        T.add_variable(bp, n, 'float'); T.set_variable_instance_editable(bp, n, True)
T.compile_blueprint(bp)
DSL_SPEC = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools\sound\flicker_test_dsl.json'
DSL_BP = P
exec(open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools\dsl_run.py', encoding='utf-8-sig').read())
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property('Every', 5.0); cdo.set_editor_property('Chance', 0.4)
unreal.EditorAssetLibrary.save_asset(P, False)
print('FlickerTest', cdo.get_editor_property('Every'), cdo.get_editor_property('Chance'))
