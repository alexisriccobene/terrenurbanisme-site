# Terrains constructibles d'une commune : parcelles libres en zone U/AU + grandes parcelles bâties divisibles
# Sortie : /tmp/out/terrains-<insee>.json (puis PDF par terrains_pdf.py)
import requests, json, os, re, io, csv, gzip, zipfile, time, math, sys
from shapely.geometry import shape, mapping
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree
from pyproj import Transformer

D = json.load(open('.github/foncier/demande.json'))
INSEE = D['insee'].upper(); DEP = INSEE[:2] if not INSEE.startswith('97') else INSEE[:3]
H = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
WFS = 'https://data.geopf.fr/wfs/ows?service=WFS&version=2.0.0&request=GetFeature&outputFormat=application/json'
SR, REF = os.environ.get('SR', ''), os.environ.get('REF', '')
t0 = time.time()
def log(*a): print(f'[{int(time.time()-t0)}s]', *a, flush=True)
def get(u, timeout=240, tries=5, stream=False):
    for i in range(tries):
        try:
            r = requests.get(u, headers=H, timeout=timeout, stream=stream); r.raise_for_status(); return r
        except Exception as e:
            log('  nouvel essai', i, str(e)[:120]); time.sleep(8 * (i + 1))
    raise RuntimeError('échec ' + u[:160])
def wfs_all(typ, bb, count=1000, extra=''):
    out, st = [], 0
    while True:
        u = f"{WFS}&typeNames={typ}&count={count}&startIndex={st}{extra}&bbox={bb[0]},{bb[1]},{bb[2]},{bb[3]},urn:ogc:def:crs:EPSG::4326"
        try: fs = get(u, tries=3).json().get('features', [])
        except Exception as e:
            log('WFS', typ, str(e)[:100]); my, mx = (bb[0]+bb[2])/2, (bb[1]+bb[3])/2
            if (bb[2]-bb[0]) < 0.005: return out
            for q in ((bb[0],bb[1],my,mx),(bb[0],mx,my,bb[3]),(my,bb[1],bb[2],mx),(my,mx,bb[2],bb[3])): out += wfs_all(typ, q, count, extra)
            return out
        out += fs
        if len(fs) < count: return out
        st += count
L93 = Transformer.from_crs(4326, 2154, always_xy=True).transform
def proj(g): return transform(L93, g)
def gz_json(u):
    return json.loads(gzip.decompress(get(u).content))

# 1. Cadastre de la commune
base = f'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/{DEP}/{INSEE}/cadastre-{INSEE}-'
par = gz_json(base + 'parcelles.json.gz')['features']
bat_cad = gz_json(base + 'batiments.json.gz')['features']
log('parcelles', len(par), 'bâtiments cadastre', len(bat_cad))
g4 = [shape(f['geometry']) for f in par]
minx = min(g.bounds[0] for g in g4); miny = min(g.bounds[1] for g in g4); maxx = max(g.bounds[2] for g in g4); maxy = max(g.bounds[3] for g in g4)
BB = (miny, minx, maxy, maxx)
# découpage en tuiles ~ 2 km pour les WFS
def tiles(bb, step=0.02):
    ny = max(1, math.ceil((bb[2]-bb[0])/step)); nx = max(1, math.ceil((bb[3]-bb[1])/step))
    dy, dx = (bb[2]-bb[0])/ny, (bb[3]-bb[1])/nx
    return [(bb[0]+i*dy, bb[1]+j*dx, bb[0]+(i+1)*dy, bb[1]+(j+1)*dx) for i in range(ny) for j in range(nx)]

# 2. Zonage du PLU (Géoportail de l'urbanisme)
zones, seen = [], set()
for bb in tiles(BB, 0.05):
    for f in wfs_all('wfs_du:zone_urba', bb, 1000):
        p = f['properties']; gid = p.get('gid') or f.get('id')
        if gid in seen: continue
        seen.add(gid)
        part = str(p.get('partition') or '')
        try: g = proj(shape(f['geometry']).buffer(0))
        except Exception: continue
        zones.append({'g': g, 'lib': (p.get('libelle') or '').strip(), 'tz': (p.get('typezone') or '').upper(), 'long': (p.get('libelong') or '').strip(), 'part': part, 'date': p.get('datappro')})
parts = {}
for z in zones: parts[z['part']] = parts.get(z['part'], 0) + z['g'].area
log('zones', len(zones), 'documents', {k: int(v/1e4) for k, v in parts.items()})
# On garde le document qui couvre le plus la commune
commune_geom = proj(unary_union(g4).buffer(0))
def cov(part): return unary_union([z['g'] for z in zones if z['part'] == part]).intersection(commune_geom).area
best = max(parts, key=cov) if parts else None
zones = [z for z in zones if z['part'] == best]
log('document retenu', best, 'zones', len(zones), sorted(set(z['lib'] for z in zones)))
ztree = STRtree([z['g'] for z in zones]) if zones else None

# 3. Prescriptions surfaciques (EBC, emplacements réservés...)
presc = []
for bb in tiles(BB, 0.05):
    for f in wfs_all('wfs_du:prescription_surf', bb, 1000):
        p = f['properties']
        if str(p.get('partition') or '') != best: continue
        try: presc.append({'g': proj(shape(f['geometry']).buffer(0)), 'typ': str(p.get('typepsc') or ''), 'lib': (p.get('libelle') or '')[:80]})
        except Exception: pass
log('prescriptions', len(presc))
ptree = STRtree([x['g'] for x in presc]) if presc else None

# 4. Bâtiments : cadastre + BD TOPO (constructions récentes)
bats = []
for f in bat_cad:
    try: bats.append(proj(shape(f['geometry']).buffer(0)))
    except Exception: pass
nb_bdt = 0
for bb in tiles(BB, 0.02):
    for f in wfs_all('BDTOPO_V3:batiment', bb, 5000, '&propertyName=geometrie,etat_de_l_objet'):
        if (f['properties'].get('etat_de_l_objet') or 'En service') not in ('En service', 'En construction', ''): continue
        try: bats.append(proj(shape(f['geometry']).buffer(0))); nb_bdt += 1
        except Exception: pass
log('bâtiments BD TOPO', nb_bdt)
btree = STRtree(bats)

# 5. Propriétaires personnes morales (DGFiP)
dn = int(DEP[:2]) if DEP[:2].isdigit() else 20
att = 'fichiers_des_parcelles_dpts_1_a_30_situation_2026zip' if dn <= 30 else 'fichier_des_parcelles_31_a_60_situation_2026zip' if dn <= 60 else 'fichiers_des_parcelles_dpts_61_a_976_situation_2026zip'
pm = {}
try:
    zp = '/tmp/pm.zip'
    with get('https://data.economie.gouv.fr/api/v2/catalog/datasets/fichiers-des-locaux-et-des-parcelles-des-personnes-morales/attachments/' + att, timeout=1800, stream=True) as r:
        with open(zp, 'wb') as f:
            for c in r.iter_content(1 << 20): f.write(c)
    z = zipfile.ZipFile(zp); pref = DEP if len(DEP) == 2 else DEP[:2]
    for i in z.infolist():
        if not re.search(r'PM_\d+_NB_' + pref + r'\d?\.csv$', i.filename, re.I): continue
        with z.open(i) as f:
            rd = csv.reader(io.TextIOWrapper(f, encoding='latin-1'), delimiter=';'); next(rd)
            for r in rd:
                try:
                    idu = r[0] + r[2].zfill(3) + ((r[4] or '').strip() or '000').zfill(3) + r[5].strip().rjust(2, '0') + r[6].strip().zfill(4)
                    if not idu.startswith(INSEE): continue
                    siren = r[19].strip()
                    pm[idu] = {'siren': siren if re.fullmatch(r'\d{9}', siren) else None, 'grp': r[20].strip(), 'den': r[23].strip()}
                except Exception: pass
except Exception as e: log('personnes morales', str(e)[:150])
log('parcelles de personnes morales', len(pm))
PUBLIC = re.compile(r"\bETAT\b|MINISTERE|ARMEE|DEFENSE|MILITAIRE|GENDARMERIE|CONSERVATOIRE|SNCF|RESEAU FERRE|OFFICE NATIONAL DES FORETS|\bONF\b|AEROPORT|PORT |CENTRE HOSPITALIER|UNIVERSITE|RECTORAT|\bLYCEE\b|\bCOLLEGE\b|OFFICE PUBLIC|HABITAT|DEPARTEMENT|COLLECTIVITE DE CORSE|REGION", re.I)

# 6. Règles de zone déjà analysées (rapports TerrenUrbanisme)
def charger_regles():
    R_ = {}
    if not SR: return R_
    try:
        r = requests.get(f'https://{REF}.supabase.co/rest/v1/analyses_reglement?select=doc_key,zone,analysis&doc_key=like.*{best}*', headers={'apikey': SR, 'Authorization': 'Bearer ' + SR}, timeout=60)
        for x in r.json():
            a = x.get('analysis') or {}
            if a.get('zone_trouvee') is False or not a.get('regles'): continue
            R_[x['zone'].split('|')[0]] = a
    except Exception as e: log('règles', str(e)[:100])
    return R_
regles = charger_regles()
# Zones U/AU sans règles analysées : analyse demandée sur une parcelle bien centrée dans la zone
manq = sorted(set(z['lib'] for z in zones if (z['tz'].startswith('U') or z['tz'].startswith('AU')) and z['lib'] not in regles and not re.match(r'^\s*2\s*AU', z['lib'], re.I)))
log('zones sans règles', manq)
if SR and manq and D.get('analyser', True):
    gP = [proj(g) for g in g4]; ptree0 = STRtree(gP)
    asked = []
    from shapely.prepared import prep
    for lib in manq:
        zl = [z['g'] for z in zones if z['lib'] == lib]
        best_k, best_a = None, 0
        for zg0 in sorted(zl, key=lambda g: -g.area)[:3]:
            pz = prep(zg0.buffer(-2))
            for k in ptree0.query(zg0):
                G0 = gP[k]
                if 400 < G0.area < 20000 and G0.area > best_a and pz.contains(G0): best_k, best_a = k, G0.area
            if best_k is not None: break
        if best_k is None: continue
        pr = par[best_k]['properties']
        try:
            r = requests.post(f'https://{REF}.supabase.co/functions/v1/stripe-webhook?zones_regles=1', headers={'Authorization': 'Bearer ' + SR, 'content-type': 'application/json'},
                              json={'parcelle': {'insee': INSEE, 'section': pr['section'], 'numero': pr['numero'], 'commune': D.get('commune', '')}}, timeout=60)
            log('analyse demandée', lib, pr['section'], pr['numero'], r.status_code); asked.append(lib)
        except Exception as e: log('analyse', lib, str(e)[:100])
        time.sleep(20)
    t1 = time.time()
    while asked and time.time() - t1 < 1500:
        time.sleep(60); regles = charger_regles()
        rest = [l for l in asked if l not in regles]
        log('règles reçues', len(asked) - len(rest), '/', len(asked))
        if not rest: break
log('zones avec règles analysées', sorted(regles))
def num(txt, pat):
    m = re.search(pat, txt or '', re.I)
    return float(m.group(1).replace(',', '.')) if m else None
def regle_de(lib):
    a = regles.get(lib)
    if not a: return None
    R = {x.get('critere'): x.get('regle') or '' for x in a.get('regles') or []}
    e = R.get('Emprise au sol') or ''; h = R.get('Hauteur maximale') or ''; s = R.get('Surface minimale ou caractéristiques du terrain') or ''
    emp = num(e, r'(\d+(?:[.,]\d+)?)\s*%')
    if emp is None and re.search(r"non r[ée]glement|sans objet|pas d.emprise|n.est pas r[ée]glement", e, re.I): emp = 'libre'
    hm = num(h, r'(\d+(?:[.,]\d+)?)\s*(?:m\b|m[eè]tres)')
    return {'emprise': emp, 'hauteur': hm, 'emprise_txt': e[:400], 'hauteur_txt': h[:300], 'surf_min_txt': s[:200]}

# 7. Analyse parcelle par parcelle
def pp(g):
    return 4 * math.pi * g.area / (g.length ** 2) if g.length else 0
GEO, FREE = {}, {}
res, stats = [], {'u_au': 0, 'trop_petit': 0, 'forme': 0, 'public': 0, 'ebc_er': 0, 'au_fermee': 0, 'bati_sans_reste': 0}
for f, g in zip(par, g4):
    pr = f['properties']; cont = int(pr.get('contenance') or 0)
    if cont < 300: continue
    try: G = proj(g.buffer(0))
    except Exception: continue
    if G.area < 250: continue
    # zone majoritaire
    zs = []
    if ztree is not None:
        for k in ztree.query(G):
            a = zones[k]['g'].intersection(G).area
            if a > 0: zs.append((a, zones[k]))
    if not zs: continue
    zs.sort(key=lambda x: -x[0]); za, zn = zs[0]
    if not (zn['tz'].startswith('U') or zn['tz'].startswith('AU')) or za / G.area < 0.6: continue
    stats['u_au'] += 1
    lib = zn['lib']; idu = pr['id']
    if zn['tz'].startswith('AU') and re.match(r'^\s*2\s*AU|^AUs|^AU\s*$', lib, re.I): stats['au_fermee'] += 1; continue
    info = pm.get(idu)
    if info and (PUBLIC.search(info['den']) or re.search(r'COPROPRIETE|SYNDICA|\bASL\b|\bAFUL?\b|COMMUNAUTE|SYNDICAT|SIVOM|SIVU', info['den'], re.I) or (re.match(r'^\s*(1|5|9)\b', info['grp'] or '') and not re.match(r'^\s*COMMUNE', info['den'], re.I))): stats['public'] += 1; continue
    # prescriptions
    pres = []
    if ptree is not None:
        for k in ptree.query(G):
            a = presc[k]['g'].intersection(G).area / G.area
            if a > 0.02: pres.append((presc[k]['typ'], presc[k]['lib'], round(a, 2)))
    bloq = sum(a for t, l, a in pres if t.startswith('01') or t.startswith('05'))
    if bloq > 0.5: stats['ebc_er'] += 1; continue
    fort = sum(a for t, l, a in pres if t.startswith('02') and re.search(r'fort', l, re.I) and not re.search(r'mod[ée]r|faible', l, re.I))
    if fort > 0.5: stats['risque_fort'] = stats.get('risque_fort', 0) + 1; continue
    # bâti
    bl = [bats[k] for k in btree.query(G)]
    bl = [b for b in bl if b.intersection(G).area > 4]
    bu = unary_union(bl).intersection(G) if bl else None
    bati = round(bu.area) if bu is not None else 0
    rec = {'id': idu, 'section': pr.get('section'), 'numero': pr.get('numero'), 'surface': cont, 'zone': lib, 'zone_long': zn['long'][:140], 'typezone': zn['tz'],
           'bati': bati, 'proprio': info['den'] if info else None, 'siren': info['siren'] if info else None,
           'prescriptions': pres or None}
    GEO[idu] = g
    c = transform(Transformer.from_crs(2154, 4326, always_xy=True).transform, G.representative_point())
    rec['lat'], rec['lon'] = round(c.y, 6), round(c.x, 6)
    if bati < 20:
        # terrain libre : forme utilisable (au moins ~10 m de large)
        if pp(G) < 0.2 or G.buffer(-5).is_empty: stats['forme'] += 1; continue
        rec['type'] = 'libre'; rec['libre_m2'] = round(G.area)
    else:
        if cont < 1200: stats['bati_sans_reste'] += 1; continue
        if bati > 500 or len(getattr(unary_union(bl), 'geoms', [1])) > 4: stats['collectif'] = stats.get('collectif', 0) + 1; continue
        # partie détachable : d'un seul côté de la maison (au-delà de son emprise + 5 m), ouverte à 7 m
        from shapely.geometry import box as _box
        hb = unary_union(bl).buffer(5); hx0, hy0, hx1, hy1 = hb.bounds; X0, Y0, X1, Y1 = G.bounds
        cands = []
        for hp in (_box(hx1, Y0 - 1, X1 + 1, Y1 + 1), _box(X0 - 1, Y0 - 1, hx0, Y1 + 1), _box(X0 - 1, hy1, X1 + 1, Y1 + 1), _box(X0 - 1, Y0 - 1, X1 + 1, hy0)):
            pc = G.intersection(hp).difference(hb).buffer(-7).buffer(7).intersection(G)
            for p in (getattr(pc, 'geoms', None) or [pc]):
                if not p.is_empty and p.geom_type == 'Polygon': cands.append(p)
        big = max(cands, key=lambda p: p.area) if cands else None
        if big is None or big.area < 600 or big.buffer(-8).is_empty: stats['bati_sans_reste'] += 1; continue
        rec['type'] = 'divisible'; rec['libre_m2'] = round(big.area)
        FREE[idu] = transform(Transformer.from_crs(2154, 4326, always_xy=True).transform, big)
    r_ = regle_de(lib)
    if r_:
        rec['regle'] = {k: r_[k] for k in ('emprise', 'hauteur')}
        if isinstance(r_['emprise'], float): rec['emprise_max_m2'] = round(rec['libre_m2'] * r_['emprise'] / 100)
    res.append(rec)
log('stats', stats, 'retenus', len(res), 'libres', sum(1 for r in res if r['type'] == 'libre'), 'divisibles', sum(1 for r in res if r['type'] == 'divisible'))
# Occupation du sol (OpenStreetMap) : parkings, chantiers, dépôts, cimetières, campings, terrains de sport
occ = []
try:
    q = f"""[out:json][timeout:180];(way["amenity"="parking"]({BB[0]},{BB[1]},{BB[2]},{BB[3]});way["landuse"~"construction|industrial|cemetery|garages|depot|railway|military|quarry|landfill"]({BB[0]},{BB[1]},{BB[2]},{BB[3]});way["leisure"~"pitch|stadium|sports_centre|golf_course|park"]({BB[0]},{BB[1]},{BB[2]},{BB[3]});way["tourism"~"camp_site|caravan_site"]({BB[0]},{BB[1]},{BB[2]},{BB[3]}););out geom;"""
    oj = None
    for ep in ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter']:
        try:
            rr = requests.post(ep, data={'data': q}, headers=H, timeout=90)
            if rr.ok and rr.text.lstrip().startswith('{'): oj = rr.json(); break
            log('OSM', ep, rr.status_code)
        except Exception as e2: log('OSM', ep, str(e2)[:80])
        time.sleep(20)
    oj = oj or {}
    from shapely.geometry import Polygon
    for e in oj.get('elements', []):
        pts = [(p['lon'], p['lat']) for p in e.get('geometry') or []]
        if len(pts) >= 4 and pts[0] == pts[-1]:
            try: occ.append(proj(Polygon(pts).buffer(0)))
            except Exception: pass
except Exception as e: log('OSM', str(e)[:120])
log('occupations OSM', len(occ))
# Occupations IGN (BD TOPO) : parkings, cimetières, terrains de sport, campings et zones d'équipement
for typ, flt in (('BDTOPO_V3:equipement_de_transport', lambda p: 'parking' in str(p.get('nature') or '').lower()),
                 ('BDTOPO_V3:cimetiere', lambda p: True), ('BDTOPO_V3:terrain_de_sport', lambda p: True),
                 ('BDTOPO_V3:zone_d_activite_ou_d_interet', lambda p: re.search(r'camping|d[ée]ch[eè]terie|station|enseignement|sant[ée]|sport|loisir|cimeti|parking|caserne|stade|gendarmerie|mairie', str(p.get('nature') or '') + ' ' + str(p.get('categorie') or ''), re.I))):
    nb0 = len(occ)
    for bb in tiles(BB, 0.05):
        for f in wfs_all(typ, bb, 2000):
            try:
                if not flt(f['properties']): continue
                g_ = shape(f['geometry'])
                if g_.geom_type in ('Polygon', 'MultiPolygon'): occ.append(proj(g_.buffer(0)))
            except Exception: pass
    log('occupations', typ, len(occ) - nb0)
if occ:
    otree = STRtree(occ); keep = []
    for r in res:
        G = proj(GEO[r['id']])
        a = sum(occ[k].intersection(G).area for k in otree.query(G)) / max(G.area, 1)
        if a > 0.3: stats['occupe'] = stats.get('occupe', 0) + 1; continue
        keep.append(r)
    res = keep

# Vignettes : vue aérienne IGN avec le contour de la parcelle ; part de sol revêtu ou occupé
import numpy as np
from PIL import Image, ImageDraw
IMG = '/tmp/img'; os.makedirs(IMG, exist_ok=True)
def vignette(r):
    g = GEO[r['id']]; x0, y0, x1, y1 = g.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; k = math.cos(math.radians(cy))
    half = max((x1 - x0) * k, (y1 - y0)) / 2 * 1.35 + 0.00025
    bb = (cx - half / k, cy - half, cx + half / k, cy + half)
    u = f"https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=HR.ORTHOIMAGERY.ORTHOPHOTOS&STYLES=&CRS=EPSG:4326&BBOX={bb[1]},{bb[0]},{bb[3]},{bb[2]}&WIDTH=480&HEIGHT=480&FORMAT=image/jpeg"
    try: im = Image.open(io.BytesIO(get(u, timeout=60, tries=2).content)).convert('RGB')
    except Exception: return False
    polys = list(getattr(g, 'geoms', None) or [g])
    P = [[((x - bb[0]) / (bb[2] - bb[0]) * 480, (bb[3] - y) / (bb[3] - bb[1]) * 480) for x, y in p.exterior.coords] for p in polys]
    mk = Image.new('L', (480, 480), 0); dm = ImageDraw.Draw(mk)
    for pts in P: dm.polygon(pts, fill=255)
    m = np.array(mk) > 0
    if m.sum() > 200:
        a = np.array(im).astype(int); mx = a.max(2); mn = a.min(2); sat = (mx - mn) / (mx + 1)
        r['gris'] = round(float(((sat < 0.18) & (mx > 110) & m).sum() / m.sum()), 2)
    fr = FREE.get(r['id'])
    if fr is not None:
        FP = [[((x - bb[0]) / (bb[2] - bb[0]) * 480, (bb[3] - y) / (bb[3] - bb[1]) * 480) for x, y in p.exterior.coords] for p in (getattr(fr, 'geoms', None) or [fr])]
        fm = Image.new('L', (480, 480), 0); df = ImageDraw.Draw(fm)
        for pts in FP: df.polygon(pts, fill=255)
        fmask = np.array(fm) > 0
        a = np.array(im).astype(int); R_, G_, B_ = a[..., 0], a[..., 1], a[..., 2]
        cyan = (B_ > 140) & (G_ > 120) & (R_ < 130) & (B_ > R_ + 40) & fmask
        if cyan.sum() > 40: r['piscine'] = True
        ov = Image.new('RGBA', (480, 480), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        for pts in FP: do.polygon(pts, fill=(232, 120, 60, 85), outline=(232, 120, 60, 255))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    d = ImageDraw.Draw(im)
    for pts in P: d.line(pts + [pts[0]], fill=(255, 214, 0), width=4)
    im.save(f"{IMG}/{r['id']}.jpg", quality=84); return True
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(8) as ex: okv = list(ex.map(vignette, res))
log('vignettes', sum(okv), '/', len(res))
npis = sum(1 for r in res if r.get('piscine')); res = [r for r in res if not r.get('piscine')]; stats['piscine'] = npis
zr = {lib: regle_de(lib) for lib in sorted(set(r['zone'] for r in res))}
os.makedirs('/tmp/out', exist_ok=True)
json.dump({'insee': INSEE, 'document': best, 'date_plu': next((z['date'] for z in zones if z['date']), None), 'stats': stats, 'zones': {l: {'long': next((z['long'] for z in zones if z['lib'] == l), ''), 'regle': zr[l]} for l in zr}, 'terrains': res},
          open(f'/tmp/out/terrains-{INSEE}.json', 'w'), ensure_ascii=False)
import subprocess
env = dict(os.environ, TU_SHEETS='1', TU_FONTS='.github/foncier/fonts/', TU_LOGO='favicon-512.png')
nom = D.get('commune') or INSEE
fn = '/tmp/out/Terrains-constructibles-' + re.sub(r'[^A-Za-z0-9]+', '-', nom).strip('-') + '.pdf'
p = subprocess.run(['python3', '.github/foncier/terrains_pdf.py', f'/tmp/out/terrains-{INSEE}.json', IMG, fn, nom, str(D.get('fiches', 150))], env=env, capture_output=True, text=True)
log('pdf', p.stdout[-400:], p.stderr[-1500:])
log('fini')
