"""Placa "FOR LEASE" de papel para a loja vazia (2026-11-30). Gera o PNG (PIL, fonte do Windows), importa como textura
e cria M_Town_PaperSign (textura -> cor, aspero) + MI_Town_LeaseSign. Rodar no editor (vigia). Idempotente.
"""
import os
OUT = r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownPlans/T_Town_LeaseSign.png'
try:   # o Python do editor nao tem PIL: gere o PNG antes com o Python do sistema (python Tools/make_lease_sign.py)
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import random
    W, H = 700, 500
    # rodada 8 (critico): papel amarelado, ~30 % mais escuro, tinta desbotada, mancha de agua e canto dobrado
    img = Image.new('RGB', (W, H), (122, 106, 74))
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for _ in range(4000):                       # papel velho: manchas e poeira
        x, y = rnd.randrange(W), rnd.randrange(H); c = rnd.randrange(70, 115)
        d.point((x, y), fill=(c, c - 12, c - 40))
    RED = (88, 34, 26)
    d.rectangle((18, 18, W - 18, H - 18), outline=RED, width=10)
    f1 = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 128)
    f2 = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 44)
    for txt, f, y, col in (('FOR', f1, 60, RED), ('LEASE', f1, 185, RED), ('CALL  555-0147', f2, 370, (46, 40, 30))):
        w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=col)
    st = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(st)   # mancha de agua escorrida do alto
    sd.ellipse((60, -120, 330, 210), fill=90); sd.rectangle((150, 0, 230, 330), fill=55)
    st = st.filter(ImageFilter.GaussianBlur(28))
    img = Image.composite(Image.new('RGB', (W, H), (98, 80, 50)), img, st)
    d = ImageDraw.Draw(img)
    k = 120                                     # canto inferior direito dobrado para a frente: verso do papel + sombra
    d.polygon([(W, H - k), (W - k, H), (W, H)], fill=(14, 13, 12))          # o que ficou atras (loja escura)
    d.polygon([(W - k, H - k), (W, H - k), (W - k, H)], fill=(132, 118, 86))  # verso do papel
    d.line([(W, H - k), (W - k, H)], fill=(70, 60, 40), width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.8))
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
