"""Ajustes de desempenho da cidade (2026-11-29, noite). Rodar DEPOIS de todos os scripts de montagem (eles recriam
as luzes). Idempotente.
- Luzes de fora (L_Library_Street e subniveis L_Town_*): affect_translucent_lighting desligado. Medido no
  BP_PerfDriver: a injecao das ~70 luzes no volume de luz de translucidos custava ~1,9 ms vista do balcao, e
  nada de fora depende disso (vidros e nevoa local nao precisam).
Subniveis L_Town_* sao salvos aqui (edicao por Python nao os marca como sujos).
"""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EL = unreal.EditorLoadingAndSavingUtils
pk = set()
n = 0
for a in eas.get_all_level_actors():
    lv = a.get_outermost().get_name()
    name = lv.split('/')[-1]
    if not (name == 'L_Library_Street' or name.startswith('L_Town_')):
        continue
    for c in a.get_components_by_class(unreal.LocalLightComponent):
        if c.get_editor_property('affect_translucent_lighting'):
            c.set_editor_property('affect_translucent_lighting', False)
            pk.add(lv); n += 1
print('luzes sem translucido', n, sorted(p.split('/')[-1] for p in pk))
if pk:
    print('salvo', EL.save_packages([unreal.load_package(p) for p in pk], False))
