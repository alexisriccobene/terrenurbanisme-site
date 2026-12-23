import json, math, os, io, subprocess, urllib.request
from PIL import Image, ImageDraw, ImageFilter
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
def sql(q):
    r = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(), headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': 'tu'})
    return json.load(urllib.request.urlopen(r))
INSEE = os.environ.get('INSEE', '2A288'); Z = 17; W, H = 1800, 1000
pts = sql(f"select lat, lon, statut, surface from terrains_dispo where insee='{INSEE}' and statut in ('libre','divisible') and surface >= 500")
def px(lat, lon):
    n = 2 ** Z; x = (lon + 180) / 360 * n * 256; y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n * 256; return x, y
P = [(px(float(p['lat']), float(p['lon'])), p) for p in pts]
best = None
for (cx, cy), _ in P:
    c = sum(1 for (x, y), _ in P if abs(x - cx) < W / 2 * .8 and abs(y - cy) < H / 2 * .8)
    if not best or c > best[0]: best = (c, cx, cy)
_, cx, cy = best; x0, y0 = int(cx - W / 2), int(cy - H / 2)
img = Image.new('RGB', (W, H))
for tx in range(x0 // 256, (x0 + W) // 256 + 1):
    for ty in range(y0 // 256, (y0 + H) // 256 + 1):
        u = f'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg&TILEMATRIX={Z}&TILEROW={ty}&TILECOL={tx}'
        t = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'tu'})).read())).convert('RGB')
        img.paste(t, (tx * 256 - x0, ty * 256 - y0))
img.save('/tmp/hero-brut.jpg', quality=88)
# version annotée : points du produit
big = img.resize((W * 2, H * 2)); d = ImageDraw.Draw(big)
n = 0
for (x, y), p in P:
    X, Y = (x - x0) * 2, (y - y0) * 2
    if 0 < X < W * 2 and 0 < Y < H * 2:
        col = (163, 70, 44) if p['statut'] == 'libre' else (201, 139, 43); r = 15
        d.ellipse([X - r - 5, Y - r - 5, X + r + 5, Y + r + 5], fill=(255, 255, 255)); d.ellipse([X - r, Y - r, X + r, Y + r], fill=col); n += 1
big.resize((W, H), Image.LANCZOS).save('/tmp/hero-points.jpg', quality=86)
print('points dans le cadre:', n)
