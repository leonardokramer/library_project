# Etapa 3 do fim na rua: liga o IK e o pulso do ABP_HunterPostProcess as variaveis EffW/EffP/WristR (mistura HeadRaise).
# Rode UMA vez (cria nos novos); os valores da pose levantada ficam no CDO do BP_MH_Hunter (RaiseW/RaisePole/RaiseRot).
import unreal, importlib
M=importlib.import_module('editor_toolset.toolsets.blueprint'); T=M.BlueprintTools
o=[]
HP='/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter'
AP='/Game/Library/Characters/Metahumans/ABP_HunterPostProcess'
h=unreal.load_asset(HP); ab=unreal.load_asset(AP)
hv=[str(v) for v in T.list_variables(h)]; av=[str(v) for v in T.list_variables(ab)]
def add(bp,have,n,t,edit=False):
    if n in have: return
    T.add_variable(bp,n,t)
    if edit: T.set_variable_instance_editable(bp,n,True)
add(h,hv,'HeadRaise','float',True); add(h,hv,'RaiseW','Vector',True); add(h,hv,'RaisePole','Vector',True); add(h,hv,'RaiseRot','Rotator',True)
for n,t in [('EffW','Vector'),('EffP','Vector'),('WristR','Rotator'),('W0','Vector'),('P0','Vector'),('R0','Rotator'),('RaiseE','float')]:
    add(ab,av,n,t)
if 'HunterRef' not in av: T.add_object_variable(ab,'HunterRef',h.generated_class())
T.compile_blueprint(h); T.compile_blueprint(ab)
eg=[g for g in T.list_graphs(ab) if g.get_name()=='EventGraph'][0]
for q in ['GetHeadRaise','GetRaiseW','GetRaisePole','GetRaiseRot','Lerp(Vector)','Rotator|Lerp','RLerp','VLerp']:
    o.append('Q %s -> %s'%(q,[str(x) for x in T.find_node_types(eg,q)]))
open(r"C:/Users/krame/AppData/Local/Temp/claude/s/846450532009/scratchpad/mk.txt","w",encoding='utf-8').write('\n'.join(o)); print('ok')

# ---- parte 2
import unreal, importlib, traceback
M=importlib.import_module('editor_toolset.toolsets.blueprint'); T=M.BlueprintTools
o=[]
def L(s): o.append(str(s))
HP='/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter'
AP='/Game/Library/Characters/Metahumans/ABP_HunterPostProcess'
h=unreal.load_asset(HP); ab=unreal.load_asset(AP)
try:
    W0=unreal.Vector(-76.3785,87.2087,149.602); P0=unreal.Vector(-70.4428,29.9264,148.688)
    R0=unreal.Rotator(pitch=-3.47906,yaw=-69.2902,roll=-1.96103)
    W1=unreal.Vector(-26.4,37.6,217.2); E1=unreal.Vector(-56.3,-1.5,199.1); sh=unreal.Vector(-19.0,3.9,161.4)
    mid=(sh+W1)*0.5; P1=E1+(E1-mid)
    R1=unreal.MathLibrary.compose_rotators(R0,unreal.Rotator(pitch=0,yaw=-30,roll=0))
    L('P1 %s R1 %s'%(P1,R1))
    # --- AnimGraph
    ag=[g for g in T.list_graphs(ab) if g.get_name()=='AnimGraph'][0]
    ik=ab.get_nodes_of_class(unreal.AnimGraphNode_TwoBoneIK)[0]
    mb=[n for n in ab.get_nodes_of_class(unreal.AnimGraphNode_ModifyBone) if n.get_name().endswith('_43')][0]
    ikinfo=T.get_node_infos([ik])[0]; mbinfo=T.get_node_infos([mb])[0]
    def inpin(info,name):
        for p in info.input_pins:
            if str(p.name)==name: return p.pin_id
    targets=[('GetEffW',inpin(ikinfo,'EffectorLocation')),('GetEffP',inpin(ikinfo,'JointTargetLocation')),('GetWristR',inpin(mbinfo,'Rotation'))]
    for i,(g,pid) in enumerate(targets):
        nd=T.create_node(ag,'Variables|Default|'+g,unreal.IntPoint(13900,900+i*120))
        inf=T.get_node_infos([nd])[0]
        T.connect_pins(inf.output_pins[0].pin_id,pid); L('connected %s'%g)
    T.compile_blueprint(ab); T.compile_blueprint(h)
    L('status ab %s h %s'%(ab.get_editor_property('status'),h.get_editor_property('status')))
    # defaults last
    acdo=unreal.get_default_object(ab.generated_class())
    for k,v in dict(W0=W0,P0=P0,R0=R0,EffW=W0,EffP=P0,WristR=R0).items(): acdo.set_editor_property(k,v)
    hcdo=unreal.get_default_object(h.generated_class())
    for k,v in dict(HeadRaise=0.0,RaiseW=W1,RaisePole=P1,RaiseRot=R1).items(): hcdo.set_editor_property(k,v)
    L('ab cdo %s %s'%(acdo.get_editor_property('W0'),acdo.get_editor_property('R0')))
    L('h cdo %s %s'%(hcdo.get_editor_property('RaiseW'),hcdo.get_editor_property('RaiseRot')))
    unreal.EditorAssetLibrary.save_asset(AP,only_if_is_dirty=False); unreal.EditorAssetLibrary.save_asset(HP,only_if_is_dirty=False)
    L('saved')
except Exception:
    L(traceback.format_exc())
open(r"C:/Users/krame/AppData/Local/Temp/claude/s/846450532009/scratchpad/mk.txt","w",encoding='utf-8').write('\n'.join(o)); print('ok')
