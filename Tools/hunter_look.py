"""Cacadora: visual (refazer depois de cada rebuild do MH_Hunter, que fica fora do git).
- pele: palida fria, cinza-azulada, umida (nao e papel; ela e da rua, da nevoa)
- olhos: M_HunterEyeGlow (iris vermelha emissiva) nos slots dos olhos do rosto
- corpo: ABP_LongMonster_PostProcess (bracos, dedos e pescoco compridos)
- cabelo: tenta ligar a simulacao do groom
Rodar pelo vigia. Log em Saved/hunter_look.log."""
import traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_look.log'
out = []
def log(s): out.append(str(s))
MEL = unreal.MaterialEditingLibrary
EAL = unreal.EditorAssetLibrary
B = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/'
try:
    # --- pele
    SKIN = [B + 'Face/Materials/MI_Face_Skin_Baked_LOD3_VT', B + 'Face/Materials/MI_Face_Skin_Baked_LOD5to7_VT', B + 'Body/Materials/MI_Body_Baked_VT']
    S = {'Basecolor Global Saturation Post-Bake': -0.7, 'Basecolor Global Value Post-Bake': 0.78,
         'Roughness Global Multiply Post-Bake': 0.55, 'Specular Global Multiply Post-Bake': 1.3,
         'Scatter Distance Global Multiply Post-Bake': 0.6}
    for p in SKIN:
        mi = unreal.load_asset(p)
        names = [str(n) for n in MEL.get_scalar_parameter_names(mi)]
        for k, v in S.items():
            if k in names: MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        MEL.set_material_instance_vector_parameter_value(mi, 'Basecolor Global Multiply Post-Bake', unreal.LinearColor(0.74, 0.79, 0.84, 1))
        MEL.update_material_instance(mi); EAL.save_asset(p, False); log('skin ' + p)
    # --- material dos olhos
    MP = '/Game/Library/Materials/M_HunterEyeGlow'
    if not EAL.does_asset_exist(MP):
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_HunterEyeGlow', '/Game/Library/Materials', unreal.Material, unreal.MaterialFactoryNew())
        uv = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
        c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, -900, 120)
        c.set_editor_property('r', 0.5); c.set_editor_property('g', 0.5)
        cpar = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -900, 220)
        cpar.set_editor_property('parameter_name', 'Center'); cpar.set_editor_property('default_value', unreal.LinearColor(0.5, 0.5, 0, 0))
        msk = MEL.create_material_expression(m, unreal.MaterialExpressionComponentMask, -700, 220)
        msk.set_editor_property('r', True); msk.set_editor_property('g', True)
        MEL.connect_material_expressions(cpar, '', msk, '')
        dist = MEL.create_material_expression(m, unreal.MaterialExpressionDistance, -600, 0)
        MEL.connect_material_expressions(uv, '', dist, 'A'); MEL.connect_material_expressions(msk, '', dist, 'B')
        rad = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 150)
        rad.set_editor_property('parameter_name', 'Radius'); rad.set_editor_property('default_value', 0.12)
        div = MEL.create_material_expression(m, unreal.MaterialExpressionDivide, -450, 0)
        MEL.connect_material_expressions(dist, '', div, 'A'); MEL.connect_material_expressions(rad, '', div, 'B')
        om = MEL.create_material_expression(m, unreal.MaterialExpressionOneMinus, -330, 0)
        MEL.connect_material_expressions(div, '', om, '')
        sat = MEL.create_material_expression(m, unreal.MaterialExpressionSaturate, -230, 0)
        MEL.connect_material_expressions(om, '', sat, '')
        pw = MEL.create_material_expression(m, unreal.MaterialExpressionPower, -130, 0)
        pex = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -230, 80); pex.set_editor_property('r', 0.6)
        MEL.connect_material_expressions(sat, '', pw, 'Base'); MEL.connect_material_expressions(pex, '', pw, 'Exp')
        col = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -130, 200)
        col.set_editor_property('parameter_name', 'GlowColor'); col.set_editor_property('default_value', unreal.LinearColor(1.0, 0.03, 0.01, 1))
        inten = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -130, 320)
        inten.set_editor_property('parameter_name', 'Intensity'); inten.set_editor_property('default_value', 40.0)
        m1 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, 50, 100)
        MEL.connect_material_expressions(col, '', m1, 'A'); MEL.connect_material_expressions(inten, '', m1, 'B')
        m2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, 200, 0)
        MEL.connect_material_expressions(pw, '', m2, 'A'); MEL.connect_material_expressions(m1, '', m2, 'B')
        MEL.connect_material_property(m2, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        bc = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, 200, -150)
        bc.set_editor_property('constant', unreal.LinearColor(0.06, 0.03, 0.03, 1))
        MEL.connect_material_property(bc, '', unreal.MaterialProperty.MP_BASE_COLOR)
        rg = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, 200, -60); rg.set_editor_property('r', 0.15)
        MEL.connect_material_property(rg, '', unreal.MaterialProperty.MP_ROUGHNESS)
        m.set_editor_property('used_with_skeletal_mesh', True)
        MEL.recompile_material(m); EAL.save_asset(MP, False); log('eye material created')
    # --- olhos no asset do rosto (o override na instancia some em jogo)
    fm = unreal.load_asset(B + 'Face/SKM_MHC_Hunter_FaceMesh')
    eye = unreal.load_asset(MP)
    mats = fm.get_editor_property('materials')
    for sm in mats:
        if str(sm.get_editor_property('material_slot_name')) in ('eyeLeft_shader_shader', 'eyeRight_shader_shader'):
            sm.set_editor_property('material_interface', eye)
    fm.set_editor_property('materials', mats)
    EAL.save_asset(fm.get_path_name().split('.')[0], False); log('face eyes set')
    # o MetaHuman reaplica os MIs dos olhos em jogo: troca o pai deles para o material vermelho
    for n in ('MI_EyeL_Baked', 'MI_EyeR_Baked'):
        mi = unreal.load_asset(B + 'Face/Materials/' + n)
        MEL.set_material_instance_parent(mi, eye)
        MEL.update_material_instance(mi); EAL.save_asset(B + 'Face/Materials/' + n, False); log('eye parent ' + n)
    # --- cabelo preto
    for n in ('MI_WI_Hair_L_Straight_Hair', 'MI_WI_Hair_L_Straight_Hair_Cards', 'MI_WI_Hair_L_Straight_Hair_Helmet'):
        mi = unreal.load_asset(B + 'Grooms/' + n)
        for k, v in (('hairMelanin', 1.0), ('hairRedness', 0.03), ('MelaninVariationFine', 0.2), ('MelaninVariationRough', 0.15), ('Roughness', 0.75)):
            MEL.set_material_instance_scalar_parameter_value(mi, k, v)
        MEL.update_material_instance(mi); EAL.save_asset(B + 'Grooms/' + n, False); log('hair ' + n)
    # --- corpo comprido
    bm = unreal.load_asset(B + 'Body/SKM_MHC_Hunter_BodyMesh')
    lp = unreal.load_class(None, '/Game/Library/Characters/Metahumans/ABP_HunterPostProcess.ABP_HunterPostProcess_C')   # copy of Variants/ABP_LongMonster_PostProcess + pose (hunter_pp_dup.py)
    bm.set_editor_property('post_process_anim_blueprint', lp)
    EAL.save_asset(bm.get_path_name().split('.')[0], False); log('long pp ' + str(lp))
    # --- fisica do cabelo
    try:
        g = unreal.load_asset(B + 'Grooms/Hair_L_Straight')
        ph = g.get_editor_property('hair_groups_physics')
        log('phys fields ' + str([p for p in dir(ph[0]) if not p.startswith('_')]))
        for i in range(len(ph)):
            st = ph[i].get_editor_property('solver_settings')
            log('solver ' + str([p for p in dir(st) if not p.startswith('_')]))
            st.set_editor_property('enable_simulation', True)
            ph[i].set_editor_property('solver_settings', st)
        g.set_editor_property('hair_groups_physics', ph)
        EAL.save_asset(g.get_path_name().split('.')[0], False); log('groom sim on')
    except Exception:
        log('groom ERR ' + traceback.format_exc())
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
