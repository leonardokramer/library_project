"""Variedade entre os predios prontos do Modular Building Set (2026-11-29): troca materiais POR INSTANCIA (nao edita
assets do pacote) para que os tres predios da familia 05 nao parecam copia um do outro: tijolo, azulejo da base e
metal das esquadrias de cada lote. Rodar DEPOIS do Tools/demo_place.py. Decide pelo material ORIGINAL da malha (slot do StaticMesh), entao pode ser
rodado de novo sozinho.
"""
import unreal
B = '/Game/ModularBuildingSet/materials/'
REMAP = {
    # lote: {material original: material novo}
    'W4': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/bricks_red',                 # vizinho da livraria: tijolo vermelho
           'Metal/metal_trim_white': 'Metal/metal_trim_green'},
    'E2': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_dark_red',     # em frente a porta: tijolo escuro, base preta
           'Metal/metal_trim_white': 'Metal/metal_trim_black'},
    'N1': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_grey',          # hotel da esquina noroeste da Elm: tijolo cinza
           'Metal/metal_trim_white': 'Metal/metal_trim_black'},
    'N2': {'Bricks_Tiles/brick_wall_beige': 'Bricks_Tiles/brick_wall_red',     # locadora/cinema (familia 03: bege em cima, vermelho na base): vermelho em cima, base escura, esquadrias verdes
           'Bricks_Tiles/brick_wall_red': 'Bricks_Tiles/brick_wall_dark_red',
           'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_dark_red',
           'Metal/metal_trim_white': 'Metal/metal_trim_green'},
    'N3': {'Bricks_Tiles/brick_wall_beige': 'Bricks_Tiles/brick_wall_grey',    # oficina de esquina: tijolo cinza em cima, base vermelha, metal cinza
           'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_dark_red',
           'Metal/metal_trim_white': 'Metal/metal_trim_light_grey'},
    'E4': {'Bricks_Tiles/bricks_red': 'Bricks_Tiles/brick_wall_beige',        # esquina da Church St: tijolo amarelo
           'Metal/metal_trim_white': 'Metal/metal_trim_light_grey'},
}

# base das vitrines (2026-11-30): o azulejo do kit em cor escura. O concreto_trim que estava aqui era outra folha de
# acabamento: o UV das vitrines e medido para a folha do azulejo, entao caiam faixas misturadas (grega, moldura,
# listras), com cara de remendo (foto do usuario). Toda variante tile_trim (o nome do pckr tem dois sublinhados)
# vira a cor escura do lote: verde onde as esquadrias sao verdes, preto no resto.
TILE_DARK = {'W4': 'tile_trim_color_green'}
for _lot in ('E2', 'E4', 'W4', 'W1', 'W6', 'N1', 'N2', 'N3'):
    REMAP.setdefault(_lot, {})
    for _n in ('tile_trim___default', 'tile_trim__color_pckr', 'tile_trim_color_green', 'tile_trim_color_black',
               'tile_trim_color_white', 'tile_trim_color_red', 'tile_trim_color_blue'):
        REMAP[_lot]['Bricks_Tiles/' + _n] = 'Bricks_Tiles/' + TILE_DARK.get(_lot, 'tile_trim_color_black')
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
        orig = c.static_mesh.get_material(i) if c.static_mesh else None
        if not m or not orig:
            continue
        key = orig.get_path_name().split('.')[0].replace(B, '')
        if key in REMAP[lot]:
            new = mat(REMAP[lot][key])
            if new and new != m:
                c.set_material(i, new)
                n += 1
print('materiais trocados', n)
