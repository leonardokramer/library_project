# Valores da versao 2 da cena final na rua (CDO + instancia StreetFinale). Rode depois do finale_dsl.py.
import unreal, os
ROOT=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project'
bp=unreal.load_asset('/Game/Library/Blueprints/Story/BP_StreetFinale')
M='/Game/Library/Characters/Metahumans/'
walk=unreal.load_asset(M+'MH_MF_Unarmed_Walk_Fwd'); run=unreal.load_asset(M+'MH_MF_Unarmed_Jog_Fwd'); idle=unreal.load_asset(M+'MH_MM_Idle')
V=dict(
  KYaw=[0.0,93.0,-86.0], KPitch=[-5.0,-1.0,-1.0], KDur=[0.0,0.0,0.0], KHold=[0.4,1.6,99.0], KFreq=[1.6,1.5,1.4],
  HSpawn=unreal.Vector(1745,-3700,0), HStop=unreal.Vector(1735,-1700,0), HSpeed=170.0, HRate=0.9,
  WalkAnim=walk, RunAnim=run, IdleAnim=idle, WalkLen=walk.get_play_length(), RunLen=run.get_play_length(), IdleLen=idle.get_play_length(),
  JigWalk=4.0, BodyScanW=0.45, LeanWalk=7.0, JitWalk=3.0, SwayWalk=4.0, SouthWait=3.0, JigRun=11.0, LeanRun=18.0, RunSpeed=750.0, RunRate=2.2, RunDur=0.85, StopScan=1.6, StareT=1.1, FlkDur=1.8,
  StepNext=0.09, LeanJit=0.0, HLean=0.0)
cdo=unreal.get_default_object(bp.generated_class())
for k,v in V.items(): cdo.set_editor_property(k,v)
o=['lens walk %.2f run %.2f idle %.2f'%(V['WalkLen'],V['RunLen'],V['IdleLen'])]
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label()=='StreetFinale':
        for k,v in V.items():
            try: a.set_editor_property(k,v)
            except Exception: pass
        a.set_editor_property('bFinaleTest',True)
        o.append('inst HSpeed %s HStop %s '%(a.get_editor_property('HSpeed'),a.get_editor_property('HStop'))+'KYaw %s RunAnim %s test %s'%(list(a.get_editor_property('KYaw')),a.get_editor_property('RunAnim').get_name(),a.get_editor_property('bFinaleTest')))
unreal.EditorAssetLibrary.save_asset('/Game/Library/Blueprints/Story/BP_StreetFinale',False)
open(os.path.join(ROOT,'Saved','stage4b.txt'),'w').write('\n'.join(o)); print('ok')
