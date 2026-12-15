import json
V = __VALUES__
ABP = '/Game/Library/Characters/Metahumans/ABP_HunterPostProcess.ABP_HunterPostProcess:AnimGraph.AnimGraphNode_ModifyBone_'
def setpin(i, v):
    return execute_tool("editor_toolset.toolsets.blueprint.BlueprintTools.set_pin_value",
        json.dumps({"pin": {"direction": "EGPD_Input", "index_id": 3, "node": {"refPath": ABP + str(i)}}, "value": "%g,%g,%g" % tuple(v)}))
def run():
    for i, v in V.items(): setpin(i, v)
    return {"set": len(V)}
