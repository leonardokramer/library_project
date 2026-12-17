# PIE/Simulate: poe HeadRaise no TEMP_Cacadora (HR=0..1 antes do exec) e devolve cameras de foto. Chama HeadInHand de novo (mudar propriedade reconstroi o ator e solta a cabeca).
import unreal, json, math
V=globals().get('HR',None)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
act=[a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label()=='TEMP_Cacadora'][0]
if V is not None:
    act.set_editor_property('HeadRaise',float(V)); act.call_method('HeadInHand')
unreal.SystemLibrary.execute_console_command(w,'r.MotionBlurQuality 0')
comps={c.get_name():c for c in act.get_components_by_class(unreal.PrimitiveComponent)}
B=comps['Body']; F=comps['Face']
hb=F.get_socket_location('head'); nk=B.get_socket_location('neck_02'); hd=B.get_socket_location('hand_r')
fw=B.get_world_transform()
fwd=fw.transform_location(unreal.Vector(0,100,0))-fw.transform_location(unreal.Vector(0,0,0)); fwd=fwd/fwd.length()
out={'HR':act.get_editor_property('HeadRaise'),'facehead':[hb.x,hb.y,hb.z],'neck':[nk.x,nk.y,nk.z],'hand':[hd.x,hd.y,hd.z],'fwd':[fwd.x,fwd.y,fwd.z]}
tgt=unreal.Vector(nk.x,nk.y,nk.z-15)
def cam(yawoff,dist,dz):
    a=math.atan2(fwd.y,fwd.x)+math.radians(yawoff)
    p=unreal.Vector(tgt.x+math.cos(a)*dist,tgt.y+math.sin(a)*dist,tgt.z+dz)
    r=unreal.MathLibrary.find_look_at_rotation(p,tgt)
    return {'location':{'x':p.x,'y':p.y,'z':p.z},'rotation':{'pitch':r.pitch,'yaw':r.yaw,'roll':0},'scale':{'x':1,'y':1,'z':1}}
out['cams']={'frente':cam(0,420,0),'34dir':cam(-45,420,0),'perfil':cam(-90,420,0)}
json.dump(out,open(r"C:/Users/krame/AppData/Local/Temp/claude/s/846450532009/scratchpad/hr.json","w"),indent=1); print('ok')
