"""Relatório da volta de desempenho (Tools/perf_tour.py).

python Tools/perf_tour_report.py dia [noite ...]
Lê Saved/perf_tour_<label>.json, os CSVs do csvprofile (médias por thread) e os
blocos do profilegpu no log (as passagens mais caras de cada ponto).
"""
import sys, os, json, csv, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Saved')
LOG = os.path.join(ROOT, 'Logs', 'library_project.log')
COLS = ['FrameTime', 'GameThreadTime', 'RenderThreadTime', 'RHIThreadTime', 'GPUTime']


def csv_means(path):
    with open(path, newline='', encoding='utf-8', errors='replace') as f:
        rows = list(csv.reader(f))
    head = rows[0]
    # 1ª coluna = EVENTS (vazia ou texto); o cabeçalho se repete no fim
    data = [r for r in rows[1:] if len(r) == len(head) and r[1] and r[1][0].isdigit()]
    out = {}
    for c in COLS + ['DynamicResolutionPercentage']:
        if c in head:
            i = head.index(c)
            vals = [float(r[i]) for r in data if r[i]]
            if vals:
                out[c] = sum(vals) / len(vals)
    extra = {}
    for i, h in enumerate(head):
        if h.startswith(('Exclusive/GameThread/', 'GPU/', 'Exclusive/RenderThread/', 'RHI/',
                         'DrawCall/', 'LightCount/', 'GPUSceneInstanceCount', 'Ticks/Total',
                         'RenderThreadIdle/', 'PSO/PSOMisses')):
            try:
                vals = [float(r[i]) for r in data if r[i]]
            except ValueError:
                continue
            if vals:
                extra[h] = sum(vals) / len(vals)
    return out, extra


def gpu_blocks():
    """profilegpu: devolve {ponto: [(ms, nome), ...]} com as passagens de 1º/2º nível."""
    txt = open(LOG, encoding='utf-8', errors='replace').read().splitlines()
    res, cur, lines = {}, None, []
    for ln in txt:
        m = re.search(r'PERF_PT (\S+)', ln)
        if m:
            if cur:
                res[cur] = lines
            cur, lines = m.group(1), []
            continue
        if cur is not None:
            lines.append(ln)
            if len(lines) > 400:
                res[cur] = lines
                cur = None
    if cur:
        res[cur] = lines
    return res


def parse_gpu(lines):
    frame = None
    items = []
    for ln in lines:
        m = re.search(r'Frame Time\s*:\s*([\d.]+)\s*ms', ln)
        if m and frame is None:
            frame = float(m.group(1))
        # linhas da tabela: "... ┃ 12.34ms ┃ ... Nome"
        m = re.search(r'LogRHI:.*?([\d.]+)\s*ms.*?([A-Za-z][\w ./()\-:]+?)\s*$', ln)
        if m and '┃' in ln:
            cells = [c.strip() for c in ln.split('┃')]
            ms = [c for c in cells if re.fullmatch(r'[\d.]+\s*ms', c)]
            name = cells[-1] if cells[-1] else cells[-2]
            depth = len(name) - len(name.lstrip())
            if ms:
                items.append((float(ms[0].replace('ms', '')), name.strip(), depth))
    return frame, items


def main(labels):
    blocks = gpu_blocks()
    for lab in labels:
        res = json.load(open(os.path.join(ROOT, 'perf_tour_%s.json' % lab)))
        print('=== %s ===' % lab)
        print('%-14s %6s %6s %6s %6s %6s %6s' % ('ponto', 'frame', 'game', 'render', 'rhi', 'gpu', 'p95'))
        for r in res:
            m, extra = csv_means(r['csv'][0]) if r.get('csv') else ({}, {})
            print('%-14s %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f' % (
                r['name'], m.get('FrameTime', 0), m.get('GameThreadTime', 0),
                m.get('RenderThreadTime', 0), m.get('RHIThreadTime', 0),
                m.get('GPUTime', 0), r['p95_ms']))
            gt = sorted(((v, k) for k, v in extra.items() if k.startswith('Exclusive/GameThread/')), reverse=True)[:6]
            print('     game:', ', '.join('%s %.1f' % (k.split('/')[-1], v) for v, k in gt))
            rt = sorted(((v, k) for k, v in extra.items() if k.startswith('Exclusive/RenderThread/')), reverse=True)[:7]
            print('     rend:', ', '.join('%s %.1f' % (k.split('/')[-1], v) for v, k in rt))
            ks = ['RHI/DrawCalls', 'RHI/PrimitivesDrawn', 'DrawCall/Basepass', 'DrawCall/ShadowDepths',
                  'DrawCall/Prepass', 'DrawCall/Translucency', 'LightCount/All', 'LightCount/UpdatedShadowMaps',
                  'GPUSceneInstanceCount', 'Ticks/Total', 'PSO/PSOMisses']
            print('     cont:', ', '.join('%s %.0f' % (k.split('/')[-1], extra[k]) for k in ks if k in extra))
            gp = sorted(((v, k) for k, v in extra.items() if k.startswith('GPU/')), reverse=True)[:8]
            if gp:
                print('     gpu :', ', '.join('%s %.1f' % (k[4:], v) for v, k in gp))
        print()


if __name__ == '__main__':
    main(sys.argv[1:] or ['dia'])
