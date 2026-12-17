# Cena final, versao 4 (2026-12-16): anda em trechos com paradas para procurar, para a ~27 m, encara imovel e corre.
# Cria as variaveis novas e grava os valores no CDO e na instancia StreetFinale. Rode antes e depois do finale_dsl.py.
import unreal, importlib, os
T=importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
P='/Game/Library/Blueprints/Story/BP_StreetFinale'
bp=unreal.load_asset(P)
have=[str(v) for v in T.list_variables(bp)]
new=[n for n in ['SegT','PauseOn','SegWalkMin','SegWalkMax','SegPauseMin','SegPauseMax','PauseBudget'] if n not in have]
for n in new: T.add_variable(bp,n,'float')
if new: T.compile_blueprint(bp)
V=dict(HStop=unreal.Vector(1735,-2500,0), RunSpeed=1100.0, RunRate=2.8, RunDur=1.4, StopScan=2.2, StareT=2.2,
       JigWalk=1.5, SwayWalk=1.5, JitWalk=1.2, ReachP=0.6, SegWalkMin=1.8, SegWalkMax=2.8, SegPauseMin=2.2, SegPauseMax=3.2, PauseBudget=6.0)
cdo=unreal.get_default_object(bp.generated_class())
for k,v in V.items(): cdo.set_editor_property(k,v)
o=['new vars %s'%new]
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    if a.get_actor_label()=='StreetFinale':
        for k,v in V.items():
            try: a.set_editor_property(k,v)
            except Exception: pass
        o.append('inst HStop %s RunSpeed %s StareT %s test %s'%(a.get_editor_property('HStop'),a.get_editor_property('RunSpeed'),a.get_editor_property('StareT'),a.get_editor_property('bFinaleTest')))
unreal.EditorAssetLibrary.save_asset(P,False)
open(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/stage4d.txt','w').write('\n'.join(o))
