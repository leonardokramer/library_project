"""Fase 0 (2026-11-29): luminarias de rua e asfalto com pecas de pacote.
- troca a cabeca quadrada do Blender (SM_Town_CobraLight, PR_StreetHead_*) pelo braco com refletor conico do
  Lighting VOL.5 (SM_Light_Set_61b, braco ao longo de -Y local) e poe a luz do poste embaixo do refletor;
- asfalto da rua: MI_Town_Road passa a ser filho do MI_Asphalt_09a (Realistic Materials VOL.6, grao fino cinza).
Idempotente (as cabecas novas tem rotulo PR_StreetHead_* e guardam a posicao do suporte em tags).
"""
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
HEAD = unreal.load_asset('/Game/LIGHTING/VOL5_Exterior/Meshes/LP/SM_Light_Set_61b')
SC = globals().get('HEAD_SCALE', 1.4)
ZOFF = globals().get('HEAD_ZOFF', -70.0)       # base do braco em relacao ao ponto antigo (5,22 m)
LAMP_LOCAL = unreal.Vector(-20.0, -62.0, 18.0)  # centro do refletor no espaco local da malha (medido na bbox: braco ate y -73)

acts = eas.get_all_level_actors()
lights = [a for a in acts if isinstance(a, (unreal.SpotLight, unreal.PointLight)) and a.get_actor_label().startswith('PR_')]
n = 0
for a in acts:
    l = a.get_actor_label()
    if not l.startswith('PR_StreetHead_') or not isinstance(a, unreal.StaticMeshActor):
        continue
    p = a.get_actor_location(); yaw = a.get_actor_rotation().yaw
    # luz mais perto da cabeca antiga (antes de mexer)
    lt = min(lights, key=lambda x: (x.get_actor_location() - p).length()) if lights else None
    toward_pos_x = abs(((yaw + 180) % 360) - 180) < 90      # yaw 0: lado oeste, aponta para +X
    new_yaw = 90.0 if toward_pos_x else -90.0
    c = a.static_mesh_component
    c.set_static_mesh(HEAD)
    a.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=new_yaw), False)
    a.set_actor_scale3d(unreal.Vector(SC, SC, SC))
    base = unreal.Vector(p.x, p.y, 522.0 + ZOFF)
    a.set_actor_location(base, False, False)
    for i in range(c.get_num_materials()):
        c.set_material(i, None)
    if lt and (lt.get_actor_location() - p).length() < 400:
        th = math.radians(new_yaw)
        lx, ly = LAMP_LOCAL.x * SC, LAMP_LOCAL.y * SC
        wx = base.x + lx * math.cos(th) - ly * math.sin(th)
        wy = base.y + lx * math.sin(th) + ly * math.cos(th)
        lt.set_actor_location(unreal.Vector(wx, wy, base.z + LAMP_LOCAL.z * SC - 6), False, False)
    n += 1

r = unreal.load_asset('/Game/Library/Materials/Town/MI_Town_Road')
MEL.set_material_instance_parent(r, unreal.load_asset('/Game/REALISTIC_MATERIALS/VOL6_RoadSidewalk/Materials/MI_Asphalt_09a'))
MEL.set_material_instance_vector_parameter_value(r, 'Albedo Color Tint (Base)', unreal.LinearColor(0.85, 0.85, 0.87, 1))
MEL.update_material_instance(r)
unreal.EditorAssetLibrary.save_asset('/Game/Library/Materials/Town/MI_Town_Road', False)
print('cabecas trocadas', n)
