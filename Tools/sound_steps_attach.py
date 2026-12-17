"""Passos (2026-12-17): defaults do BPC_Footsteps e componente 'Footsteps' no jogador e no BP_Customer.
Rodar pelo vigia. Idempotente."""
import unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\sound_build.log'
def log(s): open(LOG, 'a', encoding='utf-8').write(str(s) + '\n')
L = unreal.load_asset
FS = '/Game/Essential_Foosteps_SK/CUE/'
comp_bp = L('/Game/Library/Blueprints/BPC_Footsteps')
cls = comp_bp.generated_class()
cdo = unreal.get_default_object(cls)
for k, v in {'StrideLen': 75.0, 'Vol': 1.0, 'PitchMul': 1.0, 'TraceUp': 0.0, 'TraceDown': 250.0, 'bEnabled': True, 'b2D': False,
             'SndTile': L(FS + 'Concrete/Footstep_Concrete_Boots_Walk_1_Cue'), 'SndWood': L(FS + 'Wood/Footstep_Wood_Boots_Walk_1_Cue'),
             'SndOut': L(FS + 'Concrete/Footstep_Concrete_Boots_Walk_1_Cue'), 'SndMat': L(FS + 'Dirt/Footstep_Dirt_Boots_Walk_1_Cue'),
             'Att': L('/Game/Library/Audio/Steps/ATT_Footsteps')}.items():
    cdo.set_editor_property(k, v)
unreal.EditorAssetLibrary.save_asset('/Game/Library/Blueprints/BPC_Footsteps')
log('defaults ok: SndMat=%s' % cdo.get_editor_property('SndMat'))
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
BFL = unreal.SubobjectDataBlueprintFunctionLibrary
def attach(bp_path, props):
    bp = L(bp_path)
    hs = sub.k2_gather_subobject_data_for_blueprint(bp)
    tmpl = None
    for h in hs:
        o = BFL.get_object(BFL.get_data(h))
        if o and o.get_class() == cls:
            tmpl = o
    if tmpl is None:
        p = unreal.AddNewSubobjectParams(parent_handle=hs[0], new_class=cls, blueprint_context=bp)
        nh, fail = sub.add_new_subobject(p)
        log('%s add fail=%s' % (bp_path, fail))
        sub.rename_subobject(nh, unreal.Text('Footsteps'))
        tmpl = BFL.get_object(BFL.get_data(nh))
    for k, v in props.items():
        tmpl.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(bp_path)
    log('%s ok: %s' % (bp_path, {k: tmpl.get_editor_property(k) for k in props}))
attach('/Game/Library/Blueprints/BP_LibraryCharacter', {'b2D': True, 'StrideLen': 80.0, 'Vol': 0.5})
attach('/Game/Library/Characters/BP_Customer', {'b2D': False, 'StrideLen': 70.0, 'Vol': 0.75})
