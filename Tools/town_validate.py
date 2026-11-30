"""Validador da cidade (rodar pelo vigia ed_watch). Grava Saved/TownCatalog/validate.txt.

Confere, peca por peca (nao pela caixa do grupo):
  1. INTERSECAO: pecas solidas de grupos diferentes (predio x predio, predio x livraria) que se cruzam mais de TOL cm.
  2. FLUTUANDO/ENTERRADO: objetos soltos da rua (ST_, SX_, PR_, TR_, WR_, LD_, NB_, SP_...) cujo pe nao toca nada embaixo.
  3. VAOS: distancia entre predios vizinhos de cada lado da rua (vao de 5 a 120 cm e suspeito: nem colado nem passagem).
  4. ESCALA: malhas com escala nao uniforme > 15 % (textura esticada).
Grupos: rotulo 'DB_<lote>_' = um predio; L_Library = a livraria; cada subnivel de predio pronto = um grupo.
"""
import unreal, os, re, collections, math

OUT = r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\TownCatalog\validate.txt'
TOL = 3.0
FIX = globals().get('FIX', False)   # FIX=True empurra objetos soltos para fora dos predios
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

SOFT = re.compile(r'(?i)decal|poster|sticker|wire|awning|ladder|fire_escape|cable|sign|letter|neon|lamp|light|'
                  r'grass|weed|foliage|plant|tree|bush|ivy|shrub|dandelio|flowe|oak|trash|debris|leaf|leaves|puddle|curb|sidewalk|road|'
                  r'asphalt|ground|landscape|fence|pole|vent|exhaust|pipe|gutter|ac_unit|aircon|electrical|meter|'
                  r'blind|curtain|glass|window_panel|panel_b|panel_d|shutter|cloth|flag')
GROUND_PREFIX = ('TL_', 'ST_', 'SX_', 'PR_', 'TR_', 'WR_', 'NB_', 'SP_', 'LD_', 'MS_', 'DR_', 'NEW_', 'NP_', 'AL_')
BUILD_SUB = ('L_Town_StripMall', 'L_Town_House_A', 'L_Town_House_B', 'L_Town_House_C', 'L_Town_House_D', 'L_Town_House_E', 'L_Town_House_F', 'L_Town_House_G', 'L_Town_House_H', 'L_Town_Church', 'L_Town_School', 'L_Town_Trailer')


def level_name(a):
    try:
        return a.get_outer().get_outer().get_name()
    except Exception:
        return '?'


def mesh_name(a):
    if isinstance(a, unreal.StaticMeshActor):
        sm = a.static_mesh_component.static_mesh
        return sm.get_name() if sm else ''
    return a.get_class().get_name()


def group_of(a):
    lab = a.get_actor_label()
    lvl = level_name(a)
    if lab.startswith('DB_'):
        return 'DB_' + lab.split('_')[1]
    if lvl == 'L_Library':
        if lab.startswith(('Wall', 'Column', 'Beam', 'WallBigger', 'Floor', 'Roof', 'Ceil')) or 'Wall' in lab:
            return 'LIBRARY'
        return None
    if lvl in BUILD_SUB:
        return lvl
    for p in ('NB_', 'MS_', 'BK_'):
        if lab.startswith(p):
            return p + lab.split('_')[1] if lab.count('_') > 1 else p
    return None


def box(a):
    o, e = a.get_actor_bounds(True)
    return (o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z)


def overlap(b1, b2):
    dx = min(b1[1], b2[1]) - max(b1[0], b2[0])
    dy = min(b1[3], b2[3]) - max(b1[2], b2[2])
    dz = min(b1[5], b2[5]) - max(b1[4], b2[4])
    return dx, dy, dz


def run():
    acts = eas.get_all_level_actors()
    groups = collections.defaultdict(list)
    loose = []
    scale_bad = []
    for a in acts:
        if not isinstance(a, unreal.StaticMeshActor):
            continue
        lab = a.get_actor_label()
        s = a.get_actor_scale3d()
        sv = sorted([abs(s.x), abs(s.y), abs(s.z)])
        if sv[0] > 0 and sv[2] / sv[0] > 1.15 and not SOFT.search(mesh_name(a)) and level_name(a) != 'L_Library':
            scale_bad.append((lab, mesh_name(a), round(s.x, 2), round(s.y, 2), round(s.z, 2)))
        g = group_of(a)
        if g and not SOFT.search(mesh_name(a)) and not SOFT.search(lab):
            b = box(a)
            if (b[1] - b[0]) < 5000 and (b[3] - b[2]) < 5000 and b[5] > 5:   # ignora pisos/terrenos gigantes
                groups[g].append((a, b))
        elif lab.startswith(GROUND_PREFIX) and level_name(a) != 'L_Library':
            loose.append(a)
    lines = []
    # 1. intersecao entre grupos
    names = sorted(groups)
    gb = {}
    for g in names:
        bs = [b for _, b in groups[g]]
        gb[g] = (min(b[0] for b in bs), max(b[1] for b in bs), min(b[2] for b in bs), max(b[3] for b in bs), 0, max(b[5] for b in bs))
    hits = []
    for i, g1 in enumerate(names):
        for g2 in names[i + 1:]:
            dx, dy, dz = overlap(gb[g1], gb[g2])
            if dx <= TOL or dy <= TOL:
                continue
            for a1, b1 in groups[g1]:
                for a2, b2 in groups[g2]:
                    dx, dy, dz = overlap(b1, b2)
                    if dx > TOL and dy > TOL and dz > TOL:
                        hits.append((min(dx, dy), g1, a1.get_actor_label(), mesh_name(a1), g2, a2.get_actor_label(), mesh_name(a2)))
    hits.sort(reverse=True)
    lines.append('== INTERSECOES entre grupos (%d) ==' % len(hits))
    for h in hits[:60]:
        lines.append('  %5.0f cm  %s:%s(%s)  x  %s:%s(%s)' % h)
    # 2. objetos soltos flutuando / enterrados
    fl = []
    for a in loose:
        b = box(a)
        cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
        start = unreal.Vector(cx, cy, b[4] + 5)
        end = unreal.Vector(cx, cy, b[4] - 300)
        hit = unreal.SystemLibrary.line_trace_single(world, start, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [a], unreal.DrawDebugTrace.NONE, True)
        if hit:
            t = hit.to_tuple()
            if t[0]:
                gap = b[4] - t[4].z
                if gap > 4:
                    fl.append((gap, a.get_actor_label(), mesh_name(a)))
            else:
                fl.append((999, a.get_actor_label(), mesh_name(a)))
    fl.sort(reverse=True)
    # 2b. objetos soltos atravessando pecas solidas de predios
    cross = []
    allpieces = [(g, a2, b2) for g in groups for a2, b2 in groups[g]]
    for a in loose:
        if re.search(r'(?i)sidewalk|curb|road|asphalt', mesh_name(a)):
            continue
        b = box(a)
        if (b[1] - b[0]) > 3000 or (b[3] - b[2]) > 3000:
            continue
        for g, a2, b2 in allpieces:
            dx, dy, dz = overlap(b, b2)
            if dx > 10 and dy > 10 and dz > 10:
                cross.append((min(dx, dy), a.get_actor_label(), mesh_name(a), g, a2.get_actor_label()))
                if FIX:
                    # empurra para fora pelo eixo de menor sobreposicao (5 cm de folga)
                    loc = a.get_actor_location()
                    if dx < dy:
                        sgn = 1 if (b[0] + b[1]) > (b2[0] + b2[1]) else -1
                        loc.x += sgn * (dx + 5)
                    else:
                        sgn = 1 if (b[2] + b[3]) > (b2[2] + b2[3]) else -1
                        loc.y += sgn * (dy + 5)
                    a.set_actor_location(loc, False, False)
                break
    cross.sort(reverse=True)
    lines.append('== OBJETOS SOLTOS DENTRO DE PREDIOS (%d) ==' % len(cross))
    for c in cross[:60]:
        lines.append('  %5.0f cm  %s (%s)  em  %s:%s' % c)
    lines.append('== FLUTUANDO (pe acima do chao > 4 cm) (%d) ==' % len(fl))
    for f in fl[:40]:
        lines.append('  %5.0f cm  %s (%s)' % f)
    # 3. vaos entre vizinhos ao longo da rua (por lado)
    lines.append('== GRUPOS (caixa das pecas solidas) ==')
    for g in names:
        b = gb[g]
        lines.append('  %-18s X %6.0f..%6.0f  Y %6.0f..%6.0f  Zmax %5.0f  pecas %d' % (g, b[0], b[1], b[2], b[3], b[5], len(groups[g])))
    lines.append('== VAOS entre vizinhos ==')
    for side, sel in (('oeste', lambda b: b[1] < 1600 and b[1] > 600), ('leste', lambda b: b[0] > 2000 and b[0] < 3500)):
        row = sorted([(gb[g][2], gb[g][3], g) for g in names if sel(gb[g])])
        for (y0, y1, g1), (z0, z1, g2) in zip(row, row[1:]):
            gap = z0 - y1
            flag = '  <-- SUSPEITO' if 5 < gap < 120 else ('  <-- SOBREPOE' if gap < -TOL else '')
            lines.append('  %s: %s -> %s  vao %.0f cm%s' % (side, g1, g2, gap, flag))
    lines.append('== ESCALA NAO UNIFORME > 15%% (%d) ==' % len(scale_bad))
    for s in scale_bad[:30]:
        lines.append('  %s %s %s %s %s' % s)
    txt = '\n'.join(lines)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write(txt)
    print(txt[:5000])


run()
