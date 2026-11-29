"""Variedade entre os predios prontos do Modular Building Set (2026-11-29): troca materiais POR INSTANCIA (nao edita
assets do pacote) para que os tres predios da familia 05 nao parecam copia um do outro: tijolo, azulejo da base e
metal das esquadrias de cada lote. Rodar DEPOIS do Tools/demo_place.py (que recoloca os materiais originais).
"""
import unreal
B = '/Game/ModularBuildingSet/materials/'
REMAP = {
    # lote: {material original: material novo}
    'W4': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/bricks_red',                 # vizinho da livraria: tijolo vermelho
           'Bricks_Tiles/tile_trim___default': 'Bricks_Tiles/tile_trim_color_green',
           'Metal/metal_trim_white': 'Metal/metal_trim_green'},
    'E2': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_dark_red',     # em frente a porta: tijolo escuro, base preta
           'Bricks_Tiles/tile_trim___default': 'Bricks_Tiles/tile_trim_color_black',
           'Metal/metal_trim_white': 'Metal/metal_trim_black'},
    'E4': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_beige',        # esquina da Church St: tijolo amarelo
           'Bricks_Tiles/tile_trim___default': 'Bricks_Tiles/tile_trim_color_white',
           'Metal/metal_trim_white': 'Metal/metal_trim_light_grey'},
}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cache = {}


def mat(p):
    full = B + p
    if full not in cache:
        cache[full] = unreal.load_asset(full)
    return cache[full]


n = 0
for a in eas.get_all_level_actors():
    l = a.get_actor_label()
    if not l.startswith('DB_') or not isinstance(a, unreal.StaticMeshActor):
        continue
    lot = l.split('_')[1]
    if lot not in REMAP:
        continue
    c = a.static_mesh_component
    for i in range(c.get_num_materials()):
        m = c.get_material(i)
        if not m:
            continue
        key = m.get_path_name().split('.')[0].replace(B, '')
        if key in REMAP[lot]:
            new = mat(REMAP[lot][key])
            if new and new != m:
                c.set_material(i, new)
                n += 1
print('materiais trocados', n)
