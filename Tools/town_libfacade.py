"""Volta a fachada ORIGINAL da livraria (2026-11-28, pedido do usuario).
As tentativas de trocar a frente (tijolo do kit 'LF_' e o trecho do Building_05 'DB_LIB_') foram reprovadas:
a livraria fica do tamanho e com as janelas que tem; so se decora em cima disso, com plano aprovado antes.
Este script apaga LF_ e DB_LIB_ e recoloca as pecas originais do Blender (FC_: cornija, pilastras, toldo verde;
a faixa e as letras do letreiro nao foram tiradas). A caixa de devolucao azul (PR_BookReturn) fica fora:
o usuario achou feia.
Rodar: py "<projeto>/Tools/town_libfacade.py"
"""
import unreal

MESH_DIR = '/Game/Library/Meshes/Town'
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def run():
    n = 0
    for a in eas.get_all_level_actors():
        l = a.get_actor_label()
        if l.startswith('LF_') or l.startswith('DB_LIB_') or l in ('FC_SM_Lib_Cornice', 'FC_Pilaster_N', 'FC_Pilaster_S', 'FC_SM_Lib_Awning'):
            eas.destroy_actor(a)
            n += 1
    les.set_current_level_by_name('L_Library_Street')

    def put(name, loc, label=None):
        a = eas.spawn_actor_from_object(unreal.load_asset(MESH_DIR + '/' + name), unreal.Vector(*loc), unreal.Rotator(0, 0, 0))
        a.set_actor_label('FC_' + (label or name))
        a.set_folder_path('Town/Facade')

    WX = 1050
    put('SM_Lib_Cornice', (WX, 0, 0))
    put('SM_Lib_Pilaster', (WX, -450, 0), 'Pilaster_S')
    put('SM_Lib_Pilaster', (WX, 450, 0), 'Pilaster_N')
    put('SM_Lib_Awning', (WX, 0, 0))
    les.set_current_level_by_name('L_Library')
    print('apagados', n, '; fachada original recolocada')


run()
