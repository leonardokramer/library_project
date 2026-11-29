"""Desenha o mapa do plano-mestre a partir de docs/town/masterplan.json (fora do editor, com Pillow).
uso: python Tools/town_masterplan_draw.py  ->  docs/town/masterplan.png
Norte (+Y do Unreal) para cima, leste (+X) para a direita, grade de 25 m."""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, 'docs', 'town', 'masterplan.json'), encoding='utf-8'))
OUT = os.path.join(ROOT, 'docs', 'town', 'masterplan.png')
X0, X1, Y0, Y1 = -145, 160, -235, 205
S = 4.2   # px por metro
W, H = int((X1 - X0) * S), int((Y1 - Y0) * S)
im = Image.new('RGB', (W, H + 150), (246, 244, 238))
d = ImageDraw.Draw(im)
try:
    F = ImageFont.truetype('arial.ttf', 15); FS = ImageFont.truetype('arial.ttf', 12); FB = ImageFont.truetype('arialbd.ttf', 17)
except Exception:
    F = FS = FB = ImageFont.load_default()


def R(r):
    x0, x1, y0, y1 = r
    return [((x0 - X0) * S, (Y1 - y1) * S), ((x1 - X0) * S, (Y1 - y0) * S)]


AREA = {'water': (170, 200, 225), 'woods': (170, 200, 160), 'rock': (165, 160, 150)}
for a in P['areas']:
    d.rectangle(R(a['r']), fill=AREA[a['kind']])
for g in range(int(X0 // 25) * 25, X1 + 1, 25):
    d.line([((g - X0) * S, 0), ((g - X0) * S, H)], fill=(228, 226, 220))
for g in range(int(Y0 // 25) * 25, Y1 + 1, 25):
    d.line([(0, (Y1 - g) * S), (W, (Y1 - g) * S)], fill=(228, 226, 220))
for s in P['streets']:   # calcadas e faixa de grama em volta das ruas que tem
    w = s.get('sidewalk', 0) + s.get('lawn', 0)
    if w:
        x0, x1, y0, y1 = s['r']
        r = [x0, x1, y0 - w, y1 + w] if (x1 - x0) > (y1 - y0) else [x0 - w, x1 + w, y0, y1]
        d.rectangle(R(r), fill=(190, 188, 182))
        if s.get('lawn'):
            l = s['lawn']
            if (x1 - x0) > (y1 - y0):
                d.rectangle(R([x0, x1, y0 - l, y0]), fill=(175, 200, 150)); d.rectangle(R([x0, x1, y1, y1 + l]), fill=(175, 200, 150))
            else:
                d.rectangle(R([x0 - l, x0, y0, y1]), fill=(175, 200, 150)); d.rectangle(R([x1, x1 + l, y0, y1]), fill=(175, 200, 150))
ST = {'road': (95, 95, 100), 'sidewalk': (190, 188, 182), 'alley': (140, 135, 125), 'rail': (120, 90, 70)}
for s in P['streets']:
    d.rectangle(R(s['r']), fill=ST[s['kind']])
for s in P['streets']:
    x0, x1, y0, y1 = s['r']
    if s['kind'] in ('road', 'alley', 'rail') and s['id'] != 'main_road':
        if (x1 - x0) > (y1 - y0):
            d.text(((x0 + 3 - X0) * S, (Y1 - (y0 + y1) / 2) * S - 8), s['name'], fill=(255, 255, 255), font=FS)
        else:
            d.text((((x0 + x1) / 2 - X0) * S - 20, (Y1 - y1 + 30) * S), s['name'], fill=(255, 255, 255), font=FS)
for c in P.get('crosswalks', []):
    (a, b) = R(c['r'])
    for k in range(int(a[0]), int(b[0]), 6):
        d.rectangle([k, a[1], k + 3, b[1]], fill=(250, 250, 250)) if (b[0] - a[0]) > (b[1] - a[1]) else None
    if (b[0] - a[0]) <= (b[1] - a[1]):
        for k in range(int(a[1]), int(b[1]), 6):
            d.rectangle([a[0], k, b[0], k + 3], fill=(250, 250, 250))
d.text(((15.5 - X0) * S, (Y1 + 120) * S), 'MAIN ST', fill=(255, 255, 255), font=FB)
KC = {'hub': (200, 50, 50), 'commercial': (150, 110, 170), 'civic': (175, 125, 70), 'residential': (90, 150, 150),
      'parking': (160, 160, 160), 'vacant': (200, 190, 150), 'industrial': (120, 110, 90), 'park': (130, 170, 110),
      'water': (80, 120, 170), 'underground': (60, 60, 60)}
for l in P['lots']:
    c = KC[l['kind']]
    if l['kind'] == 'underground':
        d.rectangle(R(l['r']), outline=c, width=3)
        continue
    fill = tuple(int(v + (255 - v) * 0.55) for v in c) if l['status'] != 'planejado' else (250, 250, 250)
    d.rectangle(R(l['r']), fill=fill, outline=c, width=3 if l['status'] == 'planejado' else 2)
    (a, b) = R(l['r'])
    d.text((a[0] + 4, a[1] + 3), l['id'], fill=c, font=FB)
    name = l['name'] if len(l['name']) < 30 else l['name'][:28] + '…'
    if b[0] - a[0] > 70:
        d.text((a[0] + 4, a[1] + 22), name, fill=(30, 30, 30), font=FS)
for pth in P.get('paths', []):
    d.rectangle(R(pth['r']), fill=(215, 190, 140), outline=(150, 120, 70))
    (a, b) = R(pth['r'])
    d.text((a[0] + 2, a[1] + 1), pth['id'], fill=(110, 70, 20), font=FS)
# saidas da livraria
for n, (x, y) in enumerate([(11, 0), (-9, 0), (-4, -6), (16, -2)], 1):
    cx, cy = (x - X0) * S, (Y1 - y) * S
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(220, 40, 40))
    d.text((cx - 4, cy - 8), str(n), fill=(255, 255, 255), font=F)
# legenda
y = H + 10
d.text((10, y), 'Plano-mestre de Cedar Point (2026-11-29)  |  grade de 25 m  |  norte para cima  |  preenchido = existe hoje, branco = planejado', fill=(0, 0, 0), font=F)
y += 24
x = 10
for k, c in list(KC.items()) + [('calcada', (190, 188, 182)), ('caminho', (215, 190, 140)), ('pedra', (165, 160, 150))]:
    d.rectangle([x, y, x + 16, y + 16], fill=c); d.text((x + 20, y), k, fill=(0, 0, 0), font=FS); x += 92
y += 26
d.text((10, y), 'Saidas da livraria: 1 porta da frente -> Main St | 2 porta dos fundos -> beco Lantern | 3 janela do mezanino -> escada do W4 | 4 porao -> galeria pluvial (U1) ate o lago', fill=(0, 0, 0), font=FS)
y += 20
d.text((10, y), 'Limites: ferrovia + deposito (norte), lago (sul), mata e cemiterio (leste), paredao de pedra + mata (oeste). Fases: 0 polimento da demo, A beco, B norte, C Widow St, D igreja, E sul e lago, F galeria, G interiores.', fill=(0, 0, 0), font=FS)
im.save(OUT)
print(OUT, im.size)
