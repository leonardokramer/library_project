# Importa Caveat (bilhete a mao) e Courier Prime (carteirinha) como fontes de UI.
# Cria FontFace + Font (composta, runtime) em /Game/Library/UI/Fonts.
# Rodar no editor: py "<projeto>/Tools/ui_fonts_import.py"  (ou pelo ed_watch)
import unreal, os

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
DST = '/Game/Library/UI/Fonts'
LOG = os.path.join(PROJ, 'Saved', 'ui_fonts_import.log')
SRC = [
    ('Caveat', [('Regular', 'Tools/fonts/Caveat/Caveat-Variable.ttf')]),
    ('CourierPrime', [('Regular', 'Tools/fonts/CourierPrime/CourierPrime-Regular.ttf'),
                      ('Bold', 'Tools/fonts/CourierPrime/CourierPrime-Bold.ttf')]),
]
out = []
def log(s):
    out.append(str(s))

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
for fam, faces in SRC:
    for sub, rel in faces:
        name = 'FF_%s_%s' % (fam, sub)
        path = DST + '/' + name
        if not eal.does_asset_exist(path):
            t = unreal.AssetImportTask()
            t.filename = os.path.join(PROJ, rel)
            t.destination_path = DST
            t.destination_name = name
            t.automated = True
            t.replace_existing = True
            t.save = True
            at.import_asset_tasks([t])
            log('import %s -> %s' % (rel, list(t.imported_object_paths)))
        ff = eal.load_asset(path)
        log('face %s = %s' % (path, ff))
        if ff:
            try:
                ff.set_editor_property('loading_policy', unreal.FontLoadingPolicy.INLINE)
            except Exception as e:
                log('policy err %s' % e)
            eal.save_asset(path)
    fpath = DST + '/F_' + fam
    if not eal.does_asset_exist(fpath):
        font = at.create_asset('F_' + fam, DST, unreal.Font, unreal.FontFactory())
        font.set_editor_property('font_cache_type', unreal.FontCacheType.RUNTIME)
        eal.save_asset(fpath)
    log('font %s' % fpath)
# O CompositeFont (FontData nao existe no Python) e preenchido depois pelo
# ObjectTools.set_properties do MCP: {"CompositeFont":{"DefaultTypeface":{"Fonts":[...]}}}

open(LOG, 'w', encoding='utf-8').write('\n'.join(out))
print('\n'.join(out))
