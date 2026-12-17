# Olhos da cacadora mais fortes de longe: reconstroi o M_HunterEyeGlow (mesmo grafo do hunter_look.py) com reforco por
# distancia (PixelDepth): raio x(1 + f*RadFar) e brilho x(1 + f*IntFar), f = saturate((depth - NearD)/(FarD - NearD)).
import unreal, os
MEL=unreal.MaterialEditingLibrary; EAL=unreal.EditorAssetLibrary
ROOT=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project'
MP='/Game/Library/Materials/M_HunterEyeGlow'
o=[]
B='/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/'
for n in ('MI_EyeL_Baked','MI_EyeR_Baked'):
    p=B+'Face/Materials/'+n
    if EAL.does_asset_exist(p):
        mi=unreal.load_asset(p); o.append('%s parent %s Intensity %s'%(n,mi.get_editor_property('parent').get_name(),MEL.get_material_instance_scalar_parameter_value(mi,'Intensity')))
m=unreal.load_asset(MP)
o.append('default Intensity %s'%MEL.get_material_default_scalar_parameter_value(m,'Intensity'))
MEL.delete_all_material_expressions(m)
E=lambda cls,x,y: MEL.create_material_expression(m,cls,x,y)
def par(name,v,x,y):
    e=E(unreal.MaterialExpressionScalarParameter,x,y); e.set_editor_property('parameter_name',name); e.set_editor_property('default_value',v); return e
def C(a,ap,b,bp): MEL.connect_material_expressions(a,ap,b,bp)
# f por distancia
pd=E(unreal.MaterialExpressionPixelDepth,-1300,500)
nd=par('NearD',400.0,-1300,580); fd=par('FarD',2000.0,-1300,660)
sub=E(unreal.MaterialExpressionSubtract,-1150,500); C(pd,'',sub,'A'); C(nd,'',sub,'B')
rng=E(unreal.MaterialExpressionSubtract,-1150,620); C(fd,'',rng,'A'); C(nd,'',rng,'B')
dv=E(unreal.MaterialExpressionDivide,-1000,540); C(sub,'',dv,'A'); C(rng,'',dv,'B')
f=E(unreal.MaterialExpressionSaturate,-880,540); C(dv,'',f,'')
def boost(pname,v,x,y):
    k=par(pname,v,x,y)
    mu=E(unreal.MaterialExpressionMultiply,x+150,y); C(f,'',mu,'A'); C(k,'',mu,'B')
    ad=E(unreal.MaterialExpressionAdd,x+280,y); C(mu,'',ad,'A'); ad.set_editor_property('const_b',1.0)
    return ad
radB=boost('RadFar',3.5,-900,300); intB=boost('IntFar',40.0,-400,420)
# iris
uv=E(unreal.MaterialExpressionTextureCoordinate,-900,0)
cpar=E(unreal.MaterialExpressionVectorParameter,-900,120); cpar.set_editor_property('parameter_name','Center'); cpar.set_editor_property('default_value',unreal.LinearColor(0.5,0.5,0,0))
msk=E(unreal.MaterialExpressionComponentMask,-700,120); msk.set_editor_property('r',True); msk.set_editor_property('g',True); C(cpar,'',msk,'')
dist=E(unreal.MaterialExpressionDistance,-600,0); C(uv,'',dist,'A'); C(msk,'',dist,'B')
rad=par('Radius',0.12,-760,220)
radE=E(unreal.MaterialExpressionMultiply,-560,220); C(rad,'',radE,'A'); C(radB,'',radE,'B')
div=E(unreal.MaterialExpressionDivide,-450,0); C(dist,'',div,'A'); C(radE,'',div,'B')
om=E(unreal.MaterialExpressionOneMinus,-330,0); C(div,'',om,'')
sat=E(unreal.MaterialExpressionSaturate,-230,0); C(om,'',sat,'')
pw=E(unreal.MaterialExpressionPower,-130,0); pex=E(unreal.MaterialExpressionConstant,-230,80); pex.set_editor_property('r',0.6)
C(sat,'',pw,'Base'); C(pex,'',pw,'Exp')
col=E(unreal.MaterialExpressionVectorParameter,-130,200); col.set_editor_property('parameter_name','GlowColor'); col.set_editor_property('default_value',unreal.LinearColor(1.0,0.03,0.01,1))
inten=par('Intensity',90.0,-130,320)
intE=E(unreal.MaterialExpressionMultiply,0,360); C(inten,'',intE,'A'); C(intB,'',intE,'B')
m1=E(unreal.MaterialExpressionMultiply,100,200); C(col,'',m1,'A'); C(intE,'',m1,'B')
m2=E(unreal.MaterialExpressionMultiply,220,0); C(pw,'',m2,'A'); C(m1,'',m2,'B')
MEL.connect_material_property(m2,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
bc=E(unreal.MaterialExpressionConstant3Vector,200,-150); bc.set_editor_property('constant',unreal.LinearColor(0.06,0.03,0.03,1))
MEL.connect_material_property(bc,'',unreal.MaterialProperty.MP_BASE_COLOR)
rg=E(unreal.MaterialExpressionConstant,200,-60); rg.set_editor_property('r',0.15)
MEL.connect_material_property(rg,'',unreal.MaterialProperty.MP_ROUGHNESS)
m.set_editor_property('used_with_skeletal_mesh',True)
MEL.recompile_material(m); EAL.save_asset(MP,False)
for n in ('MI_EyeL_Baked','MI_EyeR_Baked'):
    mi=unreal.load_asset(B+'Face/Materials/'+n); MEL.clear_all_material_instance_parameters(mi); MEL.update_material_instance(mi); EAL.save_asset(B+'Face/Materials/'+n,False)
o.append('rebuilt; params %s'%[(str(x),MEL.get_material_default_scalar_parameter_value(m,x)) for x in MEL.get_scalar_parameter_names(m)])
open(os.path.join(ROOT,'Saved','eyes_far.txt'),'w').write('\n'.join(o)); print('ok')
