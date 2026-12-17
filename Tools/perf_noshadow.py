"""Tira a sombra das miudezas do Stationer e dos livros dentro da loja (por instância).

Rodar pelo vigia no mundo do editor (sem PIE). Idempotente. Não mexe em assets,
só nos componentes dos atores da cena. Grava Saved/perf_noshadow.txt com as
contagens e os pacotes de nível alterados. Para salvar: perf_noshadow.py save
(via Saved/perf_noshadow_save.txt = 1).

Motivo: veja docs/PERFORMANCE.md (cada malha sem Nanite com sombra é redesenhada
na CPU para cada uma das 72 luzes da loja; ~12 ms por quadro).
"""
import unreal, os, collections

ROOT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved'
W = unreal.UnrealEditorSubsystem().get_editor_world()
SMALL = ('SM_Pen_', 'SM_Pencil', 'SM_PaintContainer', 'SM_Notebook_', 'SM_Marker', 'SM_Brush',
         'SM_Eraser', 'SM_Scissors', 'SM_Ruler', 'SM_Tape', 'SM_Paper', 'SM_Sticker', 'SM_Crayon')
BOOK = ('SM_Book_', 'SM_BookX_')  # cuidado: 'SM_Book' sozinho pega as estantes (SM_Bookshelf_*)
SHELF = ('SM_Bookshelf', 'SM_Booshelf')  # estantes: sombra sempre ligada (conserta a 1ª passada)


def in_shop(p):
    return -760 <= p.x <= 1050 and -470 <= p.y <= 470


cnt = collections.Counter()
levels = set()
for a in unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor):
    touched = False
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m = c.get_editor_property('static_mesh')
        if m is None or not in_shop(c.get_world_location()):
            continue
        nm = m.get_name()
        if nm.startswith(SHELF):
            # sem notificar: cada PostEditChange roda o construction script de novo e
            # reaplica o valor antigo das outras peças (vaivém)
            if not c.get_editor_property('cast_shadow'):
                if not touched:
                    a.modify(); touched = True
                c.modify()
                c.set_editor_property('cast_shadow', True,
                                      unreal.PropertyAccessChangeNotifyMode.NEVER)
                cnt['estante_restaurada'] += 1
            continue
        kind = 'miudeza' if nm.startswith(SMALL) else ('livro' if nm.startswith(BOOK) else None)
        if kind is None:
            continue
        if not c.get_editor_property('cast_shadow'):
            cnt[kind + '_ja'] += 1
            continue
        if not touched:
            a.modify()
            touched = True
        c.modify()
        c.set_editor_property('cast_shadow', False)
        cnt[kind] += 1
    if touched:
        levels.add(a.get_outer().get_outermost().get_name())

out = ['alterados: %s' % dict(cnt), 'pacotes: %s' % sorted(levels)]
flag = os.path.join(ROOT, 'perf_noshadow_save.txt')
if os.path.exists(flag):
    os.remove(flag)
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    out.append('mapas sujos: %s' % dirty)
    ours = [unreal.load_package(p) for p in dirty if p.startswith('/Game/Library/')]
    ok = unreal.EditorLoadingAndSavingUtils.save_packages(ours, False)
    out.append('salvos: %s -> %s' % ([p.get_name() for p in ours], ok))
open(os.path.join(ROOT, 'perf_noshadow.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))
