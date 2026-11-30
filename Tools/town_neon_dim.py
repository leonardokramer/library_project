"""Neons e letreiros do King Wash mais fracos (2026-11-30, critica de terror: "o neon inteiro, saturado e funcionando
contradiz a cidade abandonada"). Por instancia, no subnivel L_Town_StripMall (copia nossa), com copias dos materiais em
/Game/Library/Materials/Town/Neon: letreiros e neons a 45 %, o "OPEN" da lavanderia apagado. Idempotente.
"""
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary
D = '/Game/Library/Materials/Town/Neon/'


def scaled(src, f, tag):
    if src.get_name().endswith(('_KW45', '_KW0')):
        return None
    dst = D + src.get_name() + tag
    if not EAL.does_asset_exist(dst):
        EAL.duplicate_asset(src.get_path_name().split('.')[0], dst)
    m = unreal.load_asset(dst)
    if isinstance(src, unreal.MaterialInstance):
        for x in src.get_editor_property('scalar_parameter_values'):
            if 'emissive power' in str(x.parameter_info.name).lower():
                MEL.set_material_instance_scalar_parameter_value(m, x.parameter_info.name, x.parameter_value * f)
        for x in src.get_editor_property('vector_parameter_values'):
            if str(x.parameter_info.name) == 'Emissive Color Multi':
                v = x.parameter_value
                MEL.set_material_instance_vector_parameter_value(m, x.parameter_info.name, unreal.LinearColor(v.r * f, v.g * f, v.b * f, v.a))
    MEL.update_material_instance(m); EAL.save_asset(dst, False)
    return m


n = 0
pk = set()
for a in eas.get_all_level_actors():
    lv = a.get_outermost().get_name()
    if not lv.endswith('L_Town_StripMall') or not isinstance(a, unreal.StaticMeshActor):
        continue
    sm = a.static_mesh_component.static_mesh
    if not sm or not any(k in sm.get_name() for k in ('Neon', 'King_Wash_Sign', 'Sign_Set_NN_99')):
        continue
    off = 'Sign_Neon_Set_NN_01e' in sm.get_name()          # o "OPEN" da lavanderia
    c = a.static_mesh_component
    for i in range(c.get_num_materials()):
        m = c.get_material(i)
        if m:
            new = scaled(m, 0.0 if off else 0.45, '_KW0' if off else '_KW45')
            if new:
                c.set_material(i, new); n += 1; pk.add(lv)
print('neons atenuados', n)
if pk:
    print('salvo', unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(p) for p in pk], False))
