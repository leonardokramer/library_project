"""Teste do BP_Ambience no Play (rodar pelo vigia com o PIE ligado). Move o jogador por 6 situacoes e
grava volumes/estado em Saved/amb_test.log. Nao muda nada salvo."""
import unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\amb_test.log'
open(LOG, 'w').write('')
def log(s): open(LOG, 'a', encoding='utf-8').write(str(s) + '\n')
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def find(cname):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_class().get_name() == cname: return a
amb = find('BP_Ambience_C'); rig = find('BP_LightRig_C'); door = find('BP_ShopDoor_C'); clock = find('BP_GameClock_C')
pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
comps = {c.get_name(): c for c in amb.get_components_by_class(unreal.AudioComponent)}
STEPS = [
    ('balcao', (-640, 170, 102), None),
    ('apagao', (-640, 170, 102), 'blackout'),
    ('porta_fechada_dentro', (900, 200, 102), None),
    ('porta_aberta_dentro', (900, 200, 102), 'open'),
    ('porta_aberta_balcao', (-640, 170, 102), None),
    ('rua', (1180, 200, 102), None),
    ('noite_rua', (1180, 200, 102), 'night'),
]
st = {'i': -1, 't': 0.0}
def snap(name):
    v = {k: round(c.get_editor_property('volume_multiplier'), 3) for k, c in comps.items()}
    pl = {k: c.is_playing() for k, c in comps.items()}
    g = lambda n: round(amb.get_editor_property(n), 3) if isinstance(amb.get_editor_property(n), float) else amb.get_editor_property(n)
    log('%s door=%s/%s pos=%s InA=%s DoorA=%s NightA=%s LightA=%s LPF=%s reverb=%s vol=%s playing=%s' % (
        name, round(door.get_editor_property('Angle'),1), door.get_editor_property('Target'), pawn.get_actor_location(), g('InA'), g('DoorA'), g('NightA'), g('LightA'), g('LPF'), g('bReverbOn'), v, pl))
def tick(dt):
    st['t'] += dt
    if st['i'] >= 0 and st['t'] < 2.5:
        if st['i'] < len(STEPS): pawn.set_actor_location(unreal.Vector(*STEPS[st['i']][1]), False, False)
        return
    if st['i'] >= 0: snap(STEPS[st['i']][0])
    st['i'] += 1; st['t'] = 0.0
    if st['i'] >= len(STEPS):
        unreal.unregister_slate_post_tick_callback(st['h']); log('fim'); return
    name, pos, act = STEPS[st['i']]
    pawn.set_actor_location(unreal.Vector(*pos), False, True)
    if act == 'blackout': rig.call_method('Blackout', (4.0,))
    if act == 'open': door.call_method('OpenTo', (95.0, 0.4))
    if act == 'night': clock.set_editor_property('GameMinutes', 1260.0)
log('refs amb=%s rig=%s door=%s clock=%s comps=%s' % (amb, rig, door, clock, list(comps)))
st['h'] = unreal.register_slate_post_tick_callback(tick)
