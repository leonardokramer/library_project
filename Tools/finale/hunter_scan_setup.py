# Cena final na rua: cabeca olhando para os lados (HeadYaw) e chacoalhando (HeadJig) no ABP_HunterPostProcess,
# e ClipSet/ClipPos no BP_MH_Hunter (animacao em degraus, "bugada"). Idempotente (reescreve o EventGraph do ABP).
import unreal, importlib, json, os
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
ROOT=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project'
HP='/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter'; AP='/Game/Library/Characters/Metahumans/ABP_HunterPostProcess'
o=[]
h=unreal.load_asset(HP); ab=unreal.load_asset(AP)
hv=[str(v) for v in T.list_variables(h)]
for n,t in [('HeadJig','Vector'),('HeadYaw','float')]:
    if n not in hv: T.add_variable(h,n,t); T.set_variable_instance_editable(h,n,True)
T.compile_blueprint(h)
spec=os.path.join(ROOT,'Saved','hunter_spec.json')
json.dump([['ClipSet',[['Anim','/Script/Engine.AnimSequence']],[],
 '''(fn ClipSet (Anim)
  (Components|Animation|PlayAnimation (Variables|Default|GetBody) Anim true)
  (Components|Animation|SetPlayRate (Variables|Default|GetBody) 0.0))''','new'],
 ['ClipPos',[['Pos','float']],[],
 '''(fn ClipPos (Pos)
  (Components|Animation|SetPosition (Variables|Default|GetBody) Pos false))''','new']],open(spec,'w'))
DSL_SPEC=spec; DSL_BP=HP
exec(open(os.path.join(ROOT,'Tools','dsl_run.py'),encoding='utf-8-sig').read())
for g in T.list_graphs(h):
    if g.get_name() in ('ClipSet','ClipPos'): o.append(T.read_graph_dsl(g))
eg=[g for g in T.list_graphs(ab) if g.get_name()=='EventGraph'][0]
o.append('combine types %s'%[str(x) for x in T.find_node_types(eg,'CombineRotators')])
base=open(os.path.join(ROOT,'Tools','finale','abp_eventgraph_v1.txt')).read()
new=base.replace('(Variables|Default|SetEffW (Math|Vector|Lerp(Vector) (Variables|Default|GetW0) (Class|BPMHHunter|GetRaiseW :self own) e))',
 '(Variables|Default|SetEffW (+ (Math|Vector|Lerp(Vector) (Variables|Default|GetW0) (Class|BPMHHunter|GetRaiseW :self own) e) (Class|BPMHHunter|GetHeadJig :self own)))')
new=new.replace('(Variables|Default|SetWristR (Math|Rotator|Lerp(Rotator) (Variables|Default|GetR0) (Class|BPMHHunter|GetRaiseRot :self own) e true))',
 '(Variables|Default|SetWristR (Math|Rotator|CombineRotators (Math|Rotator|Lerp(Rotator) (Variables|Default|GetR0) (Class|BPMHHunter|GetRaiseRot :self own) e true) (Math|Rotator|MakeRotator 0.0 0.0 (Class|BPMHHunter|GetHeadYaw :self own))))')
assert new!=base
for n in T.find_nodes(eg,'',None,False): T.delete_node(n)
T.write_graph_dsl(eg,new)
rb=T.read_graph_dsl(eg); o.append('ABP EG has jig %s yaw %s combine %s'%('GetHeadJig' in rb,'GetHeadYaw' in rb,'CombineRotators' in rb))
T.compile_blueprint(ab); T.compile_blueprint(h)
o.append('status %s %s'%(ab.get_editor_property('status'),h.get_editor_property('status')))
unreal.EditorAssetLibrary.save_asset(AP,False); unreal.EditorAssetLibrary.save_asset(HP,False)
open(os.path.join(ROOT,'Saved','hunter_scan.txt'),'w',encoding='utf-8').write('\n'.join(map(str,o))); print('ok')
