"""Cena de teste da cacadora (ESTADO DE TESTE). Arg 'clean' desfaz.
- WalkOutTest_TEMP: porta aberta, sem clientes, sem susto da porta, relogio travado em 21:59 (StopAt 1319)
- DemoEnding.bForceNight falso (sem o evento do fim/Estranho)
- TEMP_CacadoraRobe: SKM_HunterOutfit (roupa em camadas) preso ao Body, mesma idle (provisorio; o ator final usa SetLeaderPoseComponent)
- TEMP_Cacadora: BP_MH_Hunter no meio da rua, de frente para a porta, idle, olhos vermelhos
Log em Saved/hunter_test.log."""
import sys, math, traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\hunter_test.log'
out = []
def log(s): out.append(str(s))
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CLEAN = 'clean' in sys.argv
POS = unreal.Vector(1850, -150, -11)
DOOR = unreal.Vector(1048, 207, 0)
HP = '/Game/Library/Characters/HunterProps/'
# (label, mesh, leader component, anim BP): the extra arms follow the Face (their hands ride the FACIAL neck bones).
# Hair and outfit swing: their own skeleton (SK_HunterPhys) and ABP_HunterPhys (Copy Pose From Mesh of the attach
# parent + RigidBody on the hair/skirt chains); the others copy the leader pose (BP_LeaderFollower)
PHYS = HP + 'ABP_HunterPhys.ABP_HunterPhys_C'
# 2026-12-14: native MetaHuman hair (groom) and outfit; the Blender hair/arms/robe are off (set BLENDER_PARTS True to bring back)
BLENDER_PARTS = False
PARTS = [('TEMP_CacadoraRobe', HP + 'SKM_HunterOutfitPhys', 'Body', PHYS), ('TEMP_CacadoraHair', HP + 'SKM_HunterHairPhys', 'Body', PHYS),
         ('TEMP_CacadoraArms', HP + 'SKM_HunterArmsFace', 'Face', None)] if BLENDER_PARTS else []
try:
    acts = eas.get_all_level_actors()
    for a in acts:
        if a.get_actor_label() in ('TEMP_Cacadora', 'WalkOutTest_TEMP', 'TEMP_CacadoraRobe', 'TEMP_CacadoraHair', 'TEMP_CacadoraArms'):
            eas.destroy_actor(a)
    de = [a for a in acts if a.get_actor_label() == 'DemoEnding'][0]
    de.set_editor_property('bForceNight', CLEAN)
    log('bForceNight ' + str(CLEAN))
    if not CLEAN:
        wc = unreal.load_class(None, '/Game/Library/Debug/BP_WalkOutTest.BP_WalkOutTest_C')
        w = eas.spawn_actor_from_class(wc, unreal.Vector(900, 0, 100))
        w.set_actor_label('WalkOutTest_TEMP'); w.set_folder_path('Gameplay')
        w.set_editor_property('StopAt', 1319.0)
        cls = unreal.load_class(None, '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter.BP_MH_Hunter_C')
        yaw = math.degrees(math.atan2(DOOR.y - POS.y, DOOR.x - POS.x)) - 90
        h = eas.spawn_actor_from_class(cls, POS, unreal.Rotator(roll=0, pitch=0, yaw=yaw))
        h.set_actor_label('TEMP_Cacadora'); h.set_folder_path('Gameplay/Hunter')
        idle = unreal.load_asset('/Game/Library/Characters/Metahumans/MH_MM_Idle')
        eye = unreal.load_asset('/Game/Library/Materials/M_HunterEyeGlow')
        for c in h.get_components_by_class(unreal.SkeletalMeshComponent):
            if c.get_name() == 'Body':
                c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
                ad = unreal.SingleAnimationPlayData()
                ad.set_editor_property('anim_to_play', idle)
                ad.set_editor_property('saved_looping', True)
                ad.set_editor_property('saved_playing', True)
                c.set_editor_property('animation_data', ad)
                c.set_animation(idle); c.play(True)
            if c.get_name() == 'Face':
                for s in ('eyeLeft_shader_shader', 'eyeRight_shader_shader'):
                    c.set_material(c.get_material_index(s), eye)
        for g in h.get_components_by_class(unreal.GroomComponent):      # the MetaHuman hair: replaced by SKM_HunterHair
            if BLENDER_PARTS and g.get_name() == 'Hair':
                g.set_visibility(False); g.set_hidden_in_game(True); log('groom Hair hidden')
        comps = {c.get_name(): c for c in h.get_components_by_class(unreal.SkeletalMeshComponent)}
        # BP_LeaderFollower copies the Body's final pose at BeginPlay (a leader pose set here is not saved with the map)
        fol = unreal.load_class(None, '/Game/Library/Characters/HunterProps/BP_LeaderFollower.BP_LeaderFollower_C')
        for lab, mesh, lead, abp in PARTS:
            body = comps[lead]
            if not unreal.EditorAssetLibrary.does_asset_exist(mesh):
                log('skip ' + mesh); continue
            r = eas.spawn_actor_from_class(unreal.SkeletalMeshActor if abp else fol, POS)
            r.set_actor_label(lab); r.set_folder_path('Gameplay/Hunter')
            rc = r.get_editor_property('skeletal_mesh_component')
            rc.set_skeletal_mesh_asset(unreal.load_asset(mesh))
            r.attach_to_component(body, '', unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)
            if abp:
                rc.set_animation_mode(unreal.AnimationMode.ANIMATION_BLUEPRINT)
                rc.set_anim_instance_class(unreal.load_class(None, abp))
                rc.set_update_animation_in_editor(True)   # the editor viewport shows the pose copy too
            else:
                rc.set_leader_pose_component(body, True)  # for the editor view only
            log('attached ' + lab)
        log('hunter placed yaw %.1f' % yaw)
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(
            unreal.Vector(1060, 207, 165), unreal.Rotator(roll=0, pitch=-2, yaw=math.degrees(math.atan2(POS.y - 207, POS.x - 1060))))
except Exception:
    log('ERROR ' + traceback.format_exc())
open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
