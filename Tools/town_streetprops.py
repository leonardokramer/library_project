"""Objetos da Main Street (etapa 5 do replanejamento), cada um com lugar e motivo. Rotulos 'SX_' no subnivel
L_Library_Street; idempotente (apaga os SX_ e recoloca).
  - Terreno baldio (Y -4225..-2985, entre o Building_05_A e o Building_04_B): cerca de paineis de arame na linha da
    calcada, mato seco e lixo junto da cerca, cerca de madeira velha no fundo (fecha a vista).
  - Ruas fechadas: barreiras de concreto (Jersey) e cones atravessando a Main Street ao norte da Elm e ao sul da
    Church St, e a Elm e a Church St dos dois lados do cruzamento. Elas tambem impedem o jogador de sair do trecho.
Rodar: py "<projeto>/Tools/town_streetprops.py"
"""
import unreal, random

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
BK = '/Game/IndustrialPark_Meshingun/Environment/Asset/Mesh/Props/'
FN = '/Game/FENCES/VOL4_OldFences/Meshes/NN/'
FOL = '/Game/IndustrialPark_Meshingun/Environment/NaniteFoliage/Mesh/'
_c = {}


def asset(p):
    if p not in _c:
        _c[p] = unreal.load_asset(p)
    return _c[p]


def put(label, mesh, center, yaw=0.0, ground=10.0):
    """Coloca a malha com o CENTRO da caixa em (x, y) e a base no chao."""
    m = asset(mesh)
    b = m.get_bounding_box()
    c = (b.min + b.max) * 0.5
    import math
    r = unreal.Rotator(0, 0, yaw)
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ox, oy = c.x * cy - c.y * sy, c.x * sy + c.y * cy
    a = eas.spawn_actor_from_object(m, unreal.Vector(center[0] - ox, center[1] - oy, ground - b.min.z), r)
    a.set_actor_label('SX_' + label)
    a.set_folder_path('Town/StreetProps')
    return a


def find(prefix_path, name):
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(prefix_path, recursive=True):
        if str(a.asset_name) == name and '/LP/' not in str(a.package_name):
            return str(a.package_name)
    return None


def vacant_lot():
    panel = find('/Game/FENCES', 'SM_Fence_Metal_NN_14g')       # painel de 4 m
    post = find('/Game/FENCES', 'SM_Fence_Metal_NN_14h')
    n = 0
    y0, y1, x = -2985, -4225, 1046
    y = y0
    k = 0
    while y - 400 >= y1 - 5:
        put('Lot_Panel_%d' % k, panel, (x, y - 200), 90)
        put('Lot_Post_%d' % k, post, (x, y))
        y -= 400
        k += 1
        n += 2
    if y - y1 > 30:   # sobra: painel de 2 m girado e cortado nao; usa o de 2 m se couber
        p2 = find('/Game/FENCES', 'SM_Fence_Metal_NN_14e')
        put('Lot_Panel_end', p2, (x, y - 100), 90)
        n += 1
    put('Lot_Post_end', post, (x, y1))
    # fundo: cerca de madeira velha fechando a vista a 8 m da calcada
    wood = [p for p in (find('/Game/FENCES', 'SM_Fence_Wooden_Old_NN_01a'), find('/Game/FENCES', 'SM_Fence_Wooden_Old_NN_01b')) if p]
    if wood:
        yy = y0
        k = 0
        while yy > y1:
            put('Lot_Back_%d' % k, wood[k % len(wood)], (250, yy - 100), 90)
            yy -= 200
            k += 1
            n += 1
    # mato seco e lixo, mais denso junto da cerca e dos predios (onde ninguem pisa)
    random.seed(4)
    grass = [FOL + 'SM_Dried_Grass_01', FOL + 'SM_Patchy_Grass_01', FOL + 'SM_Patchy_Grass_02', FOL + 'SM_Patchy_Grass_03']
    for i in range(26):
        gx = random.choice([random.uniform(950, 1030), random.uniform(300, 1000)])
        gy = random.choice([random.uniform(-3050, -2995), random.uniform(-4215, -4150), random.uniform(-4200, -3000)])
        put('Lot_Grass_%d' % i, grass[i % len(grass)], (gx, gy), random.uniform(0, 360), ground=-11)
        n += 1
    for i, (gx, gy) in enumerate(((1000, -3300), (980, -3950), (600, -3600))):
        put('Lot_Trash_%d' % i, BK + 'SM_Garbage_0%da' % (i + 1), (gx, gy), random.uniform(0, 360), ground=-11)
        n += 1
    return n


def roadblocks():
    jersey = BK + 'SM_Jersey_01a'
    cone = BK + 'SM_Cone_01a'
    n = 0
    # (rotulo, centro da fileira, sentido da fileira em yaw, quantidade) - a barreira tem 3 m
    rows = [
        ('MainN', (1764, 4180), 0, 3),     # Main Street ao norte da Elm
        ('MainS', (1764, -7580), 0, 3),    # Main Street ao sul da Church St
        ('ElmW', (960, 3700), 90, 3),      # Elm a oeste do cruzamento
        ('ElmE', (2580, 3700), 90, 3),     # Elm a leste
        ('ChurchW', (960, -7100), 90, 3),  # Church St a oeste
        ('ChurchE', (2580, -7100), 90, 3), # Church St a leste
    ]
    random.seed(7)
    for label, (cx, cy), yaw, cnt in rows:
        for i in range(cnt):
            off = (i - (cnt - 1) / 2.0) * 300
            if yaw == 0:
                pos = (cx + off, cy)
                rot = 0
            else:
                pos = (cx, cy + off)
                rot = 90
            put('Block_%s_%d' % (label, i), jersey, pos, rot + random.uniform(-4, 4), ground=-11)
            n += 1
        for j in range(2):
            d = 120 if yaw == 0 else 0
            put('Cone_%s_%d' % (label, j), cone, (cx + (random.uniform(-250, 250) if yaw == 0 else random.uniform(60, 120) * (1 if cx < 1764 else -1)),
                                                   cy + (random.uniform(80, 140) * (-1 if cy > 0 else 1) if yaw == 0 else random.uniform(-300, 300))),
                random.uniform(0, 360), ground=-11)
            n += 1
    return n


def run():
    k = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('SX_'):
            eas.destroy_actor(a)
            k += 1
    les.set_current_level_by_name('L_Library_Street')
    log = ['apagados %d' % k, 'terreno %d' % vacant_lot(), 'bloqueios %d' % roadblocks()]
    les.set_current_level_by_name('L_Library')
    print('; '.join(log))


run()
