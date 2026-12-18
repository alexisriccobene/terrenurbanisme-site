# Publications « Trouver un terrain constructible » (charte verte) : une carte satellite par commune avec ses terrains,
# + un carrousel de présentation. Sortie : .github/visuels/pubs/<nn>-<slug>/<k>.png (1080 x 1350).
import json, math, os, io, urllib.request, unicodedata, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
def sql(q):
    r = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(), headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': 'tu'})
    return json.load(urllib.request.urlopen(r, timeout=180))
def dl(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'TerrenUrbanisme/1.0'}), timeout=60).read()
FONT = '/tmp/sg.ttf'
if not os.path.exists(FONT): open(FONT, 'wb').write(dl('https://github.com/google/fonts/raw/main/ofl/schibstedgrotesk/SchibstedGrotesk%5Bwght%5D.ttf'))
def F(size, w='Bold'):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
W, H = 1080, 1350
VERT, VERT_F, CREME, ENCRE = (47, 122, 75), (24, 66, 41), (246, 241, 233), (30, 24, 20)
LOGO = Image.open('assets/presse/terrenurbanisme-logo-blanc.png').convert('RGBA')
OUT = '.github/visuels/pubs'; os.makedirs(OUT, exist_ok=True)
fmt = lambda n: f'{n:,}'.replace(',', '\u00a0')
def slug(s): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).strip('-')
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
def texte(d, xy, text, font, maxw, fill, gap=1.12):
    x, y = xy
    for l in wrap(d, text, font, maxw):
        d.text((x, y), l, font=font, fill=fill); y += int(font.size * gap)
    return y
def px(lat, lon, Z):
    n = 2 ** Z * 256; return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
def satellite(pts, Z):
    P = [px(a, b, Z) for a, b in pts]
    best = None
    for cx, cy in P[::max(1, len(P) // 400)]:
        c = sum(1 for x, y in P if abs(x - cx) < W * .42 and abs(y - cy) < H * .3)
        if not best or c > best[0]: best = (c, cx, cy)
    _, cx, cy = best; x0, y0 = int(cx - W / 2), int(cy - H * .45)
    img = Image.new('RGB', (W, H))
    for tx in range(x0 // 256, (x0 + W) // 256 + 1):
        for ty in range(y0 // 256, (y0 + H) // 256 + 1):
            u = f'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg&TILEMATRIX={Z}&TILEROW={ty}&TILECOL={tx}'
            t = None
            for _ in range(3):
                try: t = Image.open(io.BytesIO(dl(u))).convert('RGB'); break
                except Exception: pass
            img.paste(t or Image.new('RGB', (256, 256), (28, 62, 84)), (tx * 256 - x0, ty * 256 - y0))
    big = img.resize((W * 2, H * 2), Image.LANCZOS); d = ImageDraw.Draw(big); n = 0
    for x, y in P:
        X, Y = (x - x0) * 2, (y - y0) * 2
        if 0 < X < W * 2 and 0 < Y < H * 2:
            r = 14; d.ellipse([X - r - 6, Y - r - 6, X + r + 6, Y + r + 6], fill=(255, 255, 255)); d.ellipse([X - r, Y - r, X + r, Y + r], fill=(39, 174, 96)); n += 1
    return big.resize((W, H), Image.LANCZOS), n
def degrade(img, y0, y1, a0, a1, col=(12, 30, 19)):
    ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for y in range(y0, y1): d.line([(0, y), (W, y)], fill=col + (int(a0 + (a1 - a0) * (y - y0) / max(1, y1 - y0)),))
    return Image.alpha_composite(img.convert('RGBA'), ov)
def cta(path, titre):
    im = Image.new('RGB', (W, H), VERT_F); d = ImageDraw.Draw(im)
    logo(im, 90, 110, 70)
    y = texte(d, (90, 330), titre, F(78), W - 180, (255, 255, 255))
    y = texte(d, (90, y + 30), 'Indiquez la commune et la surface recherchée : les terrains situés en zone constructible du PLU s\'affichent immédiatement.', F(38, 'Regular'), W - 180, (214, 232, 220), 1.35)
    d.rounded_rectangle([90, 1010, W - 90, 1120], 26, fill=(255, 255, 255)); d.text((W / 2, 1065), 'terrenurbanisme.com', font=F(46), fill=VERT_F, anchor='mm')
    d.text((W / 2, 1185), 'contact@terrenurbanisme.com', font=F(32, 'Regular'), fill=(214, 232, 220), anchor='mm')
    im.save(path)
CORSE = {'2A': 'CORSE-DU-SUD', '2B': 'HAUTE-CORSE'}
COMMUNES = os.environ.get('INSEE', '2A247 2A288 2A114 2A041 2A004 2B033 2A139 2B050 2A249').replace('-', ' ').split()
idx = 2
for insee in COMMUNES:
    c = sql(f"select nom, n_libre, n_div from terrains_blob where insee='{insee}'")[0]
    pts = [(float(r['lat']), float(r['lon'])) for r in sql(f"select lat, lon from terrains_rows(array['{insee}'])")]
    tot = c['n_libre'] + c['n_div']
    img, n = satellite(pts, int(os.environ.get('Z', '16')))
    img = degrade(img, 0, 420, 215, 0); img = degrade(img, 880, H, 0, 235)
    d = ImageDraw.Draw(img)
    d.text((80, 80), CORSE.get(insee[:2], ''), font=F(30), fill=(190, 230, 205))
    d.text((80, 122), c['nom'], font=F(96), fill=(255, 255, 255))
    d.rounded_rectangle([80, 255, 80 + int(d.textlength('Terrains à bâtir', font=F(30))) + 44, 305], 25, fill=VERT); d.text((102, 280), 'Terrains à bâtir', font=F(30), fill=(255, 255, 255), anchor='lm')
    d.text((80, 960), fmt(tot), font=F(150), fill=(255, 255, 255))
    texte(d, (84, 1125), 'terrains situés en zone constructible du PLU', F(42), W - 160, (255, 255, 255))
    logo(img, 80, 1238, 52); d.text((W - 80, 1264), 'terrenurbanisme.com', font=F(30, 'Regular'), fill=(214, 232, 220), anchor='rm')
    dossier = f'{OUT}/{idx:02d}-{slug(c["nom"])}'; os.makedirs(dossier, exist_ok=True)
    img.convert('RGB').save(f'{dossier}/1.png')
    cta(f'{dossier}/2.png', f'Trouvez votre terrain constructible à {c["nom"]}')
    print(dossier, tot, 'points', n); idx += 1
# carrousel de présentation
dos = f'{OUT}/01-presentation'; os.makedirs(dos, exist_ok=True)
pts = [(float(r['lat']), float(r['lon'])) for r in sql("select lat, lon from terrains_rows(array['2A288'])")]
img, _ = satellite(pts, 17); img = degrade(img, 0, 820, 245, 60); img = degrade(img, 1000, H, 0, 230); d = ImageDraw.Draw(img)
d.text((80, 80), 'NOUVEAU', font=F(30), fill=(190, 230, 205))
y = texte(d, (80, 125), 'Trouvez votre terrain constructible', F(92), W - 160, (255, 255, 255), 1.05)
ov = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle([64, y + 35, W - 64, y + 175], 22, fill=(18, 48, 30, 225)); img = Image.alpha_composite(img, ov); d = ImageDraw.Draw(img)
texte(d, (92, y + 58), 'Chaque point est un terrain situé en zone constructible du PLU.', F(38, 'Regular'), W - 190, (240, 247, 242), 1.3)
logo(img, 80, 1230, 56); img.convert('RGB').save(f'{dos}/1.png')
SL = [('Notre objectif', 'Faciliter votre recherche. Repérages, recherches au cadastre et lecture du plan local d\'urbanisme prennent du temps : TerrenUrbanisme réunit ces informations en quelques minutes, commune par commune.'),
      ('Notre méthode', 'Nous croisons le cadastre, le plan local d\'urbanisme et les bâtiments recensés par l\'IGN pour identifier chaque terrain en zone constructible, nu ou bâti divisible.'),
      ('Pour chaque terrain', 'Référence cadastrale et position exacte, surface, zone du PLU, valeur estimée, contraintes du secteur, et le propriétaire lorsqu\'il s\'agit d\'une société.'),
      ('Identifier le propriétaire', 'Nous vous accompagnons dans la démarche : un accès direct à la parcelle sur France Cadastre, un guide pas à pas et un modèle de courrier pour prendre contact avec le propriétaire.'),
      ('Un suivi complet', 'Vos terrains restent accessibles à vie dans votre espace : visite, contact du propriétaire, courrier, offre d\'achat, acquisition.')]
for k, (t, x) in enumerate(SL, 2):
    im = Image.new('RGB', (W, H), CREME if k % 2 else VERT_F); d = ImageDraw.Draw(im); fg = ENCRE if k % 2 else (255, 255, 255); acc = VERT if k % 2 else (190, 230, 205)
    d.text((90, 140), f'0{k - 1}', font=F(120), fill=acc)
    y = texte(d, (90, 330), t, F(84), W - 180, fg)
    texte(d, (90, y + 40), x, F(44, 'Regular'), W - 180, fg, 1.4)
    if k % 2: d.text((90, 1230), 'TerrenUrbanisme', font=F(34), fill=VERT)
    else: logo(im, 90, 1215, 56)
    im.save(f'{dos}/{k}.png')
cta(f'{dos}/7.png', 'Identifiez les terrains constructibles de votre commune')
print('ok')
