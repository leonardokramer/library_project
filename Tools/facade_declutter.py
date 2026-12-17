"""Fachada sem enfeites soltos (2026-12-17, pedido do usuario depois do teste): tira o adesivo de preco que
flutuava (LD_Price, dos caixotes que ja sairam), o cartao de horario e o letreiro dourado do vidro (ficavam
atras dos caixilhos de madeira) e as duas arandelas da porta com as luzes delas. Idempotente.
O town_libdecor.py e o town_props.py nao recriam mais essas pecas. Rodar pelo vigia."""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LABELS = ('LD_Price', 'LD_Hours', 'LD_Glass_Glass_Books', 'LD_Glass_Glass_Est',
          'PR_DoorLantern_01', 'PR_DoorLantern_03', 'PR_DoorLanternLight_02', 'PR_DoorLanternLight_04')
gone, pkgs = [], set()
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label() in LABELS:
        pkgs.add(a.get_outer().get_outer().get_path_name())
        gone.append(a.get_actor_label())
        eas.destroy_actor(a)
saved = []
for p in pkgs:
    if p.endswith('L_Library_Street'):
        lvl = unreal.load_object(None, p)
        unreal.EditorLoadingAndSavingUtils.save_packages([lvl.get_outermost()], True)
        saved.append(p)
open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\facade_declutter.log', 'w').write('apagados %s\npacotes %s\nsalvos %s' % (gone, sorted(pkgs), saved))
