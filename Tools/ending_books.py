# Fim da demo: cria os 2 livros especiais ("Make a Wish" e "Please Leave the Door Open").
# Idempotente. Rodar pelo vigia (Saved/ed_cmd.txt) ou py "<este arquivo>".
import unreal, json
EAL=unreal.EditorAssetLibrary
ROOT=r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools\covers'
NAME_BROKEN='\uE0A1\uE013\uFFFD\uE2F0\uE11B\uE0C4\uFFFD'   # glifos sem fonte (quadradinhos)
BOOKS=[
 dict(mesh='SM_Book_Wish', tex='T_BookWish_Title', mi='MI_BookWish', tint=(0.16,0.14,0.14),
      title='Make a Wish', author='The Observer', genre='Unknown',
      syn=('Um volume fino, sem editora e sem data, de capa escura e letras vermelhas. Quem o lê pode pedir um único '
           'favor a %s, que espera há muito tempo entre as estantes por alguém que se lembre de pedir. '
           'Escreva o desejo na última página e devolva o livro no prazo. %s sempre cumpre a sua parte do acordo.') % (NAME_BROKEN, NAME_BROKEN)),
 dict(mesh='SM_Book_Door', tex='T_BookDoor_Title', mi='MI_BookDoor', tint=(0.42,0.46,0.44),
      title='Please Leave the Door Open', author='Unknown', genre='Novels',
      syn='Sem editora, sem data, sem ficha. Na primeira página, a lápis: "ele não entra se ninguém segurar a porta. ele não sai se ninguém a abrir."'),
]
def imp(name):
    p='/Game/Library/Materials/'+name
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    t=unreal.AssetImportTask(); t.filename=ROOT+'/'+name+'.png'; t.destination_path='/Game/Library/Materials'
    t.destination_name=name; t.automated=True; t.save=True; t.replace_existing=False
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return unreal.load_asset(p)
parent=unreal.load_asset('/Game/Library/Materials/M_BookStrange')
for b in BOOKS:
    tex=imp(b['tex'])
    mip='/Game/Library/Materials/'+b['mi']
    mi=unreal.load_asset(mip) if EAL.does_asset_exist(mip) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(b['mi'],'/Game/Library/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    unreal.MaterialEditingLibrary.set_material_instance_parent(mi,parent)
    unreal.MaterialEditingLibrary.set_material_instance_texture_parameter_value(mi,'TitleTex',tex)
    unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi,'CoverTint',unreal.LinearColor(*b['tint'],1))
    EAL.save_asset(mip,False)
    mp='/Game/Library/Meshes/Books/'+b['mesh']
    if not EAL.does_asset_exist(mp): EAL.duplicate_asset('/Game/Library/Meshes/Books/SM_Book_06',mp)
    m=unreal.load_asset(mp); mats=m.get_editor_property('static_materials')
    for i,sm in enumerate(mats):
        if sm.material_interface and sm.material_interface.get_name().startswith(('M_BookStrange','MI_Book')):
            m.set_material(i,mi)
    EAL.save_asset(mp,False)
dt=unreal.load_asset('/Game/Library/Data/Tables/DT_Books')
d=json.loads(unreal.DataTableFunctionLibrary.export_data_table_to_json_string(dt))
d=[r for r in d if r['Name'] not in [b['mesh'] for b in BOOKS]]
for b in BOOKS:
    d.append({'Name':b['mesh'],'MeshId':b['mesh'],'Title':b['title'],'Author':b['author'],'Genre':b['genre'],'Synopsis':b['syn']})
print(unreal.DataTableFunctionLibrary.fill_data_table_from_json_string(dt,json.dumps(d,ensure_ascii=False)))
EAL.save_asset('/Game/Library/Data/Tables/DT_Books',False)
print('rows',len(d),[ (s.material_slot_name,s.material_interface.get_name() if s.material_interface else None) for s in unreal.load_asset('/Game/Library/Meshes/Books/SM_Book_Wish').get_editor_property('static_materials')])
