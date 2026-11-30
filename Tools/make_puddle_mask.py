"""Mascara de poca (2026-11-30): borda irregular, varias pocinhas em volta. Gera Saved/TownPlans/T_Town_PuddleMask.png
com o Python do sistema (PIL); o Tools/town_wet_rust.py importa e usa no decalque M_Town_PuddleDecal."""
from PIL import Image, ImageDraw, ImageFilter
import random
W = 512
r = random.Random(11)
img = Image.new('L', (W, W), 0); d = ImageDraw.Draw(img)
for _ in range(26):                      # corpo principal: uniao de elipses perto do centro
    cx, cy = r.gauss(W / 2, 55), r.gauss(W / 2, 40)
    rx, ry = r.uniform(40, 110), r.uniform(25, 70)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
for _ in range(14):                      # pocinhas soltas
    cx, cy = r.uniform(60, W - 60), r.uniform(60, W - 60)
    rr = r.uniform(6, 22)
    d.ellipse((cx - rr * 1.4, cy - rr, cx + rr * 1.4, cy + rr), fill=255)
img = img.filter(ImageFilter.GaussianBlur(9))
img = img.point(lambda v: 0 if v < 70 else min(255, int((v - 70) * 2.2)))   # borda curta, mas nao serrilhada
img = img.filter(ImageFilter.GaussianBlur(2.5))
img.save(r'C:/Users/krame/OneDrive/Documentos/Unreal Projects/library_project/Saved/TownPlans/T_Town_PuddleMask.png')
print('ok')
