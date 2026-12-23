# Pages département (urbanisme/<dep>/) : titre « Terrain constructible <département> », bloc « Trouver un terrain à bâtir »,
# avec les communes qui comptent le plus de terrains si .github/data/terrains_dep.json existe (insee, nom, n). Relançable.
import re, os, glob, json, html, urllib.parse
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CNT = {}
if os.path.exists('.github/data/terrains_dep.json'):
    for r in json.load(open('.github/data/terrains_dep.json')): CNT.setdefault(r['insee'][:3] if r['insee'][:2] in ('97',) else r['insee'][:2], []).append(r)
fmt = lambda n: f'{n:,}'.replace(',', ' ')
n = 0
for f in sorted(glob.glob('urbanisme/*/index.html')):
    dep = f.split('/')[1].upper()
    s = open(f, encoding='utf-8').read()
    m = re.search(r'› ([^<›]+)</div><h1>', s)
    if not m: continue
    nom = m.group(1).strip(); nc = re.search(r'chacune des (\d+) communes', s); nbc = nc.group(1) if nc else ''
    T = f'Terrain constructible {nom} ({dep}) : terrains à bâtir et PLU | TerrenUrbanisme'
    s = re.sub(r'<title>[^<]*</title>', '<title>' + html.escape(T, quote=False) + '</title>', s, count=1)
    s = re.sub(r'(property="og:title" content=")[^"]*"', lambda x: x.group(1) + html.escape(T) + '"', s)
    s = re.sub(r'(name="twitter:title" content=")[^"]*"', lambda x: x.group(1) + html.escape(T) + '"', s)
    D = f'Terrain constructible et terrain à bâtir {nom} ({dep}) : trouvez les terrains constructibles commune par commune et vérifiez le PLU, les règles et les risques' + (f' de chacune des {nbc} communes.' if nbc else '.')
    for k in ('name="description" content="', 'property="og:description" content="', 'name="twitter:description" content="'):
        s = re.sub('(' + re.escape(k) + ')[^"]*"', lambda x: x.group(1) + html.escape(D) + '"', s)
    s = s.replace(f'<h1>Urbanisme et terrains constructibles · {nom} ({dep})</h1>', f'<h1>Terrain constructible {nom} ({dep}) : terrains à bâtir et urbanisme</h1>')
    rows = sorted(CNT.get(dep, []), key=lambda r: -r['n'])
    tot = sum(r['n'] for r in rows)
    top = ''.join('<a href="/trouver-mon-terrain.html?c=%s&amp;n=%s">%s <b>%s</b></a>' % (r['insee'], urllib.parse.quote(r['nom']), html.escape(r['nom']), fmt(r['n'])) for r in rows[:16])
    blk = ('<section class="sec tight" data-tt-dep><div class="wrap"><div class="ttd"><div class="ttd-t"><h2>Trouver un terrain à bâtir dans le département</h2>'
           + (f'<p><b>{fmt(tot)} terrains constructibles</b> repérés dans {len(rows)} communes de {html.escape(nom)}, nus ou bâtis divisibles, même ceux qui ne sont pas à vendre.</p>' if tot else f'<p>Indiquez une commune de {html.escape(nom)}, un rayon et la surface voulue : nous listons les terrains constructibles du secteur, nus ou bâtis divisibles, même ceux qui ne sont pas à vendre.</p>')
           + '<a class="btn ttd-b" href="/trouver-mon-terrain.html">Trouver un terrain constructible</a></div>'
           + (f'<div class="ttd-c"><p class="ttd-k">Communes avec le plus de terrains</p><div class="ttd-l">{top}</div></div>' if top else '')
           + '</div></div></section>\n')
    s = re.sub(r'<section class="sec tight" data-tt-dep>.*?</section>\n', '', s, flags=re.S)
    a = s.index('</section>', s.index('<section class="page-head">')) + len('</section>')
    s = s[:a] + '\n' + blk + s[a:].lstrip('\n')
    if '.ttd{' not in s:
        s = s.replace('</main>', '<style>.ttd{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.2fr);gap:20px;padding:24px;border-radius:20px;background:#EEF6F0;border:1px solid #CFE5D6}.ttd h2{margin:0 0 8px}.ttd p{margin:0 0 14px;line-height:1.55}.ttd-b{background:linear-gradient(180deg,#36925A,#2A7848)}.ttd-k{font-size:12.5px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;color:#2F7A4B}.ttd-l{display:flex;flex-wrap:wrap;gap:8px}.ttd-l a{background:#fff;border:1px solid #CFE5D6;border-radius:99px;padding:7px 12px;text-decoration:none;color:#2A1D17;font-size:14px}.ttd-l b{color:#2F7A4B;margin-left:4px}@media (max-width:800px){.ttd{grid-template-columns:1fr}}</style>\n</main>', 1)
    open(f, 'w', encoding='utf-8').write(s); n += 1
print('departements', n, 'avec chiffres', sum(1 for d in CNT))
