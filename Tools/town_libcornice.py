"""Cornija da livraria com pecas do Modular Building Set (2026-11-30, pedido do usuario: "a juncao das coisas do topo
da livraria" estava ruim). A SM_Lib_Cornice do Blender era uma extrusao reta cortada nas pontas; o retorno da quina
norte era a mesma peca encurtada e girada (bloco torto) e o capitel das pilastras nao encostava nela.
Agora: a mesma cornija creme com denticulos do hotel N1 (beam_upper_roof_trim_a), com terminais do kit
(end_l no sul, end_r no norte), apoiada no topo das pilastras (Z 734). Rotulos FC_Trim_*. Idempotente.
MOCK = True so esconde a cornija antiga no editor (temporario, para foto); MOCK = False apaga a antiga.
Rodar com o nivel L_Library_Street carregado (e salvar com Tools/town_save.py).
"""
import unreal
MOCK = globals().get('MOCK', True)
SZ = globals().get('SZ', 1.3)           # altura da cornija (90 cm no kit x SZ = 117 cm)
SX = globals().get('SX', 1.0)           # balanco
X0 = 1057.0                             # face da parede da frente (LD_Wall_* em X 1054 +-3)
Z0 = globals().get('Z0', 760.0)         # base da cornija = topo das pilastras (esticadas de 734 para 760). Topo 877: cobre a laje
                                        # do telhado da livraria (Floor65-67, topo Z 870), que aparecia por cima vista do alto
Y0, Y1 = -478.0, 478.0                  # fora a fora das pilastras (Y +-450, meia largura 24) + 4 cm
K = '/Game/ModularBuildingSet/Meshes/Upper_Roof_Trims/'
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name('L_Library_Street')

acts = eas.get_all_level_actors()
# o mesmo concreto creme da cornija do hotel N1
mat = unreal.load_asset(globals().get('MAT', '/Game/ModularBuildingSet/materials/Concrete/concrete_trim_CLR_PKR'))
for a in acts:
    l = a.get_actor_label()
    if l.startswith('FC_Trim_'):
        eas.destroy_actor(a)
    elif l in ('FC_SM_Lib_Cornice', 'FC_CorniceReturn_N'):
        if MOCK:
            a.set_is_temporarily_hidden_in_editor(True)
        else:
            eas.destroy_actor(a)

SY = (Y1 - Y0) / (140.0 + 600.0 + 140.0)
pieces = [
    ('beam_upper_roof_trim_end_l', Y0, 1.0),
    ('beam_upper_roof_trim_a_1x1', Y0 + 70 * SY, SY),
    ('beam_upper_roof_trim_a_4x1', 0.0, SY),
    ('beam_upper_roof_trim_a_1x1', Y1 - 70 * SY, SY),
    ('beam_upper_roof_trim_end_r', Y1, 1.0),
]
n = 0
for i, (m, y, sy) in enumerate(pieces):
    a = eas.spawn_actor_from_object(unreal.load_asset(K + m), unreal.Vector(X0, y, Z0), unreal.Rotator(0, 0, 0))
    a.set_actor_scale3d(unreal.Vector(SX, sy, SZ))
    a.set_actor_label('FC_Trim_%d_%s' % (i, m.split('trim_')[-1]))
    a.set_folder_path('Town/Facade')
    if mat:
        c = a.static_mesh_component
        for k in range(c.get_num_materials()):
            c.set_material(k, mat)
    n += 1
# pilastras: esticadas ate a base da cornija (pe fica onde esta) e no tom da pedra do kit (MI_Town_TrimStone)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
TS = '/Game/Library/Materials/Town/MI_Town_TrimStone'
if not EAL.does_asset_exist(TS):
    EAL.duplicate_asset('/Game/Library/Materials/Town/MI_Town_Trim', TS)
ts = unreal.load_asset(TS)
MEL.set_material_instance_vector_parameter_value(ts, 'Color', unreal.LinearColor(0.33, 0.31, 0.27, 1))
MEL.update_material_instance(ts)
EAL.save_asset(TS, False)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ('FC_Pilaster_N', 'FC_Pilaster_S'):
        o, e = a.get_actor_bounds(False)
        bot, top = o.z - e.z, o.z + e.z
        sc = a.get_actor_scale3d(); k = (Z0 - bot) / (top - bot)
        if abs(k - 1) > 1e-3:
            a.set_actor_scale3d(unreal.Vector(sc.x, sc.y, sc.z * k))
            o2, e2 = a.get_actor_bounds(False)
            p = a.get_actor_location(); a.set_actor_location(unreal.Vector(p.x, p.y, p.z + bot - (o2.z - e2.z)), False, False)
        c = a.static_mesh_component
        for i in range(c.get_num_materials()): c.set_material(i, ts)
        o, e = a.get_actor_bounds(False); print(a.get_actor_label(), 'z', round(o.z - e.z), round(o.z + e.z))
print('cornija do kit', n, 'pecas, SY', round(SY, 3), 'material', mat.get_name() if mat else None, 'MOCK', MOCK)
