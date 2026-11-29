"""Salva so o que e nosso (/Game/Library) e FORCA o subnivel da rua (edicoes por Python nem sempre marcam o
subnivel como alterado: aconteceu em 2026-11-29). Lista o que ficou sujo de terceiros (nunca salva)."""
import unreal
L = unreal.EditorLoadingAndSavingUtils
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
dm = L.get_dirty_map_packages(); dc = L.get_dirty_content_packages()
ours = [p for p in dm + dc if p.get_name().startswith('/Game/Library')]
for a in eas.get_all_level_actors():
    pk = a.get_outermost()
    if pk.get_name().startswith('/Game/Library/Maps/Town/L_Library_Street') and pk not in ours:
        ours.append(pk); break
print('salvos', L.save_packages(ours, False), [p.get_name() for p in ours])
print('sujos de terceiros (NAO salvos):', [p.get_name() for p in dm + dc if not p.get_name().startswith('/Game/Library')])
