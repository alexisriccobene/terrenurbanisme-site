# Feu tricolore des terrains : PADDUC (ERC, ESA), bande des 100 m du rivage, PPR (servitudes PM), pente.
import functools, builtins
print = functools.partial(builtins.print, flush=True)
import os, json, gzip, time, math, urllib.request, urllib.parse
from shapely.geometry import shape, box, Point
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
CH, NCH = int(os.environ.get('CHUNK', '0')), int(os.environ.get('CHUNKS', '1'))
ONLY = os.environ.get('INSEE', '').split()
T = Transformer.from_crs(4326, 2154, always_xy=True).transform
def get(u, t=120, js=True):
    last = None
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r:
                b = r.read()
                if u.endswith('.gz'): b = gzip.decompress(b)
                return json.loads(b) if js else b
        except Exception as e:
            last = e; time.sleep(3 + 5 * a)
    raise last
def sql(q):
    rq = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(), headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': UA['User-Agent']}, method='POST')
    for a in range(4):
        try:
            with urllib.request.urlopen(rq, timeout=180) as r: return json.loads(r.read() or b'[]')
        except Exception as e:
            if a == 3: raise
            time.sleep(5)
if CH == 0 and False:
    sql("alter table public.terrains_dispo add column if not exists erc boolean, add column if not exists esa boolean, add column if not exists ppr boolean, add column if not exists rivage boolean, add column if not exists pente int, add column if not exists feu text")
def wfs(base, typ, bb=None):
    feats, start = [], 0
    while True:
        q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': typ, 'outputFormat': 'application/json', 'srsName': 'EPSG:4326', 'count': 5000, 'startIndex': start}
        if bb: q['bbox'] = '%f,%f,%f,%f,EPSG:4326' % (bb[1], bb[0], bb[3], bb[2])
        j = get(base + '?' + urllib.parse.urlencode(q), t=300)
        f = j.get('features', []); feats += f
        if len(f) < 5000: return feats
        start += 5000
DREAL = 'https://georchestra.dreal-corse.din.developpement-durable.gouv.fr/geoserver/ows'
def couche(typ):
    g = []
    for f in wfs(DREAL, typ):
        try: g.append(transform(T, shape(f['geometry'])).buffer(0))
        except Exception: pass
    print(typ, len(g)); return g, STRtree(g)
DEPTS = os.environ.get('DEPTS', '').split()
communes = [r['insee'] for r in sql("select distinct insee from terrains_dispo where statut in ('libre','divisible') and feu is null order by insee")]
if DEPTS: communes = [c for c in communes if any(c.startswith(d) for d in DEPTS)]
communes = communes[CH::NCH]
if ONLY: communes = [c for c in communes if c in ONLY]
CORSE = any(c[:2] in ('2A', '2B') for c in communes)
ERC, tERC = couche('dreal:espaces_remarquables_caracteristiques') if CORSE else ([], STRtree([]))
ESA, tESA = couche('dreal:espaces_strategiques_agricoles') if CORSE else ([], STRtree([]))
def touche(tree, geoms, g):
    return sum(geoms[i].intersection(g).area for i in tree.query(g)) > 0.3 * g.area
tot = {'rouge': 0, 'orange': 0, 'vert': 0}
for insee in communes:
    rows = sql(f"select idu, lat, lon from terrains_dispo where insee='{insee}' and statut in ('libre','divisible')")
    if not rows: continue
    dep = insee[:3] if insee.startswith('97') else insee[:2]
    try: par = get(f'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/{dep}/{insee}/cadastre-{insee}-parcelles.json.gz')['features']
    except Exception as e: print('cadastre', insee, e); continue
    geo = {p['properties']['id']: p['geometry'] for p in par}
    lats = [r['lat'] for r in rows]; lons = [r['lon'] for r in rows]
    bb = (min(lats) - .01, min(lons) - .01, max(lats) + .01, max(lons) + .01)
    cote = []
    try:
        for f in wfs('https://data.geopf.fr/wfs/ows', 'BDTOPO_V3:limite_terre_mer', bb):
            try: cote.append(transform(T, shape(f['geometry'])))
            except Exception: pass
    except Exception as e: print('cote', insee, str(e)[:80])
    tC = STRtree(cote)
    poly = {'type': 'Polygon', 'coordinates': [[[bb[1], bb[0]], [bb[3], bb[0]], [bb[3], bb[2]], [bb[1], bb[2]], [bb[1], bb[0]]]]}
    pm = []
    try:
        j = get('https://apicarto.ign.fr/api/gpu/assiette-sup-s?geom=' + urllib.parse.quote(json.dumps(poly)), t=180)
        for f in j.get('features', []):
            if str(f['properties'].get('suptype') or '').lower()[:3] in ('pm1', 'pm2', 'pm3'):
                try:
                    gg = transform(T, shape(f['geometry'])).buffer(0)
                    if gg.area < 3e6: pm.append(gg)
                except Exception: pass
    except Exception as e: print('ppr', insee, e)
    tPM = STRtree(pm) if pm else None
    # pente : altitude au centre et a 20 m dans les 4 directions
    alt = {}
    for k in range(0, len(rows), 40):
        lot = rows[k:k+40]; lo, la = [], []
        for r in lot:
            dl, dg = 20 / 111320, 20 / (111320 * math.cos(math.radians(r['lat'])))
            for a, b in ((0, 0), (dl, 0), (-dl, 0), (0, dg), (0, -dg)): la.append(r['lat'] + a); lo.append(r['lon'] + b)
        try:
            j = get('https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json?' + urllib.parse.urlencode({'lon': '|'.join('%.6f' % x for x in lo), 'lat': '|'.join('%.6f' % x for x in la), 'resource': 'ign_rge_alti_wld', 'zonly': 'true'}), t=120)
            z = j.get('elevations', [])
            for n, r in enumerate(lot):
                e = z[n * 5:(n + 1) * 5]
                if len(e) == 5 and min(e) > -100: alt[r['idu']] = int(round(max(abs(e[1] - e[2]), abs(e[3] - e[4])) / 40 * 100))
        except Exception as e: print('alti', insee, e)
    vals = []
    for r in rows:
        g0 = geo.get(r['idu'])
        g = transform(T, shape(g0)).buffer(0) if g0 else transform(T, Point(r['lon'], r['lat'])).buffer(10)
        erc = touche(tERC, ERC, g); esa = touche(tESA, ESA, g)
        riv = bool(cote) and any(cote[i].distance(g) < 100 for i in tC.query(g.buffer(100)))
        ppr = bool(tPM) and any(pm[i].intersects(g) for i in tPM.query(g))
        pe = alt.get(r['idu'])
        feu = 'rouge' if (erc or riv) else 'orange' if (esa or ppr or (pe is not None and pe >= 25)) else 'vert'
        tot[feu] += 1
        vals.append("('%s',%s,%s,%s,%s,%s,'%s')" % (r['idu'], erc, esa, ppr, riv, 'null' if pe is None else pe, feu))
    for k in range(0, len(vals), 500):
        sql("update terrains_dispo d set erc=v.erc, esa=v.esa, ppr=v.ppr, rivage=v.riv, pente=v.pe, feu=v.feu from (values " + ','.join(vals[k:k+500]) + ") as v(idu,erc,esa,ppr,riv,pe,feu) where d.idu=v.idu")
    print(insee, len(rows), 'ppr', len(pm))
print('total', tot)
