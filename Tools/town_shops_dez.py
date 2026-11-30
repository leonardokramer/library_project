"""Rodada 8 das lojas (2026-11-30): a "lista do 10" do critico (docs/town/PLANO_LOJAS.md, "Rodadas 6 e 7").
Rodar DEPOIS do town_shops.py (ele recria os SH_*). Idempotente: atores novos DZ_*; atores existentes mudados guardam o
estado original nas tags 'dz0' / 'dzT:' / 'dzM:' / 'dzm:<i>:' / 'dzhide' e sao restaurados no comeco. REVERT = True desfaz.
1. diner: o fio de luz do poste pega a mesa e as banquetas da janela + brilho frio no chao (sem luz dentro da loja)
2. loja vazia: a luz entra mirando o balcao (aresta visivel); a placa nova sai do Tools/make_lease_sign.py
3. vitrine do diner: os cartazes "lost chicken" atras do neon saem; o toldo rasgado em tiras vira o inteiro vermelho
4. janela estranha: a janela inteira (as duas metades 0094/0095), mais forte
5. quebra embaixo: persiana da porta do diner meio levantada; no King Wash uma placa torta e um escorrido na fachada
6. fundo da rua: o poste PR_StreetLight_36 (Y 2500, ao fundo da vista norte) pisca por funcao de luz
"""
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
REVERT = globals().get('REVERT', False)
T = '/Game/Library/Materials/Town/'
REBUILD_LF = globals().get('REBUILD_LF', False)
CHAIR_YAW = globals().get('CHAIR_YAW', 180.0)


def V(v):
    return [v.x, v.y, v.z]


def keep(a):
    """guarda transform, malha e materiais do ator uma vez (tags), para o restauro"""
    tg = [str(t) for t in a.tags]
    if 'dz0' in tg:
        return
    tr = {'l': V(a.get_actor_location()), 'r': [a.get_actor_rotation().pitch, a.get_actor_rotation().yaw, a.get_actor_rotation().roll],
          's': V(a.get_actor_scale3d())}
    new = ['dz0', 'dzT:' + json.dumps(tr)]
    if isinstance(a, unreal.StaticMeshActor):
        c = a.static_mesh_component
        new.append('dzM:' + c.static_mesh.get_path_name())
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            new.append('dzm:%d:%s' % (i, m.get_path_name() if m else ''))
    a.tags = list(a.tags) + [unreal.Name(t) for t in new]


# ------------------------------------------------------------------ limpeza / restauro
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('DZ_'):
        eas.destroy_actor(a); continue
    if a.get_actor_label().startswith('PR_StreetLight_') and isinstance(a, unreal.SpotLight):
        a.spot_light_component.set_editor_property('light_function_material', None)
    tg = [str(t) for t in a.tags]
    if 'dzhide' in tg:
        a.set_actor_hidden_in_game(False); a.set_is_temporarily_hidden_in_editor(False)
    if 'dz0' in tg:
        for t in tg:
            if t.startswith('dzM:') and isinstance(a, unreal.StaticMeshActor):
                a.static_mesh_component.set_static_mesh(unreal.load_asset(t[4:]))
        for t in tg:
            if t.startswith('dzm:') and isinstance(a, unreal.StaticMeshActor):
                _, i, p = t.split(':', 2)
                a.static_mesh_component.set_material(int(i), unreal.load_asset(p) if p else None)
            if t.startswith('dzT:'):
                d = json.loads(t[4:])
                a.set_actor_scale3d(unreal.Vector(*d['s']))
                a.set_actor_rotation(unreal.Rotator(pitch=d['r'][0], yaw=d['r'][1], roll=d['r'][2]), False)
                a.set_actor_location(unreal.Vector(*d['l']), False, False)
    if 'dzhide' in tg or 'dz0' in tg:
        a.tags = [unreal.Name(t) for t in tg if not (t in ('dzhide', 'dz0') or t.startswith(('dzT:', 'dzM:', 'dzm:')))]

if REVERT:
    print('rodada 8 desfeita')
    raise SystemExit
byl = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
done = []


def spot(label, loc, rot, cd, inner, outer, col, radius=1000.0):
    sl = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*loc), rot)
    c = sl.spot_light_component
    c.set_editor_property('intensity', cd); c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('inner_cone_angle', inner); c.set_editor_property('outer_cone_angle', outer)
    c.set_editor_property('light_color', unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
    c.set_editor_property('cast_shadows', False); c.set_editor_property('affect_translucent_lighting', False)
    sl.set_actor_label(label); sl.set_folder_path('Town/Shops')
    return sl


def aim(src, dst):
    return unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*src), unreal.Vector(*dst))


# 1-2. (2026-11-30, depois do teste do usuario: os feixes tortos dos postes para dentro das lojas SAIRAM; a luz de
#    dentro agora vem de luminarias da propria loja, fracas e falhando, secao 14) Historico: luz da rua dentro das lojas saindo da cabeca de um poste de verdade (regra do usuario: luz so com fonte
#    visivel). O spot extra nasce dentro da luminaria do poste e mira o interior; usa o canal de luz 1, e so o interior da
#    loja recebe o canal 1 (assim nao acende toldo, fachada nem calcada no caminho). As RectLight "Spill" de dentro da loja
#    (sem fonte) saem.
CH1 = unreal.LightingChannels(); CH1.set_editor_property('channel0', False); CH1.set_editor_property('channel1', True)
CH01 = unreal.LightingChannels(); CH01.set_editor_property('channel0', True); CH01.set_editor_property('channel1', True)
for l in ('SH_DinerSpill_1', 'SH_VaziaSpill_1', 'SH_DinerShaft_1', 'SH_VaziaShaft_1'):
    if l in byl:
        eas.destroy_actor(byl.pop(l))


def head(pole):
    q = byl[pole].get_actor_location()
    return (q.x + 25, q.y, q.z - 15)      # dentro da cabeca da luminaria, virada para a calcada leste


CH0 = unreal.LightingChannels(); CH0.set_editor_property('channel0', True); CH0.set_editor_property('channel1', False)


def ch1(prefixes, skip=()):
    n = 0
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        if l.startswith(prefixes) and isinstance(a, unreal.StaticMeshActor):
            a.static_mesh_component.set_editor_property('lighting_channels', CH0 if l.startswith(skip) else CH01)
            n += 0 if l.startswith(skip) else 1
    return n


def street_spot(label, pole, target, cd, inner, outer, col):
    src = head(pole)
    sl = spot(label, src, aim(src, target), cd, inner, outer, col, 1400.0)
    sl.spot_light_component.set_editor_property('lighting_channels', CH1)
    return sl


# diner: do poste PR_StreetLight_25 (X 1963, Y -1650) ate a mesa da janela (Y -1344) e um frio largo no piso
pass  # (removido) street_spot('DZ_DinerStreet', 'PR_StreetLight_25', (2676, -1344, 70), 14000.0, 8.0, 22.0, (226, 214, 196))
pass  # (removido) street_spot('DZ_DinerBack', 'PR_StreetLight_25', (2950, -1150, 10), 4000.0, 10.0, 22.0, (205, 205, 215))
pass  # (removido) street_spot('DZ_DinerFloorCold', 'PR_StreetLight_25', (2620, -1250, 0), 5000.0, 12.0, 30.0, (190, 200, 225))
nd = ch1(('SH_Diner',), ('SH_DinerNeon', 'SH_DinerHeader'))   # a faixa de cima da porta estourava (rodada 10)
done.append('diner %d' % nd)

# loja vazia: o balcao-guiche (SM_Desk_Window, tela de arame com cara de falsa) sai; caixas de mudanca no lugar dele,
# no vidro entre os montantes de Y -336 e -500, e a luz do poste PR_StreetLight_30 (Y -250) pega a aresta delas
desk = byl.get('SH_VaziaProp_4')
if desk:
    desk.tags = list(desk.tags) + [unreal.Name('dzhide')]
    desk.set_actor_hidden_in_game(True); desk.set_is_temporarily_hidden_in_editor(True)
bx = unreal.load_asset('/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN/SM_Cardboard_Boxes_NN_04c')
if bx:
    b = eas.spawn_actor_from_object(bx, unreal.Vector(2660, -420, 10), unreal.Rotator(0, 0, 197))
    o, e = b.get_actor_bounds(False); q = b.get_actor_location()
    b.set_actor_location(unreal.Vector(q.x + (2660 - o.x), q.y + (-420 - o.y), q.z + (1 - (o.z - e.z))), False, False)
    b.set_actor_label('DZ_VaziaBoxes'); b.set_folder_path('Town/Shops')
    pass  # (removido) street_spot('DZ_VaziaStreet', 'PR_StreetLight_30', (2660, -420, (o.z + e.z) if False else 90), 3500.0, 6.0, 15.0, (226, 214, 196))
nv = ch1(('SH_Vazia', 'DZ_VaziaBoxes'), ('SH_VaziaLease', 'SH_VaziaSide', 'SH_VaziaBack', 'SH_VaziaCeil'))   # paredes fora: o feixe passava das caixas e estourava a parede -Y   # a placa fica so no canal 0 (critico: clara demais)
done.append('vazia %d' % nv)

# 3. vitrine do diner: cartazes "lost chicken" atras do neon (manchas brancas) fora; toldo em tiras -> inteiro vermelho
for l in ('DB_E2_Building_05_B_0201', 'DB_E2_Building_05_B_0202'):
    a = byl.get(l)
    if a:
        a.tags = list(a.tags) + [unreal.Name('dzhide')]
        a.set_actor_hidden_in_game(True); a.set_is_temporarily_hidden_in_editor(True)
aw = byl.get('DB_E2_Building_05_B_0196')
if aw:
    keep(aw)
    c = aw.static_mesh_component
    o0, e0 = aw.get_actor_bounds(False)
    c.set_static_mesh(unreal.load_asset('/Game/ModularBuildingSet/Meshes/Building_Deco/deco_store_awning_intact_4x1'))
    red = unreal.load_asset('/Game/ModularBuildingSet/materials/Cloth/cloth_intact_clr_pckr_red')
    for i, sn in enumerate(c.get_material_slot_names()):
        if 'cloth' in str(sn).lower() or 'awning' in str(sn).lower():
            c.set_material(i, red)
    o1, e1 = aw.get_actor_bounds(False)          # topo e face da parede iguais aos do toldo antigo
    q = aw.get_actor_location()
    aw.set_actor_location(unreal.Vector(q.x + ((o0.x + e0.x) - (o1.x + e1.x)), q.y, q.z + ((o0.z + e0.z) - (o1.z + e1.z))), False, False)
    done.append('toldo')

# 4. janela estranha: as duas metades da janela do 3o andar (0094 e 0095), laranja mais forte
om = unreal.load_asset(T + 'MI_MS_WinLit_Odd')
MEL.set_material_instance_scalar_parameter_value(om, 'Intensity', 1.6)
MEL.set_material_instance_vector_parameter_value(om, 'Color', unreal.LinearColor(1.0, 0.42, 0.18, 1))   # mais vermelha que as quentes
MEL.update_material_instance(om); EAL.save_asset(T + 'MI_MS_WinLit_Odd', False)
for l in ('DB_E2_Building_05_B_0094', 'DB_E2_Building_05_B_0095'):
    a = byl.get(l)
    if a:
        keep(a)
        c = a.static_mesh_component
        for i in range(c.get_num_materials()):
            m = c.get_material(i)
            if m and (m.get_name().startswith('MI_MS_WinLit') or m.get_name() == 'M_Town_WindowDark'):
                c.set_material(i, om)
done.append('janela')

# 5. persiana da porta do diner meio levantada (topo fixo), placa torta e escorrido no King Wash
sh = byl.get('DB_E2_Building_05_B_0197')
if sh:
    keep(sh)
    o0, e0 = sh.get_actor_bounds(False)
    sc = sh.get_actor_scale3d()
    sh.set_actor_scale3d(unreal.Vector(sc.x, sc.y, sc.z * 0.42))
    o1, e1 = sh.get_actor_bounds(False); q = sh.get_actor_location()
    sh.set_actor_location(unreal.Vector(q.x, q.y, q.z + ((o0.z + e0.z) - (o1.z + e1.z))), False, False)
    done.append('persiana')
for a in eas.get_all_level_actors():
    # o letreiro KING WASH caido de um lado (gira em torno do centro; a fachada olha para -X, o giro e no roll)
    tilt = {'SM_Sign_Set_NN_99c2': 9.0, 'SM_King_Wash_Sign_NN_01a': -3.0}.get(a.get_actor_label())
    if tilt and a.get_outermost().get_name().endswith('L_Town_StripMall'):
        keep(a)
        o0, _ = a.get_actor_bounds(False)
        r = a.get_actor_rotation()
        a.set_actor_rotation(unreal.Rotator(pitch=r.pitch, yaw=r.yaw, roll=r.roll + tilt), False)
        o1, _ = a.get_actor_bounds(False); q = a.get_actor_location()
        a.set_actor_location(unreal.Vector(q.x + o0.x - o1.x, q.y + o0.y - o1.y, q.z + o0.z - o1.z), False, False)
        done.append('placa_torta')
    # rua lateral (Elm, asfalto Y 3300-4100): um poste e um arbusto do StripMall ficaram no meio da rua -> para a
    # beira norte (o usuario: "poste e arbusto no meio do caminho nao faz sentido")
    mv = {'SM_Electric_Poles_Set_01a': 4215.0, 'SM_Scraggly_Bush_07a5': 4300.0}.get(a.get_actor_label())
    if mv and a.get_outermost().get_name().endswith('L_Town_StripMall'):
        o, e = a.get_actor_bounds(False)
        if 3300 < o.y < 4100 and 2400 < o.x < 4000:
            keep(a)
            q = a.get_actor_location()
            a.set_actor_location(unreal.Vector(q.x, q.y + (mv - o.y), q.z), False, False)
            done.append('tirado_da_rua ' + a.get_actor_label())
ar = unreal.AssetRegistryHelpers.get_asset_registry()
lk =[str(d.package_name) for d in ar.get_assets_by_path('/Game/DECALS', recursive=True) if str(d.asset_name) == 'MI_DECAL_Leak_07a']
if lk:
    d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(4078, 2440, 330), unreal.Rotator(0, 0, 0))
    d.decal.set_decal_material(unreal.load_asset(lk[0])); d.decal.set_editor_property('decal_size', unreal.Vector(30, 70, 150))
    d.set_actor_label('DZ_KingWashLeak'); d.set_folder_path('Town/Shops')
    done.append('escorrido')

# 7. rodada 9 (critico da rodada 8): a lixeira verde de reciclagem lia como "arbusto solto" da porta e o banco claro
#    estourava na vista do diner: saem. No lugar, o "algo errado" que aparece numa foto parada: uma cadeira do diner
#    sozinha na calcada da frente, virada para a porta da livraria (Y 207).
# o "arbusto verde" da vista da porta era a lixeira tombada SH_BinDown_1 (verde-oliva, X 2283 Y 398), deitada na calcada
# em frente a loja vazia: sai (SH_* sao recriados pelo town_shops)
for l in ('SH_BinDown_1',):
    if l in byl:
        eas.destroy_actor(byl.pop(l))
for l in ('CF_Bench_1',):
    a = byl.get(l)
    if a:
        a.tags = list(a.tags) + [unreal.Name('dzhide')]
        a.set_actor_hidden_in_game(True); a.set_is_temporarily_hidden_in_editor(True)
ch = None   # 2026-11-30: a cadeira sozinha na calcada foi reprovada pelo usuario ("cadeira aleatoria na rua")
if ch:
    c = eas.spawn_actor_from_object(ch, unreal.Vector(2300, 190, 10), unreal.Rotator(0, 0, CHAIR_YAW))
    o, e = c.get_actor_bounds(False); q = c.get_actor_location()
    c.set_actor_location(unreal.Vector(q.x + (2300 - o.x), q.y + (190 - o.y), q.z + (10 - (o.z - e.z))), False, False)
    c.set_actor_label('DZ_ChairWatching'); c.set_folder_path('Town/Shops')
    done.append('cadeira')
# 8. King Wash: o chao do estacionamento sumia em preto. Luminaria de parede engradada (a mesma da porta da igreja) na
#    fachada, ao lado da porta da lavanderia, com a luz fria e fraca dela (fonte visivel)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(3700, 2380, 270), unreal.Vector(4400, 2380, 270),
                                             unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
if hit:
    hx = hit.to_tuple()[4].x
    lm = eas.spawn_actor_from_object(unreal.load_asset('/Game/LIGHTING/VOL5_Exterior/Meshes/NN/SM_Light_Set_NN_21d'),
                                     unreal.Vector(hx, 2380, 270), unreal.Rotator(0, 0, 180))
    lm.set_actor_label('DZ_KingWashLamp'); lm.set_folder_path('Town/Shops')
    pl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(hx - 22, 2380, 262))
    pc = pl.point_light_component
    pc.set_editor_property('intensity', 9.0); pc.set_editor_property('attenuation_radius', 1000.0)
    pc.set_editor_property('light_color', unreal.Color(r=235, g=214, b=176, a=255)); pc.set_editor_property('cast_shadows', False)
    pc.set_editor_property('affect_translucent_lighting', False)
    pl.set_actor_label('DZ_KingWashLampLight'); pl.set_folder_path('Town/Shops')
    done.append('kingwash_lamp x%d' % hx)

# 10. rodada 10 (critico da rodada 9)
# a) poste de madeira da esquina da Elm (TR_SpanPoleE) apoiado em cima da calcada, com a ponta redonda aparecendo: afunda 20 cm
a = byl.get('TR_SpanPoleE')
if a:
    keep(a)
    q = a.get_actor_location(); a.set_actor_location(unreal.Vector(q.x, q.y, q.z - 20), False, False)
    done.append('poste_afundado')
# b) "glitter" no asfalto da vista sul: o monte de folhas/lixo NP_Lit_30 no asfalto junto ao meio-fio oeste
a = byl.get('NP_Lit_30')
if a:
    a.tags = list(a.tags) + [unreal.Name('dzhide')]
    a.set_actor_hidden_in_game(True); a.set_is_temporarily_hidden_in_editor(True)
    done.append('sem_glitter')
# c) parede lateral da loja vazia "cartolina": mais escura e com manchas de umidade escorrendo (decalques)
wm = unreal.load_asset(T + 'MI_Town_ShopEmptyWall')
MEL.set_material_instance_vector_parameter_value(wm, 'Color', unreal.LinearColor(0.17, 0.164, 0.153, 1))
MEL.update_material_instance(wm); EAL.save_asset(T + 'MI_Town_ShopEmptyWall', False)
ar0 = unreal.AssetRegistryHelpers.get_asset_registry()
leak = [str(d.package_name) for d in ar0.get_assets_by_path('/Game/DECALS', recursive=True) if str(d.asset_name) in ('MI_DECAL_Leak_07a', 'MI_DECAL_Dirt_06a')]
side = byl.get('SH_VaziaSide_1')
kit = byl.get('DB_E2_Building_05_B_0038')   # vitrine lateral do kit (Y 21-141): a face de dentro dela, clara, era a "cartolina"
if side and kit:
    ko, ke = kit.get_actor_bounds(False); so, se = side.get_actor_bounds(False); q = side.get_actor_location()
    side.set_actor_location(unreal.Vector(q.x, q.y + ((ko.y - ke.y - 1) - (so.y + se.y)), q.z), False, False)
side2 = byl.get('SH_VaziaSide_2')   # a parede clara que o critico via e a -Y (Y -485), nao a +Y
if side2 and leak:
    o, e = side2.get_actor_bounds(False)
    for k, (x, z, sz, mi) in enumerate(((2600, 250, 230, 0), (2800, 210, 280, -1), (2950, 290, 200, 0))):
        d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(x, o.y + e.y, z), unreal.Rotator(0, 0, 90))
        d.decal.set_decal_material(unreal.load_asset(leak[mi])); d.decal.set_editor_property('decal_size', unreal.Vector(20, sz * 0.6, sz))
        d.set_actor_label('DZ_VaziaDamp_%d' % (k + 1)); d.set_folder_path('Town/Shops')
    done.append('umidade')
# d) cadeira: mais perto da luz do poste PR_StreetLight_30 (Y -250) e torta (~15 graus), como arrastada ate ali
c = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'DZ_ChairWatching':
        c = a
if c:
    c.set_actor_rotation(unreal.Rotator(pitch=0, yaw=CHAIR_YAW + 17, roll=0), False)
    o, e = c.get_actor_bounds(False); q = c.get_actor_location()
    c.set_actor_location(unreal.Vector(q.x + (2290 - o.x), q.y + (-60 - o.y), q.z), False, False)
    done.append('cadeira_movida')
# e) diner: o terreo central (porta, Y -795) ficava preto. Luz do poste PR_StreetLight_30 entrando pela porta de vidro
pass  # (removido) street_spot('DZ_DinerDoorStreet', 'PR_StreetLight_30', (2760, -960, 10), 4500.0, 12.0, 28.0, (220, 212, 200))
done.append('porta_diner')

# 11. rodada 11: teto/faixa escura das lojas mais escuros (o recorte claro no alto da loja vazia parecia placa solta);
#     a bicicleta 40 cm para fora de tras do poste (vista 11)
cm = unreal.load_asset(T + 'MI_Town_ShopCeilingDark')
MEL.set_material_instance_vector_parameter_value(cm, 'Color', unreal.LinearColor(0.045, 0.043, 0.04, 1))
MEL.update_material_instance(cm); EAL.save_asset(T + 'MI_Town_ShopCeilingDark', False)
bk = byl.get('SH_Old_1')
if bk:
    keep(bk)
    q = bk.get_actor_location(); bk.set_actor_location(unreal.Vector(q.x - 32, q.y - 38, q.z), False, False)
    done.append('bike')

# 12. a laje de teto do demo do diner (SH_DinerDemo_115, Y -2103 a -327) entrava na loja vazia por baixo do teto
#     dela e lia como "placa clara solta" (rodada 11): termina em Y -500
slab = byl.get('SH_DinerDemo_115')
if slab:
    o, e = slab.get_actor_bounds(False)
    ymin, ymax = o.y - e.y, -500.0
    if o.y + e.y > ymax + 1:
        k = (ymax - ymin) / (2 * e.y); sc = slab.get_actor_scale3d()
        for cand in (unreal.Vector(sc.x * k, sc.y, sc.z), unreal.Vector(sc.x, sc.y * k, sc.z)):
            slab.set_actor_scale3d(cand)
            o2, e2 = slab.get_actor_bounds(False)
            if abs(e2.y - e.y * k) < 2:
                break
            slab.set_actor_scale3d(sc)
        o2, e2 = slab.get_actor_bounds(False); q = slab.get_actor_location()
        slab.set_actor_location(unreal.Vector(q.x, q.y + ((ymin + ymax) / 2 - o2.y), q.z), False, False)
        done.append('laje_cortada')

# 13. rodada 13: o entulho SH_VaziaDebris_3 (Y -847) e a caixa SH_VaziaProp_2 (Y -695) sao da loja vazia mas o
#     town_shops os pos fora dela (v0 + 900 passa da parede de Y -495), dentro do diner: viravam "manchas amarelas"
for l in ('SH_VaziaDebris_3', 'SH_VaziaProp_2'):
    if l in byl:
        eas.destroy_actor(byl.pop(l))
reg = unreal.AssetRegistryHelpers.get_asset_registry()
def first(name, root='/Game/MERIDIAN'):
    r = [str(d.package_name) for d in reg.get_assets_by_path(root, recursive=True) if str(d.asset_name) == name]
    return r[0] if r else None
np_ = first('SM_Newspapers_NN_01a')
if np_:   # jornal largado no meio da Elm, perto da faixa amarela (o "algo errado" pequeno da esquina)
    a = eas.spawn_actor_from_object(unreal.load_asset(np_), unreal.Vector(2120, 3650, 0), unreal.Rotator(0, 0, 63))
    a.set_actor_scale3d(unreal.Vector(2.4, 2.4, 2.4))
    wd = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    hg = unreal.SystemLibrary.line_trace_single(wd, unreal.Vector(2120, 3650, 300), unreal.Vector(2120, 3650, -300),
                                                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a], unreal.DrawDebugTrace.NONE, True)
    gz = hg.to_tuple()[4].z if hg else -10.0
    o, e = a.get_actor_bounds(False); q = a.get_actor_location()
    a.set_actor_location(unreal.Vector(q.x, q.y, q.z + (gz + 0.5 - (o.z - e.z))), False, False)
    a.set_actor_label('DZ_ElmNewspaper'); a.set_folder_path('Town/Shops')
    done.append('jornal_elm')
oil = first('MI_DECAL_Dirt_06a', '/Game/DECALS')
if oil:   # mancha de oleo no asfalto do estacionamento do King Wash
    d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(4040, 2385, 0), unreal.Rotator(roll=0, pitch=-90, yaw=21))
    d.decal.set_decal_material(unreal.load_asset(oil)); d.decal.set_editor_property('decal_size', unreal.Vector(40, 130, 110))
    d.set_actor_label('DZ_KingWashOil'); d.set_folder_path('Town/Shops')
    done.append('oleo')

# 6. poste piscando ao fundo: funcao de luz que corta a luz em degraus aleatorios (~9 por segundo, 25 % apagado)
def make_lf(name, rate, thresh, low):
    """funcao de luz: corta a luz em degraus aleatorios (rate por segundo; abaixo de thresh fica em low)"""
    path = T + name
    fresh = not EAL.does_asset_exist(path)
    if fresh or REBUILD_LF:
        if fresh:
            m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, T[:-1], unreal.Material, unreal.MaterialFactoryNew())
        else:      # refaz o grafo no mesmo asset (apagar um material em uso abre dialogo no editor)
            m = unreal.load_asset(path); MEL.delete_all_material_expressions(m)
        m.set_editor_property('material_domain', unreal.MaterialDomain.MD_LIGHT_FUNCTION)
        E = lambda cls, x, y: MEL.create_material_expression(m, cls, x, y)
        def K(v, x, y):
            k = E(unreal.MaterialExpressionConstant, x, y); k.set_editor_property('r', v); return k
        tm = E(unreal.MaterialExpressionTime, -1400, 0)
        m1 = E(unreal.MaterialExpressionMultiply, -1250, 0); MEL.connect_material_expressions(tm, '', m1, 'A'); MEL.connect_material_expressions(K(rate, -1400, 80), '', m1, 'B')
        fl = E(unreal.MaterialExpressionFloor, -1100, 0); MEL.connect_material_expressions(m1, '', fl, '')
        m2 = E(unreal.MaterialExpressionMultiply, -950, 0); MEL.connect_material_expressions(fl, '', m2, 'A'); MEL.connect_material_expressions(K(12.9898, -1100, 80), '', m2, 'B')
        sn = E(unreal.MaterialExpressionSine, -800, 0); MEL.connect_material_expressions(m2, '', sn, '')
        m3 = E(unreal.MaterialExpressionMultiply, -650, 0); MEL.connect_material_expressions(sn, '', m3, 'A'); MEL.connect_material_expressions(K(43758.5453, -800, 80), '', m3, 'B')
        fr = E(unreal.MaterialExpressionFrac, -500, 0); MEL.connect_material_expressions(m3, '', fr, '')
        # sem o no If (no 5.8 a entrada AGreaterThanB nao ligava pelo Python): low + (1 - low) * ceil(fr - thresh)
        sb = E(unreal.MaterialExpressionSubtract, -380, 0); MEL.connect_material_expressions(fr, '', sb, 'A'); MEL.connect_material_expressions(K(thresh, -500, 100), '', sb, 'B')
        ce = E(unreal.MaterialExpressionCeil, -260, 0); MEL.connect_material_expressions(sb, '', ce, '')
        mm = E(unreal.MaterialExpressionMultiply, -140, 0); MEL.connect_material_expressions(ce, '', mm, 'A'); MEL.connect_material_expressions(K(1.0 - low, -260, 100), '', mm, 'B')
        iff = E(unreal.MaterialExpressionAdd, -20, 0); MEL.connect_material_expressions(mm, '', iff, 'A'); MEL.connect_material_expressions(K(low, -140, 100), '', iff, 'B')
        MEL.connect_material_property(iff, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        MEL.recompile_material(m); EAL.save_asset(path, False)
    return unreal.load_asset(path)


LF = T + 'M_Town_LF_Flicker'
make_lf('M_Town_LF_Flicker', 9.0, 0.25, 0.06)
fm = unreal.load_asset(LF)
s = byl.get('PR_StreetLight_36')
if s:
    s.spot_light_component.set_editor_property('light_function_material', fm)
    done.append('poste_pisca')

# 14. luz dentro das lojas, SO de luminarias que estao la, fracas e falhando (pedido do usuario 2026-11-30; prepara as
#     lojas para o jogador entrar na versao cidade). Sem sombra; funcoes de luz diferentes para nao piscarem juntas.
LF2 = make_lf('M_Town_LF_Flicker2', 5.0, 0.45, 0.12)    # pendente do diner: falha devagar
LF3 = make_lf('M_Town_LF_Buzz', 14.0, 0.12, 0.35)       # fluorescente: quase sempre acesa, tremendo


def lamp(label, cls, loc, cd, radius, col, lf=None, length=0.0):
    l = eas.spawn_actor_from_class(cls, unreal.Vector(*loc))
    c = l.get_component_by_class(unreal.LocalLightComponent)
    c.set_editor_property('intensity', cd); c.set_editor_property('attenuation_radius', radius)
    c.set_editor_property('light_color', unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
    c.set_editor_property('cast_shadows', False); c.set_editor_property('affect_translucent_lighting', False)
    c.set_editor_property('volumetric_scattering_intensity', 0.0)    # sem feixe na nevoa
    if isinstance(c, unreal.PointLightComponent) and length:
        c.set_editor_property('source_length', length)
    if lf:
        c.set_editor_property('light_function_material', lf)
    l.set_actor_label(label); l.set_folder_path('Town/Shops/Lights')
    return l


# diner: dois pendentes da janela (SM_Light_01a, base em Z ~202). O da mesa de Y -1446 pisca; o de Y -1047 fica fraco
# e firme. A luz fica logo abaixo da cupula, que se acende por dentro.
pend = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('SH_DinerFixture') and isinstance(a, unreal.StaticMeshActor)
        and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'SM_Light_01a']
for yy, cd, lf in ((-1446, 14.0, LF2), (-1047, 6.0, None)):
    best = min(pend, key=lambda a: abs(a.get_actor_location().y - yy) + abs(a.get_actor_location().x - 2662)) if pend else None
    if best:
        o, e = best.get_actor_bounds(False)
        lamp('DZ_DinerPendant_%d' % (-yy), unreal.PointLight, (o.x, o.y, o.z - e.z + 6), cd, 520.0, (255, 196, 140), lf)
done.append('pendentes diner')
# loja vazia: uma calha fluorescente pendurada no meio do teto (a mesma da lavanderia), fria e tremendo
tube = unreal.load_asset('/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN/SM_Lights_Set_NN_10a')
if tube:
    f = eas.spawn_actor_from_object(tube, unreal.Vector(2760, -190, 394), unreal.Rotator(0, 0, 0))
    o, e = f.get_actor_bounds(False); q = f.get_actor_location()
    f.set_actor_location(unreal.Vector(q.x, q.y, q.z + (394 - (o.z + e.z))), False, False)
    f.set_actor_label('DZ_VaziaTube'); f.set_folder_path('Town/Shops/Lights')
    o, e = f.get_actor_bounds(False)
    lamp('DZ_VaziaTubeLight', unreal.PointLight, (o.x, o.y, o.z - e.z - 4), 16.0, 650.0, (205, 222, 240), LF3, 90.0)
    done.append('calha vazia')
# King Wash: o tubo do meio dos 3 da lavanderia acende fraco e falha
kt = byl.get('SH_LaundryTube_2')
if kt:
    o, e = kt.get_actor_bounds(False)
    lamp('DZ_KingWashTubeLight', unreal.PointLight, (o.x, o.y, o.z - e.z - 4), 14.0, 800.0, (200, 220, 245), LF2, 90.0)
    done.append('tubo king wash')
print('rodada 8', done)
