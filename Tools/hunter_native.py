"""Cacadora com cabelo e roupa nativos do MetaHuman (2026-12-14): troca o cabelo e a roupa do MHC_Hunter.
Cabelo: Hair_L_StraightBangs (franja ate os olhos). Roupa: gola alta sem manga + calca cargo + botas (gratis no projeto),
envelhecidas depois no material (hunter_native_cloth.py). Rodar com o editor no /Engine/Maps/Entry; depois montar com
Tools/mh_build_all.ps1 -Names Hunter e reaplicar hunter_pp_dup, hunter_look, hunter_skin, hunter_face. Log em Saved/bq.txt."""
import traceback, unreal
HAIR = '/MetaHumanCharacter/Optional/Grooms/Bindings/Hair/WI_Hair_L_StraightBangs'
OUTFITS = ['/Game/Fab/MetaHuman/WI_SleevelessTurtleneck', '/Game/Fab/MetaHuman/WI_OA_Cargopants', '/Game/Fab/MetaHuman/WI_OA_Boots']
out = []
try:
    ch = unreal.load_asset('/Game/Library/Characters/Metahumans/Hunter/MHC_Hunter')
    col = ch.get_editor_property('internal_collection'); inst = col.get_editor_property('default_instance')
    def key_for(slot, path):
        wi = unreal.load_asset(path)
        ks = col.get_item_keys_for_wardrobe_item(wi)
        k = ks[0] if ks else col.try_add_item_from_wardrobe_item(slot, wi)
        out.append('%s %s -> %s (slot %s)' % (slot, path, k, col.get_item_slot_name(k) if k is not None else '?'))
        return k
    inst.set_single_slot_selection('Hair', key_for('Hair', HAIR))
    first = True
    for p in OUTFITS:
        k = key_for('Outfits', p)
        if first:
            inst.set_single_slot_selection('Outfits', k); first = False
        else:
            sel = unreal.MetaHumanPipelineSlotSelection()
            sel.set_editor_property('slot_name', 'Outfits'); sel.set_editor_property('selected_item', k)
            out.append('add %s' % inst.try_add_slot_selection(sel))
    out.append('selection: ' + str(inst.get_slot_selection_data()))
    unreal.EditorAssetLibrary.save_loaded_asset(ch, False); out.append('saved')
except Exception:
    out.append('ERROR ' + traceback.format_exc())
open(unreal.Paths.project_saved_dir() + 'bq.txt', 'w').write('\n'.join(out))
