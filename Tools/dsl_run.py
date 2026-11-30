"""Escreve funcoes de Blueprint a partir de um JSON (sem MCP), pelo vigia (Saved/ed_cmd.txt).
Uso: defina DSL_SPEC = r'<arquivo.json>' e DSL_BP = '/Game/...BP' antes de exec, ou edite abaixo.
JSON: [[nome, [[param, tipo]...], [[saida, tipo]...], codigo_dsl, modo?], ...]
  tipo: 'bool','int','float','string','vector' ou caminho de classe ('/Game/...X.X_C').
  modo: 'new' (padrao; pula se existir), 'replace' (apaga nos da funcao, menos entrada/saida, e reescreve),
        'event' (codigo vai para o EventGraph, apagando tudo antes).
Log: Saved/dsl_run.log
"""
import json, unreal, traceback
import importlib
T = importlib.import_module('editor_toolset.toolsets.blueprint').BlueprintTools
LOG = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\dsl_run.log'
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(str(s) + '\n')
spec = globals().get('DSL_SPEC')
bpp = globals().get('DSL_BP')
log('=== %s -> %s' % (spec, bpp))
bp = unreal.load_asset(bpp)
graphs = {g.get_name(): g for g in T.list_graphs(bp)}
for item in json.load(open(spec, encoding='utf-8')):
    name, ins, outs, code = item[:4]
    mode = item[4] if len(item) > 4 else 'new'
    try:
        if mode == 'event':
            g = graphs['EventGraph']
            for n in T.find_nodes(g, '', None, False):
                T.delete_node(n)
        elif mode == 'replace':
            g = graphs[name]
            for n in T.find_nodes(g, '', None, False):
                c = n.get_class().get_name()
                if 'FunctionEntry' in c or 'FunctionResult' in c:
                    continue
                T.delete_node(n)
        else:
            if name in graphs:
                log('skip (exists) ' + name)
                continue
            g = T.add_function_graph(bp, name)
            graphs[name] = g
            for pn, pt in ins:
                if pt.startswith('/'):
                    T.add_object_function_param(g, pn, unreal.load_class(None, pt), True)
                else:
                    T.add_function_param(g, pn, pt, True)
            for pn, pt in outs:
                if pt.startswith('/'):
                    T.add_object_function_param(g, pn, unreal.load_class(None, pt), False)
                else:
                    T.add_function_param(g, pn, pt, False)
        r = T.write_graph_dsl(g, code)
        rb = T.read_graph_dsl(g)
        nl = rb.count(chr(10))
        log(('ok %s lines=%d' if nl > 1 else 'EMPTY (veja LogScript no log) %s lines=%d') % (name, nl))
    except Exception:
        log('ERR %s %s' % (name, traceback.format_exc()[-900:]))
try:
    T.compile_blueprint(bp)
    log('compiled status=%s' % bp.get_editor_property('status'))
except Exception:
    log('compile ERR ' + traceback.format_exc()[-600:])
