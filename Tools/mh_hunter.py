"""Cacadora (susto final): cria MHC_Hunter em Metahumans/Hunter a partir de um preset feminino.
Uso (editor no /Engine/Maps/Entry): py mh_hunter.py [presetA] [presetB] [k] [quit]
Rosto = A + k*(A - B) (B = rosto cheio, para afinar). Corpo: alta, muito magra, bracos e pescoco longos.
Medidas: commit_body_state(ch) depois de set_body_constraints (sem isso nada fica gravado). Log em Saved/mh_hunter.log.
"""
import sys, traceback, unreal
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\mh_hunter.log'
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(str(s) + '\n')
D = '/Game/Library/Characters/Metahumans/Hunter/'
PRE = '/MetaHumanCharacter/Optional/Presets/'
args = [a for a in sys.argv[1:] if a not in ('quit', 'redo')]
pa = args[0] if len(args) > 0 else 'Jelena'
pb = args[1] if len(args) > 1 else 'Celeste'
k = float(args[2]) if len(args) > 2 else 0.5
HAIR = '/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/WI_Hair_L_Straight'
OUTFIT = '/Game/Fab/MetaHuman/WI_KhaosMDF503'
MIN = ['Fat', 'Muscularity', 'Masculine/Feminine', 'Chest', 'Underbust', 'Waist', 'Hip', 'High Hip', 'Thigh', 'Knee',
       'Calf', 'Bicep', 'Elbow', 'Wrist', 'Forearm', 'Neck', 'Neck Base', 'Across Shoulder', 'Hand Circumference', 'Bust Span']
MAX = ['Height', 'Upper Arm Length', 'Lower Arm Length', 'Neck Length', 'Inseam']
try:
    log('--- hunter A=%s B=%s k=%.2f' % (pa, pb, k))
    EAL = unreal.EditorAssetLibrary
    dst = D + 'MHC_Hunter'
    if not EAL.does_asset_exist(dst):
        log('dup ' + str(EAL.duplicate_asset(PRE + pa, dst)))
    sub = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    ch = unreal.load_asset(dst)
    a = unreal.load_asset(PRE + pa); b = unreal.load_asset(PRE + pb)
    for o in (a, b):
        log('add %s %s' % (o.get_name(), sub.try_add_object_to_edit(o)))
    ca = list(sub.get_face_model_coefficients(a)); cb = list(sub.get_face_model_coefficients(b))
    log('add ch %s' % sub.try_add_object_to_edit(ch))
    sub.set_face_model_coefficients(ch, [x + k * (x - y) for x, y in zip(ca, cb)])
    log('face set')
    try:
        sub.commit_face_state(ch)
    except Exception as e:
        log('commit_face_state: %s' % e)
    # corpo: medidas no limite da faixa (com faixas escaladas pela altura)
    for rnd in range(2):
        cons = list(sub.get_body_constraints(ch, rnd == 1))
        for c in cons:
            n = str(c.get_editor_property('name'))
            lo = c.get_editor_property('min_measurement'); hi = c.get_editor_property('max_measurement')
            if rnd == 0:
                log('  %s cur=%.1f [%.1f, %.1f]' % (n, c.get_editor_property('target_measurement'), lo, hi))
            v = None
            if n in MIN: v = lo + 0.04 * (hi - lo)
            if n in MAX: v = hi - 0.02 * (hi - lo)
            if n == 'Masculine/Feminine': v = lo + 0.15 * (hi - lo)
            if v is not None:
                c.set_editor_property('is_active', True)
                c.set_editor_property('target_measurement', v)
        sub.set_body_constraints(ch, cons)
    sub.commit_body_state(ch)
    for c in sub.get_body_constraints(ch):
        log('  after %s=%.1f' % (c.get_editor_property('name'), c.get_editor_property('target_measurement')))
    # cabelo e roupa
    col = ch.get_editor_property('internal_collection'); inst = col.get_editor_property('default_instance')
    for slot, path in (('Hair', HAIR), ('Outfits', OUTFIT)):
        wi = unreal.load_asset(path)
        key = None
        ks = col.get_item_keys_for_wardrobe_item(wi) if wi else []
        if ks: key = ks[0]
        else: key = col.try_add_item_from_wardrobe_item(slot, wi)
        log('wi %s %s -> %s' % (slot, path, key))
        if key is not None:
            inst.set_single_slot_selection(slot, key)
    for slot in ('Beard', 'Mustache'):
        try:
            inst.set_single_slot_selection(slot, unreal.MetaHumanPaletteItemKey())
        except Exception as e:
            log('clear %s %s' % (slot, e))
    for kk in col.get_all_item_keys():
        log('key %s %s' % (col.get_item_slot_name(kk), col.get_item_display_name(kk)))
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
