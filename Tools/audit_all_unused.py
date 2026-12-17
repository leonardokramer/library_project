"""Levantamento (NAO apaga nada) do que esta sem uso em /Game inteiro.
Raizes: todo /Game/Library (inclui os mapas e subniveis) + a cena de referencia L_Stationer.
Segue dependencias duras e leves (recursivo). Tudo o que nao for alcancado e candidato.
Saidas em Saved/:
  audit_reach.txt          pacotes alcancados (um /Game/... por linha) -> serve de lista "manter"
  audit_unreached.txt      pacotes nao alcancados, com pasta de topo
  audit_library_orphans.txt  assets de /Game/Library sem nenhum referenciador (revisar a mao)
Rodar no editor: py "<caminho>/audit_all_unused.py"
"""
import unreal
SAVED = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved'
ar = unreal.AssetRegistryHelpers.get_asset_registry()
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                             include_searchable_names=False, include_soft_management_references=True,
                                             include_hard_management_references=True)
all_pk = sorted({str(a.package_name) for a in ar.get_assets_by_path('/Game', recursive=True)})
roots = [p for p in all_pk if p.startswith('/Game/Library/')] + ['/Game/Stationer/Levels/L_Stationer']
seen, stack = set(), list(roots)
while stack:
    p = stack.pop()
    if p in seen:
        continue
    seen.add(p)
    for d in (ar.get_dependencies(p, opts) or []):
        d = str(d)
        if d.startswith('/Game/') and d not in seen:
            stack.append(d)
with open(SAVED + r'\audit_reach.txt', 'w') as f:
    f.write('\n'.join(sorted(seen)))
un = [p for p in all_pk if p not in seen]
with open(SAVED + r'\audit_unreached.txt', 'w') as f:
    f.write('\n'.join(un))
# orfaos dentro de /Game/Library (nada aponta para eles)
ropts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True,
                                              include_searchable_names=True, include_soft_management_references=True,
                                              include_hard_management_references=True)
rows = []
for ad in ar.get_assets_by_path('/Game/Library', recursive=True):
    pk = str(ad.package_name)
    if '/Maps/' in pk:
        continue
    refs = [str(r) for r in (ar.get_referencers(pk, ropts) or []) if str(r) != pk]
    if not refs:
        rows.append('%s\t%s' % (str(ad.asset_class_path.asset_name), pk))
rows.sort()
with open(SAVED + r'\audit_library_orphans.txt', 'w') as f:
    f.write('\n'.join(rows))
unreal.log('AUDIT_DONE all=%d reach=%d unreached=%d lib_orphans=%d' % (len(all_pk), len(seen), len(un), len(rows)))
