# Cena final, ajustes depois do teste da etapa 5 (2026-12-16): caminhada em zigue-zague com uma pausa so,
# avanco direto com a mao no pescoco (clipe do empurrao) e cabeca pelo ombro centrada. Variaveis + valores.
import unreal, importlib
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
bp=unreal.load_asset(P)
have=[str(v) for v in T.list_variables(bp)]
F=['HProg','HLen','ZigAmp','ZigLen','PauseDone','PauseAt','LungeSink','LungeClip0','LungeClip1','LungeGrab','LungeP','LungeLift','LungeHeadYaw']
Vv=['HDir','HPerp']
new=[n for n in F+Vv if n not in have]
for n in F:
    if n not in have: T.add_variable(bp,n,'float')
for n in Vv:
    if n not in have: T.add_variable(bp,n,'Vector')
if 'PushAnim' not in have:
    T.add_object_variable(bp,'PushAnim',unreal.AnimSequence.static_class()); new.append('PushAnim')
if new: T.compile_blueprint(bp)
V=dict(ZigAmp=85.0, ZigLen=780.0, PauseAt=0.5, SegPauseMin=2.6, SegPauseMax=3.4, PauseBudget=4.4,
       LungeHold=0.0, LungeMove=0.1, LungeFar=115.0, LungeNear=62.0, LungeHeadYaw=38.0, LungeReach=unreal.Vector(27.2,-18.5,0), LungeSink=32.0, LungeClip0=0.92, LungeClip1=1.0,
       LungeGrab=0.3, LungeLift=4.0,
       ShoulderYaw=-135.0, ShoulderReach=unreal.Vector(18,60,0),
       PushAnim=unreal.load_asset('/Game/Library/Characters/Anims/Mixamo/MH/MH_A_Mixamo_Push'))
cdo=unreal.get_default_object(bp.generated_class())
for k,v in V.items(): cdo.set_editor_property(k,v)
o=['new %s'%new]
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label()=='StreetFinale':
        for k,v in V.items():
            try: a.set_editor_property(k,v)
            except Exception: pass
        o.append('inst test %s'%a.get_editor_property('bFinaleTest'))
unreal.EditorAssetLibrary.save_asset(P,False)
open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/stage5.txt','w').write('\n'.join(o))
