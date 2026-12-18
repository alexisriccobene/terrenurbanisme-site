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
def tuiles(cx, cy, Z, bw, bh):
    x0, y0 = int(cx - bw / 2), int(cy - bh / 2)
    img = Image.new('RGB', (bw, bh))
    for tx in range(x0 // 256, (x0 + bw) // 256 + 1):
        for ty in range(y0 // 256, (y0 + bh) // 256 + 1):
            u = f'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/jpeg&TILEMATRIX={Z}&TILEROW={ty}&TILECOL={tx}'
            t = None
            for _ in range(3):
                try: t = Image.open(io.BytesIO(dl(u))).convert('RGB'); break
                except Exception: pass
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
CORSE = {'2A': 'CORSE-DU-SUD', '2B': 'HAUTE-CORSE'}
INSEE = os.environ.get('INSEE', '2A247').replace('-', ' ').replace(',', ' ').split()
for insee in INSEE:
    c = sql(f"select nom, n_libre, n_div from terrains_blob where insee='{insee}'")
    if not c: print('pas de données', insee); continue
    c = c[0]; nom = c['nom']; tot = c['n_libre'] + c['n_div']
    rows = sql(f"select lat, lon, statut, surface, zone, feu from terrains_rows(array['{insee}'])")
    pts = [(float(r['lat']), float(r['lon']), r['statut']) for r in rows]
    # zone la plus dense (vue large, z16)
    Z1, Z2 = 16, 18
    P1 = [px(a, b, Z1) + (s,) for a, b, s in pts]
    best = None
    for cx, cy, _ in P1[::max(1, len(P1) // 400)]:
        n = sum(1 for x, y, _ in P1 if abs(x - cx) < W * .45 and abs(y - cy) < H * .3)
        if not best or n > best[0]: best = (n, cx, cy)
    _, cx, cy = best
    # terrain d'exemple : nu, feu vert, 400 à 1 500 m², proche du centre dense
    cand = [r for r in rows if r['statut'] == 'libre' and r.get('feu') == 'vert' and 400 <= (r['surface'] or 0) <= 1500] or [r for r in rows if r['statut'] == 'libre'] or rows
    ex = min(cand, key=lambda r: (px(float(r['lat']), float(r['lon']), Z1)[0] - cx) ** 2 + (px(float(r['lat']), float(r['lon']), Z1)[1] - cy) ** 2)
    # --- fonds satellites
    BW1, BH1 = 1500, 2600
    sat1, x01, y01 = tuiles(cx, cy, Z1, BW1, BH1)
    ex2 = px(float(ex['lat']), float(ex['lon']), Z2)
    BW2, BH2 = 1400, 2400
    sat2, x02, y02 = tuiles(ex2[0], ex2[1] + 260, Z2, BW2, BH2)  # parcelle un peu au-dessus du centre, la fiche dessous
    ordre = sorted([(x - x01, y - y01, s) for x, y, s in P1 if 0 < x - x01 < BW1 and 0 < y - y01 < BH1], key=lambda p: (p[0] - BW1 / 2) ** 2 + (p[1] - BH1 / 2) ** 2)
    d2 = ImageDraw.Draw(sat2)
    for a, b, s in pts:
        x, y = px(a, b, Z2); x -= x02; y -= y02
        if 0 < x < BW2 and 0 < y < BH2:
            r = 15; d2.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=BLANC); d2.ellipse([x - r, y - r, x + r, y + r], fill=VERT if s == 'libre' else AMBRE)
    exX, exY = ex2[0] - x02, ex2[1] - y02
    # --- calques de texte
    dep = CORSE.get(insee[:2], '')
    hautA = Image.alpha_composite(Image.alpha_composite(degrade((W, H), 0, 730, 238, 225), degrade((W, H), 730, 1000, 225, 0)), degrade((W, H), 1250, H, 0, 150)); d = ImageDraw.Draw(hautA)
    d.text((70, 190), (nom.upper() + ('  ·  ' + dep if dep else '')), font=F(34), fill=VERT_C)
    d.text((62, 238), fmt(tot), font=F(230), fill=BLANC)
    d.text((70, 500), 'terrains constructibles', font=F(82), fill=BLANC)
    texte(d, (72, 610), 'repérés dans le plan local d\'urbanisme de la commune', F(40, 'Regular'), W - 220, (225, 240, 230), 1.3)
    legende = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl_ = ImageDraw.Draw(legende)
    pastille(dl_, 70, 1190, VERT, f"{fmt(c['n_libre'])} terrains nus", F(38))
    pastille(dl_, 70, 1284, AMBRE, f"{fmt(c['n_div'])} terrains bâtis divisibles", F(38))
    hautB = Image.alpha_composite(degrade((W, H), 0, 420, 235, 220), degrade((W, H), 420, 620, 220, 0)); d = ImageDraw.Draw(hautB)
    d.text((70, 190), nom.upper(), font=F(34), fill=VERT_C)
    texte(d, (70, 238), 'Chaque point est un terrain à bâtir', F(76), W - 160, BLANC, 1.08)
    fiche = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fiche)
    fy = 1130
    d.rounded_rectangle([60, fy, W - 60, fy + 360], 34, fill=(255, 255, 255, 245))
    d.rounded_rectangle([100, fy + 38, 100 + int(d.textlength('Terrain nu', font=F(30))) + 44, fy + 88], 25, fill=VERT); d.text((122, fy + 63), 'Terrain nu', font=F(30), fill=BLANC, anchor='lm')
    d.text((100, fy + 112), f"{fmt(int(ex['surface']))} m²", font=F(86), fill=VERT_F)
    d.text((100, fy + 218), f"Zone {ex['zone']} du PLU", font=F(40), fill=(40, 52, 44))
    d.text((100, fy + 276), 'Propriétaire : nous vous guidons pour l\'identifier', font=F(32, 'Regular'), fill=(70, 84, 74))
    marque = Image.new('RGBA', (W, H), (0, 0, 0, 0)); logo(marque, 70, 96, 50)
    # --- écran final
    fin = Image.new('RGB', (W, H), VERT_F); d = ImageDraw.Draw(fin)
    logo(fin, 90, 250, 80)
    y = texte(d, (90, 470), f'Trouvez votre terrain constructible à {nom}', F(84), W - 180, BLANC, 1.08)
    y = texte(d, (90, y + 40), 'Indiquez la surface recherchée : les terrains s\'affichent sur la carte.', F(40, 'Regular'), W - 180, (214, 232, 220), 1.35)
    y = texte(d, (90, y + 24), 'Nous vous accompagnons pour identifier chaque propriétaire.', F(40, 'Regular'), W - 180, (214, 232, 220), 1.35)
    d.rounded_rectangle([90, 1150, W - 90, 1270], 30, fill=BLANC); d.text((W / 2, 1210), 'terrenurbanisme.com', font=F(50), fill=VERT_F, anchor='mm')
    d.text((W / 2, 1335), 'contact@terrenurbanisme.com', font=F(36, 'Regular'), fill=(214, 232, 220), anchor='mm')
    d.text((W / 2, 1410), 'Professionnels : devenez partenaire', font=F(34), fill=VERT_C, anchor='mm')
    # --- rendu
    nom_f = f'{OUT}/TT-{slug(nom)}'
    tmp = nom_f + '.tmp.mp4'
    NA, NB, NC, XF = int(4.6 * FPS), int(4.6 * FPS), int(3.4 * FPS), 8
    dur = (NA + NB + NC) / FPS
    audio = (f"aevalsrc='0.05*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.04*sin(2*PI*277.18*t)+0.035*sin(2*PI*329.63*t)+0.02*sin(2*PI*440*t)*(0.5+0.5*sin(2*PI*0.5*t))':s=44100:d={dur}")
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'lavfi', '-i', audio, '-af', f'lowpass=f=1800,afade=t=in:d=0.8,afade=t=out:st={dur - 1.2}:d=1.2',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    base = sat1.copy(); db = ImageDraw.Draw(base); fait = 0; dernier = None
    for i in range(NA):
        t = i / FPS
        k = len(ordre) if t >= 2.2 else int(len(ordre) * (0.35 + 0.65 * ease(t / 2.2)))
        for x, y, s in ordre[fait:k]:
            r = 8; db.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=BLANC); db.ellipse([x - r, y - r, x + r, y + r], fill=VERT if s == 'libre' else AMBRE)
        fait = max(fait, k)
        im = camera(base, 1.0 + 0.14 * ease(t / 4.6), BW1 / 2, BH1 / 2).convert('RGBA')
        im = Image.alpha_composite(im, hautA)
        if t >= 2.4:
            a = ease((t - 2.4) / 0.4); lg = legende.copy(); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * a))); im = Image.alpha_composite(im, lg)
        im = Image.alpha_composite(im, marque).convert('RGB')
        if i == int(2.3 * FPS): im.save(nom_f + '.jpg', quality=92)
        ff.stdin.write(im.tobytes()); dernier = im
    for i in range(NB):
        t = i / FPS
        s = 1.0 + 0.22 * ease(t / 4.6)
        im = camera(sat2, s, exX, exY + 260 - 240 * ease(t / 4.6)).convert('RGBA')
        # anneau pulsé autour du terrain d'exemple (coordonnées écran)
        ww, hh = W / s, H / s; fx, fy0 = exX, exY + 260 - 240 * ease(t / 4.6)
        x0 = min(max(fx - ww / 2, 0), BW2 - ww); y0 = min(max(fy0 - hh / 2, 0), BH2 - hh)
        X, Y = (exX - x0) * s, (exY - y0) * s
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        R = 46 + 10 * math.sin(t * 6)
        do.ellipse([X - R, Y - R, X + R, Y + R], outline=BLANC, width=7); do.ellipse([X - R - 14, Y - R - 14, X + R + 14, Y + R + 14], outline=(255, 255, 255, 110), width=4)
        im = Image.alpha_composite(im, ov); im = Image.alpha_composite(im, hautB)
        if t >= 0.7:
            a = ease((t - 0.7) / 0.45); fc = fiche.copy(); fc.putalpha(fc.getchannel('A').point(lambda v: int(v * a)))
            im = Image.alpha_composite(im, fc.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, int(60 * (1 - a)))))
        im = Image.alpha_composite(im, marque).convert('RGB')
        if i < XF: im = Image.blend(dernier, im, (i + 1) / (XF + 1))
        ff.stdin.write(im.tobytes()); fin_b = im
    for i in range(NC):
        im = Image.blend(fin_b, fin, min(1, (i + 1) / XF)) if i < XF else fin
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(tmp, nom_f + '.mp4')
    txt = (f"{fmt(tot)} terrains constructibles à {nom}.\n\n"
           f"Nous avons repéré dans le plan local d'urbanisme de {nom} {fmt(c['n_libre'])} terrains nus et {fmt(c['n_div'])} terrains bâtis divisibles. "
           f"Pour chacun : surface, zone, valeur estimée, et un accompagnement pour identifier le propriétaire.\n\n"
           f"Indiquez la surface recherchée et découvrez-les sur https://terrenurbanisme.com\n"
           f"Contact : contact@terrenurbanisme.com\n\n#terrainconstructible #{slug(nom).replace('-', '')} #terrainabatir #immobilier #construiresamaison")
    open(nom_f + '.txt', 'w', encoding='utf-8').write(txt)
    print(nom_f, tot, 'exemple', ex['surface'], ex['zone'])
