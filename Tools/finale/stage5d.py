# Cena final, etapa 5 (2026-12-16, segundo pedido): fim por tempo/distancia = so um pedaco da cabeca no canto da tela
# (visao periferica), o personagem vira para tras sozinho e vem o mesmo avanco. Pose achada no Simulate:
# corpo 55 cm atras do jogador olhando para o mesmo lado, HeadYaw -90, HeadJig (-13.4, 52, z) -> olhos a 47 graus
# do centro, na beira direita, 5 cm abaixo da camera.
import unreal, importlib
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
bp=unreal.load_asset(P)
have=[str(v) for v in T.list_variables(bp)]
F=['PeekHeadYaw','PeekEyeH','PeekTurnAng']; Vv=['PeekJig0','PeekJig1']
new=[n for n in F+Vv if n not in have]
for n in F:
    if n not in have: T.add_variable(bp,n,'float')
for n in Vv:
    if n not in have: T.add_variable(bp,n,'Vector')
if new: T.compile_blueprint(bp)
V=dict(PeekDist=55.0, PeekHeadYaw=-90.0, PeekEyeH=201.0, PeekJig0=unreal.Vector(-30,40,0), PeekJig1=unreal.Vector(-10,53,0),
       PeekIn=1.3, PeekHold=1.3, PeekTurn=0.35, PeekTurnAng=150.0, PeekPitch=0.0)
cdo=unreal.get_default_object(bp.generated_class())
for k,v in V.items(): cdo.set_editor_property(k,v)
o=['new %s'%new]
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label()=='StreetFinale':
        for k,v in V.items():
            try: a.set_editor_property(k,v)
            except Exception: pass
        o.append('inst behind %s'%a.get_editor_property('bBehindTest'))
unreal.EditorAssetLibrary.save_asset(P,False)
open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/stage5.txt','w').write('\n'.join(o))
