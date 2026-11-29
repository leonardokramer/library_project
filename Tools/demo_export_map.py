"""Exporta TODOS os atores de malha, decalques e luzes do mapa aberto para Saved/DemoBuildings/<NOME>.json,
no mesmo formato do Tools/demo_export.py (lido pelo Tools/demo_place.py). Feito para o diner Double Triangle
(/Game/DoubleTriangle/Maps/Demonstration): defina NAME antes de exec, ou o padrao e 'DoubleTriangle'.
"""
import unreal, json, os

OUT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\DemoBuildings'
NAME = globals().get('NAME', 'DoubleTriangle')


def tr(t):
    l, r, s = t.translation, t.rotation.rotator(), t.scale3d
    return [l.x, l.y, l.z, r.pitch, r.yaw, r.roll, s.x, s.y, s.z]


def run():
    os.makedirs(OUT, exist_ok=True)
    items = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor):
            c = a.static_mesh_component
            if not c.static_mesh:
                continue
            mats = [(c.get_material(i).get_path_name() if c.get_material(i) else None) for i in range(c.get_num_materials())]
            items.append(dict(t='sm', mesh=c.static_mesh.get_path_name(), mats=mats, x=tr(a.get_actor_transform()),
                              label=a.get_actor_label()))
        elif isinstance(a, unreal.DecalActor):
            m = a.decal.get_decal_material()
            items.append(dict(t='decal', mat=m.get_path_name() if m else None,
                              size=list(a.decal.get_editor_property('decal_size').to_tuple()), x=tr(a.get_actor_transform())))
        elif isinstance(a, (unreal.RectLight, unreal.PointLight, unreal.SpotLight)):
            lc = a.light_component
            col = lc.get_editor_property('light_color')
            d = dict(t='light', cls=type(a).__name__, x=tr(a.get_actor_transform()), intensity=lc.intensity,
                     color=[col.r, col.g, col.b], radius=lc.get_editor_property('attenuation_radius'))
            if isinstance(a, unreal.RectLight):
                d['w'] = lc.get_editor_property('source_width')
                d['h'] = lc.get_editor_property('source_height')
            if isinstance(a, unreal.SpotLight):
                d['outer'] = lc.get_editor_property('outer_cone_angle')
            items.append(d)
    json.dump(items, open(os.path.join(OUT, NAME + '.json'), 'w'))
    print('exportado', NAME, len(items), 'luzes', sum(1 for i in items if i['t'] == 'light'))


run()
