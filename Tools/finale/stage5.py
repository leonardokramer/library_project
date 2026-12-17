# Cena final, etapa 5 (2026-12-16): apagao, ela atras do jogador, olhar para tras -> avanco; tempo/distancia -> cabeca
# pelo ombro; preto e fecha o jogo. Variaveis + valores (CDO e instancia). Rode antes e depois do finale_dsl.py.
import unreal, importlib
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
bp=unreal.load_asset(P)
have=[str(v) for v in T.list_variables(bp)]
F=['DarkT','BlackDur','FollowT','FollowDist','FollowMax','RoamMax','SeeCos','Moving','LungeT','LungeYaw','LungeHold','LungeMove','LungeFar','LungeNear',
   'ShoulderT','ShoulderDur','ShoulderHold','ShoulderBack','EndT','EndHold','ShZ','ShoulderYaw','ShoulderEyeH','LungeEyeH']
Vv=['BackDir','FollowOrigin','LungeReach','ShoulderReach']
new=[n for n in F if n not in have]+[n for n in Vv if n not in have]
for n in F:
    if n not in have: T.add_variable(bp,n,'float')
for n in Vv:
    if n not in have: T.add_variable(bp,n,'Vector')
if new: T.compile_blueprint(bp)
V=dict(BlackDur=2.2, FollowDist=100.0, FollowMax=70.0, RoamMax=700.0, SeeCos=0.62, LungeHold=0.5, LungeMove=0.3, LungeFar=100.0, LungeNear=55.0, LungeEyeH=195.7, ShoulderEyeH=197.0, ShoulderYaw=-120.0,
       ShoulderDur=2.5, ShoulderHold=1.2, ShoulderBack=55.0, EndHold=1.5,
       LungeReach=unreal.Vector(16.6,-18.5,0), ShoulderReach=unreal.Vector(5.6,60,0))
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
