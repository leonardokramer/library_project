"""Desenha a planta da cidade a partir de Saved/TownCatalog/boxes.json (rodar fora do editor, com Pillow).
uso: python town_plan_draw.py <saida.png> [xmin xmax ymin ymax] ; norte (+Y) para cima, leste (+X) para a direita."""
import json, sys, re
from PIL import Image, ImageDraw
B = json.load(open(r'C:\Users\krame\OneDrive\Documentos\Unreal Projects\library_project\Saved\TownCatalog\boxes.json'))
out = sys.argv[1]
x0, x1, y0, y1 = (map(float, sys.argv[2:6]) if len(sys.argv) > 5 else (-4000, 9000, -9000, 6000))
W = 1000; sc = W / (x1 - x0); H = int((y1 - y0) * sc)
im = Image.new('RGB', (W, H), (245, 245, 240)); d = ImageDraw.Draw(im)
def P(x, y): return ((x - x0) * sc, (y1 - y) * sc)
COL = [(r'^(ST_)', (200, 200, 200)), (r'Southern_Oak|Tree|Pine|Birch|Shrub|Foliage', (150, 200, 140)),
       (r'L_Library$', (200, 60, 60)), (r'^DB_W', (120, 90, 160)), (r'^DB_E', (90, 120, 170)),
       (r'L_Town_StripMall', (220, 150, 60)), (r'L_Town_Church', (160, 120, 80)), (r'L_Town_House', (100, 160, 160)),
       (r'L_Town_Trailer', (120, 160, 100)), (r'L_Town_School', (180, 180, 90))]
items = []
for lab, lvl, m, ax0, ax1, ay0, ay1, z0, z1 in B:
    key = lab + ' ' + lvl + ' ' + m
    c = (170, 170, 170)
    for pat, col in COL:
        if re.search(pat, lab) or re.search(pat, lvl) or re.search(pat, m):
            c = col; break
    if ax1 - ax0 > 6000 or ay1 - ay0 > 6000: continue
    items.append((z1, c, ax0, ax1, ay0, ay1))
for z1, c, ax0, ax1, ay0, ay1 in sorted(items, key=lambda t: t[1] == (200, 200, 200), reverse=True):
    a = P(ax0, ay1); b = P(ax1, ay0)
    d.rectangle([a, b], outline=c)
for gx in range(int(x0 // 1000) * 1000, int(x1) + 1, 1000):
    d.line([P(gx, y0), P(gx, y1)], fill=(225, 225, 225)); d.text(P(gx + 20, y1 - 20), str(gx // 100), fill=(0, 0, 0))
for gy in range(int(y0 // 1000) * 1000, int(y1) + 1, 1000):
    d.line([P(x0, gy), P(x1, gy)], fill=(225, 225, 225)); d.text(P(x0 + 20, gy + 120), str(gy // 100), fill=(0, 0, 0))
im.save(out); print(out, im.size)
