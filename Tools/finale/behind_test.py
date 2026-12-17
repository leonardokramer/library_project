# Atalho de teste da etapa 5: bBehindTest (instancia StreetFinale). Ligado = 2 s depois do Play o jogador vai para o
# meio da rua olhando para o sul e a cacadora ja aparece atras (pula a caminhada e a corrida).
# Uso: ON=True/False antes do exec. Ligar o atalho desliga o bFinaleTest e vice-versa.
import unreal, importlib
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
bp=unreal.load_asset(P)
have=[str(v) for v in T.list_variables(bp)]
if 'bBehindTest' not in have:
    T.add_variable(bp,'bBehindTest','bool'); T.set_variable_instance_editable(bp,'bBehindTest',True); T.compile_blueprint(bp)
ON=globals().get('ON',True)
o=[]
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label()=='StreetFinale':
        a.set_editor_property('bBehindTest',ON); a.set_editor_property('bFinaleTest',not ON)
        o.append('behind %s finale %s'%(a.get_editor_property('bBehindTest'),a.get_editor_property('bFinaleTest')))
unreal.EditorAssetLibrary.save_asset(P,False)
open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/stage5.txt','w').write('\n'.join(o))
