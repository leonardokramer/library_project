"""Exporta a caixa (bounds) de cada ator da cidade para Saved/TownCatalog/boxes.json (para desenhar a planta)."""
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
res = []
for a in eas.get_all_level_actors():
    try:
        lvl = a.get_outer().get_outer().get_name()
    except Exception:
        lvl = '?'
    if lvl == 'L_Lighting':
        continue
    lab = a.get_actor_label()
    if lvl == 'L_Library' and not any(k in lab for k in ('Wall', 'Column', 'Floor', 'Window', 'Door', 'Stair')):
        continue
    if not isinstance(a, (unreal.StaticMeshActor,)) and 'BP_' not in a.get_class().get_name():
        continue
    o, e = a.get_actor_bounds(True)
    if e.x > 20000 or e.y > 20000:
        continue
    m = ''
    if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh:
        m = a.static_mesh_component.static_mesh.get_name()
    res.append([lab, lvl, m, round(o.x - e.x), round(o.x + e.x), round(o.y - e.y), round(o.y + e.y), round(o.z - e.z), round(o.z + e.z)])
json.dump(res, open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\TownCatalog\boxes.json', 'w'))
print('boxes', len(res))
