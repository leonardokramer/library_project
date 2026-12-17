# Halo dos olhos da cacadora (visivel de longe na nevoa): M_HunterEyeFlare (aditivo, sem luz, sem nevoa, cresce com a
# distancia por WPO) + componentes EyeFlareL/EyeFlareR (esfera, filhos do Face) no BP_MH_Hunter. Presos aos ossos
# FACIAL_L/R_Eye pela funcao EyeFlares (chamada pelo BP_StreetFinale.Refs). Idempotente.
import unreal, os
MEL=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary
ROOT=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project'
MP='/Game/Library/Materials/M_HunterEyeFlare'
o=[]
if EAL.does_asset_exist(MP): m=unreal.load_asset(MP); MEL.delete_all_material_expressions(m)
else: m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterEyeFlare','/Game/Library/Materials',unreal.Material,unreal.MaterialFactoryNew())
m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_ADDITIVE)
m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
for k,v in (('use_translucency_vertex_fog',False),('used_with_static_lighting',False)):
    try: m.set_editor_property(k,v)
    except Exception as e: o.append('prop %s %s'%(k,e))
E=lambda cls,x,y: MEL.create_material_expression(m,cls,x,y)
def par(n,v,x,y):
    e=E(unreal.MaterialExpressionScalarParameter,x,y); e.set_editor_property('parameter_name',n); e.set_editor_property('default_value',v); return e
def C(a,ap,b,bp): MEL.connect_material_expressions(a,ap,b,bp)
# escala por distancia
wp=E(unreal.MaterialExpressionWorldPosition,-1200,400); op=E(unreal.MaterialExpressionObjectPositionWS,-1200,500); cp=E(unreal.MaterialExpressionCameraPositionWS,-1200,600)
dv=E(unreal.MaterialExpressionDistance,-1000,560); C(cp,'',dv,'A'); C(op,'',dv,'B')
nd=par('NearD',350.0,-1000,660)
q=E(unreal.MaterialExpressionDivide,-850,560); C(dv,'',q,'A'); C(nd,'',q,'B')
mx=par('MaxScale',3.0,-850,660)
cl=E(unreal.MaterialExpressionClamp,-700,560); C(q,'',cl,''); cl.set_editor_property('min_default',1.0); C(mx,'',cl,'Max')
s1=E(unreal.MaterialExpressionSubtract,-560,560); C(cl,'',s1,'A'); s1.set_editor_property('const_b',1.0)
rel=E(unreal.MaterialExpressionSubtract,-850,420); C(wp,'',rel,'A'); C(op,'',rel,'B')
wpo=E(unreal.MaterialExpressionMultiply,-420,460); C(rel,'',wpo,'A'); C(s1,'',wpo,'B')
MEL.connect_material_property(wpo,'',unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET)
# brilho: centro forte, borda suave
vn=E(unreal.MaterialExpressionVertexNormalWS,-900,0); cv=E(unreal.MaterialExpressionCameraVectorWS,-900,100)
dt=E(unreal.MaterialExpressionDotProduct,-750,40); C(vn,'',dt,'A'); C(cv,'',dt,'B')
sa=E(unreal.MaterialExpressionSaturate,-620,40); C(dt,'',sa,'')
ex=par('Falloff',3.0,-620,140)
pw=E(unreal.MaterialExpressionPower,-480,40); C(sa,'',pw,'Base'); C(ex,'',pw,'Exp')
col=E(unreal.MaterialExpressionVectorParameter,-480,200); col.set_editor_property('parameter_name','GlowColor'); col.set_editor_property('default_value',unreal.LinearColor(1.0,0.04,0.015,1))
it=par('Intensity',25.0,-480,320)
m1=E(unreal.MaterialExpressionMultiply,-320,250); C(col,'',m1,'A'); C(it,'',m1,'B')
m2=E(unreal.MaterialExpressionMultiply,-180,60); C(pw,'',m2,'A'); C(m1,'',m2,'B')
MEL.connect_material_property(m2,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); EAL.save_asset(MP,False); o.append('material ok')
# componentes
bp=unreal.load_asset('/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter')
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L=unreal.SubobjectDataBlueprintFunctionLibrary
names={str(L.get_variable_name(L.get_data(h))):h for h in sds.k2_gather_subobject_data_for_blueprint(bp)}
sph=unreal.load_asset('/Engine/BasicShapes/Sphere')
for nm in ('EyeFlareL','EyeFlareR'):
    if nm not in names:
        h,fail=sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=names['Face'],new_class=unreal.StaticMeshComponent,blueprint_context=bp))
        sds.rename_subobject(h,nm); names[nm]=h; o.append('add %s fail=%s'%(nm,fail))
    c=L.get_object(L.get_data(names[nm]))
    c.set_editor_property('static_mesh',sph)
    c.set_material(0,m)
    c.set_editor_property('cast_shadow',False)
    c.set_collision_profile_name('NoCollision')
    c.set_editor_property('relative_scale3d',unreal.Vector(0.024,0.024,0.024))
unreal.BlueprintEditorLibrary.compile_blueprint(bp); EAL.save_asset(bp.get_path_name().split('.')[0],False)
o.append('bp %s'%bp.get_editor_property('status'))
open(os.path.join(ROOT,'Saved','eye_flare.txt'),'w').write('\n'.join(o)); print('ok')
