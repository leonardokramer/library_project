"""Estranho (fim da demo): cria MHC_Stranger a partir de um cliente ja vestido e troca o rosto.
Uso (editor no /Engine/Maps/Entry): py mh_stranger.py [base] [presetA] [presetB] [k] [quit]
Rosto = A + k*(A - B)  (extrapolado: humano, mas "errado"). Log em Saved/mh_stranger.log.
"""
import sys, traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\mh_stranger.log'
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(str(s) + '\n')
C = '/Game/Library/Characters/Metahumans/Customers/'
PRE = '/MetaHumanCharacter/Optional/Presets/'
args = [a for a in sys.argv[1:] if a != 'quit']
base = args[0] if len(args) > 0 else 'Otavio'
pa = args[1] if len(args) > 1 else 'Victor'
pb = args[2] if len(args) > 2 else 'Mateo'
k = float(args[3]) if len(args) > 3 else 0.35
try:
    log('--- stranger base=%s A=%s B=%s k=%.2f' % (base, pa, pb, k))
    EAL = unreal.EditorAssetLibrary
    dst = C + 'MHC_Stranger'
    if not EAL.does_asset_exist(dst):
        log('dup ' + str(EAL.duplicate_asset(C + 'MHC_' + base, dst)))
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    ch = unreal.load_asset(dst)
    a = unreal.load_asset(PRE + pa); b = unreal.load_asset(PRE + pb)
    for o in (a, b):
        log('add %s %s' % (o.get_name(), sub.try_add_object_to_edit(o)))
    ca = list(sub.get_face_model_coefficients(a)); cb = list(sub.get_face_model_coefficients(b))
    mix = [x + k * (x - y) for x, y in zip(ca, cb)]
    log('add ch %s' % sub.try_add_object_to_edit(ch))
    sub.set_face_model_coefficients(ch, mix)
    log('face set (%d)' % len(mix))
    # corpo: mais alto e magro
    try:
        cons = list(sub.get_body_constraints(ch))
        names = []
        for c in cons:
            n = str(c.get_editor_property('name'))
            names.append('%s=%.1f' % (n, c.get_editor_property('target_measurement')))
            want = {'Height': 189.0, 'Chest': 92.0, 'Underbust': 86.0, 'Waist': 78.0, 'Hip': 94.0, 'High Hip': 90.0, 'Thigh': 52.0, 'Neck Length': 7.0}.get(n)
            if want is not None:
                c.set_editor_property('is_active', True)
                c.set_editor_property('target_measurement', want)
        sub.set_body_constraints(ch, cons)
        if hasattr(sub, 'get_body_state'):
            sub.commit_body_state(ch, sub.get_body_state(ch))
        log('body ' + ', '.join(names))
    except Exception:
        log('body ERR ' + traceback.format_exc())
    log('sub methods: ' + ' '.join(m for m in dir(sub) if any(w in m.lower() for w in ('wardrobe', 'cloth', 'outfit', 'groom', 'hair', 'skin', 'param', 'color'))))
    EAL.save_loaded_asset(ch, False)
    log('saved')
    for o in (a, b):
        sub.remove_object_to_edit(o)
    sub.remove_object_to_edit(ch)
except Exception:
    log('ERROR ' + traceback.format_exc())
if 'quit' in sys.argv:
    log('quit')
    unreal.SystemLibrary.quit_editor()
