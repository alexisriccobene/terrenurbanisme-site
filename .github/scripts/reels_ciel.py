# Réels « Votre commune vue du ciel, 1950 et aujourd'hui » (charte terracotta), un par commune, 1080 x 1920, ~12 s.
# Accroche dès la 1re image : la photo aérienne ancienne de la commune, puis le volet qui révèle aujourd'hui.
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from reels_commun import *
TERRA, TERRA_F, CREME_ = (163, 70, 44), (92, 36, 22), (246, 241, 233)
CORSE = {'2A': 'CORSE-DU-SUD', '2B': 'HAUTE-CORSE'}
INSEE = os.environ.get('INSEE', '2A247').replace('-', ' ').replace(',', ' ').split()
for insee in INSEE:
    c = sql(f"select nom from terrains_blob where insee='{insee}'")
    if not c: print('pas de données', insee); continue
    nom = c[0]['nom']
    rows = sql(f"select lat, lon from terrains_rows(array['{insee}'])")
    Z = 16
    P = [px(float(r['lat']), float(r['lon']), Z) for r in rows]
    best = None
    for cx, cy in P[::max(1, len(P) // 400)]:
        n = sum(1 for x, y in P if abs(x - cx) < W * .45 and abs(y - cy) < H * .3)
        if not best or n > best[0]: best = (n, cx, cy)
    _, cx, cy = best
    BW, BH = 1300, 2250
    MANQUE[0] = 0; old, _, _ = tuiles(cx, cy, Z, BW, BH, 'ORTHOIMAGERY.ORTHOPHOTOS.1950-1965')
    if MANQUE[0] > 6: print('photo ancienne incomplète', nom, MANQUE[0]); continue
    new, _, _ = tuiles(cx, cy, Z, BW, BH)
    old = old.convert('L').convert('RGB')
    dep = CORSE.get(insee[:2], '')
    def entete(an, sous):
        ov = Image.alpha_composite(Image.alpha_composite(degrade((W, H), 0, 560, 235, 215), degrade((W, H), 560, 760, 215, 0)), degrade((W, H), 1400, H, 0, 140)); d = ImageDraw.Draw(ov)
        logo(ov, 70, 96, 50)
        d.text((70, 190), nom.upper() + ('  ·  ' + dep if dep else ''), font=F(34), fill=(240, 196, 176))
        fs = 200
        while d.textlength(an, font=F(fs)) > W - 140 and fs > 90: fs -= 6
        d.text((62, 236 + (200 - fs) // 2), an, font=F(fs), fill=BLANC)
        texte(d, (70, 470), sous, F(46), W - 160, (245, 232, 224), 1.2)
        return ov
    A = entete('Années 1950', 'Votre commune vue du ciel. Et aujourd\'hui ?')
    B = entete('Aujourd\'hui', 'Ce qui était constructible hier ne l\'est pas toujours aujourd\'hui.')
    msg = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(msg)
    d.rounded_rectangle([60, 1150, W - 60, 1470], 34, fill=CREME_ + (248,))
    y = texte(d, (100, 1190), 'Le plan local d\'urbanisme évolue.', F(50), W - 200, TERRA_F, 1.15)
    texte(d, (100, y + 14), 'Avant de vendre, d\'acheter ou de construire, vérifiez ce que dit la règle aujourd\'hui sur votre terrain.', F(36, 'Regular'), W - 200, (70, 50, 40), 1.32)
    fin = Image.new('RGB', (W, H), TERRA); d = ImageDraw.Draw(fin)
    logo(fin, 90, 250, 80)
    y = texte(d, (90, 470), f'Votre terrain à {nom} est-il constructible ?', F(84), W - 180, BLANC, 1.08)
    y = texte(d, (90, y + 40), 'Zone du PLU, règles de construction, risques et servitudes : la réponse en quelques minutes.', F(40, 'Regular'), W - 180, (250, 226, 214), 1.35)
    d.rounded_rectangle([90, 1150, W - 90, 1270], 30, fill=BLANC); d.text((W / 2, 1210), 'terrenurbanisme.com', font=F(50), fill=TERRA, anchor='mm')
    d.text((W / 2, 1335), 'contact@terrenurbanisme.com', font=F(36, 'Regular'), fill=(250, 226, 214), anchor='mm')
    d.text((W / 2, 1410), 'Professionnels : devenez partenaire', font=F(34), fill=(255, 214, 196), anchor='mm')
    nom_f = f'{OUT}/CIEL-{slug(nom)}'; tmp = nom_f + '.tmp.mp4'
    N1, N2, N3, XF = int(1.3 * FPS), int(7.2 * FPS), int(3.4 * FPS), 8
    dur = (N1 + N2 + N3) / FPS
    audio = (f"aevalsrc='0.05*sin(2*PI*196*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.04*sin(2*PI*246.94*t)+0.035*sin(2*PI*293.66*t)+0.02*sin(2*PI*392*t)*(0.5+0.5*sin(2*PI*0.5*t))':s=44100:d={dur}")
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'lavfi', '-i', audio, '-af', f'lowpass=f=1800,afade=t=in:d=0.8,afade=t=out:st={dur - 1.2}:d=1.2',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '25', '-maxrate', '2200k', '-bufsize', '4400k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    total = N1 + N2
    for i in range(total):
        t = i / FPS; s = 1.0 + 0.12 * (i / total)
        a = camera(old, s, BW / 2, BH / 2); b = camera(new, s, BW / 2, BH / 2)
        # volet : 0 avant 1,3 s ; balayage jusqu'à 3,1 s ; va-et-vient lent ensuite
        if t < 1.3: v = 0.0
        elif t < 3.1: v = ease((t - 1.3) / 1.8)
        elif t < 5.6: v = 1.0
        else: v = 0.5 + 0.5 * math.cos((t - 5.6) * 1.4)
        X = int(W * v)
        im = a.copy()
        if X > 0: im.paste(b.crop((0, 0, X, H)), (0, 0))
        im = im.convert('RGBA')
        if 0 < X < W:
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov); do.rectangle([X - 4, 0, X + 4, H], fill=BLANC)
            do.ellipse([X - 34, H / 2 - 34, X + 34, H / 2 + 34], fill=BLANC); do.text((X, H / 2), '‹ ›', font=F(34), fill=TERRA, anchor='mm')
            im = Image.alpha_composite(im, ov)
        im = Image.alpha_composite(im, A if v < 0.5 else B)
        if t >= 5.0:
            al = ease((t - 5.0) / 0.45); m = msg.copy(); m.putalpha(m.getchannel('A').point(lambda q: int(q * al)))
            im = Image.alpha_composite(im, m.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, int(60 * (1 - al)))))
        im = im.convert('RGB')
        if i == 0: im.save(nom_f + '.jpg', quality=92)
        ff.stdin.write(im.tobytes()); last = im
    for i in range(N3):
        im = Image.blend(last, fin, min(1, (i + 1) / XF)) if i < XF else fin
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(tmp, nom_f + '.mp4')
    txt = (f"{nom} vue du ciel : années 1950 et aujourd'hui.\n\n"
           f"En quelques décennies, le paysage a changé, et les règles d'urbanisme aussi. Un terrain constructible hier ne l'est pas forcément aujourd'hui, et inversement.\n\n"
           f"Avant de vendre, d'acheter ou de construire à {nom}, vérifiez ce que dit le plan local d'urbanisme sur votre terrain : https://terrenurbanisme.com\n"
           f"Contact : contact@terrenurbanisme.com\n\n#urbanisme #{slug(nom).replace('-', '')} #terrainconstructible #patrimoine #immobilier")
    open(nom_f + '.txt', 'w', encoding='utf-8').write(txt)
    print(nom_f)
