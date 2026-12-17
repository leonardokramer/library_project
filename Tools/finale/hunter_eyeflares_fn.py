# Cria a variavel FlareFwd e a funcao EyeFlares no BP_MH_Hunter (prende os halos aos olhos). Rode uma vez.
import unreal, importlib
T0=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
bp=unreal.load_asset('/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter')
if 'FlareFwd' not in [str(v) for v in T0.list_variables(bp)]: T0.add_variable(bp,'FlareFwd','float')
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
DSL_SPEC=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/eyeflares_spec.json'
DSL_BP='/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter'
exec(open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Tools/dsl_run.py',encoding='utf-8').read())
cdo=unreal.get_default_object(unreal.load_class(None,DSL_BP+'.BP_MH_Hunter_C'))
cdo.set_editor_property('FlareFwd',1.0)
unreal.EditorAssetLibrary.save_asset(DSL_BP,False); log('saved FlareFwd=%s'%cdo.get_editor_property('FlareFwd'))
