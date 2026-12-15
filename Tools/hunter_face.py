"""Cacadora: expressao de raiva com sorriso maleffico (ABP_HunterFace, copia do ABP_StrangerFace) e liga no Face do
BP_MH_Hunter. Refazer depois de cada rebuild. Curvas CTRL_expressions_* vao para o RigLogic do rosto."""
import unreal
C = {
    'browDownL': 1.0, 'browDownR': 1.0, 'browLateralL': 0.8, 'browLateralR': 0.8,
    'eyeSquintInnerL': 0.8, 'eyeSquintInnerR': 0.8, 'eyeCheekRaiseL': 0.0, 'eyeCheekRaiseR': 0.0,
    'noseWrinkleL': 0.85, 'noseWrinkleR': 0.7, 'noseNasolabialDeepenL': 0.6, 'noseNasolabialDeepenR': 0.5,
    'mouthCornerPullL': 0.8, 'mouthCornerPullR': 0.35, 'mouthStretchL': 0.7, 'mouthStretchR': 0.6,
    'mouthUpperLipRaiseL': 0.95, 'mouthUpperLipRaiseR': 0.8, 'mouthLowerLipDepressL': 0.65, 'mouthLowerLipDepressR': 0.55,
    'jawOpen': 0.12, 'eyeLookUpL': 0.3, 'eyeLookUpR': 0.3,
}
curves = {'CTRL_expressions_' + k: v for k, v in C.items()}
P = '/Game/Library/Characters/Metahumans/ABP_HunterFace'
bp = unreal.load_asset(P)
n_set = 0
for o in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyCurve):
    if o.get_path_name().startswith(P + '.ABP_HunterFace:AnimGraph'):
        nd = o.get_editor_property('node'); nd.set_editor_property('curve_map', curves); o.set_editor_property('node', nd); n_set += 1
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset(P, False)
bpp = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter'
hb = unreal.load_asset(bpp)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
cls = unreal.load_class(None, P + '.ABP_HunterFace_C')
for h in sds.k2_gather_subobject_data_for_blueprint(hb):
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if o and o.get_name().startswith('Face') and isinstance(o, unreal.SkeletalMeshComponent):
        o.set_editor_property('anim_class', cls); print('face', o.get_name())
unreal.BlueprintEditorLibrary.compile_blueprint(hb)
unreal.EditorAssetLibrary.save_asset(bpp, False)
print('nodes set', n_set)
