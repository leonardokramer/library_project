# Etapa 4 do fim na rua: variaveis novas do BP_StreetFinale e funcao PlayBody no BP_MH_Hunter. Idempotente.
import unreal, importlib, json, os
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
ROOT=r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project'
o=[]
bp=unreal.load_asset('/Game/Library/Blueprints/Story/BP_StreetFinale')
have=[str(v) for v in T.list_variables(bp)]
for n,t in [('HT','float'),('HSpeed','float'),('HRate','float'),('HRaiseDur','float'),('FlkT','float'),('FlkDur','float'),('AppDist','float'),
            ('HPhase','int'),('HSpawn','Vector'),('HStop','Vector'),('HGoal','Vector'),('bHidDone','bool'),('FlkS','float')]:
    if n not in have: T.add_variable(bp,n,t)
T.compile_blueprint(bp)
o.append('vars %s'%[str(v) for v in T.list_variables(bp)])
# funcao PlayBody no BP_MH_Hunter
spec=os.path.join(ROOT,'Saved','hunter_spec.json')
json.dump([['PlayBody',[['Anim','/Script/Engine.AnimSequence'],['Rate','float']],[],
 '''(fn PlayBody (Anim Rate)
  (Components|Animation|PlayAnimation (Variables|Default|GetBody) Anim true)
  (Components|Animation|SetPlayRate (Variables|Default|GetBody) Rate))''','new']],open(spec,'w'))
DSL_SPEC=spec; DSL_BP='/Game/Library/Characters/Metahumans/Hunter/MH_Hunter/BP_MH_Hunter'
exec(open(os.path.join(ROOT,'Tools','dsl_run.py'),encoding='utf-8-sig').read())
h=unreal.load_asset(DSL_BP)
g=[x for x in T.list_graphs(h) if x.get_name()=='PlayBody'][0]
o.append(T.read_graph_dsl(g))
open(os.path.join(ROOT,'Saved','stage4_vars.txt'),'w',encoding='utf-8').write('\n'.join(o)); print('ok')
