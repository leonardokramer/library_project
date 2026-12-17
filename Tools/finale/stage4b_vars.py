# Cena final na rua, versao 2 (2026-12-16): variaveis e valores do BP_StreetFinale para a cacadora "cacando". Idempotente.
import unreal, importlib, os
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
ROOT=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project'
bp=unreal.load_asset('/Game/Library/Blueprints/Story/BP_StreetFinale')
have=[str(v) for v in T.list_variables(bp)]
for n in ['StepAcc','StepNext','ClipT','ClipLen','ClipRate','StepFPS','ScanT','ScanTgt','HYaw','HSpd','HBaseYaw','HLean','LeanJit','JigAmp',
          'JigWalk','JigRun','LeanRun','RunSpeed','RunRate','RunDur','StopScan','StareT','WalkLen','RunLen','IdleLen','BodyScan','BodyScanW','LeanWalk','JitWalk','Sway','SwayWalk','SouthWait','WaitT']:
    if n not in have: T.add_variable(bp,n,'float')
if 'bArrivedH' not in have: T.add_variable(bp,'bArrivedH','bool')
if 'RunAnim' not in have: T.add_object_variable(bp,'RunAnim',unreal.AnimSequence.static_class())
T.compile_blueprint(bp)
o=['vars ok']
open(os.path.join(ROOT,'Saved','stage4b.txt'),'w').write('\n'.join(o)); print('ok')
