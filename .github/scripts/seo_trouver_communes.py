# Lien « Terrains constructibles à <commune> » vers l'outil Trouver un terrain, sur chaque page commune (18/12/2026).
import re, os, glob, html, urllib.parse
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
MARK = 'data-tt-lien'
def bloc(insee, nom):
    u = '/trouver-mon-terrain.html?c=%s&amp;n=%s' % (insee, urllib.parse.quote(nom))
    return ('<div class="box" %s><strong>Terrains à bâtir à %s.</strong> Indiquez la surface voulue : nous listons les terrains constructibles de la commune et des environs, nus ou divisibles, avec leur référence cadastrale et leur position sur la carte. <a href="%s">Voir les terrains constructibles à %s</a></div>\n' % (MARK, nom, u, nom))
n = 0; manque = []
for f in glob.glob('urbanisme/*/*/index.html') + glob.glob('plu/*/index.html'):
    s = open(f, encoding='utf-8').read()
    if MARK in s: continue
    m = re.search(r'data-insee="([0-9AB]{5})" data-nom="([^"]+)"', s)
    if not m: manque.append(f); continue
    insee, nom = m.group(1), html.unescape(m.group(2))
    nomh = html.escape(nom, quote=False)
    a = re.search(r'<h2>Terrain constructible à [^<]*</h2>', s) or re.search(r"<h2>Ce qu'il faut vérifier avant de construire à [^<]*</h2>", s) or re.search(r'<h2>Questions fréquentes', s)
    if not a: manque.append(f); continue
    s = s[:a.start()] + bloc(insee, nomh) + s[a.start():]
    open(f, 'w', encoding='utf-8').write(s); n += 1
print('communes', n, 'sans ancre', len(manque), manque[:5])
