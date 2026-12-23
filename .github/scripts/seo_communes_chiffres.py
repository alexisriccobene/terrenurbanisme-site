# Pages communes (plu/ et urbanisme/) : titre, description, H1 et encadré « Terrains à bâtir » avec le nombre réel
# de terrains en zone constructible (.github/data/terrains_communes.json : insee, nom, l = nus, d = divisibles). Relançable.
import re, os, glob, json, html, urllib.parse
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = {r['insee']: r for r in json.load(open('.github/data/terrains_communes.json', encoding='utf-8'))}
fmt = lambda n: f'{n:,}'.replace(',', '\u00a0')
fmt_t = lambda n: f'{n:,}'.replace(',', ' ')
n = 0
for f in glob.glob('plu/*/index.html') + glob.glob('urbanisme/*/*/index.html'):
    s = open(f, encoding='utf-8').read()
    m = re.search(r'data-insee="([0-9AB]{5})" data-nom="([^"]+)"', s)
    if not m or m.group(1) not in D: continue
    r = D[m.group(1)]; insee = m.group(1); nom = html.unescape(m.group(2)); nh = html.escape(nom, quote=False)
    tot = r['l'] + r['d']
    if tot < 1: continue
    pl = 's' if tot > 1 else ''
    # Titre de 70 caractères au plus (recommandation Bing) : la marque saute en premier si le nom de commune est long
    T = next(t for t in (f'Terrain constructible {nom} : {fmt_t(tot)} terrain{pl} à bâtir | TerrenUrbanisme', f'Terrain constructible {nom} : {fmt_t(tot)} terrain{pl} à bâtir',
                         f'Terrain constructible {nom} | TerrenUrbanisme', f'Terrain constructible {nom}') if len(t) <= 70 or t == f'Terrain constructible {nom}')
    Dd = (f'{nom} : {fmt_t(tot)} terrain{pl} en zone constructible du PLU ({fmt_t(r["l"])} nu{"s" if r["l"] > 1 else ""}, {fmt_t(r["d"])} bâti{"s" if r["d"] > 1 else ""} divisible{"s" if r["d"] > 1 else ""}). '
          f'Trouvez votre terrain à bâtir, consultez le PLU, le cadastre et les risques, et vérifiez votre parcelle.')
    s = re.sub(r'<title>[^<]*</title>', lambda x: '<title>' + html.escape(T, quote=False) + '</title>', s, count=1)
    for k in ('property="og:title" content="', 'name="twitter:title" content="'):
        s = re.sub('(' + re.escape(k) + ')[^"]*"', lambda x: x.group(1) + html.escape(T) + '"', s)
    for k in ('name="description" content="', 'property="og:description" content="', 'name="twitter:description" content="'):
        s = re.sub('(' + re.escape(k) + ')[^"]*"', lambda x: x.group(1) + html.escape(Dd) + '"', s)
    s = re.sub(r'(<h1 id="c-nom">)[^<]*(</h1>)', lambda x: x.group(1) + f'Terrain constructible à {nh} : PLU, cadastre et terrains à bâtir' + x.group(2), s, count=1)
    u = '/trouver-mon-terrain.html?c=%s&amp;n=%s' % (insee, urllib.parse.quote(nom))
    box = (f'<div class="box ttc" data-tt-lien><p class="ttc-n"><b>{fmt(tot)}</b> terrain{pl} en zone constructible du PLU à {nh}</p>'
           f'<p>Dont {fmt(r["l"])} terrain{"s" if r["l"] > 1 else ""} nu{"s" if r["l"] > 1 else ""} et {fmt(r["d"])} terrain{"s" if r["d"] > 1 else ""} bâti{"s" if r["d"] > 1 else ""} divisible{"s" if r["d"] > 1 else ""}, y compris ceux qui ne sont pas mis en vente. '
           f'Indiquez la surface recherchée : nous vous présentons les terrains les mieux adaptés, avec leur référence cadastrale, leur position, leur valeur estimée et leurs contraintes.</p>'
           f'<a class="btn ttc-b" href="{u}">Voir les terrains constructibles à {nh}</a></div>\n')
    s, k = re.subn(r'<div class="box[^"]*" data-tt-lien>.*?</div>\n', lambda x: box, s, count=1, flags=re.S)
    if not k: continue
    if '.ttc{' not in s:
        s = s.replace('</main>', '<style>.ttc{background:#EEF6F0;border-color:#CFE5D6}.ttc-n{font-size:18px;margin:0 0 6px}.ttc-n b{font-size:28px;color:#2F7A4B;margin-right:4px}.ttc p{line-height:1.55}.ttc-b{background:linear-gradient(180deg,#36925A,#2A7848);margin-top:6px}</style>\n</main>', 1)
    open(f, 'w', encoding='utf-8').write(s); n += 1
print('pages communes chiffrees', n)
