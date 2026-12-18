# Controle des terrains "libres" et "divisibles" avec les batiments de la BD TOPO (IGN, photos aeriennes),
# en plus de ceux du cadastre : une maison recente absente du cadastre ne doit pas laisser passer un terrain comme nu.
import functools, builtins
print = functools.partial(builtins.print, flush=True)
import os, json, gzip, time, urllib.request, urllib.parse
from shapely.geometry import shape
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
CH, NCH = int(os.environ.get('CHUNK', '0')), int(os.environ.get('CHUNKS', '1'))
ONLY = os.environ.get('INSEE', '').split()
T = Transformer.from_crs(4326, 2154, always_xy=True).transform
def get(u, t=180):
    last = None
    for a in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r:
                b = r.read()
                if u.endswith('.gz'): b = gzip.decompress(b)
                return json.loads(b)
        except Exception as e:
            last = e; time.sleep(4 + 6 * a)
    raise last
def sql(q):
    rq = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(), headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': UA['User-Agent']}, method='POST')
    for a in range(4):
        try:
            with urllib.request.urlopen(rq, timeout=180) as r: return json.loads(r.read() or b'[]')
        except Exception:
            if a == 3: raise
            time.sleep(5)
def bdtopo(bb):
    out, start = [], 0
    while True:
        q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': 'BDTOPO_V3:batiment', 'outputFormat': 'application/json', 'srsName': 'EPSG:4326', 'count': 5000, 'startIndex': start, 'bbox': '%f,%f,%f,%f,EPSG:4326' % bb}
        f = get('https://data.geopf.fr/wfs/ows?' + urllib.parse.urlencode(q)).get('features', [])
        out += f
        if len(f) < 5000: return out
        start += 5000
communes = [r['insee'] for r in sql("select distinct insee from terrains_dispo where statut in ('libre','divisible') order by insee")][CH::NCH]
if ONLY: communes = [c for c in communes if c in ONLY]
tot = {'controles': 0, 'devenus_divisibles': 0, 'retires': 0, 'libre_reduit': 0}
for insee in communes:
    rows = sql(f"select idu, statut, surface_libre from terrains_dispo where insee='{insee}' and statut in ('libre','divisible')")
    dep = insee[:2]
    try:
        par = {p['properties']['id']: p['geometry'] for p in get(f'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/{dep}/{insee}/cadastre-{insee}-parcelles.json.gz')['features']}
        bat = get(f'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/{dep}/{insee}/cadastre-{insee}-batiments.json.gz').get('features', [])
    except Exception as e: print('cadastre', insee, e); continue
    gs = [shape(par[r['idu']]) for r in rows if r['idu'] in par]
    if not gs: continue
    xs = [b for g in gs for b in (g.bounds[0], g.bounds[2])]; ys = [b for g in gs for b in (g.bounds[1], g.bounds[3])]
    try: bt = bdtopo((min(xs) - .002, min(ys) - .002, max(xs) + .002, max(ys) + .002))
    except Exception as e: print('bdtopo', insee, e); continue
    bl = []
    for b in list(bat) + bt:
        try: bl.append(transform(T, shape(b['geometry'])).buffer(0))
        except Exception: pass
    tr = STRtree(bl) if bl else None
    maj = []
    for r in rows:
        g0 = par.get(r['idu'])
        if not g0: continue
        g = transform(T, shape(g0)).buffer(0); a = g.area; tot['controles'] += 1
        idx = list(tr.query(g)) if tr else []
        built = sum(g.intersection(bl[i]).area for i in idx) if idx else 0.0
        if built < 20 and built < 0.03 * a:
            if r['statut'] != 'libre': maj.append((r['idu'], 'libre', int(a)))
            continue
        libre = g.difference(unary_union([bl[i].buffer(5) for i in idx])).area if idx else a
        if a >= 2000 and libre >= 1000:
            if r['statut'] == 'libre': tot['devenus_divisibles'] += 1
            elif abs(int(libre) - (r['surface_libre'] or 0)) > 50: tot['libre_reduit'] += 1
            maj.append((r['idu'], 'divisible', int(libre)))
        else:
            tot['retires'] += 1; maj.append((r['idu'], 'bati', int(libre)))
    for k in range(0, len(maj), 500):
        sql("update terrains_dispo d set statut=v.s, surface_libre=v.l from (values " + ','.join("('%s','%s',%d)" % m for m in maj[k:k+500]) + ") as v(idu,s,l) where d.idu=v.idu")
    print(insee, len(rows), 'bdtopo', len(bt), 'cadastre', len(bat))
print('total', tot)
