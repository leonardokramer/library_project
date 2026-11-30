"""Lojas da Main Street (docs/town/PLANO_LOJAS.md, aprovado pelo critico em 2026-11-30, v2).
Os predios do Modular Building Set sao ocos e as vitrines tinham fundo preto. Para cada loja: a vitrine vira a
variante de Store_fronts_interiors (vidro sem fundo, mesmos materiais), monta-se a sala atras e os moveis.
Rotulos SH_*; a malha original da vitrine fica na tag 'sf0:<caminho>'; atores do kit tirados (persiana da porta do
diner) ficam escondidos com a tag 'shhide'. Idempotente. REVERT = True desfaz tudo.
Rodar depois do demo_place/town_variety (eles recriam as vitrines).
Espaco local da loja (a partir da 1a vitrine): d = profundidade a partir do vidro (para dentro), v = lateral (+Y local
da vitrine). put_fit() encaixa a caixa da malha (ja girada) numa caixa alvo (d0..d1, v0..v1, z), sem chutar pivo.
"""
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
REVERT = globals().get('REVERT', False)
ONLY = globals().get('ONLY', None)
KI = '/Game/ModularBuildingSet/Meshes/Store_fronts_interiors/'
DT = '/Game/DoubleTriangle/Meshes/SM_'
CUBE = unreal.load_asset('/Engine/BasicShapes/Cube')

# ------------------------------------------------------------------ limpeza
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith('SH_'):
        eas.destroy_actor(a); continue
    tg = [str(t) for t in a.tags]
    if any(t.startswith('sf0:') for t in tg) and isinstance(a, unreal.StaticMeshActor):
        path = [t for t in tg if t.startswith('sf0:')][0][4:]
        c = a.static_mesh_component
        mats = {str(c.get_material_slot_names()[i]): c.get_material(i) for i in range(c.get_num_materials())}
        c.set_static_mesh(unreal.load_asset(path))
        for i, sn in enumerate(c.get_material_slot_names()):
            c.set_material(i, mats.get(str(sn)))
        a.tags = [unreal.Name(t) for t in tg if not t.startswith('sf0:')]
    if 'shhide' in tg:
        a.set_actor_hidden_in_game(False); a.set_is_temporarily_hidden_in_editor(False)
        a.static_mesh_component.set_visibility(True)
        a.tags = [unreal.Name(t) for t in tg if t != 'shhide']
if REVERT:
    print('lojas desfeitas')
else:
    byl = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    cnt = {}

    def lab(k):
        cnt[k] = cnt.get(k, 0) + 1
        return 'SH_%s_%d' % (k, cnt[k])

    class Shop:
        def __init__(self, name, fronts):
            self.name = name
            self.fr = [byl[l] for l in fronts if l in byl]
            ref = self.fr[0]
            self.P = ref.get_actor_location(); self.yaw = ref.get_actor_rotation().yaw
            th = math.radians(self.yaw)
            self.f = (math.cos(th), math.sin(th)); self.r = (-math.sin(th), math.cos(th))
            vs = []
            for a in self.fr:
                q = a.get_actor_location() - self.P
                vs.append(q.x * self.r[0] + q.y * self.r[1])
            self.v0, self.v1 = min(vs) - 300, max(vs) + 300

        def W(self, d, v, z=0.0):
            return unreal.Vector(self.P.x - self.f[0] * d + self.r[0] * v, self.P.y - self.f[1] * d + self.r[1] * v, self.P.z + z)

        def glass(self):
            for a in self.fr:
                c = a.static_mesh_component; old = c.static_mesh
                new = unreal.load_asset(KI + old.get_name())
                if not new:
                    continue
                mats = {str(c.get_material_slot_names()[i]): c.get_material(i) for i in range(c.get_num_materials())}
                a.tags = list(a.tags) + [unreal.Name('sf0:' + old.get_path_name().split('.')[0])]
                c.set_static_mesh(new)
                for i, sn in enumerate(c.get_material_slot_names()):
                    sn = str(sn)
                    c.set_material(i, mats[sn] if (sn in mats and sn != 'Glass') else None)

        def put_fit(self, mesh, kind, d0, d1, v0, v1, z, ly=0.0, scale=1.0, fit=True):
            """gira a malha ly graus (em relacao a vitrine) e encaixa a caixa dela no alvo; fit=False so centra."""
            m = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
            a = eas.spawn_actor_from_object(m, self.W((d0 + d1) / 2, (v0 + v1) / 2, z), unreal.Rotator(0, 0, self.yaw + ly))
            a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
            o, e = a.get_actor_bounds(False)
            # centro alvo no mundo e base em z
            t = self.W((d0 + d1) / 2, (v0 + v1) / 2, z)
            p = a.get_actor_location()
            a.set_actor_location(unreal.Vector(p.x + (t.x - o.x), p.y + (t.y - o.y), p.z + (t.z - (o.z - e.z))), False, False)
            a.set_actor_label(lab(self.name + kind)); a.set_folder_path('Town/Shops')
            return a

        def box(self, kind, d0, d1, v0, v1, z0, z1, mat):
            a = eas.spawn_actor_from_object(CUBE, self.W((d0 + d1) / 2, (v0 + v1) / 2, (z0 + z1) / 2), unreal.Rotator(0, 0, self.yaw))
            a.set_actor_scale3d(unreal.Vector((d1 - d0) / 100.0, (v1 - v0) / 100.0, (z1 - z0) / 100.0))
            o, e = a.get_actor_bounds(False); p = a.get_actor_location()
            a.set_actor_location(unreal.Vector(p.x, p.y, p.z - e.z + (z1 - z0) / 2.0), False, False)
            a.static_mesh_component.set_material(0, mat)
            a.set_actor_label(lab(self.name + kind)); a.set_folder_path('Town/Shops')
            return a

        def light(self, kind, d, v, z, cd, radius, col, length=0.0):
            l = eas.spawn_actor_from_class(unreal.PointLight, self.W(d, v, z))
            c = l.get_component_by_class(unreal.PointLightComponent)
            c.set_editor_property('intensity', cd); c.set_editor_property('attenuation_radius', radius)
            c.set_editor_property('light_color', unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
            c.set_editor_property('source_length', length); c.set_editor_property('cast_shadows', False)
            c.set_editor_property('affect_translucent_lighting', False)
            l.set_actor_label(lab(self.name + kind)); l.set_folder_path('Town/Shops')
            return l

    def paint(name, col):
        p = '/Game/Library/Materials/Town/' + name
        if not EAL.does_asset_exist(p):
            EAL.duplicate_asset('/Game/Library/Materials/Town/MI_Town_Trim', p)
        m = unreal.load_asset(p)
        MEL.set_material_instance_vector_parameter_value(m, 'Color', unreal.LinearColor(col[0], col[1], col[2], 1))
        MEL.update_material_instance(m); EAL.save_asset(p, False)
        return m

    # ============================================================== Rosie's Diner (E2, Y -1395 e porta Y -795), FECHADO
    # Copia a frente (15 m) do diner montado pelo artista no mapa de demonstracao do pacote (Double Triangle), girada 90
    # graus: a porta do demo (X 1390) cai exatamente na porta da vitrine (Y -795). Sem luz dentro (o usuario: loja acesa
    # chamaria atencao demais; so a luz da rua entra pelo vidro); as luminarias do pacote ficam so como malha.
    if ONLY in (None, 'Diner'):
        s = Shop('Diner', ['DB_E2_Building_05_B_0040', 'DB_E2_Building_05_B_0039'])
        # a vitrine quebrada vira inteira (diner fechado, nao abandonado)
        a40 = s.fr[0]
        if a40.static_mesh_component.static_mesh.get_name() == 'store_front_windows_broken_4x1_a':
            c = a40.static_mesh_component
            mats = {str(c.get_material_slot_names()[i]): c.get_material(i) for i in range(c.get_num_materials())}
            a40.tags = list(a40.tags) + [unreal.Name('sf0:' + c.static_mesh.get_path_name().split('.')[0])]
            c.set_static_mesh(unreal.load_asset(KI + 'store_front_windows_intact_4x1_a'))
            for i, sn in enumerate(c.get_material_slot_names()):
                sn = str(sn); c.set_material(i, mats[sn] if (sn in mats and sn != 'Glass') else None)
            s.fr = s.fr[1:]
        s.glass()
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        DEMO = '/Game/DoubleTriangle/Maps/Demonstration'
        OFF = unreal.Vector(0, 30000, 0)
        if DEMO not in [lv.get_outermost().get_name() for lv in unreal.EditorLevelUtils.get_levels(world)]:
            unreal.EditorLevelUtils.add_level_to_world_with_transform(world, DEMO, unreal.LevelStreamingAlwaysLoaded,
                                                                       unreal.Transform(location=OFF))
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
        XF = 2595.0                    # face de dentro da vitrine (vidro em X 2481, a variante tem 106 cm de fundo)
        ML = unreal.MathLibrary
        TMAP = ML.compose_transforms(ML.compose_transforms(unreal.Transform(location=unreal.Vector(-1090, -480, 0)),
                                                           unreal.Transform(rotation=unreal.Rotator(0, 0, 90))),
                                     unreal.Transform(location=unreal.Vector(XF, -1095, -10)))
        SKIP = ('Window_Sill', 'FrontDoor', 'Doorway_Front')
        lightmesh = unreal.load_asset(DT + 'Light_01a')
        ceilmesh = unreal.load_asset(DT + 'Ceiling_01a')
        for src in eas.get_all_level_actors():
            if src.get_outermost().get_name() != DEMO:
                continue
            t = src.get_actor_transform()
            loc = t.translation - OFF
            if not (580 <= loc.x <= 1600 and -1100 <= loc.y <= 474 and -50 <= loc.z <= 420):
                continue
            rel = unreal.Transform(location=loc, rotation=t.rotation.rotator(), scale=t.scale3d)
            nt = ML.compose_transforms(rel, TMAP)
            if isinstance(src, unreal.StaticMeshActor):
                sm = src.static_mesh_component.static_mesh
                if not sm or any(k in sm.get_name() for k in SKIP):
                    continue
                a = eas.spawn_actor_from_object(sm, nt.translation, nt.rotation.rotator())
                a.set_actor_scale3d(nt.scale3d)
                sc = src.static_mesh_component
                for i in range(sc.get_num_materials()):
                    a.static_mesh_component.set_material(i, sc.get_material(i))
                a.set_actor_label(lab('DinerDemo')); a.set_folder_path('Town/Shops/Diner')
            elif isinstance(src, unreal.DecalActor):
                d = eas.spawn_actor_from_class(unreal.DecalActor, nt.translation, nt.rotation.rotator())
                d.set_actor_scale3d(nt.scale3d)
                dc, sc = d.decal, src.decal
                dc.set_decal_material(sc.get_decal_material()); dc.set_editor_property('decal_size', sc.get_editor_property('decal_size'))
                d.set_actor_label(lab('DinerDecal')); d.set_folder_path('Town/Shops/Diner')
            elif 'HangingLight' in src.get_class().get_name() or 'CeilingLight' in src.get_class().get_name():
                # so a luminaria (malhas do BP), sem as luzes
                for c in src.get_components_by_class(unreal.StaticMeshComponent):
                    if not c.static_mesh or 'LightBeam' in c.static_mesh.get_name():
                        continue
                    ct = ML.compose_transforms(unreal.Transform(location=c.get_world_location() - OFF, rotation=c.get_world_rotation(), scale=c.get_world_scale()), TMAP)
                    a = eas.spawn_actor_from_object(c.static_mesh, ct.translation, ct.rotation.rotator())
                    a.set_actor_scale3d(ct.scale3d)
                    for i in range(c.get_num_materials()):
                        a.static_mesh_component.set_material(i, c.get_material(i))
                    a.set_actor_label(lab('DinerFixture')); a.set_folder_path('Town/Shops/Diner')
        # diner fechado: as luminarias, o cardapio iluminado e o letreiro do pacote brilham pelo material
        # (Multiply Emissive 2 a 10); usam copias nossas com o emissivo zerado
        OFFD = '/Game/Library/Materials/Town/DinerOff'
        offm = {}
        for nm in ('MI_Ceiling_Light_01a', 'MI_Hanging_Light_01a', 'MI_Hanging_Light_03a', 'MI_Lightbox_01a', 'MI_Sign_01a'):
            dst = OFFD + '/' + nm + '_Off'
            if not EAL.does_asset_exist(dst):
                EAL.duplicate_asset('/Game/DoubleTriangle/Materials/' + nm, dst) or EAL.duplicate_asset(
                    [str(d.package_name) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/DoubleTriangle', recursive=True) if str(d.asset_name) == nm][0], dst)
            m = unreal.load_asset(dst)
            MEL.set_material_instance_scalar_parameter_value(m, 'Multiply Emissive', 0.0)
            MEL.update_material_instance(m); EAL.save_asset(dst, False)
            offm[nm] = m
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith(('SH_DinerDemo', 'SH_DinerFixture')) and isinstance(a, unreal.StaticMeshActor):
                c = a.static_mesh_component
                for i in range(c.get_num_materials()):
                    m = c.get_material(i)
                    if m and m.get_name() in offm:
                        c.set_material(i, offm[m.get_name()])
        dk = paint('MI_Town_ShopCeilingDark', (0.045, 0.043, 0.04))
        s.box('Header', -5, 160, s.v0, s.v1, 352, 404, dk)     # entre o teto do demo (Z 360) e o topo da vitrine
        # menos pendentes (critico: "loja de lustres"): sai ~40 %, de forma deterministica
        pend = sorted([a for a in eas.get_all_level_actors() if a.get_actor_label().startswith('SH_DinerFixture') and isinstance(a, unreal.StaticMeshActor)
                       and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == 'SM_Light_01a'],
                      key=lambda a: (round(a.get_actor_location().x), round(a.get_actor_location().y)))
        for i, a in enumerate(pend):
            if i % 5 in (1, 3):
                eas.destroy_actor(a)
        # luz da rua entrando pelo vidro (sem fonte dentro): retangular fraca, cor de sodio, so os primeiros metros
        rl = eas.spawn_actor_from_class(unreal.RectLight, unreal.Vector(2600, -1395, 300), unreal.Rotator(roll=0, pitch=-55, yaw=0))   # de cima, como a luz do poste
        rc = rl.get_component_by_class(unreal.RectLightComponent)
        rc.set_editor_property('intensity', 30.0); rc.set_editor_property('attenuation_radius', 520.0)
        rc.set_editor_property('source_width', 560.0); rc.set_editor_property('source_height', 180.0)
        rc.set_editor_property('light_color', unreal.Color(r=214, g=214, b=206, a=255)); rc.set_editor_property('cast_shadows', False)
        rc.set_editor_property('affect_translucent_lighting', False); rc.set_editor_property('barn_door_angle', 60.0)
        rl.set_actor_label(lab('DinerSpill')); rl.set_folder_path('Town/Shops')
        # neon "RESTAURANT" da Signage VOL.3 na fachada, fraco, com uma peca apagada (cidade abandonada)
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        sp = {str(d.asset_name): str(d.package_name) for d in ar.get_assets_by_path('/Game/Signage', recursive=True) if str(d.asset_class_path.asset_name) == 'StaticMesh'}

        def neon_mi(src, factor, tag):
            dst = '/Game/Library/Materials/Town/Neon/' + src.get_name() + '_' + tag
            if not EAL.does_asset_exist(dst):
                EAL.duplicate_asset(src.get_path_name().split('.')[0], dst)
            m = unreal.load_asset(dst)
            if isinstance(src, unreal.MaterialInstance):
                for x in src.get_editor_property('scalar_parameter_values'):
                    if 'miss' in str(x.parameter_info.name).lower():
                        MEL.set_material_instance_scalar_parameter_value(m, x.parameter_info.name, x.parameter_value * factor)
                for x in src.get_editor_property('vector_parameter_values'):
                    if 'miss' in str(x.parameter_info.name).lower():
                        v = x.parameter_value
                        MEL.set_material_instance_vector_parameter_value(m, x.parameter_info.name, unreal.LinearColor(v.r * factor, v.g * factor, v.b * factor, v.a))
            MEL.update_material_instance(m); EAL.save_asset(dst, False)
            return m
        # dentro da vitrine Y -1395 (Y -1695..-1095), logo atras do vidro, virado para a rua (yaw 90; com -90 ficava de
        # costas, letras espelhadas, e cruzava o toldo). Pecas da esquerda para a direita de quem olha da rua (+Y -> -Y)
        pieces = []
        for k, nm in enumerate(('SM_Neon_Sign_Set_17c', 'SM_Neon_Sign_Set_17d')):   # c/d = BAR RESTAURANT; a/b sao um circulo OPEN e uma placa de marca: fora
            if nm not in sp:
                continue
            a = eas.spawn_actor_from_object(unreal.load_asset(sp[nm]), unreal.Vector(2515, -1395, 240), unreal.Rotator(0, 0, 90))
            c = a.static_mesh_component
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                if m:
                    c.set_material(i, neon_mi(m, 0.0 if k == 0 else 0.35, 'Off' if k == 0 else 'Dim'))
            a.set_actor_label(lab('DinerNeon')); a.set_folder_path('Town/Shops')
            pieces.append(a)
        PANES = [(-1342.0, 100.0), (-1463.0, 100.0)]       # (centro Y, largura util) de cada vidro
        for x, (yc, wd) in zip(pieces, PANES):
            e0 = x.get_actor_bounds(False)[1]
            sc = min(1.0, wd / (2 * e0.y))
            x.set_actor_scale3d(unreal.Vector(sc, sc, sc))
            o, e = x.get_actor_bounds(False); q = x.get_actor_location()
            x.set_actor_location(unreal.Vector(q.x + (2515 - o.x), q.y + (yc - o.y), q.z + (255 - o.z)), False, False)
        nl = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(2465, -1463, 250))   # o vermelho do neon vazando na calcada
        nc = nl.get_component_by_class(unreal.PointLightComponent)
        nc.set_editor_property('intensity', 6.0); nc.set_editor_property('attenuation_radius', 380.0)
        nc.set_editor_property('light_color', unreal.Color(r=255, g=70, b=60, a=255)); nc.set_editor_property('cast_shadows', False)
        nc.set_editor_property('affect_translucent_lighting', False)
        nl.set_actor_label(lab('DinerNeonGlow')); nl.set_folder_path('Town/Shops')
        # parede do fundo onde o recorte termina (Y do demo -1100 -> X do mundo XF + 1580)
        wall = paint('MI_Town_ShopDinerWall', (0.42, 0.36, 0.28))
        s.box('Back', XF - 2481 + 1580 - (2481 - 2481), XF - 2481 + 1600, s.v0 - 300, s.v1 + 300, 0, 380, wall)
        for lv in unreal.EditorLevelUtils.get_levels(world):
            if lv.get_outermost().get_name() == DEMO:
                unreal.EditorLevelUtils.remove_level_from_world(lv)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')
    # ============================================================== loja vazia (E2, Y -195, em frente a porta da livraria)
    if ONLY in (None, 'Vazia'):
        s = Shop('Vazia', ['DB_E2_Building_05_B_0022'])        # em frente a porta da livraria
        s.glass()
        D0, D1, H = 30.0, 530.0, 330.0
        v0, v1 = s.v0, s.v1
        wall = paint('MI_Town_ShopEmptyWall', (0.15, 0.145, 0.135))   # rodada 9: o poste estourava a parede clara
        flo = paint('MI_Town_ShopEmptyFloor', (0.16, 0.15, 0.14))
        s.box('Floor', D0, D1, v0, v1, -6, 1, flo)
        H = 394.0          # topo da vitrine: sem vao entre o teto e a vitrine (usuario viu o ceu pelo vao)
        s.box('Ceil', -5, D1 + 10, v0, v1, H, H + 10, paint('MI_Town_ShopCeilingDark', (0.045, 0.043, 0.04)))
        s.box('Back', D1, D1 + 10, v0, v1, 0, H, wall)
        s.box('Side', -5, D1, v0, v0 + 10, 0, H, wall)
        s.box('Side', -5, D1, v1 - 10, v1, 0, H, wall)
        M = '/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN/'
        M21 = '/Game/MERIDIAN/VOL21_55ElmStreet/Meshes/'
        # caixas de mudanca empilhadas no fundo e uma perto do vidro; jornal e entulho no chao; o balcao velho do kit
        for nm, d0, d1, va, vb, z, ly in (('SM_Cardboard_Boxes_NN_05a', 380, 520, v0 + 40, v0 + 260, 1, 15),
                                          ('SM_Cardboard_Boxes_NN_04c', 400, 520, v0 + 700, v0 + 900, 1, -10),
                                          ('SM_Cardboard_Box_NN_03a', 120, 200, v0 + 450, v0 + 530, 1, 30),
                                          ('SM_Desk_Window_NN_01a', 170, 290, v0 + 330, v0 + 560, 1, 0)):
            if unreal.EditorAssetLibrary.does_asset_exist(M + nm):
                s.put_fit(M + nm, 'Prop', d0, d1, va, vb, z, ly=ly)
        for nm, d0, va in (('Landscape/LP/SM_Trash_Debris_Ground_01b', 150, v0 + 200), ('NN/SM_Trash_Debris_Ground_01c', 260, v0 + 620),
                           ('Landscape/LP/SM_Trash_Debris_Ground_01f', 90, v0 + 900)):
            if unreal.EditorAssetLibrary.does_asset_exist(M21 + nm):
                s.put_fit(M21 + nm, 'Debris', d0, d0 + 120, va, va + 120, 1)
        # placa "FOR LEASE" de papel colada por dentro do vidro (textura feita por Tools/make_lease_sign.py)
        lm = unreal.load_asset('/Game/Library/Materials/Town/MI_Town_LeaseSign')
        if lm:
            rot = unreal.MathLibrary.make_rotation_from_axes(unreal.Vector(-s.r[0], -s.r[1], 0), unreal.Vector(0, 0, -1), unreal.Vector(s.f[0], s.f[1], 0))   # face para a rua, texto sem espelhar
            pl = eas.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Plane'), s.W(14, 72.0, 150), rot)   # v 72 = Y -267, centro do vao entre montantes
            pl.set_actor_scale3d(unreal.Vector(0.56, 0.4, 1)); pl.static_mesh_component.set_material(0, lm)
            pl.set_actor_label(lab('VaziaLease')); pl.set_folder_path('Town/Shops')
        # sem luz dentro; so a luz da rua entrando pelo vidro (fria, fraca, primeiros metros), como no diner
        rl = eas.spawn_actor_from_class(unreal.RectLight, s.W(115, (v0 + v1) / 2, 300), unreal.Rotator(roll=0, pitch=-55, yaw=s.yaw + 180))
        rc = rl.get_component_by_class(unreal.RectLightComponent)
        rc.set_editor_property('intensity', 30.0); rc.set_editor_property('attenuation_radius', 480.0)
        rc.set_editor_property('source_width', 560.0); rc.set_editor_property('source_height', 180.0)
        rc.set_editor_property('light_color', unreal.Color(r=214, g=214, b=206, a=255)); rc.set_editor_property('cast_shadows', False)
        rc.set_editor_property('affect_translucent_lighting', False); rc.set_editor_property('barn_door_angle', 60.0)
        rl.set_actor_label(lab('VaziaSpill')); rl.set_folder_path('Town/Shops')
    # ============================================================== lavanderia do King Wash (interior ja existe no subnivel)
    if ONLY in (None, 'Laundromat'):
        def wlight(kind, x, y, z, cd, col):
            l = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = l.get_component_by_class(unreal.PointLightComponent)
            c.set_editor_property('intensity', cd); c.set_editor_property('attenuation_radius', 750.0)
            c.set_editor_property('light_color', unreal.Color(r=col[0], g=col[1], b=col[2], a=255))
            c.set_editor_property('source_length', 90.0); c.set_editor_property('cast_shadows', False)
            c.set_editor_property('affect_translucent_lighting', False)
            cnt[kind] = cnt.get(kind, 0) + 1
            l.set_actor_label('SH_%s_%d' % (kind, cnt[kind])); l.set_folder_path('Town/Shops')
        # sala da lavanderia (medida por raios): vidro em X 4165, fundo X 5273, lados Y 1862..2797, teto Z 360, piso Z 20.
        # 3 luminarias de tubo no teto (SM_Lights_Set_NN_10a do proprio pacote); luz azul-branco palido nas pontas e a do
        # meio pisca (BP_CeilingLight_Flicker_03a do Double Triangle, intensidade baixa)
        tube = unreal.load_asset('/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN/SM_Lights_Set_NN_10a')
        for k, x in enumerate((4420, 4760, 5100)):
            f = eas.spawn_actor_from_object(tube, unreal.Vector(x, 2330, 360), unreal.Rotator(0, 0, 0))
            o, e = f.get_actor_bounds(False); p = f.get_actor_location()
            f.set_actor_location(unreal.Vector(p.x, p.y, p.z + (360 - (o.z + e.z))), False, False)
            cnt['LaundryTube'] = cnt.get('LaundryTube', 0) + 1
            f.set_actor_label('SH_LaundryTube_%d' % cnt['LaundryTube']); f.set_folder_path('Town/Shops')
            if False:   # 2026-11-30: lojas sem luz acesa dentro (pedido do usuario)
                fl = unreal.EditorAssetLibrary.load_blueprint_class('/Game/DoubleTriangle/Blueprints/BP_CeilingLight_Flicker_03a')
                a2 = eas.spawn_actor_from_class(fl, unreal.Vector(x, 2330, 300), unreal.Rotator(0, 0, 0))
                a2.set_actor_label('SH_LaundryFlicker_1'); a2.set_folder_path('Town/Shops')
                for sm in a2.get_components_by_class(unreal.StaticMeshComponent):
                    sm.set_visibility(False)      # a luminaria visivel e o tubo do King Wash logo acima
                for c in a2.get_components_by_class(unreal.LightComponent):
                    c.set_editor_property('intensity', c.get_editor_property('intensity') * (0.004 if isinstance(c, unreal.SpotLightComponent) else 0.3))
                    c.set_editor_property('light_color', unreal.Color(r=200, g=222, b=255, a=255))
                    c.set_editor_property('cast_shadows', False)
            elif False:
                wlight('LaundryLight', x, 2330, 330, 30.0, (205, 225, 255))
    # ============================================================== rua: jornaleiros, sacos de lixo, persianas baixadas
    if ONLY in (None, 'Rua'):
        ar = unreal.AssetRegistryHelpers.get_asset_registry()

        def find(prefix):
            r = [str(d.package_name) for d in ar.get_assets_by_path('/Game/MERIDIAN', recursive=True)
                 if str(d.asset_name).startswith(prefix) and str(d.asset_class_path.asset_name) == 'StaticMesh']
            return sorted(r)

        def street(path, kind, x, y, yaw):
            a = eas.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, 10), unreal.Rotator(0, 0, yaw))
            o, e = a.get_actor_bounds(False); p = a.get_actor_location()
            a.set_actor_location(unreal.Vector(p.x, p.y, p.z + (10 - (o.z - e.z))), False, False)
            cnt[kind] = cnt.get(kind, 0) + 1
            a.set_actor_label('SH_%s_%d' % (kind, cnt[kind])); a.set_folder_path('Town/Shops')
        ns = find('SM_Newspaper_Stand_Set_NN')
        bags = find('SM_Trashbags_NN')
        if ns:
            street(ns[0], 'NewsStand', 2235, 120, 90)       # junto da porta do diner (calcada leste)
            street(ns[-1], 'NewsStand', 1300, -1250, -90)   # em frente a farmacia (calcada oeste)
        for nm, x, y, yaw in (('SM_Newspapers_NN_01a', 2445, -700, 20), ('SM_Old_Bike_NN_01a', 2330, -1740, 70),
                              ('SM_Recycle_Bin_NN_01a', 2450, 60, 90)):
            f = find(nm)
            if f:
                street(f[0], nm.split('_')[1], x, y, yaw)
        deb = find('SM_Trash_Debris_Ground')
        for k, (x, y, yaw) in enumerate(((2300, -560, 30), (2420, 250, 110), (1180, 520, 200), (1300, -900, 75), (2260, 700, 160), (2350, -1900, 10))):
            if deb:
                street(deb[k % len(deb)], 'Litter', x, y, yaw)
        tc = find('SM_Trashcan_NN_07a')
        if tc:   # lixeira tombada na calcada leste, perto da loja vazia
            a = eas.spawn_actor_from_object(unreal.load_asset(tc[0]), unreal.Vector(2330, 420, 40), unreal.Rotator(roll=0, pitch=88, yaw=25))
            o, e = a.get_actor_bounds(False); p = a.get_actor_location()
            a.set_actor_location(unreal.Vector(p.x, p.y, p.z + (10 - (o.z - e.z))), False, False)
            a.set_actor_label('SH_BinDown_1'); a.set_folder_path('Town/Shops')
        for k, (x, y, sz, mi) in enumerate(((2290, -150, 180, 'MI_DECAL_Dirt_06a'), (1220, -400, 220, 'MI_DECAL_Leak_07a'), (2300, 900, 160, 'MI_DECAL_Dirt_06a'))):
            f = [str(d.package_name) for d in ar.get_assets_by_path('/Game/DECALS', recursive=True) if str(d.asset_name) == mi]
            if f:
                d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(x, y, 10), unreal.Rotator(roll=0, pitch=-90, yaw=37 * k))
                d.decal.set_decal_material(unreal.load_asset(f[0])); d.decal.set_editor_property('decal_size', unreal.Vector(40, sz, sz))
                d.set_actor_label('SH_Stain_%d' % (k + 1)); d.set_folder_path('Town/Shops')
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith('SH_Old_'):          # caida de lado no chao
                r = a.get_actor_rotation(); a.set_actor_rotation(unreal.Rotator(roll=0, pitch=84, yaw=r.yaw), False)   # eixo comprido da malha e o Y: deita com pitch
                o, e = a.get_actor_bounds(False); q = a.get_actor_location()
                a.set_actor_location(unreal.Vector(q.x, q.y, q.z + (10 - (o.z - e.z))), False, False)
        ph = find('SM_Phone_Wall_NN_01b')
        if ph:   # orelhao na pilastra do E2 entre o diner e a loja vazia, de frente para a calcada
            a = eas.spawn_actor_from_object(unreal.load_asset(ph[0]), unreal.Vector(2470, -470, 130), unreal.Rotator(0, 0, 180))
            a.set_actor_label('SH_Phone_1'); a.set_folder_path('Town/Shops')
        for k, y in enumerate((-1560, -1610, -1700)):     # sacos na sarjeta em frente a loja vazia
            if bags:
                street(bags[k % len(bags)], 'Bags', 2205 + 10 * k, y, 37 * k)
        # 2026-11-30: as persianas cinzas listradas incomodaram o usuario; as janelas voltam ao vidro escuro
        dark = unreal.load_asset('/Game/Library/Materials/Town/M_Town_WindowDark')
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith('DB_') and isinstance(a, unreal.StaticMeshActor):
                c = a.static_mesh_component
                for i in range(c.get_num_materials()):
                    if c.get_material(i) and c.get_material(i).get_name() == 'MI_MS_WinBlindDark':
                        c.set_material(i, dark)
    # ============================================================== rodada do 10 (critica): fio de luz do poste no chao das
    # lojas (com sombra dos montantes) e uma unica janela de cima acesa no predio escuro da frente ("algo errado")
    if ONLY in (None, 'Rua', 'Dez'):
        for nm, y in (('DinerShaft', -1430.0), ('VaziaShaft', -250.0)):
            sl = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(2250, y, 420), unreal.Rotator(roll=0, pitch=-39, yaw=0))
            c = sl.get_component_by_class(unreal.SpotLightComponent)
            c.set_editor_property('intensity', 1500.0); c.set_editor_property('attenuation_radius', 900.0)
            c.set_editor_property('inner_cone_angle', 10.0); c.set_editor_property('outer_cone_angle', 22.0)
            c.set_editor_property('light_color', unreal.Color(r=226, g=214, b=196, a=255)); c.set_editor_property('cast_shadows', False)   # o vidro da vitrine bloqueava
            c.set_editor_property('affect_translucent_lighting', False)
            cnt[nm] = 1; sl.set_actor_label('SH_%s_1' % nm); sl.set_folder_path('Town/Shops')
        OP = '/Game/Library/Materials/Town/MI_MS_WinLit_Odd'
        if not EAL.does_asset_exist(OP):
            EAL.duplicate_asset('/Game/Library/Materials/Town/MI_MS_WinLit_Dim', OP)
        om = unreal.load_asset(OP)
        MEL.set_material_instance_vector_parameter_value(om, 'Color', unreal.LinearColor(1.0, 0.62, 0.30, 1))
        MEL.set_material_instance_scalar_parameter_value(om, 'Intensity', 0.45)
        MEL.update_material_instance(om); EAL.save_asset(OP, False)
        best = None
        for a in eas.get_all_level_actors():
            if a.get_actor_label().startswith('DB_E2') and isinstance(a, unreal.StaticMeshActor):
                o, e = a.get_actor_bounds(False)
                c = a.static_mesh_component
                idx = [i for i in range(c.get_num_materials()) if c.get_material(i) and c.get_material(i).get_name() in ('M_Town_WindowDark', 'MI_MS_WinLit_Odd')]
                if idx and o.z > 400 and o.x < 2600:
                    dd = abs(o.y + 195) + abs(o.z - 600)
                    if best is None or dd < best[0]:
                        best = (dd, a, idx)
        if best:
            for i in best[2]:
                best[1].static_mesh_component.set_material(i, om)
            cnt['OddWindow'] = 1
    print('lojas', cnt)
