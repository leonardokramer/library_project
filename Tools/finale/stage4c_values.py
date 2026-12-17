# Valores da versao 3b no CDO do BP_StreetFinale.
import unreal, os
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
cdo=unreal.get_default_object(unreal.load_class(None,P+'.BP_StreetFinale_C'))
V=dict(FlkMin=0.04,FlkMax=0.16,FlkOnP=0.45,FlkChance=0.55, WFlkMin=0.07,WFlkMax=0.55,WFlkOnP=0.72,WFlkChance=0.35,
       ReachSide=45.0,ReachUp=20.0,ReachP=0.5)
for k,v in V.items(): cdo.set_editor_property(k,v)
unreal.EditorAssetLibrary.save_asset(P,False)
open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/stage4c.txt','w').write(str({k:cdo.get_editor_property(k) for k in V}))
