"""Estranho (fim da demo) mais uncanny sem virar monstro: edita os MIs do MH_Stranger (fora do git, refazer com este
script depois de cada rebuild do MetaHuman). Rodar: py "<caminho>/stranger_uncanny.py" [off]
- pele: palida, dessaturada, um pouco cerosa (menos rugosa, mais brilho e espalhamento) -> boneco de cera
- olhos: iris grandes demais e desbotadas, pupila pequena, cornea vitrea
'off' volta aos valores do bake.
"""
import sys, unreal
MEL = unreal.MaterialEditingLibrary
B = '/Game/Library/Characters/Metahumans/Customers/MH_Stranger/'
SKIN = [B + 'Face/Materials/MI_Face_Skin_Baked_LOD3_VT', B + 'Face/Materials/MI_Face_Skin_Baked_LOD5to7_VT',
        B + 'Body/Materials/MI_Body_Baked_VT']
EYES = [B + 'Face/Materials/MI_EyeL_Baked', B + 'Face/Materials/MI_EyeR_Baked']
OFF = 'off' in sys.argv
SKIN_S = {'Basecolor Global Saturation Post-Bake': (0.0, -0.45), 'Basecolor Global Value Post-Bake': (1.0, 1.12),
          'Roughness Global Multiply Post-Bake': (1.0, 0.72), 'Specular Global Multiply Post-Bake': (1.0, 1.25),
          'Scatter Distance Global Multiply Post-Bake': (1.0, 1.5)}
SKIN_V = {'Basecolor Global Multiply Post-Bake': ((1, 1, 1), (0.93, 0.96, 0.90))}
EYE_S = {'Iris Scale': (1.0, 1.16), 'Iris Global Saturation': (1.7, 0.25), 'Iris Primary Color Value': (0.5, 0.78),
         'Iris Secondary Color Value': (0.4, 0.7), 'Pupil Dilation': (0.95, 0.5), 'Cornea Roughness': (0.075, 0.02)}
log = []
for p in SKIN:
    mi = unreal.load_asset(p)
    if not mi:
        log.append('missing ' + p); continue
    names = [str(n) for n in MEL.get_scalar_parameter_names(mi)]
    for k, (a, b) in SKIN_S.items():
        if k in names:
            MEL.set_material_instance_scalar_parameter_value(mi, k, a if OFF else b)
    for k, (a, b) in SKIN_V.items():
        c = a if OFF else b
        MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(c[0], c[1], c[2], 1))
    MEL.update_material_instance(mi); unreal.EditorAssetLibrary.save_asset(p, False); log.append('skin ' + p)
for p in EYES:
    mi = unreal.load_asset(p)
    for k, (a, b) in EYE_S.items():
        MEL.set_material_instance_scalar_parameter_value(mi, k, a if OFF else b)
    MEL.update_material_instance(mi); unreal.EditorAssetLibrary.save_asset(p, False); log.append('eye ' + p)
open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\stranger_uncanny.log', 'w').write('\n'.join(log))
