# Image d'aperçu (partage WhatsApp, Facebook, LinkedIn…) de « Trouver un terrain constructible » : 1200 x 630, charte verte.
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from reels_commun import *
W2, H2 = 1200, 630
rows = sql("select lat, lon, statut from terrains_rows(array['2A247'])")
Z = 16
P = [px(float(r['lat']), float(r['lon']), Z) + (r['statut'],) for r in rows]
best = None
for cx, cy, _ in P[::max(1, len(P) // 400)]:
    n = sum(1 for x, y, _ in P if abs(x - cx) < 380 and abs(y - cy) < 315)
    if not best or n > best[0]: best = (n, cx, cy)
_, cx, cy = best
sat, x0, y0 = tuiles(cx - 200, cy, Z, W2, H2)
d = ImageDraw.Draw(sat)
for x, y, s in P:
    x -= x0; y -= y0
    if 0 < x < W2 and 0 < y < H2:
        r = 7; d.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=BLANC); d.ellipse([x - r, y - r, x + r, y + r], fill=VERT if s == 'libre' else AMBRE)
im = sat.convert('RGBA')
ov = Image.new('RGBA', (W2, H2), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
for x in range(W2):
    a = 238 if x < 560 else max(0, int(238 * (1 - (x - 560) / 260)))
    do.line([(x, 0), (x, H2)], fill=(14, 40, 25, a))
im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
logo(im, 60, 52, 42)
d.rounded_rectangle([60, 128, 60 + int(d.textlength('NOUVEAU', font=F(24))) + 40, 170], 21, fill=VERT); d.text((80, 149), 'NOUVEAU', font=F(24), fill=BLANC, anchor='lm')
y = texte(d, (60, 196), 'Trouvez votre terrain constructible', F(62), 520, BLANC, 1.06)
y = texte(d, (60, y + 18), 'Tous les terrains à bâtir de votre commune, sur la carte : nus ou divisibles, en zone constructible du PLU.', F(27, 'Regular'), 500, (214, 232, 220), 1.32)
d.rounded_rectangle([60, 520, 480, 580], 30, fill=VERT); d.text((270, 550), 'terrenurbanisme.com', font=F(30), fill=BLANC, anchor='mm')
im.convert('RGB').save('assets/og-trouver.jpg', quality=88)
print('ok', best[0])
