"""Teste do fim da demo no PIE (rodar pelo vigia durante o PIE). Uso: defina CMD antes de exec.
CMD: 'state' | 'stage N' | 'catalog' | 'open' | 'select <titulo>' | 'givewish' | 'counterwish' | 'givedoor' | 'tp x y z yaw pitch'
     | 'setwalk s' | 'call <func>'
Saida em Saved/pie_ending.log
"""
import unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\pie_ending.log'
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(str(s) + '\n')
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
def one(path):
    a = GS.get_all_actors_of_class(W, unreal.load_class(None, path))
    return a[0] if a else None
E = one('/Game/Library/Blueprints/Story/BP_DemoEnding.BP_DemoEnding_C')
P = GS.get_player_character(W, 0)
cmd = globals().get('CMD', 'state').split()
def g(o, k):
    try:
        return o.get_editor_property(k)
    except Exception as ex:
        return 'ERR ' + str(ex)[:60]
def state():
    clk = one('/Game/Library/Blueprints/BP_GameClock.BP_GameClock_C')
    st = g(E, 'Stranger')
    log('stage=%s pending=%r cust=%s door=%s genre=%s min=%.1f day=%s walkT=%s seq=%s' % (
        g(E, 'Stage'), g(E, 'PendingReq'), g(E, 'Cust'), (g(E, 'DoorBook').get_actor_label() if g(E, 'DoorBook') else None),
        g(E, 'DoorGenre'), g(clk, 'GameMinutes'), g(clk, 'DayNumber'), g(E, 'WalkT'), g(E, 'SeqT')))
    if st:
        log(' stranger loc=%s state=%s req=%s name=%r' % (st.get_actor_location(), g(st, 'State'), g(st, 'RequestedTitles'), g(st, 'CustomerName')))
    for c in GS.get_all_actors_of_class(W, unreal.load_class(None, '/Game/Library/Characters/BP_Customer.BP_Customer_C')):
        log(' cust %s state=%s mode=%s req=%s' % (c.get_name(), g(c, 'State'), g(c, 'Mode'), g(c, 'RequestedTitles')))
    log(' player %s held=%s' % (P.get_actor_location(), [b.get_name() for b in g(P, 'HeldBooks')]))
try:
    log('>>> ' + ' '.join(cmd))
    if cmd[0] == 'state':
        state()
    elif cmd[0] == 'stage':
        E.set_editor_property('Stage', int(cmd[1])); state()
    elif cmd[0] == 'catalog':
        sysa = one('/Game/Library/Blueprints/BP_LibrarySystem.BP_LibrarySystem_C')
        r = sysa.call_method('BuildCatalog')
        t = list(r[0]); o = sysa.call_method('SortOrder', (r[0], False)); log('so type %s %r' % (type(o), str(o)[:200])); o = [int(x) for x in (o[-1] if isinstance(o, tuple) else o)]
        log('catalog n=%d first=%s' % (len(t), [t[i] for i in o[:3]]))
        for i, idx in enumerate(o):
            if t[idx] in ('Make a Wish', 'Please Leave the Door Open') or (t[idx] >= 'Li' and t[idx] <= 'Mo'):
                log('  %d %s copies=%s genre=%s' % (i, t[idx], r[2][idx], sysa.call_method('GenreOf', (t[idx],))))
    elif cmd[0] == 'leaveall':
        for c in GS.get_all_actors_of_class(W, unreal.load_class(None, '/Game/Library/Characters/BP_Customer.BP_Customer_C')):
            if c != g(E, 'Stranger'): c.destroy_actor()
        log('customers gone')
    elif cmd[0] == 'finishA':
        a = g(E, 'ScareA'); a.call_method('Finish'); log('finish A')
    elif cmd[0] == 'facing':
        st = g(E, 'Stranger'); m = st.get_editor_property('Mesh')
        f = st.get_actor_forward_vector()
        toe = m.get_socket_location('ball_l') - m.get_socket_location('foot_l')
        log('actor yaw=%.1f fwd=%s toe=%s dot=%.2f' % (st.get_actor_rotation().yaw, f, toe, (f.x*toe.x+f.y*toe.y)/max(1e-3,(toe.x**2+toe.y**2)**0.5)))
    elif cmd[0] == 'door':
        d = one('/Game/Library/Blueprints/BP_ShopDoor.BP_ShopDoor_C'); sd = g(E, 'ScareDoor')
        log('door angle=%s target=%s knock=%s doorBusy=%s stranger=%s' % (g(d, 'Angle'), g(d, 'Target'), g(P, 'KnockPhase'), g(sd, 'bDoorBusy'), g(E, 'Stranger')))
        st = g(E, 'Stranger')
        log(' seq=%.2f stranger=%s' % (g(E, 'SeqT'), st.get_actor_location() if st else None))
        for b in g(E, 'FlyBooks'): log(' fly %s %s' % (b.get_name(), b.get_actor_location()))
    elif cmd[0] == 'slomo':
        unreal.SystemLibrary.execute_console_command(W, 'slomo ' + cmd[1]); log('slomo')
    elif cmd[0] == 'anim':
        st = g(E, 'Stranger'); m = st.get_editor_property('Mesh'); ai = m.get_anim_instance()
        log('montage=%s holdA=%s holdB=%s mode=%s' % (ai.is_any_montage_playing(), g(ai, 'HoldAlpha'), g(ai, 'HoldBooks'), m.get_editor_property('animation_mode')))
        for b in g(st, 'CarriedBooks'):
            log(' book %s parent=%s sock=%s hand=%s' % (b.get_name(), b.get_attach_parent_actor(), b.root_component.get_attach_socket_name(), m.get_socket_location('hand_r') - b.get_actor_location()))
    elif cmd[0] == 'interact':
        log('interact %s' % (g(E, 'Stranger').call_method('Interact'),))
    elif cmd[0] == 'doorbook':
        b = g(E, 'DoorBook'); log('doorbook %s %s %s hidden=%s' % (b.get_actor_label(), b.get_actor_location(), b.get_actor_rotation(), b.is_hidden_ed()))
    elif cmd[0] == 'head':
        a = g(E, 'StrAnim'); log('head yaw=%s rhead=%s alpha=%s' % (g(E, 'HeadYaw'), g(a, 'R_head'), g(a, 'FloatAlpha')))
    elif cmd[0] == 'close':
        P.call_method('CloseUI'); log('closed')
    elif cmd[0] == 'scare':
        a = g(E, 'ScareA'); m = g(E, 'Mgr')
        log('A state=%s ready=%s mgrBusy=%s phase=%s' % (g(a, 'State'), a.call_method('ReadyNow'), g(m, 'bBusy'), g(a, 'Phase')))
        log(' book %s' % g(E, 'WishBook').get_actor_location())
    elif cmd[0] == 'open':
        P.call_method('OpenSystem', (one('/Game/Library/Blueprints/BP_LibrarySystem.BP_LibrarySystem_C'),))
    elif cmd[0] == 'select':
        for w in [w for w in unreal.ObjectIterator(unreal.load_class(None, '/Game/Library/UI/WBP_ScreenBooks.WBP_ScreenBooks_C')) if w.get_world() == W]:
            w.call_method('SelectBook', (' '.join(cmd[1:]), 'The Observer', 1)); log('selected')
    elif cmd[0] == 'search':
        for w in [w for w in unreal.ObjectIterator(unreal.load_class(None, '/Game/Library/UI/WBP_ScreenBooks.WBP_ScreenBooks_C')) if w.get_world() == W]:
            w.get_editor_property('SearchBox').set_text(' '.join(cmd[1:])); w.call_method('Refresh'); log('search ok')
    elif cmd[0] in ('givewish', 'givedoor'):
        b = g(E, 'WishBook') if cmd[0] == 'givewish' else g(E, 'DoorBook')
        hb = list(g(P, 'HeldBooks'))
        b.call_method('PickUp', (len(hb), len(hb) * 4.5)); hb.append(b)
        try:
            P.set_editor_property('HeldBooks', hb)
        except Exception as ex:
            log('held nao editavel: ' + str(ex)[:80])
        log('held ' + str([x.get_name() for x in g(P, 'HeldBooks')]))
    elif cmd[0] == 'counterwish':
        b = g(E, 'WishBook')
        sp = one('/Game/Library/Blueprints/BP_CustomerSpawner.BP_CustomerSpawner_C')
        z = g(sp, 'CounterZone'); b.call_method('PlaceAt', (z.get_actor_transform(), False)); log('placed at counter %s' % z.get_actor_location())
    elif cmd[0] == 'tp':
        x, y, z, yaw, pitch = [float(v) for v in cmd[1:6]]
        P.set_actor_location(unreal.Vector(x, y, z), False, True)
        GS.get_player_controller(W, 0).set_control_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw)); state()
    elif cmd[0] == 'setwalk':
        E.set_editor_property('WalkT', float(cmd[1])); state()
    elif cmd[0] == 'call':
        E.call_method(cmd[1]); state()
except Exception as ex:
    import traceback; log('ERR ' + traceback.format_exc()[-800:])
