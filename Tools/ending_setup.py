# Fim da demo: liga o sorriso no BP_MH_Stranger e troca o livro da mesa (ScareA_Livro) para "Make a Wish". Idempotente.
import unreal
bpp='/Game/Library/Characters/Metahumans/Customers/MH_Stranger/BP_MH_Stranger'
bp=unreal.load_asset(bpp)
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o=unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if o and o.get_name().startswith('Face') and isinstance(o, unreal.SkeletalMeshComponent):
        o.set_editor_property('anim_class', unreal.load_class(None,'/Game/Library/Characters/Metahumans/ABP_StrangerFace.ABP_StrangerFace_C'))
        print('face', o.get_name(), o.get_editor_property('anim_class'))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset(bpp, False)
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
b=[a for a in eas.get_all_level_actors() if a.get_actor_label()=='ScareA_Livro'][0]
b.get_component_by_class(unreal.StaticMeshComponent).set_static_mesh(unreal.load_asset('/Game/Library/Meshes/Books/SM_Book_Wish'))
print('livro', b.get_component_by_class(unreal.StaticMeshComponent).static_mesh.get_name())
