"""Auditoria de sombras (rodar pelo vigia, no mundo do editor).

Conta as luzes locais (ponto/spot/retângulo) com sombra, por região, e as malhas
estáticas que fazem sombra sem Nanite (cada uma é desenhada na CPU para cada luz
que a alcança). Saída: Saved/perf_shadow_audit.txt
"""
import unreal, os, collections

ROOT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved'
W = unreal.UnrealEditorSubsystem().get_editor_world()

def region(p):
    if -760 <= p.x <= 1050 and -470 <= p.y <= 470:
        return 'loja'
    if p.x <= 3500 and -1500 <= p.y <= 1500:
        return 'rua_perto'
    return 'cidade'

out = []
actors = unreal.GameplayStatics.get_all_actors_of_class(W, unreal.Actor)

# ---- luzes
lights = collections.Counter()
shadow_lights = collections.Counter()
detail = []
for a in actors:
    for c in a.get_components_by_class(unreal.LocalLightComponent):
        if not c.is_visible() or c.get_editor_property('intensity') <= 0:
            continue
        p = c.get_world_location()
        r = region(p)
        lights[r] += 1
        if c.get_editor_property('cast_shadows'):
            shadow_lights[r] += 1
            if r == 'loja':
                detail.append('%-40s %-28s %-14s rad %5.0f int %7.1f  (%5.0f,%5.0f,%4.0f) mob %s' % (
                    a.get_actor_label()[:40], c.get_name()[:28], c.get_class().get_name()[:14],
                    c.get_editor_property('attenuation_radius'), c.get_editor_property('intensity'),
                    p.x, p.y, p.z, c.get_editor_property('mobility')))
out.append('LUZES visíveis por região: %s' % dict(lights))
out.append('LUZES com sombra por região: %s' % dict(shadow_lights))
out.append('')
out.append('Luzes com sombra dentro da loja:')
out += sorted(detail)
out.append('')

# ---- malhas
stat = collections.defaultdict(lambda: [0, 0, 0])  # mesh -> [comps, sombra sem nanite, tris]
reg_cnt = collections.Counter()
for a in actors:
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.is_visible():
            continue
        m = c.get_editor_property('static_mesh')
        if m is None:
            continue
        p = c.get_world_location()
        r = region(p)
        n_inst = 1
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            n_inst = c.get_instance_count()
        try:
            nanite = m.get_editor_property('nanite_settings').get_editor_property('enabled')
        except Exception:
            nanite = False
        key = (r, m.get_path_name().split('.')[0])
        s = stat[key]
        s[0] += n_inst
        if c.get_editor_property('cast_shadow') and not nanite:
            s[1] += n_inst
        reg_cnt[(r, 'nanite' if nanite else 'nao_nanite', 'sombra' if c.get_editor_property('cast_shadow') else 'sem_sombra')] += n_inst

out.append('Instâncias de malha por região/nanite/sombra:')
for k, v in sorted(reg_cnt.items()):
    out.append('  %-60s %6d' % (' / '.join(k), v))
out.append('')
out.append('Malhas da LOJA que fazem sombra sem Nanite (mais frequentes):')
rows = sorted(((v[1], k[1]) for k, v in stat.items() if k[0] == 'loja' and v[1] > 0), reverse=True)
for n, path in rows[:45]:
    out.append('  %5d  %s' % (n, path))
out.append('  (total de malhas distintas: %d)' % len(rows))

with open(os.path.join(ROOT, 'perf_shadow_audit.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('ok', len(actors), 'actors')
