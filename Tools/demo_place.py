"""Coloca predios prontos do demo do Modular Building Set (exportados por Tools/demo_export.py) na nossa rua,
inteiros, sem remontar. Subnivel L_Library_Street, rotulos 'DB_<lote>_'. Idempotente por lote.
PLACES: lote -> (predio, yaw, (canto_demo_x, canto_demo_y), (destino_x, destino_y)): o canto do predio no demo
vai para o destino depois de girar 'yaw' graus em volta dele.
Rodar: py "<projeto>/Tools/demo_place.py"   (ou ONLY = ['W4'] antes de exec)
"""
import unreal, json, math, os

SRC = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\DemoBuildings'
# lote -> lista de (pasta do predio, yaw, canto no demo, destino). Os cantos sao pontos da linha das vitrines.
PLACES = {
    # 2026-11-29 (noite): quadra refeita so com predios BAIXOS (cidade pequena: 2-5 andares), validada por Tools/town_validate.py
    # oeste (frente +X em X 1050), de norte para sul
    'W1': [('Building_02_B', 90, (-1033, 4000), (1050, 3300))],       # esquina da Elm, 4-5 andares; beco de servico de ~4 m ate a livraria
    'W4': [('Building_05_A', 0, (4485, 6160), (1050, -526))],          # 3 andares, ENCOSTADO na pilastra sul da livraria (Y -474; validador: 0 cm)
    'W6': [('Building_01_A', 0, (-1100, -1500), (1050, -4385))],       # esquina da Church St, 5 andares; terreno baldio entre W4 e W6
    # hotel na esquina noroeste da Elm com a Main (fase B, 2026-11-29): fachada em X 1050, Y 4685..7000
    'N1': [('Building_01_A', 0, (-1100, -1500), (1050, 7000))],
    # fase B, N2/N3 (2026-11-29): testados Building_03_A/03_B e DESCARTADOS (predios de apartamento de 4-5 andares, sem vitrine,
    # e a Main St termina em Y ~7200: ficavam alem do fim da rua). Antes de N2/N3 e preciso estender a rua para o norte.
    'N2': [],
    'N3': [],
    # leste (frente -X em X 2480), de norte para sul (o King Wash recuado com estacionamento fica ao norte, subnivel)
    'E2': [('Building_05_B', 0, (7480, 2220), (2480, 105))],           # 3 andares, em frente a porta da livraria (fachada yaw 180 do demo)
    'E3': [],                                                           # estacionamento aberto (deixa ver a torre da igreja)
    'E4': [('Building_05_C', 0, (-4590, 11212), (2480, -4300))],       # esquina da Church St, 3 andares
}
REMOVE_ALL_GENERATED = True   # tira todos os predios montados a mao (BK_)

SKIP = ('Rubble_Piles',)   # entulho do demo (tem neve; a nossa rua e julho)
_DARK = '/Game/Library/Materials/Town/M_Town_WindowDark.M_Town_WindowDark'
# vidros: o opaco reflete a nevoa clara e o translucido fica branco dentro do LocalFog -> vidro escuro nosso
MAT_SWAP = {'/Game/ModularBuildingSet/materials/Glass/Glass_Opaque.Glass_Opaque': _DARK,
            '/Game/ModularBuildingSet/materials/Glass/Glass.Glass': _DARK,
            '/Game/ModularBuildingSet/materials/Glass/Glass_Cracked.Glass_Cracked': '/Game/ModularBuildingSet/materials/Glass/Glass_Opaq_Cracked.Glass_Opaq_Cracked'}

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
_c = {}


def asset(p):
    if p and p not in _c:
        _c[p] = unreal.load_asset(p)
    return _c.get(p)


def place(lot, bld, yaw, piv, dst, filt=None):
    items = json.load(open(os.path.join(SRC, bld + '.json')))
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    n = 0
    for it in items:
        x, y, z, p, yw, r, s1, s2, s3 = it['x']
        if filt:
            if 'y' in filt and not (filt['y'][0] <= y <= filt['y'][1]):
                continue
            if 'x' in filt and not (filt['x'][0] <= x <= filt['x'][1]):
                continue
            name = it.get('mesh') or it.get('mat') or ''
            if any(k in name for k in filt.get('drop', ())):
                continue
            if 'decal_min_z' in filt and (it['t'] == 'decal' or 'Decals_Stickers' in name) and z < filt['decal_min_z']:
                continue
        dx, dy = x - piv[0], y - piv[1]
        loc = unreal.Vector(dst[0] + dx * cy - dy * sy, dst[1] + dx * sy + dy * cy, z)
        rot = unreal.Rotator(roll=r, pitch=p, yaw=yw + yaw)
        if it['t'] == 'sm' and any(k in it['mesh'] for k in SKIP):
            continue
        # nada dos predios do demo dentro da livraria (o toldo rasgado do 05_A atravessava a parede sul)
        if -950 < loc.x < 1110 and -520 < loc.y < 640 and loc.z < 800:
            continue
        if it['t'] == 'light':
            cls = {'RectLight': unreal.RectLight, 'PointLight': unreal.PointLight, 'SpotLight': unreal.SpotLight}[it['cls']]
            a = eas.spawn_actor_from_class(cls, loc, rot)
            lc = a.light_component
            lc.set_intensity(it['intensity'])
            lc.set_light_color(unreal.LinearColor(*it['color'], 1.0))
            lc.set_editor_property('attenuation_radius', it['radius'])
            if 'w' in it:
                lc.set_editor_property('source_width', it['w'])
                lc.set_editor_property('source_height', it['h'])
            if 'outer' in it:
                lc.set_editor_property('outer_cone_angle', it['outer'])
            n += 1
            a.set_actor_label('DB_%s_%s_%04d' % (lot, bld[:14], n))
            a.set_folder_path('Town/Demo/%s_%s' % (lot, bld))
            continue
        if it['t'] == 'sm':
            a = eas.spawn_actor_from_object(asset(it['mesh']), loc, rot)
            if not a:
                continue
            c = a.static_mesh_component
            for i, m in enumerate(it['mats']):
                if m:
                    c.set_material(i, asset(MAT_SWAP.get(m, m)))
        else:
            a = eas.spawn_actor_from_class(unreal.DecalActor, loc, rot)
            if it['mat']:
                a.decal.set_decal_material(asset(it['mat']))
            a.decal.set_editor_property('decal_size', unreal.Vector(*it['size']))
        a.set_actor_scale3d(unreal.Vector(s1, s2, s3))
        n += 1
        a.set_actor_label('DB_%s_%s_%04d' % (lot, bld[:14], n))
        a.set_folder_path('Town/Demo/%s_%s' % (lot, bld))
    return n


def run(only=None):
    les.set_current_level_by_name('L_Library_Street')
    lots = [k for k in PLACES if not only or k in only]
    gone = 0
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        if (l.startswith('DB_') and l.split('_')[1] in lots) or (REMOVE_ALL_GENERATED and l.startswith('BK_')):
            eas.destroy_actor(a)
            gone += 1
    total = 0
    for k in lots:
        for part in PLACES[k]:
            total += place(k, *part)
    les.set_current_level_by_name('L_Library')
    print('apagados', gone, 'colocados', total, lots)


run(globals().get('ONLY'))
