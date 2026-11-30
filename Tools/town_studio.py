"""Estudio de catalogo (2026-11-29): fotografa materiais ou malhas isolados, longe da cidade, sem nevoa.
Uso pelo vigia (ed_watch): crie um .py que defina ITEMS e MODE e faca exec deste arquivo.
  MODE = 'materials' : ITEMS = ['/Game/.../MI_X', ...]  -> um plano de 4 x 4 m por material, visto de cima a 45 graus
  MODE = 'meshes'    : ITEMS = ['/Game/.../SM_X', ...]  -> a malha no chao, com um cubo de 1,8 m ao lado (escala humana)
  OUT  = pasta de saida (padrao Saved/TownCatalog/studio); as fotos saem com o nome do asset.
  CLEAN = True : so apaga o estudio (TMPSTUDIO_) e devolve a nevoa. Rode sempre no fim.
Nao rode com o Simulate/PIE ligado.
"""
import unreal, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools')
sys.path.insert(0, r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools')
import importlib, town_shot
importlib.reload(town_shot)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
G = globals()
OUT = G.get('OUT', r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\TownCatalog\studio')
X0, Y0, STEP = 0, 250000, 1500


def clean():
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith('TMPSTUDIO_'):
            eas.destroy_actor(a)
    for a in getattr(unreal, 'STUDIO_HID', []):
        try:
            a.set_is_temporarily_hidden_in_editor(False)
        except Exception:
            pass
    unreal.STUDIO_HID = []


clean()
if not G.get('CLEAN'):
    hid = []
    for a in eas.get_all_level_actors():
        if 'Fog' in a.get_class().get_name() or 'Fog' in a.get_actor_label():
            a.set_is_temporarily_hidden_in_editor(True)
            hid.append(a)
    unreal.STUDIO_HID = hid
    plane = unreal.load_asset('/Engine/BasicShapes/Plane')
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    shots = []
    for i, p in enumerate(G['ITEMS']):
        asset = unreal.load_asset(p)
        if not asset:
            print('falta', p)
            continue
        y = Y0 + i * STEP
        name = p.split('/')[-1].split('.')[0]
        if G.get('MODE', 'materials') == 'materials':
            a = eas.spawn_actor_from_object(plane, unreal.Vector(X0, y, 0), unreal.Rotator(0, 0, 0))
            a.set_actor_scale3d(unreal.Vector(4, 4, 1))
            a.static_mesh_component.set_material(0, asset)
            shots.append((name, (X0 - 380, y, 330), (-40, 0)))
        else:
            a = eas.spawn_actor_from_object(asset, unreal.Vector(X0, y, 0), unreal.Rotator(0, 0, 0))
            o, e = a.get_actor_bounds(False)
            a.set_actor_location(unreal.Vector(X0, y, -(o.z - e.z)), False, False)
            h = eas.spawn_actor_from_object(cube, unreal.Vector(X0, y + max(e.y, 50) + 60, 90), unreal.Rotator(0, 0, 0))
            h.set_actor_scale3d(unreal.Vector(0.4, 0.4, 1.8))
            h.set_actor_label('TMPSTUDIO_h%d' % i)
            r = max(e.x, e.y, e.z, 120)
            shots.append((name, (X0 - r * 2.6, y - r * 1.2, max(e.z, 90)), (-8, 25)))
        a.set_actor_label('TMPSTUDIO_%d' % i)
    os.makedirs(OUT, exist_ok=True)
    town_shot.OUTDIR = OUT
    town_shot.run(shots, w=640, h=400)
    print('fotos', len(shots), OUT)
