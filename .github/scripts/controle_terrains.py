# Contrôle qualité indépendant de la liste des terrains : pour un échantillon de terrains par commune,
# re-vérifie (1) la zone du PLU au centre du terrain via l'API du Géoportail de l'Urbanisme,
# (2) que la parcelle existe toujours au cadastre, (3) les bâtiments sur la parcelle (BD TOPO IGN et OpenStreetMap).
import os, json, random, time, urllib.request, urllib.parse
from shapely.geometry import shape, Point
from shapely.ops import transform
import pyproj
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
T = pyproj.Transformer.from_crs('EPSG:4326', 'EPSG:2154', always_xy=True).transform
def get(u, t=60, data=None, essais=4):
    for a in range(essais):
        try:
            rq = urllib.request.Request(u, headers=UA, data=data)
            with urllib.request.urlopen(rq, timeout=t) as r: return json.loads(r.read() or b'null')
        except Exception as e:
            if a == essais - 1: return None
            time.sleep(3 * (a + 1))
def sql(q):
    rq = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(),
        headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': UA['User-Agent']}, method='POST')
    with urllib.request.urlopen(rq, timeout=180) as r: return json.loads(r.read())
COMMUNES = os.environ.get('INSEE', '2A247 2A288 2A114 2A041 2A004 2B033 2A139 2B050 2A249 2B120').split()
N = int(os.environ.get('N', '30'))
LOCAL = set(r['insee'] for r in sql("select distinct insee from zonage_local"))
random.seed(7)
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
tot = {'controles': 0, 'zone_ok': 0, 'zone_ko': 0, 'zone_inconnue': 0, 'parcelle_absente': 0, 'bati_ign': 0, 'bati_osm': 0}
anomalies = []
for insee in COMMUNES:
    rows = sql(f"select idu, section, numero, surface, surface_libre, statut, zone, lat, lon from terrains_rows(array['{insee}'])")
    if not rows: print(insee, 'aucun terrain'); continue
    ech = random.sample(rows, min(N, len(rows)))
    c = {'n': 0, 'zone_ko': 0, 'absente': 0, 'bati': 0}
    for r in ech:
        tot['controles'] += 1; c['n'] += 1
        sc = r['section'] if len(r['section']) == 2 else '0' + r['section']
        p = get('https://apicarto.ign.fr/api/cadastre/parcelle?' + urllib.parse.urlencode({'code_insee': insee, 'section': sc, 'numero': str(r['numero']).zfill(4)}))
        feats = (p or {}).get('features') or []
        if not feats: tot['parcelle_absente'] += 1; c['absente'] += 1; anomalies.append((insee, r['idu'], 'parcelle introuvable au cadastre')); continue
        g = shape(feats[0]['geometry']); pt = g.representative_point()
        # 1. zone du PLU (sauf communes à zonage numérisé par nos soins)
        if insee not in LOCAL:
            z = get('https://apicarto.ign.fr/api/gpu/zone-urba?' + urllib.parse.urlencode({'geom': json.dumps({'type': 'Point', 'coordinates': [pt.x, pt.y]})}))
            tz = [str(f['properties'].get('typezone') or '').upper() for f in (z or {}).get('features') or []]
            if not tz: tot['zone_inconnue'] += 1
            elif any(t in ('U', 'AUC') for t in tz): tot['zone_ok'] += 1
            else: tot['zone_ko'] += 1; c['zone_ko'] += 1; anomalies.append((insee, r['idu'], 'zone ' + '/'.join(tz) + ' au centre du terrain (liste : ' + str(r['zone']) + ')'))
        # 2. bâtiments sur la parcelle, si terrain annoncé nu
        if r['statut'] == 'libre':
            gl = transform(T, g); bb = g.bounds
            q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': 'BDTOPO_V3:batiment', 'outputFormat': 'application/json', 'srsName': 'EPSG:4326', 'count': 500, 'bbox': '%f,%f,%f,%f,EPSG:4326' % (bb[1], bb[0], bb[3], bb[2])}
            b = get('https://data.geopf.fr/wfs/ows?' + urllib.parse.urlencode(q)) or {}
            ign = sum(transform(T, shape(f['geometry'])).intersection(gl).area for f in b.get('features') or [] if f.get('geometry'))
            o = get(OVERPASS[tot['controles'] % 2], t=25, essais=1, data=urllib.parse.urlencode({'data': '[out:json][timeout:60];way["building"](%f,%f,%f,%f);out geom;' % (bb[1], bb[0], bb[3], bb[2])}).encode())
            osm = 0.0
            for w in (o or {}).get('elements') or []:
                pts = [(n['lon'], n['lat']) for n in w.get('geometry') or []]
                if len(pts) >= 4:
                    try: osm += transform(T, shape({'type': 'Polygon', 'coordinates': [pts]})).buffer(0).intersection(gl).area
                    except Exception: pass
            if ign > 20: tot['bati_ign'] += 1
            if osm > 20: tot['bati_osm'] += 1
            if ign > 20 or osm > 20: c['bati'] += 1; anomalies.append((insee, r['idu'], 'bâtiment sur un terrain annoncé nu : %d m² (IGN) / %d m² (OSM)' % (ign, osm)))
    print(insee, json.dumps(c), flush=True)
print('TOTAL', json.dumps(tot, ensure_ascii=False))
for a in anomalies: print('ANOMALIE', *a)
json.dump({'total': tot, 'anomalies': anomalies}, open('controle.json', 'w'), ensure_ascii=False)
