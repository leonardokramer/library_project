# Cena final, etapa 5 (2026-12-16, pedido do usuario): o fim por tempo/distancia deixou de ser a cabeca pelo ombro.
# Agora ela aparece no canto do olho (PeekPlace), o personagem vira sozinho para ela e vem o mesmo avanco (LungeStart).
import unreal, importlib
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
bp=unreal.load_asset(P)
have=[str(v) for v in T.list_variables(bp)]
F=['PeekSide','PeekAng0','PeekAng1','PeekIn','PeekHold','PeekTurn','PeekDist','PeekY0','PeekP','PeekPitch']
new=[n for n in F if n not in have]
for n in new: T.add_variable(bp,n,'float')
if new: T.compile_blueprint(bp)
V=dict(PeekAng0=55.0, PeekAng1=41.0, PeekIn=1.4, PeekHold=1.1, PeekTurn=0.45, PeekDist=170.0, PeekPitch=4.0)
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
