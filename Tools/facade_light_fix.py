"""Luzes da fachada que vazavam para dentro da livraria (2026-12-17).

As lanternas da porta (PR_DoorLanternLight_*) e os holofotes do letreiro
(PR_SignLampLight_*) eram luzes sem sombra: atravessavam a parede e acendiam o
teto da entrada e o piso/parede do mezanino junto da janela. Agora fazem sombra
(a parede bloqueia) e as lanternas têm raio menor. Idempotente. Rodar pelo vigia
no mundo do editor; salva o L_Library_Street.
"""
import unreal

W = unreal.UnrealEditorSubsystem().get_editor_world()
FIX = {
    'PR_DoorLanternLight': {'cast_shadows': True, 'attenuation_radius': 350.0},
    'PR_SignLampLight': {'cast_shadows': True},
}
pk = set()
n = 0
for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
    lab = a.get_actor_label()
    for pre, props in FIX.items():
        if not lab.startswith(pre):
            continue
        for c in a.get_components_by_class(unreal.LocalLightComponent):
            a.modify(); c.modify()
            for k, v in props.items():
                c.set_editor_property(k, v)
            n += 1
            pk.add(a.get_outer().get_outermost().get_name())
pkgs = [unreal.load_package(p) for p in sorted(pk)]
ok = unreal.EditorLoadingAndSavingUtils.save_packages(pkgs, False) if pkgs else None
print('luzes:', n, 'pacotes:', sorted(pk), 'salvo:', ok)
