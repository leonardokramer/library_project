"""Fase 2 (ambiente): cria o BP_Ambience (ator) com 4 AudioComponents 2D e as variaveis.
A logica vem de Tools/sound/ambience_dsl.json (dsl_run). Rodar pelo vigia. Idempotente."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\sound_amb.log'
def log(s): open(LOG, 'a', encoding='utf-8').write(str(s) + '\n')
EAL = unreal.EditorAssetLibrary
BPP = '/Game/Library/Blueprints/BP_Ambience'
if not EAL.does_asset_exist(BPP):
    T.create('/Game/Library/Blueprints', 'BP_Ambience', unreal.Actor.static_class())
    log('BP criado')
bp = unreal.load_asset(BPP)
SOUNDS = {
    'Room': '/Game/Essential_Ambience_SK/CUE/Room/Ambience_RomeTone_1_Cue',
    'Hum': '/Game/Library/Audio/Ambience/S_LightHum',
    'StreetDay': '/Game/Essential_Ambience_SK/CUE/City/Ambience_Suburbs_1_Cue',
    'StreetNight': '/Game/Essential_Ambience_SK/CUE/City/Ambience_Snow_Wind_Cue',
}
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
L = unreal.SubobjectDataBlueprintFunctionLibrary
hs = sub.k2_gather_subobject_data_for_blueprint(bp)
have = {}
for h in hs:
    o = L.get_object(L.get_data(h))
    if o: have[o.get_name().replace('_GEN_VARIABLE', '')] = o
for name, snd in SOUNDS.items():
    if name not in have:
        h, fail = sub.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=hs[0], new_class=unreal.AudioComponent.static_class(), blueprint_context=bp))
        sub.rename_subobject(h, unreal.Text(name))
        have[name] = L.get_object(L.get_data(h))
    c = have[name]
    c.set_editor_property('sound', unreal.load_asset(snd))
    c.set_editor_property('allow_spatialization', False)
    c.set_editor_property('auto_activate', True)
    c.set_editor_property('volume_multiplier', 0.0)
    c.set_editor_property('enable_low_pass_filter', name.startswith('Street'))
    c.set_editor_property('low_pass_filter_frequency', 20000.0)
have_v = {str(v) for v in (T.list_variables(bp) or [])}
def addv(n, t, ed=True):
    if n not in have_v:
        T.add_variable(bp, n, t)
        if ed: T.set_variable_instance_editable(bp, n, True)
for n in ('RoomVol', 'HumVol', 'StreetVol', 'NightMul', 'InVol', 'DoorBoost', 'InLPF', 'DoorLPF', 'DoorRadius', 'LightRadius', 'InSpeed', 'ReverbVol'):
    addv(n, 'float')
addv('bEnabled', 'bool')
for n in ('InA', 'NightA', 'DoorA', 'LightA', 'HumCur'):
    addv(n, 'float', False)
addv('bReverbOn', 'bool', False)
addv('DoorPos', 'Vector')
def addo(n, cls):
    if n not in have_v:
        T.add_object_variable(bp, n, cls)
addo('Rig', unreal.load_class(None, '/Game/Library/Blueprints/Horror/BP_LightRig.BP_LightRig_C'))
addo('Clock', unreal.load_class(None, '/Game/Library/Blueprints/BP_GameClock.BP_GameClock_C'))
addo('Door', unreal.load_class(None, '/Game/Library/Blueprints/BP_ShopDoor.BP_ShopDoor_C'))
if 'Reverb' not in have_v:
    T.add_object_variable(bp, 'Reverb', unreal.ReverbEffect.static_class())
    T.set_variable_instance_editable(bp, 'Reverb', True)
T.compile_blueprint(bp)
EAL.save_asset(BPP, False)
log('BP vars: %s' % [str(v) for v in T.list_variables(bp)])
# tira o PyRunner temporario
es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in es.get_all_level_actors():
    if a.get_class().get_name() == 'BP_PyRunner_C':
        es.destroy_actor(a); log('PyRunner removido')
# nomes de nos
g = [x for x in T.list_graphs(bp) if x.get_name() == 'EventGraph'][0]
for q in ('SetVolumeMultiplier', 'SetLowPassFilterFrequency', 'ActivateReverbEffect', 'DeactivateReverbEffect', 'GetPlayerPawn', 'GetGameMinutes', 'GetAngle', 'GetLightCur', 'GetLightComps', 'FInterpTo', 'GetWorldLocation', 'MapRangeClamped'):
    try: log('%s -> %s' % (q, [str(x) for x in T.find_node_types(g, q)][:6]))
    except Exception as e: log('ERR find %s %s' % (q, e))
