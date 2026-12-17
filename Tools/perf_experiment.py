"""Experimentos de desempenho SÓ no mundo do PIE (nada é salvo).

Saved/perf_exp.txt diz o que aplicar (pode acumular, separado por vírgula):
  props_noshadow  - tira a sombra das miudezas do Stationer (canetas, tintas, cadernos, lápis...)
  books_noshadow  - tira a sombra dos livros (BP_Book e livros decorativos)
  trio_one        - nos grupos de 3 spots (Light_12..42), só o primeiro faz sombra
  lights_noshadow - nenhuma luz local da loja faz sombra (teto do ganho possível)
  cvar:<comando>  - roda um comando de console no PIE (ex.: cvar:r.MegaLights.EnableForProject 1)
                    ⚠️ cvars continuam valendo no editor depois do PIE: desfaça.
"""
import unreal, os

ROOT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved'
W = unreal.UnrealEditorSubsystem().get_game_world()
modes = [s.strip() for s in open(os.path.join(ROOT, 'perf_exp.txt')).read().split(',') if s.strip()]
for m in [m for m in modes if m.startswith('cvar:')]:
    unreal.SystemLibrary.execute_console_command(W, m[5:])
    print('cvar', m[5:])
modes = [m for m in modes if not m.startswith('cvar:')]
SMALL = ('SM_Pen_', 'SM_Pencil', 'SM_PaintContainer', 'SM_Notebook_', 'SM_Marker', 'SM_Brush',
         'SM_Eraser', 'SM_Scissors', 'SM_Ruler', 'SM_Tape', 'SM_Paper', 'SM_Sticker', 'SM_Crayon')

def in_shop(p):
    return -760 <= p.x <= 1050 and -470 <= p.y <= 470

n = {m: 0 for m in modes}
for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
    if 'props_noshadow' in modes or 'books_noshadow' in modes:
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            m = c.get_editor_property('static_mesh')
            if m is None or not in_shop(c.get_world_location()):
                continue
            nm = m.get_name()
            if 'props_noshadow' in modes and nm.startswith(SMALL):
                c.set_cast_shadow(False); n['props_noshadow'] += 1
            if 'books_noshadow' in modes and (nm.startswith('SM_Book') ):
                c.set_cast_shadow(False); n['books_noshadow'] += 1
    lab = a.get_actor_label()
    for c in a.get_components_by_class(unreal.LocalLightComponent):
        if not in_shop(c.get_world_location()):
            continue
        if 'lights_noshadow' in modes:
            c.set_cast_shadows(False); n['lights_noshadow'] += 1
        elif 'trio_one' in modes and isinstance(c, unreal.SpotLightComponent) and lab.startswith('Light_') \
                and c.get_name() in ('SpotLight1', 'SpotLight2', 'SpotLight3') and lab != 'Light_35':
            c.set_cast_shadows(False); n['trio_one'] += 1
        elif 'trio_one' in modes and lab == 'Light_35' and c.get_name() in ('SpotLight2', 'SpotLight3'):
            c.set_cast_shadows(False); n['trio_one'] += 1
print('applied', n)
