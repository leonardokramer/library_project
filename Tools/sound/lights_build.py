"""Sons de luz (2026-12-17): importa S_LightHum2 (laco), S_LightFlicker e S_LightPop de RawAudio/Lights,
troca o zumbido do BP_Ambience pelo gravado e escreve a logica da falha (FlickSfx/PopCheck/BurstCheck).
Rodar pelo vigia, depois de python Tools/sound/lights_cut.py. Idempotente."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
EAL = unreal.EditorAssetLibrary
ROOT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project'
DST = '/Game/Library/Audio/Ambience'
tasks = []
for n in ('S_LightHum2', 'S_LightFlicker', 'S_LightPop'):
    t = unreal.AssetImportTask(); t.filename = ROOT + r'\RawAudio\Lights\%s.wav' % n
    t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = False
    tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
hum = unreal.load_asset(DST + '/S_LightHum2'); hum.set_editor_property('looping', True)
for n in ('S_LightHum2', 'S_LightFlicker', 'S_LightPop'):
    EAL.save_asset(DST + '/' + n, False)
bp = unreal.load_asset('/Game/Library/Blueprints/BP_Ambience')
have = {str(v) for v in T.list_variables(bp)}
for n in ('DL', 'PrevL', 'Act', 'BurstT', 'NextBurst', 'PopT'):
    if n not in have: T.add_variable(bp, n, 'float')
for n in ('FlickVol', 'PopVol', 'ActThr'):
    if n not in have: T.add_variable(bp, n, 'float'); T.set_variable_instance_editable(bp, n, True)
for n in ('SndFlicker', 'SndPop'):
    if n not in have: T.add_object_variable(bp, n, unreal.SoundBase.static_class()); T.set_variable_instance_editable(bp, n, True)
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sub.k2_gather_subobject_data_for_blueprint(bp):
    o = L.get_object(L.get_data(h))
    if o and o.get_name().startswith('Hum'):
        o.set_editor_property('sound', hum)
T.compile_blueprint(bp)
DSL_SPEC = ROOT + r'\Tools\sound\ambience_dsl.json'
DSL_BP = '/Game/Library/Blueprints/BP_Ambience'
exec(open(ROOT + r'\Tools\dsl_run.py', encoding='utf-8-sig').read())
exec(open(ROOT + r'\Tools\sound\ambience_defaults.py', encoding='utf-8-sig').read())
