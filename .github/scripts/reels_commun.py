# Réels « Trouver un terrain constructible » (charte verte), un par commune, 1080 x 1920, 30 i/s, ~12,5 s.
# Accroche dès la 1re image : le nombre de terrains constructibles de la commune sur sa vue satellite.
# Sortie : .github/visuels/reels/TT-<slug>.mp4 + TT-<slug>.jpg (couverture) + TT-<slug>.txt (texte de publication)
import json, math, os, io, re, subprocess, unicodedata, urllib.request
from PIL import Image, ImageDraw, ImageFont
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
def sql(q):
    r = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(), headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': 'tu'})
    return json.load(urllib.request.urlopen(r, timeout=180))
def dl(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'TerrenUrbanisme/1.0'}), timeout=60).read()
FONT = '/tmp/sg.ttf'
if not os.path.exists(FONT): open(FONT, 'wb').write(dl('https://github.com/google/fonts/raw/main/ofl/schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf'))
_fc = {}
def F(size, w='Bold'):
    k = (size, w)
    if k not in _fc:
        f = ImageFont.truetype(FONT, size)
        try: f.set_variation_by_name(w)
        except Exception: pass
        _fc[k] = f
    return _fc[k]
W, H, FPS = 1080, 1920, 30
VERT, VERT_F, VERT_C, AMBRE, BLANC = (39, 174, 96), (24, 66, 41), (190, 230, 205), (242, 177, 52), (255, 255, 255)
LOGO = Image.open('assets/presse/terrenurbanisme-logo-blanc.png').convert('RGBA')
OUT = '.github/visuels/reels'; os.makedirs(OUT, exist_ok=True)
fmt = lambda n: f'{n:,}'.replace(',', '\u00a0')
def slug(s): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip('-')
def px(lat, lon, Z):
    n = 2 ** Z * 256; return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
def logo(img, x, y, h):
    l = LOGO.resize((int(LOGO.width * h / LOGO.height), h), Image.LANCZOS); img.paste(l, (x, y), l)
def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def texte(d, xy, text, font, maxw, fill, gap=1.12, anchor=None):
    x, y = xy
    for l in wrap(d, text, font, maxw):
        if anchor == 'c': d.text((W / 2, y), l, font=font, fill=fill, anchor='ma')
        else: d.text((x, y), l, font=font, fill=fill)
        y += int(font.size * gap)
    return y
MANQUE = [0]
def tuiles(cx, cy, Z, bw, bh, layer='ORTHOIMAGERY.ORTHOPHOTOS'):
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    img = Image.new('RGB', (bw, bh))
    for tx in range(x0 // 256, (x0 + bw) // 256 + 1):
        for ty in range(y0 // 256, (y0 + bh) // 256 + 1):
            u = f'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER={layer}&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg&TILEMATRIX={Z}&TILEROW={ty}&TILECOL={tx}'
            t = None
            for _ in range(2):
                for fm in ('jpeg', 'png'):
                    try: t = Image.open(io.BytesIO(dl(u.replace('image/jpeg', 'image/' + fm)))).convert('RGB'); break
                    except Exception: pass
                if t: break
            if t is None: MANQUE[0] += 1
            img.paste(t or Image.new('RGB', (256, 256), (28, 62, 84)), (tx * 256 - x0, ty * 256 - y0))
    return img, x0, y0
def degrade(size, y0, y1, a0, a1, col=(10, 26, 16)):
    ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(y0, y1): d.line([(0, y), (size[0], y)], fill=col + (int(a0 + (a1 - a0) * (y - y0) / max(1, y1 - y0)),))
    return ov
def pastille(d, x, y, col, txt, f):
    w = int(d.textlength(txt, font=f)) + 92
    d.rounded_rectangle([x, y, x + w, y + 74], 37, fill=(12, 32, 20, 215)); d.ellipse([x + 26, y + 23, x + 54, y + 51], fill=col, outline=BLANC, width=4)
    d.text((x + 70, y + 37), txt, font=f, fill=BLANC, anchor='lm'); return w
ease = lambda t: 1 - (1 - max(0, min(1, t))) ** 3
def camera(base, s, fx, fy):
    # fenêtre W/s x H/s centrée sur (fx, fy) du fond, ramenée à W x H
    ww, hh = W / s, H / s
    x = min(max(fx - ww / 2, 0), base.width - ww); y = min(max(fy - hh / 2, 0), base.height - hh)
    return base.resize((W, H), Image.BILINEAR, box=(x, y, x + ww, y + hh))
