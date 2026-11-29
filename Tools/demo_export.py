"""Exporta os predios prontos do mapa de demonstracao do Modular Building Set para JSON
(Saved/DemoBuildings/<pasta>.json): malha, transform, materiais por slot; decalques com material e tamanho.
Rodar com o /Game/ModularBuildingSet/Demo_Scene aberto: py "<projeto>/Tools/demo_export.py"
Os predios sao copiados para a nossa rua inteiros (sem remontar) pelo Tools/demo_place.py.
"""
import unreal, json, os, collections

OUT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\DemoBuildings'
SKIP_MESH = ('sign_store',)   # placas de loja com letreiro chines: ficam de fora


def key_of(folder):
    p = folder.split('/')
    if p[0] == 'Buildings' and len(p) >= 3:
        return p[2] if '/Z_Propping' not in folder else p[2] + '_' + folder.split('/Z_Propping')[1].split('/')[0]
    if p[0] == 'Z_Propping' and len(p) >= 2:
        return 'ZP' + p[1].replace('Z_Propping', '')
    return None


def tr(t):
    l, r, s = t.translation, t.rotation.rotator(), t.scale3d
    return [l.x, l.y, l.z, r.pitch, r.yaw, r.roll, s.x, s.y, s.z]


def run():
    os.makedirs(OUT, exist_ok=True)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    G = collections.defaultdict(list)
    skipped = 0
    for a in eas.get_all_level_actors():
        k = key_of(str(a.get_folder_path()))
        if not k:
            continue
        if isinstance(a, unreal.StaticMeshActor):
            c = a.static_mesh_component
            sm = c.static_mesh
            if not sm:
                continue
            if any(s in sm.get_name() for s in SKIP_MESH):
                skipped += 1
                continue
            mats = [(c.get_material(i).get_path_name() if c.get_material(i) else None) for i in range(c.get_num_materials())]
            G[k].append(dict(t='sm', mesh=sm.get_path_name(), mats=mats, x=tr(a.get_actor_transform())))
        elif isinstance(a, unreal.DecalActor):
            d = a.decal
            m = d.get_decal_material()
            if m and 'sign' in m.get_name().lower():
                skipped += 1
                continue
            G[k].append(dict(t='decal', mat=m.get_path_name() if m else None,
                             size=[d.decal_size.x, d.decal_size.y, d.decal_size.z], x=tr(a.get_actor_transform())))
    for k, items in G.items():
        json.dump(items, open(os.path.join(OUT, k + '.json'), 'w'))
    print('exportados', {k: len(v) for k, v in G.items()}, 'placas puladas', skipped)


run()
