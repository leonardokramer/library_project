"""Passos (2026-12-17): cria ATT_Footsteps e o componente BPC_Footsteps (variaveis e defaults).
A logica (funcoes) e escrita por DSL via Tools/dsl_run.py com Tools/sound/steps_dsl.json.
Rodar pelo vigia. Idempotente: so cria o que falta."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\sound_build.log'
def log(s):
    open(LOG, 'a', encoding='utf-8').write(str(s) + '\n')
at = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary
# 1) atenuacao
ATT = '/Game/Library/Audio/Steps/ATT_Footsteps'
if not EAL.does_asset_exist(ATT):
    a = at.create_asset('ATT_Footsteps', '/Game/Library/Audio/Steps', unreal.SoundAttenuation, unreal.SoundAttenuationFactory())
    s = a.get_editor_property('attenuation')
    s.set_editor_property('falloff_distance', 1800.0)
    s.set_editor_property('attenuation_shape_extents', unreal.Vector(150.0, 0, 0))
    s.set_editor_property('distance_algorithm', unreal.AttenuationDistanceModel.NATURAL_SOUND)
    s.set_editor_property('spatialize', True)
    a.set_editor_property('attenuation', s)
    EAL.save_asset(ATT)
    log('ATT criado')
# 2) componente
BPP = '/Game/Library/Blueprints/BPC_Footsteps'
if not EAL.does_asset_exist(BPP):
    T.create('/Game/Library/Blueprints', 'BPC_Footsteps', unreal.ActorComponent.static_class())
    log('BPC criado')
bp = unreal.load_asset(BPP)
have = {str(v) for v in (T.list_variables(bp) or [])}
log('vars antes: %s' % have)
def addv(n, t):
    if not any(n == h or ("'%s'" % n) in h or n in h for h in have):
        T.add_variable(bp, n, t)
        T.set_variable_instance_editable(bp, n, True)
addv('StrideLen', 'float'); addv('Vol', 'float'); addv('PitchMul', 'float'); addv('b2D', 'bool')
addv('TraceUp', 'float'); addv('TraceDown', 'float'); addv('bEnabled', 'bool')
addv('LastLoc', 'Vector'); addv('Accum', 'float'); addv('bInit', 'bool'); addv('LastSurf', 'int')
for n in ('SndTile', 'SndWood', 'SndOut', 'SndMat'):
    if not any(n in h for h in have):
        T.add_object_variable(bp, n, unreal.SoundBase.static_class())
        T.set_variable_instance_editable(bp, n, True)
if not any('Att' == h or "'Att'" in h for h in have):
    T.add_object_variable(bp, 'Att', unreal.SoundAttenuation.static_class())
    T.set_variable_instance_editable(bp, 'Att', True)
T.compile_blueprint(bp)
log('vars depois: %s' % [str(v) for v in T.list_variables(bp)])
EAL.save_asset(BPP)
