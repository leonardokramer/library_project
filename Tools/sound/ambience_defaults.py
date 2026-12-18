"""Valores padrao do BP_Ambience (CDO). Rodar por ultimo (defaults podem voltar ao padrao apos mudancas estruturais)."""
import unreal
bp = unreal.load_asset('/Game/Library/Blueprints/BP_Ambience')
cdo = unreal.get_default_object(bp.generated_class())
D = dict(RoomVol=0.2, HumVol=0.12, StreetVol=0.6, NightMul=0.45, InVol=0.12, DoorBoost=0.45,
         InLPF=500.0, DoorLPF=3500.0, DoorRadius=900.0, LightRadius=900.0, InSpeed=2.0, ReverbVol=0.6,
         bEnabled=True, DoorPos=unreal.Vector(1040.0, 207.0, 100.0),
         Reverb=unreal.load_asset('/Game/Library/Audio/Ambience/RE_Library'),
         FlickVol=0.5, PopVol=0.6, ActThr=0.15, SndLen=0.9,
         SndFlicker=unreal.load_asset('/Game/Library/Audio/Ambience/S_LightFlicker'),
         SndPop=unreal.load_asset('/Game/Library/Audio/Ambience/S_LightPop'))
for k, v in D.items():
    cdo.set_editor_property(k, v)
cdo.set_editor_property('InA', 1.0)
cdo.set_editor_property('PrevL', 1.0); cdo.set_editor_property('PopT', 1.0)
unreal.EditorAssetLibrary.save_asset('/Game/Library/Blueprints/BP_Ambience', False)
open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\dsl_run.log', 'a').write('defaults: %s\n' % {k: cdo.get_editor_property(k) for k in D})
