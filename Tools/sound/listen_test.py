"""Cena para ouvir o ambiente (NAO salva o mapa): `setup` poe WalkOutTest_TEMP (porta aberta, sem clientes,
relogio normal travado em 21:50) e FlickerTest_TEMP (rajadas de luz piscando no terreo) e poe o relogio
as 21:00; `clean` desfaz. Uso pelo vigia com um .py que ajuste MODE antes do exec."""
import unreal
MODE = globals().get('MODE', 'setup')
es = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = es.get_all_level_actors()
clock = [a for a in acts if a.get_class().get_name() == 'BP_GameClock_C'][0]
for a in acts:
    if a.get_actor_label() in ('WalkOutTest_TEMP', 'FlickerTest_TEMP'):
        es.destroy_actor(a)
if MODE == 'setup':
    w = es.spawn_actor_from_class(unreal.load_class(None, '/Game/Library/Debug/BP_WalkOutTest.BP_WalkOutTest_C'), unreal.Vector(0, 0, -3000))
    w.set_actor_label('WalkOutTest_TEMP'); w.set_folder_path('Gameplay')
    w.set_editor_property('Speed', 2.0); w.set_editor_property('StopAt', 1310.0)
    f = es.spawn_actor_from_class(unreal.load_class(None, '/Game/Library/Debug/BP_FlickerTest.BP_FlickerTest_C'), unreal.Vector(0, 0, -3000))
    f.set_actor_label('FlickerTest_TEMP'); f.set_folder_path('Gameplay'); f.set_editor_property('Chance', 0.7)
    clock.set_editor_property('DebugStartMinutes', 1260.0)
else:
    clock.set_editor_property('DebugStartMinutes', 0.0)
print(MODE, 'DebugStartMinutes', clock.get_editor_property('DebugStartMinutes'))
