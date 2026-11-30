# Fim da demo, ajustes depois do 1o teste do usuario (2026-11-30). Idempotente.
import unreal
MEL=unreal.MaterialEditingLibrary
# 1) modal do pedido do sistema mais largo
pt=unreal.find_object(None,'/Game/Library/UI/WBP_LibrarySystem.WBP_LibrarySystem:WidgetTree.PaperText')
pt.set_editor_property('min_desired_width', 620.0)
unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset('/Game/Library/UI/WBP_LibrarySystem'))
unreal.EditorAssetLibrary.save_asset('/Game/Library/UI/WBP_LibrarySystem', False)
# 2) brilho fraco no titulo dos livros estranhos (parametro TitleGlow, padrao 0)
P='/Game/Library/Materials/M_BookStrange.M_BookStrange:'
mat=unreal.load_asset('/Game/Library/Materials/M_BookStrange')
if unreal.find_object(None,P+'MaterialExpressionScalarParameter_0') is None:
    tp=unreal.find_object(None,P+'MaterialExpressionTextureSampleParameter2D_0')
    m1=unreal.find_object(None,P+'MaterialExpressionMultiply_1')
    sp=MEL.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -200, 600)
    sp.set_editor_property('parameter_name','TitleGlow'); sp.set_editor_property('default_value',0.0)
    a=MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, 0, 600)
    b=MEL.create_material_expression(mat, unreal.MaterialExpressionMultiply, 150, 600)
    MEL.connect_material_expressions(tp,'RGB',a,'A'); MEL.connect_material_expressions(m1,'',a,'B')
    MEL.connect_material_expressions(a,'',b,'A'); MEL.connect_material_expressions(sp,'',b,'B')
    print('emissive', MEL.connect_material_property(b,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR))
    MEL.recompile_material(mat)
    unreal.EditorAssetLibrary.save_asset('/Game/Library/Materials/M_BookStrange', False)
for mi,glow,tint in [('MI_BookWish',1.2,None),('MI_BookDoor',0.4,(0.55,0.06,0.05))]:
    m=unreal.load_asset('/Game/Library/Materials/'+mi)
    MEL.set_material_instance_scalar_parameter_value(m,'TitleGlow',glow)
    if tint: MEL.set_material_instance_vector_parameter_value(m,'CoverTint',unreal.LinearColor(*tint,1))
    unreal.EditorAssetLibrary.save_asset('/Game/Library/Materials/'+mi, False)
# 3) susto A: so reage com o jogador perto, sem tempos de seguranca
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a=[x for x in eas.get_all_level_actors() if x.get_actor_label()=='ScareA_MesaLeitura'][0]
for k,v in [('SeenLimit',99999.0),('StareLimit',99999.0),('PointMax',999999.0),('NearDist',300.0)]:
    try:
        a.set_editor_property(k,v)
    except Exception as e:
        print('ERR',k,e)
print('A', [ (k,a.get_editor_property(k)) for k in ('SeenLimit','StareLimit','PointMax','NearDist')])
