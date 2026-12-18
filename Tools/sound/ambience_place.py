"""Poe o ator Ambience (BP_Ambience) na L_Library, pasta Gameplay, e salva so o mapa. Idempotente."""
import unreal
es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.set_current_level_by_name('L_Library')
cls = unreal.load_class(None, '/Game/Library/Blueprints/BP_Ambience.BP_Ambience_C')
have = [a for a in es.get_all_level_actors() if a.get_class() == cls]
if not have:
    a = es.spawn_actor_from_class(cls, unreal.Vector(0, 0, 300))
    a.set_actor_label('Ambience'); a.set_folder_path('Gameplay')
    print('spawned', a.get_path_name())
else:
    print('exists', [x.get_path_name() for x in have])
dirty = [str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
mdirty = [str(p.get_path_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
print('dirty content', dirty); print('dirty maps', mdirty)
pk = unreal.load_package('/Game/Library/Maps/L_Library')
print('save', unreal.EditorLoadingAndSavingUtils.save_packages([pk], True))
