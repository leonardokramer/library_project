"""Escreve a logica do BP_Ambience (ambience_dsl.json) e ajusta os defaults. Rodar pelo vigia depois do ambience_build.py."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
bp = unreal.load_asset('/Game/Library/Blueprints/BP_Ambience')
have = {str(v) for v in T.list_variables(bp)}
for n in ('LSum', 'LW', 'StreetMix', 'LPF'):
    if n not in have: T.add_variable(bp, n, 'float')
if 'PPos' not in have: T.add_variable(bp, 'PPos', 'Vector')
DSL_SPEC = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools\sound\ambience_dsl.json'
DSL_BP = '/Game/Library/Blueprints/BP_Ambience'
exec(open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools\dsl_run.py', encoding='utf-8-sig').read())
exec(open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Tools\sound\ambience_defaults.py', encoding='utf-8-sig').read())
