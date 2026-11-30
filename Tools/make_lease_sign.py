"""Placa "FOR LEASE" de papel para a loja vazia (2026-11-30). Gera o PNG (PIL, fonte do Windows), importa como textura
e cria M_Town_PaperSign (textura -> cor, aspero) + MI_Town_LeaseSign. Rodar no editor (vigia). Idempotente.
"""
import os
OUT = r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownPlans/T_Town_LeaseSign.png'
try:   # o Python do editor nao tem PIL: gere o PNG antes com o Python do sistema (python Tools/make_lease_sign.py)
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import random
    W, H = 700, 500
    img = Image.new('RGB', (W, H), (226, 218, 196))
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for _ in range(1800):                       # papel velho: manchas e poeira
        x, y = rnd.randrange(W), rnd.randrange(H); c = rnd.randrange(150, 215)
        d.point((x, y), fill=(c, c - 8, c - 25))
    d.rectangle((18, 18, W - 18, H - 18), outline=(150, 32, 28), width=10)
    f1 = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 128)
    f2 = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 44)
    for txt, f, y, col in (('FOR', f1, 60, (150, 32, 28)), ('LEASE', f1, 185, (150, 32, 28)), ('CALL  555-0147', f2, 370, (40, 36, 30))):
        w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=col)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(OUT)

except ImportError:
    pass
try:
    import unreal
except ImportError:
    raise SystemExit('PNG gerado: ' + OUT)
D = '/Game/Library/Textures/Town'
t = unreal.AssetImportTask()
t.set_editor_property('filename', OUT); t.set_editor_property('destination_path', D)
t.set_editor_property('destination_name', 'T_Town_LeaseSign'); t.set_editor_property('replace_existing', True)
t.set_editor_property('automated', True); t.set_editor_property('save', True)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tex = unreal.load_asset(D + '/T_Town_LeaseSign')
MEL = unreal.MaterialEditingLibrary; EAL = unreal.EditorAssetLibrary
MP = '/Game/Library/Materials/Town/M_Town_PaperSign'
if not EAL.does_asset_exist(MP):
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Town_PaperSign', '/Game/Library/Materials/Town', unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True)
    ts = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -400, 0)
    ts.set_editor_property('parameter_name', 'Tex'); ts.set_editor_property('texture', tex)
    MEL.connect_material_property(ts, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    r = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250); r.set_editor_property('r', 0.85)
    MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.recompile_material(m); EAL.save_asset(MP, False)
IP = '/Game/Library/Materials/Town/MI_Town_LeaseSign'
if not EAL.does_asset_exist(IP):
    mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_Town_LeaseSign', '/Game/Library/Materials/Town', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property('parent', unreal.load_asset(MP))
mi = unreal.load_asset(IP)
MEL.set_material_instance_texture_parameter_value(mi, 'Tex', tex); MEL.update_material_instance(mi)
print('placa', EAL.save_asset(IP, False))
