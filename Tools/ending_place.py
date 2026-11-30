# Fim da demo: valores do BP_DemoEnding e o ator DemoEnding na L_Library (Gameplay/Story). Idempotente.
import unreal
bpp='/Game/Library/Blueprints/Story/BP_DemoEnding'
cls=unreal.load_class(None, bpp+'.BP_DemoEnding_C')
cdo=unreal.get_default_object(cls)
BROKEN='\uE0A1\uE013\uFFFD\uE2F0\uE11B\uE0C4\uFFFD'
vals={'WishTitle':'Make a Wish','DoorTitle':'Please Leave the Door Open','StartDay':7,'NightMin':1140.0,'HoldAt':1305.0,
      'WalkDur':120.0,'NameBroken':BROKEN,'DocBroken':'\uE0B3\uFFFD\uE0B3\uE0B3-\uFFFD\uE0B3'}
for k,v in vals.items():
    cdo.set_editor_property(k, v)
unreal.EditorAssetLibrary.save_asset(bpp, False)
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); les.set_current_level_by_name('L_Library')
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts=eas.get_all_level_actors()
e=[a for a in acts if a.get_actor_label()=='DemoEnding']
e=e[0] if e else eas.spawn_actor_from_class(cls, unreal.Vector(-600,200,400), unreal.Rotator())
e.set_actor_label('DemoEnding'); e.set_folder_path('Gameplay/Story')
e.set_editor_property('WishBook',[a for a in acts if a.get_actor_label()=='ScareA_Livro'][0])
e.set_editor_property('ScareA',[a for a in acts if a.get_actor_label()=='ScareA_MesaLeitura'][0])
print('ok', e.get_editor_property('WishBook').get_actor_label(), e.get_editor_property('ScareA').get_actor_label(), cdo.get_editor_property('StartDay'), repr(cdo.get_editor_property('NameBroken')))
