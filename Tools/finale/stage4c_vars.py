# Cena final, versao 3b (2026-12-16): luzes piscando na caminhada e braco esticando na procura. Variaveis + valores. Idempotente.
import unreal, importlib, os
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
bp=unreal.load_asset('/Game/Library/Blueprints/Story/BP_StreetFinale')
have=[str(v) for v in T.list_variables(bp)]
for n in ['FlkMin','FlkMax','FlkOnP','FlkChance','WFlkMin','WFlkMax','WFlkOnP','WFlkChance','ReachSide','ReachUp','ReachP']:
    if n not in have: T.add_variable(bp,n,'float')
for n in ['Reach','ReachTgt']:
    if n not in have: T.add_variable(bp,n,'Vector')
T.compile_blueprint(bp)
