# Remplace les réels programmés de l'ancien format par les nouveaux formats (réels CIEL, INFO, TT et carrousels « Trouver un terrain »).
# Avant le 5 janvier 2027 : uniquement des contenus terracotta (vérification). À partir du 5 janvier : lancement « Trouver un terrain » (vert).
import json, os, re, shutil, glob
from PIL import Image
R = '.github/visuels/reels'; IMG = '.github/social/img'; PLAN = '.github/social/plan.json'
plan = json.load(open(PLAN))
infos = {s['id']: s for s in json.load(open('.github/data/reels_infos.json'))}
LANCEMENT = '2027-01-05'
TAGS_V = '#terrainconstructible #terrainabatir #immobilier #construire #urbanisme'
TAGS_T = '#urbanisme #PLU #terrain #immobilier #construction'
def lire(f): return open(f, encoding='utf-8').read().strip()
def item(base, theme, texte, tags, titre):
    t_long = re.sub(r'\n\n#.*$', '', texte, flags=re.S)
    return {'theme': theme, 'texte_instagram': t_long + '\n\n' + tags, 'texte_facebook': t_long, 'texte_linkedin': t_long + '\n\n' + tags,
            'texte_tiktok': t_long + '\n\n' + tags, 'texte_youtube': t_long, 'titre_youtube': (titre[:90] + ' #Shorts')}
terra, vert = [], []
for f in sorted(glob.glob(R + '/CIEL-*.mp4')):
    b = os.path.basename(f)[:-4]; tx = lire(f[:-4] + '.txt')
    terra.append(('reel', b, item(b, tx.split('\n')[0], tx, TAGS_T, tx.split('\n')[0])))
for f in sorted(glob.glob(R + '/INFO-*.mp4')):
    b = os.path.basename(f)[:-4]; sc = infos.get(b[5:])
    if not sc: continue
    tx = lire(f[:-4] + '.txt')
    (vert if sc['palette'] == 'vert' else terra).append(('reel', b, item(b, sc['hook'], tx, TAGS_V if sc['palette'] == 'vert' else TAGS_T, sc['hook'])))
tt = []
for f in sorted(glob.glob(R + '/TT-*.mp4')):
    b = os.path.basename(f)[:-4]; tx = lire(f[:-4] + '.txt')
    tt.append(('reel', b, item(b, tx.split('\n')[0], tx, TAGS_V, tx.split('\n')[0])))
# carrousels « Trouver un terrain » (validés) : textes
CHIF = {'02-porto-vecchio': ('Porto-Vecchio', '1 454'), '03-sotta': ('Sotta', '1 314'), '04-figari': ('Figari', '1 298'), '05-bonifacio': ('Bonifacio', '947'),
        '06-ajaccio': ('Ajaccio', '1 481'), '07-bastia': ('Bastia', '1 040'), '08-lecci': ('Lecci', '682'), '09-calvi': ('Calvi', '731'), '10-propriano': ('Propriano', '352')}
T1 = ("Trouver un terrain à bâtir demande du temps : repérages, recherches au cadastre, lecture du PLU.\n"
      "TerrenUrbanisme facilite ce travail. En quelques minutes, vous voyez les terrains situés en zone constructible de votre commune, avec leur surface, leur zone et leur valeur estimée.\n"
      "Nous vous accompagnons aussi pour identifier le propriétaire, jusqu'au premier courrier.\n"
      "Découvrez les terrains de votre commune sur https://terrenurbanisme.com\nContact : contact@terrenurbanisme.com")
def tc(c, n): return (f"Trouver un terrain à bâtir à {c} demande du temps : repérages, cadastre, plan local d'urbanisme.\n"
                      f"TerrenUrbanisme a identifié {n} terrains situés en zone constructible du PLU à {c}, nus ou bâtis divisibles.\n"
                      "Pour chacun : surface, zone, valeur estimée, et un accompagnement pour identifier le propriétaire.\n"
                      "Découvrez-les sur https://terrenurbanisme.com\nContact : contact@terrenurbanisme.com")
caro = []
for d in sorted(glob.glob('.github/visuels/pubs/*/')):
    k = os.path.basename(d.rstrip('/'))
    ims = []
    for png in sorted(glob.glob(d + '*.png'), key=lambda x: int(os.path.basename(x)[:-4])):
        j = f'TT-pub-{k}-{os.path.basename(png)[:-4]}.jpg'
        Image.open(png).convert('RGB').save(f'{IMG}/{j}', quality=90); ims.append(j)
    if k == '01-presentation': theme, tx = 'Trouvez votre terrain constructible', T1
    else: c, n = CHIF[k]; theme, tx = f'{n} terrains constructibles à {c}', tc(c, n)
    it = item(k, theme, tx, TAGS_V, theme); it['images'] = ims
    caro.append(('carrousel', k, it))
pres = caro.pop(0)
# ordre vert : présentation, puis alternance réel commune / info / carrousel commune, en écartant une même commune
tt_by = {b[3:]: x for x in tt for b in [x[1]]}
seq_v, used = [pres], set()
car_q, tt_q, inf_q = list(caro), list(tt), list(vert)
while car_q or tt_q or inf_q:
    for q in (tt_q, inf_q, car_q):
        if q: seq_v.append(q.pop(0))
# slots
slots = sorted([e for e in plan if e['date'] >= '2026-12-19' and e.get('type') == 'reel'], key=lambda e: e['date'])
avant = [s for s in slots if s['date'] < LANCEMENT]; apres = [s for s in slots if s['date'] >= LANCEMENT]
seq_t = list(terra)
out = []
for s in avant: out.append((s, seq_t.pop(0)))
# après lancement : répartir vert et terracotta de façon régulière, en commençant par la présentation
nv, nt = len(seq_v), len(seq_t); ratio = nv / max(1, nv + nt)
for i, s in enumerate(apres):
    v = i == 0 or int((i + 1) * ratio) > int(i * ratio)
    if (v and seq_v) or not seq_t: out.append((s, seq_v.pop(0)))
    else: out.append((s, seq_t.pop(0)))
reste = len(seq_v) + len(seq_t)
for s, (typ, b, it) in out:
    for k in ('video', 'video_tiktok', 'images', 'origine'): s.pop(k, None)
    s.update(it)
    if typ == 'reel':
        s['type'] = 'reel'; s['video'] = b + '.mp4'
        shutil.copy(f'{R}/{b}.mp4', f'{IMG}/{b}.mp4')
        s['reseaux'] = ['instagram', 'facebook', 'linkedin', 'youtube', 'tiktok']
    else:
        s.pop('type', None); s['reseaux'] = ['instagram', 'facebook', 'linkedin', 'tiktok']
    s['nouveau_format'] = True
json.dump(plan, open(PLAN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('remplacés', len(out), 'non placés', reste)
for s, (typ, b, it) in out: print(s['date'][:10], typ, b)
