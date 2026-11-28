# PDF « Terrains constructibles » d'une commune + tableau Excel complet
import json, sys, os, re, math, datetime, urllib.parse
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.lib.colors import HexColor, white

src, imgdir, out, commune = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
NMAX = int(sys.argv[5]) if len(sys.argv) > 5 else 150
D = json.load(open(src))
FD = os.environ.get('TU_FONTS', '/mnt/skills/examples/canvas-design/canvas-fonts/')
pdfmetrics.registerFont(TTFont('R', FD + 'WorkSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('B', FD + 'WorkSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('I', FD + 'WorkSans-Italic.ttf'))
pdfmetrics.registerFont(TTFont('S', FD + 'InstrumentSerif-Regular.ttf'))
TC, INK, MUTE, LINE, SOFT = HexColor('#A3462C'), HexColor('#22201D'), HexColor('#6E6760'), HexColor('#E7DFD7'), HexColor('#F8F3EE')
W, H = A4; M = 42
LOGO = os.environ.get('TU_LOGO', '/home/claude/terrenurbanisme-site/favicon-512.png')
c = canvas.Canvas(out, pagesize=A4)
c.setTitle(f'Terrains constructibles · {commune}'); c.setAuthor('TerrenUrbanisme')
page = [0]
def nb(n): return f'{n:,}'.replace(',', ' ')
def foot():
    page[0] += 1
    c.setFont('R', 8); c.setFillColor(MUTE)
    c.drawString(M, 24, f'TerrenUrbanisme · Terrains constructibles · {commune}')
    c.drawRightString(W - M, 24, str(page[0]))
def para(txt, x, y, w, font='R', size=10, color=INK, lead=1.38):
    c.setFont(font, size); c.setFillColor(color)
    for ln in simpleSplit(txt, font, size, w):
        c.drawString(x, y, ln); y -= size * lead
    return y
def h1(t, y):
    c.setFont('S', 30); c.setFillColor(INK); c.drawString(M, y, t); return y - 14
def label(t, x, y):
    c.setFont('B', 7.5); c.setFillColor(TC); c.drawString(x, y, t.upper()); return y - 13

ACT = re.compile(r'^(1AU|U)(E|eq|Camp|X|Y|Z|I)')
T = [t for t in D['terrains'] if not ACT.match(t['zone'])]
lib = [t for t in T if t['type'] == 'libre']; div = [t for t in T if t['type'] == 'divisible']
Z = D['zones']
mois = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
today = datetime.date.today(); dtxt = f'{today.day} {mois[today.month-1]} {today.year}'

# ---------- Interprétation ----------
def niveaux(t):
    n = None
    for typ, l, a in t.get('prescriptions') or []:
        m = re.search(r'R\+(\d)', l)
        if typ.startswith('39') and m and a >= 0.3: n = int(m.group(1)) + 1
    rg = (Z.get(t['zone']) or {}).get('regle') or {}
    return n
def emp_zone(z):
    rg = (Z.get(z) or {}).get('regle') or {}
    txt = rg.get('emprise_txt') or ''
    if not txt: return None
    P = r'(\d+(?:[.,]\d+)?)\s*%'
    NR = r'non r[ée]glement|sans objet|pas de r[èe]gle|n.est pas r[ée]glement'
    for m in re.finditer(r'(?<![A-Za-z0-9])' + re.escape(z) + r'(?![A-Za-z0-9])', txt):
        before = re.split(r'[(;.]', txt[max(0, m.start() - 90):m.start()])[-1]
        if re.search(NR, before, re.I): return 'libre'
        pb = re.findall(P, before)
        if pb: return float(pb[-1].replace(',', '.'))
        after = re.split(r'[(;,.]', txt[m.end():m.end() + 75])[0]
        pa = re.findall(P, after)
        if pa: return float(pa[0].replace(',', '.'))
    head = re.split(r'[(;.]', txt)[0]
    if re.search(NR, head, re.I): return 'libre'
    ph = re.findall(P, head)
    if ph and not re.search(r'secteur|zone [A-Z0-9]', head): return float(ph[0].replace(',', '.'))
    return None
EMP = {z: emp_zone(z) for z in Z}
def emprise(t):
    e = EMP.get(t['zone'])
    return e if isinstance(e, (int, float)) else None
def points(t):
    P = []
    for typ, l, a in sorted(t.get('prescriptions') or [], key=lambda x: -x[2]):
        part = '' if a >= 0.9 else f' (sur {round(a*100)} % du terrain)'
        if typ.startswith('02'): P.append(('risque', l.rstrip('_ ') .replace('_', ' : ') + part))
        elif typ.startswith('56'): P.append(('info', 'Résidence principale imposée pour les logements neufs' + part))
        elif typ.startswith('35'): P.append(('risque', 'Espace stratégique agricole du PADDUC : construction très encadrée' + part))
        elif typ.startswith('17'): P.append(('info', 'Mixité sociale : une part de logements sociaux peut être exigée' + part))
        elif typ.startswith('18'): P.append(('info', "Secteur d'OAP : le projet doit suivre l'orientation d'aménagement" + part))
        elif typ.startswith('07'): P.append(('risque', 'Espace paysager protégé : partie à préserver' + part))
        elif typ.startswith('05'): P.append(('risque', 'Emplacement réservé pour un équipement public' + part))
        elif typ.startswith('01'): P.append(('risque', 'Espace boisé classé : partie inconstructible' + part))
        elif typ.startswith('39'): continue
        else: P.append(('info', l + part))
    if (t.get('gris') or 0) >= 0.38: P.insert(0, ('risque', 'Sol en grande partie revêtu ou occupé sur la vue aérienne (parking, dépôt, chantier ?) : à vérifier sur place'))
    seen, out_ = set(), []
    for k, v in P:
        if v not in seen: seen.add(v); out_.append((k, v))
    return out_[:4]
def score(t):
    s = t['libre_m2'] ** 0.5
    s -= 12 * sum(1 for k, v in points(t) if k == 'risque')
    if t['type'] == 'libre': s += 25
    if (t.get('proprio') or '').upper().startswith('COMMUNE'): s -= 40
    if (t.get('gris') or 0) >= 0.38: s -= 80
    return s
for t in T: t['_s'] = score(t)
sel_l = sorted(lib, key=lambda t: -t['_s']); sel_d = sorted(div, key=lambda t: -t['_s'])
nl = min(len(sel_l), int(NMAX * 0.6)); nd = min(len(sel_d), NMAX - nl)
sel = sel_l[:nl] + sel_d[:nd]

# ---------- Page 1 : couverture ----------
c.setFillColor(SOFT); c.rect(0, H - 330, W, 330, stroke=0, fill=1)
c.drawImage(LOGO, M, H - 80, 34, 34, mask='auto')
c.setFont('B', 13); c.setFillColor(INK); c.drawString(M + 44, H - 68, 'TerrenUrbanisme')
c.setFont('B', 9); c.setFillColor(TC); c.drawString(M, H - 140, 'LISTE DES TERRAINS CONSTRUCTIBLES')
c.setFont('S', 44); c.setFillColor(INK); c.drawString(M, H - 190, commune)
y = para(f"Les terrains libres et les grandes parcelles divisibles situés en zone constructible du plan local d'urbanisme, repérés parcelle par parcelle.", M, H - 222, W - 2 * M, 'R', 12, MUTE)
c.setFont('R', 9); c.setFillColor(MUTE); c.drawString(M, H - 300, f'Édition du {dtxt}')
# chiffres clés
ky = H - 400
tiles = [(nb(len(lib)), 'terrain libre' if len(lib) == 1 else 'terrains libres', 'Aucune construction, forme utilisable'),
         (nb(len(div)), 'terrain divisible' if len(div) == 1 else 'terrains divisibles', 'Maison existante, grand jardin détachable'),
         (nb(round(sum(t['libre_m2'] for t in T) / 1e4)) + ' ha', 'de foncier libre', 'Surface cumulée des parties libres')]
tw = (W - 2 * M - 24) / 3
for i, (v, l, sub) in enumerate(tiles):
    x = M + i * (tw + 12)
    c.setStrokeColor(LINE); c.setFillColor(white); c.roundRect(x, ky - 70, tw, 92, 8, stroke=1, fill=1)
    c.setFont('S', 28); c.setFillColor(TC); c.drawString(x + 14, ky - 8, v)
    c.setFont('B', 10); c.setFillColor(INK); c.drawString(x + 14, ky - 28, l)
    para(sub, x + 14, ky - 44, tw - 28, 'R', 8, MUTE)
y = ky - 110
y = label('Ce que contient cette liste', M, y)
for s in [f"Les {nb(len(sel))} terrains les plus intéressants, détaillés une fiche par terrain : vue aérienne, surface, zone, ce qu'on peut y construire, points d'attention.",
          f"Le tableau complet des {nb(len(T))} terrains repérés, dans le fichier Excel joint.",
          "La marche à suivre pour contacter le propriétaire et lancer votre projet."]:
    c.setFillColor(TC); c.circle(M + 3, y + 3, 2, stroke=0, fill=1); y = para(s, M + 12, y, W - 2 * M - 12, 'R', 10.5) - 4
y -= 6
y = label('Document d’urbanisme utilisé', M, y)
y = para(f"Plan local d'urbanisme de {commune} publié sur le Géoportail de l'urbanisme ({D['document']}). Seules les zones urbaines (U) et à urbaniser ouvertes (1AU) sont retenues ; les zones 2AU, fermées à la construction, sont écartées.", M, y, W - 2 * M, 'R', 10)
foot(); c.showPage()

# ---------- Page 2 : comment passer à l'action ----------
y = h1('Comment passer à l’action', H - 80) - 10
steps = [('Choisir un terrain', "Repérez dans la liste les terrains qui correspondent à votre projet : surface, zone, hauteur possible. Les fiches sont classées du plus intéressant au moins intéressant."),
         ('Identifier le propriétaire', "Quand le terrain appartient à une société ou à une collectivité, son nom figure sur la fiche (fichier public de la DGFiP). Pour un particulier, le nom n'est pas public : demandez-le au service des impôts fonciers (centre des finances publiques), en indiquant la référence cadastrale. Un notaire ou un agent immobilier peut aussi faire la démarche."),
         ('Contacter le propriétaire', "Présentez votre projet et proposez une offre. Pour un terrain divisible, proposez l'achat de la seule partie libre : le propriétaire garde sa maison."),
         ('Vérifier le terrain en détail', "Avant toute offre ferme, commandez le rapport complet de la parcelle sur terrenurbanisme.com : règles exactes de la zone, risques, servitudes, réseaux, ce que vous pouvez construire au mètre carré près."),
         ('Sécuriser auprès de la mairie', "Demandez un certificat d'urbanisme opérationnel : il fige les règles pendant 18 mois. Pour une division, une déclaration préalable de division est déposée avant la vente.")]
for i, (t_, d_) in enumerate(steps):
    c.setFillColor(TC); c.circle(M + 12, y - 4, 12, stroke=0, fill=1)
    c.setFont('B', 12); c.setFillColor(white); c.drawCentredString(M + 12, y - 8.5, str(i + 1))
    c.setFont('B', 12); c.setFillColor(INK); c.drawString(M + 36, y - 2, t_)
    y = para(d_, M + 36, y - 18, W - 2 * M - 36, 'R', 10, INK) - 14
y -= 4
c.setFillColor(SOFT); c.roundRect(M, y - 92, W - 2 * M, 100, 8, stroke=0, fill=1)
label('À savoir', M + 16, y - 12)
para("Un terrain en zone constructible n'est pas forcément constructible en l'état : accès, réseaux, pente ou risque peuvent limiter le projet. Cette liste repère les terrains à fort potentiel ; le rapport complet de la parcelle et le certificat d'urbanisme confirment ce que vous pourrez construire.", M + 16, y - 30, W - 2 * M - 32, 'R', 9.5, INK)
foot(); c.showPage()

# ---------- Page 3 : les zones ----------
y = h1('Les zones constructibles', H - 80) - 6
y = para("Pour chaque zone où des terrains ont été repérés : les règles clés du règlement écrit. L'emprise au sol est la part du terrain que la construction peut couvrir.", M, y, W - 2 * M, 'R', 10, MUTE) - 10
cnt = {}
for t in T: cnt[t['zone']] = cnt.get(t['zone'], 0) + 1
cols = [M, M + 90, M + 190]
c.setFont('B', 8); c.setFillColor(TC)
for x_, h_ in zip(cols, ['ZONE', 'TERRAINS', 'EMPRISE AU SOL MAXIMALE']): c.drawString(x_, y, h_)
y -= 8; c.setStrokeColor(LINE); c.line(M, y, W - M, y); y -= 16
for z in sorted(cnt, key=lambda k: -cnt[k]):
    if y < 70: foot(); c.showPage(); y = H - 70
    rg = (Z.get(z) or {}).get('regle') or {}
    e = EMP.get(z); h = None
    c.setFont('B', 10); c.setFillColor(INK); c.drawString(cols[0], y, z)
    c.setFont('R', 10); c.drawString(cols[1], y, nb(cnt[z]))
    c.drawString(cols[2], y, f'{e:g} %' if isinstance(e, (int, float)) else ('non limitée' if e == 'libre' else '—'))
    y -= 8; c.setStrokeColor(LINE); c.line(M, y, W - M, y); y -= 15
y -= 4
para("« — » : règle à lire dans le rapport complet de la parcelle. La hauteur, fixée par le plan des hauteurs du PLU, figure sur chaque fiche. Les zones d'activités et d'équipements ne sont pas reprises dans cette liste.", M, y, W - 2 * M, 'I', 8.5, MUTE)
foot(); c.showPage()

# ---------- Fiches ----------
def gp_url(t): return f"https://www.geoportail.gouv.fr/carte?c={t['lon']},{t['lat']}&z=19&l0=ORTHOIMAGERY.ORTHOPHOTOS::GEOPORTAIL:OGC:WMTS(1)&l1=CADASTRALPARCELS.PARCELLAIRE_EXPRESS::GEOPORTAIL:OGC:WMTS(1)&permalink=yes"
def tu_url(t): return 'https://terrenurbanisme.com/?' + urllib.parse.urlencode({'commune': commune, 'section': t['section'], 'numero': t['numero']})
def ref(t): return f"Section {t['section'].lstrip('0')} n° {int(t['numero'])}"
CH = 228
def fiche(t, y, idx):
    c.setStrokeColor(LINE); c.setFillColor(white); c.roundRect(M, y - CH, W - 2 * M, CH, 8, stroke=1, fill=1)
    ip = os.path.join(imgdir, t['id'] + '.jpg'); S = CH - 24
    if os.path.exists(ip): c.drawImage(ImageReader(ip), M + 12, y - 12 - S, S, S)
    else: c.setFillColor(SOFT); c.rect(M + 12, y - 12 - S, S, S, stroke=0, fill=1)
    x = M + 24 + S; w = W - M - 12 - x; yy = y - 26
    c.setFont('B', 8); c.setFillColor(TC); c.drawString(x, yy, f"N° {idx} · {'TERRAIN LIBRE' if t['type'] == 'libre' else 'TERRAIN DIVISIBLE'}")
    yy -= 20; c.setFont('B', 15); c.setFillColor(INK); c.drawString(x, yy, ref(t))
    yy -= 15; c.setFont('R', 9); c.setFillColor(MUTE); c.drawString(x, yy, f"Zone {t['zone']} · parcelle de {nb(t['surface'])} m²")
    yy -= 18
    rows = []
    if t['type'] == 'libre': rows.append(('Surface libre', f"{nb(t['libre_m2'])} m², sans construction" if (t.get('bati') or 0) < 20 else f"{nb(t['libre_m2'])} m², seulement un petit abri de {nb(t['bati'])} m²"))
    else: rows.append(('Partie libre', f"{nb(t['libre_m2'])} m² détachables (maison existante de {nb(t['bati'])} m² au sol)"))
    e = emprise(t); n = niveaux(t)
    if e:
        em = round(t['libre_m2'] * e / 100)
        rows.append(('Constructible', f"jusqu'à {nb(em)} m² au sol ({e:g} % du terrain)" + (f", {n} niveau{'x' if n > 1 else ''} au plus (R+{n-1})" if n else '')))
    elif EMP.get(t['zone']) == 'libre': rows.append(('Constructible', 'emprise au sol non limitée par le règlement' + (f", {n} niveau{'x' if n > 1 else ''} au plus" if n else '')))
    elif n: rows.append(('Hauteur', f"{n} niveau{'x' if n > 1 else ''} au plus (R+{n-1})"))
    else: rows.append(('Constructible', 'surface exacte dans le rapport complet'))
    pro = t.get('proprio')
    rows.append(('Propriétaire', pro.title() if pro else 'Particulier (nom à demander aux impôts fonciers)'))
    for k, v in rows:
        c.setFont('B', 8.5); c.setFillColor(INK); c.drawString(x, yy, k)
        yy = para(v, x + 78, yy, w - 78, 'R', 8.5, INK, 1.3) - 3
    P = points(t)
    if P:
        yy -= 2; c.setFont('B', 8); c.setFillColor(TC); c.drawString(x, yy, 'POINTS D’ATTENTION'); yy -= 12
        for k, v in P[:3]:
            if yy < y - CH + 40: break
            c.setFillColor(TC if k == 'risque' else MUTE); c.circle(x + 2.5, yy + 2.8, 1.8, stroke=0, fill=1)
            yy = para(v, x + 9, yy, w - 9, 'R', 8, INK, 1.25) - 2
    # liens
    by = y - CH + 14
    c.setFont('B', 8.5); c.setFillColor(TC)
    t1 = 'Voir sur la carte'; c.drawString(x, by, t1); tw1 = c.stringWidth(t1, 'B', 8.5)
    c.linkURL(gp_url(t), (x, by - 3, x + tw1, by + 9), relative=0)
    t2 = 'Rapport complet de la parcelle'; x2 = x + tw1 + 18; c.drawString(x2, by, t2)
    c.linkURL(tu_url(t), (x2, by - 3, x2 + c.stringWidth(t2, 'B', 8.5), by + 9), relative=0)

def section(title, intro, items, start):
    y = h1(title, H - 80) - 4
    y = para(intro, M, y, W - 2 * M, 'R', 10, MUTE) - 12
    i = start
    for t in items:
        if y - CH < 40: foot(); c.showPage(); y = H - 50
        fiche(t, y, i); y -= CH + 12; i += 1
    foot(); c.showPage(); return i
n0 = section('Terrains libres', f"Les {nb(nl)} terrains libres les plus intéressants sur {nb(len(lib))} repérés : aucune construction, une forme qui permet de bâtir.", sel_l[:nl], 1)
section('Terrains divisibles', f"Les {nb(nd)} parcelles bâties avec la plus grande partie libre, sur {nb(len(div))} repérées : le propriétaire peut vendre le jardin et garder sa maison. En orange sur la vue aérienne : la partie détachable.", sel_d[:nd], n0)

# ---------- Méthode ----------
y = h1('Méthode et sources', H - 80) - 6
st = D['stats']
for k, v in [('Zonage', f"Plan local d'urbanisme publié sur le Géoportail de l'urbanisme ({D['document']}), avec ses prescriptions (risques, hauteurs, servitudes)."),
             ('Parcelles', "Plan cadastral (DGFiP, Etalab). Une parcelle est retenue quand au moins 60 % de sa surface est en zone U ou 1AU."),
             ('Constructions', "Bâtiments du cadastre et de la BD TOPO de l'IGN, qui ajoute les constructions récentes vues sur les photos aériennes."),
             ('Terrain libre', "Moins de 60 m² construits (au plus un abri ou une annexe), au moins 300 m², et assez large pour bâtir (10 m au minimum)."),
             ('Terrain divisible', "Parcelle d'au moins 1 200 m² dont la partie libre, située d'un seul côté de la maison et à plus de 5 m de celle-ci, fait au moins 600 m² et 16 m de large."),
             ('Propriétaires', "Fichier des parcelles des personnes morales (DGFiP, 2026). Les terrains de l'État, des intercommunalités, des copropriétés et des associations syndicales sont écartés."),
             ('Écartés', f"{nb(st.get('ebc_er', 0))} terrains en espace boisé classé ou emplacement réservé, {nb(st.get('risque_fort', 0))} en zone de risque fort, {nb(st.get('au_fermee', 0))} en zone 2AU fermée, {nb(st.get('public', 0))} publics ou collectifs, {nb(st.get('forme', 0))} trop étroits, {nb(st.get('occupe', 0))} occupés (parking, chantier, dépôt, équipement), {nb(st.get('collectif', 0) + st.get('piscine', 0))} parcelles bâties sans vrai jardin détachable (résidence, piscine).")]:
    c.setFont('B', 10); c.setFillColor(INK); c.drawString(M, y, k)
    y = para(v, M + 110, y, W - 2 * M - 110, 'R', 9.5) - 10
y -= 6
para("Les données publiques peuvent comporter des retards (construction très récente, division non encore cadastrée). Avant tout engagement, vérifiez le terrain sur place et commandez son rapport complet.", M, y, W - 2 * M, 'I', 9, MUTE)
y = 120
c.setFont('B', 10); c.setFillColor(INK); c.drawString(M, y, 'TerrenUrbanisme')
para('terrenurbanisme.com · contact@terrenurbanisme.com · SIREN 898 332 473', M, y - 15, W - 2 * M, 'R', 9, MUTE)
foot(); c.save()
print('pdf', out, page[0], 'pages', 'fiches', len(sel))

# ---------- Excel complet ----------
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
wb = Workbook(); ws = wb.active; ws.title = 'Terrains'
hd = ['Type', 'Section', 'Numéro', 'Surface parcelle (m²)', 'Partie libre (m²)', 'Bâti existant (m²)', 'Zone', 'Emprise max (%)', 'Constructible au sol (m²)', 'Niveaux', 'Propriétaire (société)', 'SIREN', "Points d'attention", 'Carte', 'Rapport complet']
ws.append(hd)
for cell in ws[1]: cell.font = Font(bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', fgColor='A3462C'); cell.alignment = Alignment(wrap_text=True, vertical='center')
for t in sorted(T, key=lambda t: -t['_s']):
    e = emprise(t); n = niveaux(t)
    ws.append(['Libre' if t['type'] == 'libre' else 'Divisible', t['section'].lstrip('0'), int(t['numero']), t['surface'], t['libre_m2'], t['bati'] or 0, t['zone'], e, round(t['libre_m2'] * e / 100) if e else None, n,
               (t.get('proprio') or '').title() or None, t.get('siren'), ' ; '.join(v for k, v in points(t)) or None, gp_url(t), tu_url(t)])
    for col in (14, 15):
        cl = ws.cell(ws.max_row, col); cl.hyperlink = cl.value; cl.value = 'Carte' if col == 14 else 'Rapport'; cl.font = Font(color='A3462C', underline='single')
for i, wd in enumerate([10, 8, 8, 12, 12, 12, 9, 10, 12, 8, 30, 12, 60, 8, 9], 1): ws.column_dimensions[chr(64 + i)].width = wd
ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
xo = out.replace('.pdf', '.xlsx'); wb.save(xo); print('xlsx', xo, len(T))

# Planches de contrôle (vignettes des fiches, numérotées)
if os.environ.get('TU_SHEETS'):
    from PIL import Image as PI, ImageDraw as PD
    for k in range(0, len(sel), 30):
        sh = PI.new('RGB', (6 * 220, 5 * 230), 'white'); d = PD.Draw(sh)
        for j, t in enumerate(sel[k:k + 30]):
            p = os.path.join(imgdir, t['id'] + '.jpg'); x, y = (j % 6) * 220, (j // 6) * 230
            if os.path.exists(p): sh.paste(PI.open(p).resize((210, 210)), (x + 5, y + 5))
            d.rectangle([x + 5, y + 5, x + 90, y + 22], fill='black'); d.text((x + 8, y + 8), f"{k + j + 1} {t['type'][0]} {t.get('gris', '')}", fill='white')
        sh.save(os.path.join(os.path.dirname(out), f'planche{k // 30 + 1}.jpg'), quality=78)
