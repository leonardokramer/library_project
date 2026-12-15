"""Cacadora nativa: liga e amacia a simulacao do groom do cabelo (Hair_L_StraightBangs da montagem).
Sem simulacao o cabelo fica rigido preso a cabeca e "espeta" quando ela inclina o corpo. Rodar no /Engine/Maps/Entry.
Log em Saved/bq.txt."""
import traceback, unreal
EAL = unreal.EditorAssetLibrary
G = '/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/Grooms/Hair_L_StraightBangs'
out = []
def setp(st, name, val):
    try:
        st.set_editor_property(name, val); out.append('  %s=%s' % (name, val))
    except Exception as e:
        out.append('  ! %s %s' % (name, e))
try:
    g = unreal.load_asset(G)
    ph = g.get_editor_property('hair_groups_physics')
    for i in range(len(ph)):
        p = ph[i]
        so = p.get_editor_property('solver_settings')
        out.append('group %d solver %s' % (i, so.to_dict() if hasattr(so, 'to_dict') else so))
        setp(so, 'enable_simulation', True)
        setp(so, 'sub_steps', 5); setp(so, 'iteration_count', 20)
        p.set_editor_property('solver_settings', so)
        mc = p.get_editor_property('material_constraints')
        bc = mc.get_editor_property('bend_constraint')
        out.append('  bend before ' + str(bc.to_dict()))
        setp(bc, 'solve_bend', True); setp(bc, 'bend_stiffness', 0.002); setp(bc, 'bend_damping', 0.02)
        mc.set_editor_property('bend_constraint', bc)
        sc = mc.get_editor_property('stretch_constraint')
        setp(sc, 'solve_stretch', True); setp(sc, 'stretch_damping', 0.02)
        mc.set_editor_property('stretch_constraint', sc)
        cc = mc.get_editor_property('collision_constraint')
        out.append('  coll before ' + str(cc.to_dict()))
        setp(cc, 'solve_collision', True)
        mc.set_editor_property('collision_constraint', cc)
        p.set_editor_property('material_constraints', mc)
        ef = p.get_editor_property('external_forces')
        out.append('  forces ' + str(ef.to_dict()))
        setp(ef, 'air_drag', 0.1)
        p.set_editor_property('external_forces', ef)
        ph[i] = p
    g.set_editor_property('hair_groups_physics', ph)
    # the cards LODs (used at mid distance and on High) ship with Simulation=Disable: the hair looked stiff behind her
    gl = g.get_editor_property('hair_groups_lod')
    for i in range(len(gl)):
        grp = gl[i]; lods = grp.get_editor_property('lods')
        for j in range(len(lods)):
            l = lods[j]; t = l.export_text()
            if 'GeometryType=Meshes' in t:
                continue
            l.import_text(t.replace('Simulation=Disable', 'Simulation=Enable').replace('Simulation=Auto', 'Simulation=Enable'))
            lods[j] = l
        grp.set_editor_property('lods', lods); gl[i] = grp
        out.append('lods %d %s' % (i, [x.export_text().split('Simulation=')[1].split(',')[0] for x in lods]))
    g.set_editor_property('hair_groups_lod', gl)
    EAL.save_asset(G, False); out.append('saved')
except Exception:
    out.append('ERROR ' + traceback.format_exc())
open(unreal.Paths.project_saved_dir() + 'bq.txt', 'w').write('\n'.join(out))
