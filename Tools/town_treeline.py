"""Linha de pinheiros em volta da cidade (entre as casas e a caixa de nevoa), para o horizonte parecer
preenchido (mata ao fundo, silhuetas na nevoa). L_Library_Street, rotulos 'TL_'. Sem sombra e sem vento.
Idempotente e deterministico (semente fixa). Rodar: py "<caminho>/town_treeline.py"
"""
import unreal, random, math, traceback
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\town_treeline.log'
TREES = ('SM_Spruce_Tree_NN_01d', 'SM_Spruce_Tree_NN_01f', 'SM_Spruce_Tree_NN_01g', 'SM_Spruce_Tree_NN_01i')
# faixas (x0, x1, y0, y1, quantidade): fora das ruas e das casas, dentro da caixa (X -4100..9100, Y +-9200)
BANDS = [   # 2026-11-29: refeito para a quadra nova (igreja em X 5230..11113, Y -4827..3; trailer em X <-500, Y <-8667)
    (-3800, 8800, 7300, 8800, 26),     # norte, atras das casas da Elm Street
    (-300, 8800, -9800, -7700, 26),    # sul, alem da Church St (fecha a ponta sul da Main)
    (-3800, -2600, -9800, -7000, 6),   # sudoeste, ao lado do trailer
    (6800, 8900, 300, 7000, 8),        # leste, ao norte da igreja (atras do King Wash)
    (5500, 8900, -6200, -5100, 6),     # leste, ao sul da igreja
    (-1800, 1100, 4500, 7200, 9),      # canto noroeste da Elm com a Main (entre a Main e a casa A)
    (2350, 3050, 4500, 7000, 4),       # canto nordeste (entre a Main e a casa C)
    (-7900, -7450, -6550, 3150, 22),   # oeste da Widow St (2026-11-29): fecha o lado sem casas (R2.x nao feitas) e esconde a borda do chao em X -8000
]
ROADS = [(1250, 2300)]   # a Main St continua na nevoa: nada de arvore no leito da rua
# predios que ocupam parte das faixas (x0, x1, y0, y1, com folga de ~1,5 m): hotel N1
EXCLUDE = [(-1550, 1200, 4550, 7150),
           (-7400, -2300, -6800, 3350),    # Fase C: Widow St (leito, calcadas) e lotes leste R1.1..R1.4 (casas E..H)
           (-8000, -3000, -7600, -6650),   # extensao da Church St ate a Widow
           (-8000, -2300, 3250, 4150)]     # extensao da Elm St ate a Widow

def log(*a):
    with open(LOG, 'a') as f:
        f.write(' '.join(str(x) for x in a) + '\n')

def run():
    open(LOG, 'w').close()
    random.seed(1996)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    paths = {str(a.asset_name): str(a.package_name) for a in ar.get_assets_by_path('/Game/MERIDIAN/VOL55_KingWashStrip/Meshes/NN', recursive=True)}
    meshes = [unreal.load_asset(paths[t]) for t in TREES if t in paths]
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    les.set_current_level_by_name('L_Library_Street')
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('TL_'):
            eas.destroy_actor(a)
    n = 0
    for x0, x1, y0, y1, k in BANDS:
        for i in range(k):
            sm = random.choice(meshes); b = sm.get_bounding_box()
            s = random.uniform(1.0, 1.6)
            x = random.uniform(x0, x1); y = random.uniform(y0, y1)
            if any(r0 < x < r1 for r0, r1 in ROADS):
                continue
            if any(e0 < x < e1 and f0 < y < f1 for e0, e1, f0, f1 in EXCLUDE):
                continue
            a = eas.spawn_actor_from_object(sm, unreal.Vector(x, y, -11 - b.min.z * s), unreal.Rotator(roll=0, pitch=0, yaw=random.uniform(0, 360)))
            a.set_actor_scale3d(unreal.Vector(s, s, s))
            a.set_actor_label('TL_Spruce'); a.set_folder_path('Town/Treeline')
            c = a.static_mesh_component
            c.set_cast_shadow(False)
            c.set_editor_property('evaluate_world_position_offset', False)
            n += 1
    # tira as arvores cuja copa encosta em predio pronto (DB_) ou em objeto de quintal/carro (2026-11-29)
    def box(a):
        o, e = a.get_actor_bounds(True); return (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y)
    keys = ('Dog_House', 'Wooden_Palette', 'Old_Bike', 'SM_Car_')
    obst = [box(a) for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh
            and (a.get_actor_label().startswith('DB_') or any(k in a.static_mesh_component.static_mesh.get_name() for k in keys))]
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('TL_'):
            b = box(a)
            if any(min(b[1], c[1]) - max(b[0], c[0]) > 5 and min(b[3], c[3]) - max(b[2], c[2]) > 5 for c in obst):
                eas.destroy_actor(a); n -= 1
    les.set_current_level_by_name('L_Library')
    unreal.EditorLoadingAndSavingUtils.save_packages([p for p in list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()) if p.get_name().startswith('/Game/Library')], True)
    log('trees', n, 'meshes', len(meshes))

try:
    run()
except Exception:
    log(traceback.format_exc())
