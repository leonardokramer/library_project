"""BP_Ambience: funcoes AudioVol(C, V) e AudioLPF(C, F) chamando o SetVolumeMultiplier / SetLowPassFilterFrequency
do AudioComponent. O DSL resolve esses nomes para o SynthComponent (mesmo type_id), entao o no e criado
criado com create_node(declaring_class=AudioComponent). Rodar pelo vigia. Idempotente."""
import unreal, importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
bp = unreal.load_asset('/Game/Library/Blueprints/BP_Ambience')
AC = unreal.AudioComponent.static_class()
def build(name, pname, type_id, pin):
    gs = {g.get_name(): g for g in T.list_graphs(bp)}
    if name in gs:
        print('skip', name); return  # remove_function_graph + add de novo cria Nome_0 (o nome antigo fica preso ate o GC)
    g = T.add_function_graph(bp, name)
    T.add_object_function_param(g, 'C', AC, True)
    T.add_function_param(g, pname, 'float', True)
    call = T.create_node(g, type_id, unreal.IntPoint(300, 0), AC)
    entry = [n for n in T.find_nodes(g, '', None, False) if 'FunctionEntry' in n.get_class().get_name()][0]
    def pid(node, name, out):
        inf = T.get_node_infos([node])[0]
        for pi in (inf.output_pins if out else inf.input_pins):
            if str(pi.name) == name:
                return pi.pin_id
        raise RuntimeError('pin %s nao achado em %s: %s' % (name, node.get_name(), [str(x.name) for x in (inf.output_pins if out else inf.input_pins)]))
    ok = []
    for a, b in (('then', 'execute'), ('C', 'self'), (pname, pin)):
        ok.append(T.connect_pins(pid(entry, a, True), pid(call, b, False)))
    print(name, 'connect', ok)
    print(T.read_graph_dsl(g))
build('AudioVol', 'V', 'Audio|Components|Audio|SetVolumeMultiplier', 'NewVolumeMultiplier')
build('AudioLPF', 'F', 'Audio|Components|Audio|SetLowPassFilterFrequency', 'InLowPassFilterFrequency')
for old in ('SetVol_0', 'SetVol_1', 'VolTo_0', 'FilterTo_0'):
    if old in {g.get_name() for g in T.list_graphs(bp)}:
        T.remove_function_graph(bp, old)
T.compile_blueprint(bp)
