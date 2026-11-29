"""Predios da Main Street do recorte da demo (etapa 5 do replanejamento; lotes em docs/TOWN_PLAN.md).
Monta cada fachada com pecas do Modular Building Set: terreo de loja (vitrine, porta, pilares de tijolo),
andares de cima com janela, cornija e platibanda. Fundo das lojas fechado (parede escura) e, nas lojas
fechadas, porta de aco baixada. Esquinas ganham a fachada lateral.
Subnivel L_Library_Street, rotulos 'BK_<lote>_'. Idempotente por lote: apaga os BK_ do lote e recoloca.
Rodar: py "<projeto>/Tools/town_block.py"            (todos os lotes de BUILDINGS)
       ou defina ONLY = ['W1', ...] antes de exec para refazer alguns.
"""
import unreal, math

B = '/Game/ModularBuildingSet/Meshes/'
M = '/Game/ModularBuildingSet/materials/'
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
_cache = {}


def asset(p):
    if p not in _cache:
        _cache[p] = unreal.load_asset(p)
    return _cache[p]


GROUND_H = 394
FLOOR_H = 350
WALL = 'Upper_Brick_Wndws/upper_brick_wall_a_l_2x2'   # plano de tijolo 299 x 349, comeca em Y local 0
WIN = {'a': 'upper_brick_wndw_a_l_2x2', 'b': 'upper_brick_wndw_b_l_2x2', 'c': 'upper_brick_wndw_c_l_2x2',
       'd': 'upper_brick_wndw_d_2x2', 'mid': None}
STORE = {'win': ('Store_fronts/store_front_windows_intact_4x1_a', 600),
         'winb': ('Store_fronts/store_front_windows_intact_4x1_b', 600),
         'winc': ('Store_fronts/store_front_windows_intact_4x1_c', 600),
         'broken': ('Store_fronts/store_front_windows_broken_4x1_a', 600),
         'door': ('Store_fronts/store_front_door_4x1_a', 600),
         'doorb': ('Store_fronts/store_front_door_4x1_b', 600),
         'door5': ('Store_fronts/store_front_door_5x1_a', 740)}

# Lotes (Y crescente = norte). side: W (frente +X em X=1050) ou E (frente -X em X=2480).
# ground: modulos de terreo de sul para norte (W) ou de norte para sul (E), i.e. no sentido da fachada.
BUILDINGS = [
    dict(id='W1', side='W', y0=1550, y1=3200, floors=2, brick='brick_wall_red', win='c', trim='a',
         ground=['win', 'door', 'win'], shut=[False, False, False], corner='N', awning='blue'),
    dict(id='W2', side='W', y0=560, y1=1500, floors=2, brick='brick_wall_beige', win='b', trim='b',
         ground=['doorb'], shut=[True], corner=None, awning=None),
    dict(id='W4', side='W', y0=-3000, y1=-560, floors=4, brick='brick_wall_orange', win='a', trim='a',
         ground=['win', 'door5', 'win'], shut=[True, False, True], corner=None, awning=None, fire=-1),
    dict(id='W5', side='W', y0=-4650, y1=-3050, floors=2, brick='brick_wall_grey', win='d', trim='b',
         ground=['door', 'winb'], shut=[False, False], corner=None, awning='red_torn'),
    dict(id='W6', side='W', y0=-6650, y1=-4700, floors=2, brick='bricks_red_concrete_trim', win='c', trim='a',
         ground=['win', 'door5', 'win'], shut=[False, False, False], corner='S', awning=None),
    # lado leste (frente para -X em X 2480); ground de norte para sul
    dict(id='E2', side='E', y0=-600, y1=600, floors=1, brick='brick_wall_dark_red', win='a', trim='b',
         ground=['door', 'win'], shut=[False, False], corner=None, awning=None),
    dict(id='E3', side='E', y0=-2450, y1=-650, floors=2, brick='brick_wall_red', win='b', trim='a',
         ground=['winb', 'door', 'winb'], shut=[False, False, True], corner=None, awning='blue_torn'),
    dict(id='E4', side='E', y0=-4250, y1=-2500, floors=3, brick='brick_wall_beige', win='a', trim='b',
         ground=['doorb', 'win'], shut=[False, False], corner=None, awning=None),
    dict(id='E5', side='E', y0=-6650, y1=-4300, floors=2, brick='brick_wall_grey', win='c', trim='a',
         ground=['win', 'door', 'win'], shut=[False, False, True], corner='S', awning='red'),
]


def mat(name):
    for sub in ('Bricks_Tiles', 'Metal', 'Cloth', 'Glass', 'Concrete', ''):
        p = M + (sub + '/' if sub else '') + name
        if unreal.EditorAssetLibrary.does_asset_exist(p):
            return asset(p)
    return None


class Facade:
    """Uma fachada: eixo s ao longo dela (local +Y das pecas), frente para fora."""
    def __init__(self, tag, origin, sdir, yaw, brick, trim_mat):
        self.tag, self.o, self.d, self.yaw = tag, origin, sdir, yaw
        self.brick, self.trim = brick, trim_mat
        self.n = 0

    def w(self, s, depth=0.0, z=0.0):
        # posicao no mundo: origem + s*dir + depth*normal (normal = frente)
        nx, ny = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        return unreal.Vector(self.o[0] + self.d[0] * s + nx * depth, self.o[1] + self.d[1] * s + ny * depth, z)

    def put(self, mesh, s, z, depth=0.0, scale=(1, 1, 1), recolor=True, extra=None):
        a = eas.spawn_actor_from_object(asset(B + mesh), self.w(s, depth, z), unreal.Rotator(0, 0, self.yaw))
        a.set_actor_scale3d(unreal.Vector(*scale))
        self.n += 1
        a.set_actor_label('BK_%s_%03d' % (self.tag, self.n))
        a.set_folder_path('Town/Blocks/' + self.tag.split('_')[0])
        c = a.static_mesh_component
        if recolor:
            for i in range(len(c.get_material_slot_names())):
                m = c.get_material(i)
                nm = (m.get_name() if m else '').lower()
                if 'brick' in nm and self.brick:
                    c.set_material(i, self.brick)
                elif 'metal_trim' in nm and self.trim:
                    c.set_material(i, self.trim)
                elif extra and 'cloth' in nm:
                    c.set_material(i, extra)
        return a

    def wall(self, s0, s1, z0, z1):
        if s1 - s0 < 1:
            return
        self.put(WALL, s0, z0, -1, (1, (s1 - s0) / 299.0, (z1 - z0) / 349.0))

    def trims(self, W, ztop, style):
        rt = 'Roof_Trims/beam_roof_trim_4x1_a'
        r1 = 'Roof_Trims/beam_roof_trim_1x1_a'
        pt = 'Upper_Roof_Trims/beam_upper_roof_trim_%s_4x1' % style
        p1 = 'Upper_Roof_Trims/beam_upper_roof_trim_%s_1x1' % style
        for big, small, bw, sw_, z in ((rt, r1, 600, 150, ztop + 37), (pt, p1, 600, 140, ztop + 151)):
            n600 = int(W // bw)
            rem = W - n600 * bw
            s = 0.0
            for _ in range(n600):
                self.put(big, s + bw / 2, z)
                s += bw
            if rem > 5:
                k = max(1, int(math.ceil(rem / sw_)))
                each = rem / k
                for _ in range(k):
                    self.put(small, s + each / 2, z, scale=(1, each / sw_, 1))
                    s += each


def build(spec):
    side = spec['side']
    W = spec['y1'] - spec['y0']
    if side == 'W':
        f = Facade(spec['id'], (1050, spec['y0']), (0, 1), 0, mat(spec['brick']), mat('metal_trim_black'))
    else:
        f = Facade(spec['id'], (2480, spec['y1']), (0, -1), 180, mat(spec['brick']), mat('metal_trim_black'))
    # terreo
    mods = [STORE[m] for m in spec['ground']]
    used = sum(w for _, w in mods)
    pier = (W - used) / 2.0
    f.wall(0, pier, 0, GROUND_H)
    f.wall(W - pier, W, 0, GROUND_H)
    s = pier
    shut = spec.get('shut', [])
    black = mat('black_interior')
    for k, (mesh, mw) in enumerate(mods):
        f.put(mesh, s + mw / 2, 0)
        # fundo da loja: parede escura a 2,5 m
        bw = f.put('Walls_Grounds/plane_wall_3x3', s, 0, -250, (1, mw / 450.0, GROUND_H / 450.0), recolor=False)
        if black:
            bw.static_mesh_component.set_material(0, black)
        if k < len(shut) and shut[k]:
            f.put('Store_fronts/store_front_shutters_4x1_a', s + mw / 2, 0, -30, (1, mw / 600.0, 1))
        s += mw
    # andares de cima
    nwin = int(W // 300)
    rem = (W - nwin * 300) / 2.0
    for fl in range(1, spec['floors']):
        z = GROUND_H + (fl - 1) * FLOOR_H
        f.wall(0, rem, z, z + FLOOR_H)
        f.wall(W - rem, W, z, z + FLOOR_H)
        for k in range(nwin):
            f.put('Upper_Brick_Wndws/' + WIN[spec['win']], rem + k * 300, z)
    ztop = GROUND_H + (spec['floors'] - 1) * FLOOR_H
    f.trims(W, ztop, spec['trim'])
    # escada de incendio na frente, na coluna de janelas 'fire' (-1 = a ultima no sentido da fachada)
    if spec.get('fire') is not None:
        k = spec['fire'] % nwin
        sc = rem + k * 300 + 150
        for fl in range(1, spec['floors']):
            z = GROUND_H + (fl - 1) * FLOOR_H + 15
            f.put('Upper_Deco/deco_fire_escape_balcony', sc, z, 0, recolor=False)
            f.put('Upper_Deco/deco_fire_escape_ladder', sc - 60, z - FLOOR_H + 15 if fl > 1 else z - 230, 30, recolor=False)
        f.put('Upper_Deco/deco_fire_escape_ladder_top', sc - 60, ztop + 15, 30, recolor=False)
    # toldo sobre o primeiro modulo de vitrine
    if spec.get('awning'):
        cloth = mat({'blue': 'cloth_intact_clr_pckr_blue', 'red': 'cloth_intact_clr_pckr_red',
                     'red_torn': 'cloth_torn_clr_pckr_red', 'blue_torn': 'cloth_torn_clr_pckr_blue'}[spec['awning']])
        mesh = 'Building_Deco/deco_store_awning_torn_4x1' if 'torn' in spec['awning'] else 'Building_Deco/deco_store_awning_intact_4x1'
        f.put(mesh, pier + mods[0][1] / 2, 200, 0, extra=cloth)
    # fachada lateral de esquina (so tijolo e janelas; porta lateral entra na fase do beco)
    if spec.get('corner'):
        if side == 'W':
            depth = 1050 - (-1500)
            if spec['corner'] == 'N':
                g = Facade(spec['id'] + '_side', (1048, spec['y1'] + 2), (-1, 0), 90, f.brick, f.trim)
            else:
                g = Facade(spec['id'] + '_side', (-1500, spec['y0'] - 2), (1, 0), -90, f.brick, f.trim)
        else:
            depth = 5500 - 2480
            if spec['corner'] == 'N':
                g = Facade(spec['id'] + '_side', (5500, spec['y1'] + 2), (-1, 0), 90, f.brick, f.trim)
            else:
                g = Facade(spec['id'] + '_side', (2480, spec['y0'] - 2), (1, 0), -90, f.brick, f.trim)
        g.wall(0, depth, 0, GROUND_H)
        nw = int(depth // 300)
        r = (depth - nw * 300) / 2.0
        for fl in range(1, spec['floors']):
            z = GROUND_H + (fl - 1) * FLOOR_H
            g.wall(0, r, z, z + FLOOR_H)
            g.wall(depth - r, depth, z, z + FLOOR_H)
            for k in range(nw):
                g.put('Upper_Brick_Wndws/' + WIN[spec['win']], r + k * 300, z)
        g.trims(depth, ztop, spec['trim'])
    return f.n


def run(only=None):
    les.set_current_level_by_name('L_Library_Street')
    ids = [b['id'] for b in BUILDINGS if not only or b['id'] in only]
    gone = 0
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        if l.startswith('BK_') and l.split('_')[1] in ids:
            eas.destroy_actor(a)
            gone += 1
    total = 0
    for b in BUILDINGS:
        if b['id'] in ids:
            total += build(b)
    les.set_current_level_by_name('L_Library')
    print('apagados', gone, 'colocados', total, ids)


run(globals().get('ONLY'))
