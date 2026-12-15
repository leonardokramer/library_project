"""Textura de feridas da cacadora (repetivel, 1024^2, RGBA linear):
R = nucleo dos cortes/arranhoes (fundo, sangue vivo)   G = halo vermelho inchado em volta
B = hematomas (manchas roxas)                           A = sangue seco espalhado/escorrido
Uso: python Tools/hunter_wound_texture.py <saida.png>"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
N = 1024
random.seed(7)
def layer(): return Image.new('L', (N, N), 0)
def wrap_draw(img, fn):
    # desenha com deslocamentos para ficar repetivel
    for dx in (-N, 0, N):
        for dy in (-N, 0, N):
            fn(ImageDraw.Draw(img), dx, dy)
def curve(x0, y0, ang, length, bend, steps=24):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        a = ang + bend * (t - 0.5)
        pts.append((x0 + math.cos(a) * length * t, y0 + math.sin(a) * length * t + bend * 30 * math.sin(t * math.pi)))
    return pts
core, halo, bruise, blood = layer(), layer(), layer(), layer()
# arranhoes de unhas: grupos de 3-4 linhas paralelas
for _ in range(9):
    x, y = random.uniform(0, N), random.uniform(0, N)
    ang = random.uniform(0, math.pi); L = random.uniform(120, 260); bend = random.uniform(-0.4, 0.4)
    k = random.choice((3, 4)); gap = random.uniform(14, 22)
    for j in range(k):
        ox, oy = -math.sin(ang) * gap * j, math.cos(ang) * gap * j
        pts = curve(x + ox, y + oy, ang, L * random.uniform(0.75, 1.0), bend)
        w = random.choice((2, 3, 3, 4))
        wrap_draw(core, lambda d, dx, dy: d.line([(px + dx, py + dy) for px, py in pts], fill=255, width=w))
        wrap_draw(halo, lambda d, dx, dy: d.line([(px + dx, py + dy) for px, py in pts], fill=200, width=w * 5))
        # gotas que escorrem de alguns arranhoes
        if random.random() < 0.5:
            px, py = pts[random.randint(3, len(pts) - 3)]
            dl = random.uniform(30, 110)
            wrap_draw(blood, lambda d, dx, dy: d.line([(px + dx, py + dy), (px + dx + random.uniform(-4, 4), py + dy + dl)], fill=230, width=random.choice((3, 4, 5))))
# cortes longos e finos (faca)
for _ in range(5):
    x, y = random.uniform(0, N), random.uniform(0, N)
    ang = random.uniform(0, math.pi); L = random.uniform(150, 320)
    pts = curve(x, y, ang, L, random.uniform(-0.15, 0.15))
    wrap_draw(core, lambda d, dx, dy: d.line([(px + dx, py + dy) for px, py in pts], fill=255, width=5))
    wrap_draw(halo, lambda d, dx, dy: d.line([(px + dx, py + dy) for px, py in pts], fill=255, width=16))
    wrap_draw(blood, lambda d, dx, dy: d.line([(px + dx, py + dy) for px, py in pts], fill=255, width=26))
# hematomas
for _ in range(7):
    x, y = random.uniform(0, N), random.uniform(0, N); r = random.uniform(30, 75)
    for _ in range(5):
        cx, cy, rr = x + random.uniform(-r, r) * 0.6, y + random.uniform(-r, r) * 0.6, r * random.uniform(0.4, 0.8)
        wrap_draw(bruise, lambda d, dx, dy: d.ellipse([cx - rr + dx, cy - rr + dy, cx + rr + dx, cy + rr + dy], fill=random.randint(120, 220)))
# manchas de sangue seco (respingos e borrao de mao)
for _ in range(14):
    x, y = random.uniform(0, N), random.uniform(0, N); r = random.uniform(6, 28)
    wrap_draw(blood, lambda d, dx, dy: d.ellipse([x - r + dx, y - r + dy, x + r + dx, y + r + dy], fill=random.randint(150, 255)))
    for _ in range(random.randint(2, 6)):
        a = random.uniform(0, 6.28); dd = r + random.uniform(5, 40); rs = random.uniform(2, 6)
        sx, sy = x + math.cos(a) * dd, y + math.sin(a) * dd
        wrap_draw(blood, lambda d, dx, dy: d.ellipse([sx - rs + dx, sy - rs + dy, sx + rs + dx, sy + rs + dy], fill=200))
core = core.filter(ImageFilter.GaussianBlur(0.8))
halo = halo.filter(ImageFilter.GaussianBlur(6))
bruise = bruise.filter(ImageFilter.GaussianBlur(22))
noise = Image.effect_noise((N, N), 60).filter(ImageFilter.GaussianBlur(3))
blood = ImageChops.multiply(blood.filter(ImageFilter.GaussianBlur(2.5)), noise.point(lambda v: min(255, v * 2)))
Image.merge('RGBA', (core, halo, bruise, blood)).save(sys.argv[1])
print('ok')
