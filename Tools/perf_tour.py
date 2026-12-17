"""Volta de medição de desempenho (rodar pelo vigia, com o PIE já rodando).

Leva o jogador por pontos fixos; em cada um espera a luz assentar (WARM s),
grava SAMPLE s de tempos de quadro (csvprofile + dt do tick), roda um
profilegpu e tira uma foto. Resultado em Saved/perf_tour_<LABEL>.json; os
blocos do profilegpu ficam no log entre "PERF_PT <nome>".

Uso: escreva LABEL em Saved/perf_label.txt (ex.: dia, noite) e mande este
arquivo para Saved/ed_cmd.txt. Leia o resultado com Tools/perf_tour_report.py.
"""
import unreal, os, json, time, glob

ROOT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved'
WARM, SAMPLE = 4.0, 5.0

# nome, (x, y, z do centro da cápsula), (pitch, yaw)
POINTS = [
    ('balcao',        (-640, 170, 102), (-5, 0)),
    ('terreo_meio',   (400, 0, 106),    (-5, 180)),
    ('porta_dentro',  (860, 150, 106),  (0, 10)),
    ('mezz_atrio',    (-200, 100, 426), (-15, 0)),
    ('mezz_leitura',  (840, 120, 426),  (-5, 200)),
    ('rua_sul',       (1764, 200, 160), (0, -90)),
    ('rua_norte',     (1764, 200, 160), (0, 90)),
    ('rua_fachada',   (1900, 150, 160), (5, 180)),
]

_pf = os.path.join(ROOT, 'perf_points.txt')  # opcional: só estes pontos (separados por vírgula)
if os.path.exists(_pf):
    _only = [s.strip() for s in open(_pf).read().split(',') if s.strip()]
    if _only:
        POINTS = [p for p in POINTS if p[0] in _only]

def _label():
    p = os.path.join(ROOT, 'perf_label.txt')
    return open(p).read().strip() if os.path.exists(p) else 'run'

S = {'i': -1, 'phase': 'go', 't': 0.0, 'dts': [], 'res': [], 'label': _label()}

def world():
    return unreal.UnrealEditorSubsystem().get_game_world()

def cmd(c):
    unreal.SystemLibrary.execute_console_command(world(), c)

def csv_files():
    return set(glob.glob(os.path.join(ROOT, 'Profiling', 'CSV', '*.csv')))

def place(pt):
    w = world()
    pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    (x, y, z), (pi, ya) = pt[1], pt[2]
    pawn.set_actor_location(unreal.Vector(x, y, z), False, True)
    pc.set_control_rotation(unreal.Rotator(pitch=pi, yaw=ya, roll=0))

def finish():
    unreal.unregister_slate_post_tick_callback(S['h'])
    out = os.path.join(ROOT, 'perf_tour_%s.json' % S['label'])
    with open(out, 'w') as f:
        json.dump(S['res'], f, indent=1)
    unreal.log('PERF_TOUR_END ' + out)

def tick(dt):
    try:
        if world() is None:
            unreal.log_warning('PERF_TOUR aborted: PIE not running')
            unreal.unregister_slate_post_tick_callback(S['h'])
            return
        S['t'] += dt
        ph = S['phase']
        if ph == 'go':
            S['i'] += 1
            if S['i'] >= len(POINTS):
                finish(); return
            place(POINTS[S['i']])
            S['phase'], S['t'] = 'warm', 0.0
        elif ph == 'warm':
            if S['t'] >= WARM:
                place(POINTS[S['i']])  # de novo, caso tenha escorregado
                S['before'] = csv_files()
                cmd('csvprofile start')
                S['dts'], S['phase'], S['t'] = [], 'sample', 0.0
        elif ph == 'sample':
            S['dts'].append(dt)
            if S['t'] >= SAMPLE:
                cmd('csvprofile stop')
                name = POINTS[S['i']][0]
                unreal.log('PERF_PT ' + name)
                cmd('profilegpu')
                d = sorted(S['dts'])
                n = len(d)
                pawn = unreal.GameplayStatics.get_player_pawn(world(), 0)
                S['res'].append({
                    'name': name, 'frames': n,
                    'avg_ms': 1000 * sum(d) / n,
                    'p50_ms': 1000 * d[n // 2],
                    'p95_ms': 1000 * d[int(n * 0.95)],
                    'max_ms': 1000 * d[-1],
                    'pawn': str(pawn.get_actor_location()),
                    'time': time.time(),
                })
                S['phase'], S['t'] = 'shot', 0.0
        elif ph == 'shot':
            if S['t'] >= 1.0:
                cmd('Shot')
                new = sorted(csv_files() - S['before'])
                S['res'][-1]['csv'] = new
                S['phase'], S['t'] = 'post', 0.0
        elif ph == 'post':
            if S['t'] >= 1.0:
                S['phase'] = 'go'
    except Exception as e:
        unreal.log_error('PERF_TOUR error: %r' % e)
        unreal.unregister_slate_post_tick_callback(S['h'])

cmd('r.ProfileGPU.ShowUI 0')
unreal.log('PERF_TOUR_BEGIN ' + S['label'])
S['h'] = unreal.register_slate_post_tick_callback(tick)
print('perf tour started', S['label'], len(POINTS), 'points')
