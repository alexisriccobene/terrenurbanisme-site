# Réels « info » : la réponse dès la 1re image (accroche + badge), puis 3 ou 4 points courts, puis l'écran final.
# Scripts dans .github/data/reels_infos.json ; palette verte (Trouver un terrain) ou terracotta (vérification).
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from reels_commun import *
PAL = {'vert': dict(fond=VERT_F, accent=VERT, clair=(214, 232, 220), badge=(39, 174, 96), ombre=(10, 26, 16)),
       'terra': dict(fond=(163, 70, 44), accent=(163, 70, 44), clair=(250, 226, 214), badge=(196, 92, 60), ombre=(36, 16, 10))}
IDS = [x for x in os.environ.get('INSEE', '').split() if x != '-']
for sc in json.load(open('.github/data/reels_infos.json')):
    if IDS and sc['id'] not in IDS: continue
    p = PAL[sc['palette']]
    rows = sql(f"select lat, lon from terrains_rows(array['{sc['insee']}'])")
    P = [px(float(r['lat']), float(r['lon']), 17) for r in rows]
    best = None
    for cx, cy in P[::max(1, len(P) // 300)]:
        n = sum(1 for x, y in P if abs(x - cx) < 500 and abs(y - cy) < 800)
        if not best or n > best[0]: best = (n, cx, cy)
    sat, _, _ = tuiles(best[1], best[2], 17, 1250, 2200)
    voile = Image.new('RGBA', (W, H), p['ombre'] + (150,))
    titre = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(titre)
    logo(titre, 70, 96, 50)
    bf = F(36); bw = int(d.textlength(sc['badge'], font=bf)) + 56
    d.rounded_rectangle([70, 200, 70 + bw, 268], 34, fill=p['badge']); d.text((98, 234), sc['badge'], font=bf, fill=BLANC, anchor='lm')
    yh = texte(d, (70, 305), sc['hook'], F(84), W - 150, BLANC, 1.1)
    cartes = []
    y = max(yh + 50, 760)
    for k, pt in enumerate(sc['points']):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dc = ImageDraw.Draw(c)
        lines = wrap(dc, pt, F(42), W - 270); h = 56 + len(lines) * 54
        dc.rounded_rectangle([60, y, W - 60, y + h], 28, fill=(255, 255, 255, 240))
        dc.ellipse([92, y + 28, 152, y + 88], fill=p['accent']); dc.text((122, y + 58), str(k + 1), font=F(34), fill=BLANC, anchor='mm')
        yy = y + 30
        for l in lines: dc.text((180, yy), l, font=F(42), fill=(34, 30, 28)); yy += 54
        cartes.append(c); y += h + 22
    fin = Image.new('RGB', (W, H), p['fond']); d = ImageDraw.Draw(fin)
    logo(fin, 90, 250, 80)
    yy = texte(d, (90, 470), sc['fin'], F(84), W - 180, BLANC, 1.08)
    d.rounded_rectangle([90, 1150, W - 90, 1270], 30, fill=BLANC); d.text((W / 2, 1210), 'terrenurbanisme.com', font=F(50), fill=p['fond'], anchor='mm')
    d.text((W / 2, 1335), 'contact@terrenurbanisme.com', font=F(36, 'Regular'), fill=p['clair'], anchor='mm')
    d.text((W / 2, 1410), 'Professionnels : devenez partenaire', font=F(34), fill=p['clair'], anchor='mm')
    nom_f = f"{OUT}/INFO-{sc['id']}"; tmp = nom_f + '.tmp.mp4'
    T0, TP, TH, XF = 0.9, 2.3, 1.0, 8
    NM = int((T0 + TP * len(cartes) + TH) * FPS); NC = int(3.4 * FPS); dur = (NM + NC) / FPS
    audio = (f"aevalsrc='0.05*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*0.25*t))+0.04*sin(2*PI*261.63*t)+0.035*sin(2*PI*329.63*t)+0.02*sin(2*PI*440*t)*(0.5+0.5*sin(2*PI*0.5*t))':s=44100:d={dur}")
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-f', 'lavfi', '-i', audio, '-af', f'lowpass=f=1800,afade=t=in:d=0.8,afade=t=out:st={dur - 1.2}:d=1.2',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '25', '-maxrate', '2200k', '-bufsize', '4400k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    for i in range(NM):
        t = i / FPS
        im = camera(sat, 1.0 + 0.15 * i / NM, sat.width / 2, sat.height / 2).convert('RGBA')
        im = Image.alpha_composite(Image.alpha_composite(im, voile), titre)
        for k, c in enumerate(cartes):
            t0 = T0 + TP * k
            if t >= t0:
                a = ease((t - t0) / 0.4); cc = c.copy(); cc.putalpha(cc.getchannel('A').point(lambda q: int(q * a)))
                im = Image.alpha_composite(im, cc.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, int(50 * (1 - a)))))
        im = im.convert('RGB')
        if i == 0: im.save(nom_f + '.jpg', quality=92)
        ff.stdin.write(im.tobytes()); last = im
    for i in range(NC):
        ff.stdin.write((Image.blend(last, fin, min(1, (i + 1) / XF)) if i < XF else fin).tobytes())
    ff.stdin.close(); ff.wait()
    if ff.returncode == 0: os.replace(tmp, nom_f + '.mp4')
    txt = sc['hook'] + '\n\n' + '\n'.join('• ' + x for x in sc['points']) + '\n\n' + (sc['fin'] + '\nVérifiez-le sur https://terrenurbanisme.com' if sc['fin'].endswith('?') else sc['fin'] + ' sur https://terrenurbanisme.com') + '\nContact : contact@terrenurbanisme.com'
    open(nom_f + '.txt', 'w', encoding='utf-8').write(txt)
    print(nom_f, dur)
