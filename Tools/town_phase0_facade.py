"""Fase 0 do plano-mestre (2026-11-29): correcoes da fachada da livraria pedidas pelo usuario. Idempotente.
- letreiro dourado no plano do VIDRO (X 1039, atras dos caixilhos em 1041,8), nao na frente da madeira;
- tira os caixotes de livros e o banco da frente, e os decalques de reboco (LD_Leak/Dirt/Patch);
- toldo com lona lisa (a lona do Modular Building Set tem a franja desenhada e repetia no meio);
- cornija: termina rente ao vizinho no sul (Y -477) e no norte ganha um retorno de quina (rotulo FC_CorniceReturn_N).
- pinheiros (TL_) que a cupula de nevoa cortaria (fora de 95 m da origem) saem.
"""
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GLASS_X = 1039.0
CORN_LEN = 1018.0          # comprimento original da SM_Lib_Cornice (Y -509..509)
N_END, S_END = 489.0, -477.0
out = {'apagados': 0}
for a in list(eas.get_all_level_actors()):
    l = a.get_actor_label()
    # 2026-11-29: tambem o decalque orfao do town_libdecor (rotulo padrao 'DecalActor', tamanho padrao 2,5 x 5 x 5 m):
    # a caixa dele atravessava a fachada e custava ~3,8 ms de GPU vista do balcao
    if l.startswith(('LD_Crate', 'LD_Leak', 'LD_Dirt', 'LD_Patch', 'FC_CorniceReturn')) or l == 'PR_Bench_41' or (isinstance(a, unreal.DecalActor) and l.startswith('DecalActor')):
        eas.destroy_actor(a); out['apagados'] += 1
        continue
    if l.startswith(('LD_Glass', 'LD_Hours')):
        p = a.get_actor_location(); a.set_actor_location(unreal.Vector(GLASS_X, p.y, p.z), False, False)
    if l == 'FC_SM_Lib_Awning':
        a.static_mesh_component.set_material(0, unreal.load_asset('/Game/Library/Materials/Town/MI_Town_LibAwning'))
    if l == 'TL_Spruce':
        o, e = a.get_actor_bounds(False)
        far = max(math.hypot(x, y) for x in (o.x - e.x, o.x + e.x) for y in (o.y - e.y, o.y + e.y))
        if far > 9500:
            eas.destroy_actor(a); out['apagados'] += 1
corn = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'FC_SM_Lib_Cornice':
        corn = a
if corn:
    p = corn.get_actor_location()
    corn.set_actor_scale3d(unreal.Vector(1, (N_END - S_END) / CORN_LEN, 1))
    corn.set_actor_location(unreal.Vector(p.x, (N_END + S_END) / 2.0, p.z), False, False)
    les.set_current_level_by_name('L_Library_Street')
    r = eas.spawn_actor_from_object(corn.static_mesh_component.static_mesh, unreal.Vector(1042.5, 454.0, p.z), unreal.Rotator(roll=0, pitch=0, yaw=90))
    r.set_actor_scale3d(unreal.Vector(1, 85.0 / CORN_LEN, 1))
    for i in range(corn.static_mesh_component.get_num_materials()):
        r.static_mesh_component.set_material(i, corn.static_mesh_component.get_material(i))
    r.set_actor_label('FC_CorniceReturn_N'); r.set_folder_path('Town/Facade')
    les.set_current_level_by_name('L_Library')
    out['cornija'] = 'ok'
print(out)
