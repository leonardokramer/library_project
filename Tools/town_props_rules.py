"""Fase 0 dos aderecos da rua (2026-11-29): carros, lixo, puddles e desgaste do asfalto, cada coisa com motivo.
Idempotente: apaga tudo que tem rotulo NP_ e refaz. Rodar pelo vigia (ed_watch) com o Simulate DESLIGADO.
Tudo vai para o subnivel L_Library_Street (pasta Town/StreetProps); no fim volta o nivel atual para L_Library.
Carros: malha inteira 'a' do Vehicles VOL.4 (pivo no chao, frente = +Y local: yaw 0 = norte, -90 = leste, 90 = oeste, 180 = sul).
Lixo: Meridian (Trash_Debris/Trashbags/Cardboard) + Trash VOL.2 (Dead_Leaf_Pile, Rock_Debris_Pile).
Puddles removidos (2026-11-29). Desgaste: Decals VOL.2 DamagedRoad com opacidade pela metade (MI_NP_Wear_NN).
Sem jornaleiros: o catalogo so tem uma maquina de refrigerante (Vending_Machine), nao caixa de jornal.
"""
import unreal, random, math
random.seed(1996)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
FOLDER = 'Town/StreetProps'
V = '/Game/Vehicles/VOL4_RetroCars/Meshes/'
TR = '/Game/Trash/VOL2_GroundScatter/Meshes/'
M21 = '/Game/MERIDIAN/VOL21_55ElmStreet/Meshes/'
M55 = '/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/'
counts = {}
skipped = []
keepout = []   # caixas (x0,x1,y0,y1) dos carros


def lab(kind):
    counts[kind] = counts.get(kind, 0) + 1
    return 'NP_%s_%d' % (kind, counts[kind])


FOG = [a for a in eas.get_all_level_actors() if 'Fog' in a.get_class().get_name()]   # a caixa de nevoa tem colisao e engana o raio


def ground(x, y, ignore=()):
    ignore = list(ignore) + FOG
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 45), unreal.Vector(x, y, -100),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, list(ignore),
                                                 unreal.DrawDebugTrace.NONE, True)
    if hit:
        t = hit.to_tuple()
        if t[0]:
            return t[4].z
    return None


def bounds(a):
    o, e = a.get_actor_bounds(False)
    return (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)


def put(path, kind, x, y, yaw=0.0, scale=1.0, gz=None):
    asset = unreal.load_asset(path)
    if not asset:
        skipped.append(path)
        return None
    if gz is None:
        gz = ground(x, y)
        if gz is None:
            skipped.append('sem chao %s %.0f,%.0f' % (kind, x, y))
            return None
    a = eas.spawn_actor_from_object(asset, unreal.Vector(x, y, gz), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    if scale != 1.0:
        a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if kind == 'Lit':
        o_, e_ = a.get_actor_bounds(False)
        if e_.x * 2 > 120 or e_.y * 2 > 120:   # lixo grande (ex.: Rock_Debris_Pile) parece pedra na rua
            eas.destroy_actor(a)
            skipped.append('grande ' + path)
            return None
    a.set_actor_label(lab(kind))
    a.set_folder_path(FOLDER)
    b = bounds(a)
    l = a.get_actor_location()
    a.set_actor_location(unreal.Vector(l.x, l.y, l.z + (gz - b[4])), False, False)
    return a


def in_keepout(x, y, pad=30):
    return any(k[0] - pad < x < k[1] + pad and k[2] - pad < y < k[3] + pad for k in keepout)


def car(name, x, y, yaw, edge=None):
    """edge=('maxx', valor) ou ('minx', valor): encosta a lateral do carro nessa linha."""
    a = put(V + name, 'Car', x, y, yaw)
    if not a:
        return None
    b = bounds(a)
    if edge:
        dx = (edge[1] - b[1]) if edge[0] == 'maxx' else (edge[1] - b[0])
        l = a.get_actor_location()
        a.set_actor_location(unreal.Vector(l.x + dx, l.y, l.z), False, False)
        b = bounds(a)
    keepout.append(b[:4])
    print('car', a.get_actor_label(), name, 'yaw', yaw, 'x %.0f..%.0f y %.0f..%.0f z %.0f' % b[:5])
    return a


# ---------------------------------------------------------------- limpeza e nivel
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('NP_'):
        eas.destroy_actor(a)
print('nivel', les.set_current_level_by_name('L_Library_Street'))

# ---------------------------------------------------------------- 1. carros
# E3: 3 carros de frente para o leste (yaw -90), traseira em X ~3300, 60 cm entre eles
yc = -3900
CARS = (('SM_Wagon_01a', 118, 251), ('SM_Van_02a', 94, 212), ('SM_Car_24a', 139, 264))
for i, (nm, half_w, half_l) in enumerate(CARS):
    car(nm, 3300 + half_l + random.uniform(-6, 6), yc, -90 + random.uniform(-2, 2))
    if i + 1 < len(CARS):
        yc += half_w + 60 + CARS[i + 1][1]
# Main St, meio-fio leste: paralelos, de frente para o norte (yaw 0); rodas a ~30 cm do meio-fio (face X 2164)
car('SM_Car_24a', 2040, -1300, 0.0, ('maxx', 2164 - 8))
car('SM_Van_02a', 2040, -2950, 0.0, ('maxx', 2164 - 8))
# meio-fio oeste: de frente para o sul (yaw 180); face X 1364
car('SM_Wagon_01a', 1490, -3600, 180.0, ('minx', 1364 + 8))

# ---------------------------------------------------------------- 2. lixo de sarjeta
LITTER = [M21 + 'Landscape/LP/SM_Trash_Debris_Ground_01b', M21 + 'Landscape/LP/SM_Trash_Debris_Ground_01f',
          M21 + 'NN/SM_Trash_Debris_Ground_01c', M21 + 'NN/SM_Trash_Debris_Ground_01d']
LEAF = [TR + 'SM_Dead_Leaf_Pile_01%s' % c for c in 'ahcejl']


def cluster(cx, cy, n=None, spread=45):
    n = n or random.randint(2, 4)
    for _ in range(n):
        x = cx + random.uniform(-spread, spread)
        y = cy + random.uniform(-spread, spread)
        if in_keepout(x, y, 15):
            continue
        pool = LITTER if random.random() < 0.6 else LEAF
        put(random.choice(pool), 'Lit', x, y, random.uniform(0, 360), random.uniform(1.4, 2.4))


for gx0, gx1 in ((1375, 1415), (2112, 2155)):
    y = -6600 + random.uniform(0, 300)
    while y < 3200:
        cluster(random.uniform(gx0, gx1), y)
        y += random.uniform(600, 1000)
# base da borda do estacionamento E3 e terreno baldio W5
for x in (2800, 3350, 4100, 4750):
    cluster(x, -4140 + random.uniform(-15, 15), 3, 70)
for x in (2750, 3700, 4500):
    cluster(x, -2520 + random.uniform(-15, 15), 3, 70)
for x, y in ((700, -3250), (450, -3500), (850, -4150), (300, -3300)):
    cluster(x, y, 3, 80)

# ---------------------------------------------------------------- 3. sacos e caixas
BAGS = [M21 + 'NN/SM_Trashbags_NN_03g', M21 + 'NN/SM_Trashbags_NN_03h', M55 + 'NN/SM_Trashbags_NN_03d']
BOX = [M55 + 'NN/SM_Cardboard_Box_NN_03a', M55 + 'NN/SM_Cardboard_Boxes_NN_05a', M55 + 'NN/SM_Cardboard_Boxes_NN_04c']
# passagem Y 474..857 (parede da livraria em Y 474): encostados na parede, deixando ~3 m livres
for i, x in enumerate((330, 470, 560, 690, 790)):
    pool = BAGS if i % 2 == 0 else BOX
    put(pool[i % 3], 'Bag', x, 474 + random.uniform(38, 55), random.uniform(0, 360), 1.0)
put(M55 + 'NN/SM_Trash_Plastic_Dumpster_NN_01a', 'Bin', 400, 474 + 45, 0.0)   # lixeira de rodas junto aos sacos
# canto de fundo do E3 (lado leste, junto a parede da farmacia)
for x, y in ((4830, -4185), (4770, -4175), (4850, -4120)):
    put(random.choice(BAGS), 'Bag', x, y, random.uniform(0, 360), 1.0)

# ---------------------------------------------------------------- 5. (puddles removidos: pareciam manchas de oleo)
def decal(kind, material, x, y, size, yaw, flat=1.0, depth=0.12):
    gz = ground(x, y)
    if gz is None:
        skipped.append('sem chao decal %.0f,%.0f' % (x, y))
        return None
    d = eas.spawn_actor_from_class(unreal.DecalActor, unreal.Vector(x, y, gz), unreal.Rotator(roll=0, pitch=90, yaw=yaw))
    d.set_actor_label(lab(kind))
    d.set_folder_path(FOLDER)
    d.decal.set_decal_material(material)
    s = size / 512.0
    d.set_actor_scale3d(unreal.Vector(depth, s, s * flat))
    return d


def half_wear(i):
    """copia do MI do desgaste com 'Opacity Multi' pela metade (MI_NP_Wear_NN)."""
    src = '/Game/DECALS/VOL2_StreetsRoads/Materials/MI_DECAL_DamagedRoad_%02d' % i
    dst = '/Game/Library/Materials/Town/MI_NP_Wear_%02d' % i
    if not unreal.EditorAssetLibrary.does_asset_exist(dst):
        unreal.EditorAssetLibrary.duplicate_asset(src, dst)
        m = unreal.load_asset(dst)
        v = unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(m, 'Opacity Multi')
        unreal.MaterialEditingLibrary.set_material_instance_scalar_parameter_value(m, 'Opacity Multi', v * 0.5)
        unreal.EditorAssetLibrary.save_asset(dst)
    return unreal.load_asset(dst)


# 6. desgaste do asfalto removido (2026-11-29): sem decals de estrada.

les.set_current_level_by_name('L_Library')
print('contagem', counts)
print('pulados', skipped)
