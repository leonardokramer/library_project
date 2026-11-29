"""Tijolo pintado nas paredes LATERAIS de fora da livraria (2026-11-29). Nao muda o predio: poe uma copia de cada
parede lateral 4 cm para fora (rotulos 'LS_', subnivel L_Library_Street) com o MI_Town_LibBrick. Idempotente."""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
brick = unreal.load_asset('/Game/Library/Materials/Town/M_Town_WorldBrick')   # tijolo pelo mundo (o UV das paredes da Stationer esticava o MI)
for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith('LS_'):
        eas.destroy_actor(a)
src = []
for a in eas.get_all_level_actors():
    try:
        lvl = a.get_outer().get_outer().get_name()
    except Exception:
        continue
    if lvl != 'L_Library' or not isinstance(a, unreal.StaticMeshActor) or 'Wall' not in a.get_actor_label():
        continue
    o, e = a.get_actor_bounds(False)
    if e.y < 30 and e.x > 80 and abs(o.y) > 400:   # parede fina no eixo Y, longe do centro: lateral
        src.append((a, 1 if o.y > 0 else -1))
les.set_current_level_by_name('L_Library_Street')
n = 0
for a, sgn in src:
    p = a.get_actor_location(); r = a.get_actor_rotation(); s = a.get_actor_scale3d()
    b = eas.spawn_actor_from_object(a.static_mesh_component.static_mesh, unreal.Vector(p.x, p.y + sgn * 4.0, p.z), r)
    b.set_actor_scale3d(s)
    c = b.static_mesh_component
    for i in range(c.get_num_materials()):
        c.set_material(i, brick)
    b.set_actor_label('LS_%s_%s' % ('N' if sgn > 0 else 'S', a.get_actor_label()))
    b.set_folder_path('Town/LibSide')
    n += 1
les.set_current_level_by_name('L_Library')
print('paredes laterais', n, [x.get_actor_label() for x, _ in src][:20])
