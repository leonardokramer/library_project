"""Fase 2 (ambiente): importa o zumbido (RawAudio/Ambience/S_LightHum.wav) e cria o reverb RE_Library.
Rodar pelo vigia. Idempotente."""
import unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\sound_amb.log'
def log(s): open(LOG, 'a', encoding='utf-8').write(str(s) + '\n')
EAL = unreal.EditorAssetLibrary
DST = '/Game/Library/Audio/Ambience'
HUM = DST + '/S_LightHum'
if not EAL.does_asset_exist(HUM):
    t = unreal.AssetImportTask()
    t.filename = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\RawAudio\Ambience\S_LightHum.wav'
    t.destination_path = DST; t.automated = True; t.replace_existing = True; t.save = False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    log('import: %s' % list(t.imported_object_paths))
w = unreal.load_asset(HUM)
w.set_editor_property('looping', True)
EAL.save_asset(HUM, False)
log('hum dur=%s loop=%s' % (w.get_editor_property('duration'), w.get_editor_property('looping')))
RE = DST + '/RE_Library'
if not EAL.does_asset_exist(RE):
    fac = unreal.ReverbEffectFactory() if hasattr(unreal, 'ReverbEffectFactory') else None
    log('factory %s' % fac)
    r = unreal.AssetToolsHelpers.get_asset_tools().create_asset('RE_Library', DST, unreal.ReverbEffect, fac)
r = unreal.load_asset(RE)
vals = dict(density=0.85, diffusion=0.8, gain=0.32, gain_hf=0.55, decay_time=1.3, decay_hf_ratio=0.55,
            reflections_gain=0.12, reflections_delay=0.012, late_gain=1.1, late_delay=0.025, air_absorption_gain_hf=0.994)
for k, v in vals.items():
    try: r.set_editor_property(k, v)
    except Exception as e: log('ERR %s %s' % (k, e))
EAL.save_asset(RE, False)
log('reverb ok %s' % {k: r.get_editor_property(k) for k in vals})
