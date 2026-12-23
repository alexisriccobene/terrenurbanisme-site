# Ventes DVF rangées par carreaux de 0,02° (environ 2 km), un dossier par département : dvf/tuiles/<dep>/<lat>_<lon>.csv
# Années : geo-dvf d'Etalab (fichiers départementaux) + année en cours préparée par dvf_annee.py (dvf/<année>/<commune>.csv).
# Usage : dvf_tuiles.py <dep> <annees séparées par des virgules>
import csv, gzip, io, json, math, os, sys, time, urllib.request, concurrent.futures as cf

U = os.environ['SUPABASE_URL'].rstrip('/'); K = os.environ['SUPABASE_SERVICE_ROLE_KEY']
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
COLS = ['id_mutation', 'date_mutation', 'nature_mutation', 'valeur_fonciere', 'code_commune', 'nom_commune', 'id_parcelle', 'type_local',
        'surface_reelle_bati', 'nombre_pieces_principales', 'code_nature_culture', 'surface_terrain', 'longitude', 'latitude']
T = 50

def get(url, timeout=300, headers=None):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(headers or {})}), timeout=timeout) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 404): return None
            time.sleep(5 * (k + 1))
        except Exception:
            time.sleep(5 * (k + 1))
    return None

tiles = {}; seen = {}
def add(row):
    if not str(row.get('nature_mutation') or '').lower().startswith('vente'): return
    try: lo = float(row['longitude']); la = float(row['latitude'])
    except (TypeError, ValueError, KeyError): return
    key = '%d_%d' % (math.floor(la * T), math.floor(lo * T))
    tiles.setdefault(key, []).append([row.get(c, '') or '' for c in COLS])

def main(dep, annees):
    ok_years = []
    for y in annees:
        b = get('https://files.data.gouv.fr/geo-dvf/latest/csv/%s/departements/%s.csv.gz' % (y, dep))
        if b:
            n = 0
            for row in csv.DictReader(io.StringIO(gzip.decompress(b).decode('utf-8', 'replace'))): add(row); n += 1
            print(dep, y, 'geo-dvf', n); ok_years.append(y); continue
        # Année pas encore publiée par Etalab : fichiers communaux préparés par TerrenUrbanisme
        # Liste paginée (1 000 noms au plus par page), filtrée sur le département
        names, off = [], 0
        while True:
            req = urllib.request.Request('%s/storage/v1/object/list/dvf' % U, data=json.dumps({'prefix': str(y), 'search': dep, 'limit': 1000, 'offset': off, 'sortBy': {'column': 'name', 'order': 'asc'}}).encode(), method='POST',
                  headers={'Authorization': 'Bearer ' + K, 'apikey': K, 'Content-Type': 'application/json'})
            try: page = json.loads(urllib.request.urlopen(req, timeout=120).read())
            except Exception as e: print(dep, y, 'liste', repr(e)[:120]); break
            names += [o['name'] for o in page if o.get('name', '').endswith('.csv')]
            if len(page) < 1000: break
            off += 1000
        names = [x for x in names if x.startswith(dep) and len(x) == 9]
        def one(nm):
            d = get('%s/storage/v1/object/public/dvf/%s/%s' % (U, y, nm), 60)
            return list(csv.DictReader(io.StringIO(d.decode('utf-8', 'replace')))) if d else []
        n = 0
        with cf.ThreadPoolExecutor(8) as ex:
            for rows in ex.map(one, names):
                for row in rows: add(row); n += 1
        print(dep, y, 'fichier DGFiP', len(names), 'communes', n, 'lignes')
        if n: ok_years.append(y)
    print(dep, 'carreaux', len(tiles))
    def send(item):
        key, rows = item
        buf = io.StringIO(); w = csv.writer(buf, lineterminator='\n'); w.writerow(COLS)
        for r in sorted(rows, key=lambda r: r[1]): w.writerow(r)
        data = buf.getvalue().encode('utf-8')
        for k in range(4):
            try:
                req = urllib.request.Request('%s/storage/v1/object/dvf/tuiles/%s/%s.csv' % (U, dep, key), data=data, method='POST',
                      headers={'Authorization': 'Bearer ' + K, 'apikey': K, 'Content-Type': 'text/csv; charset=utf-8', 'x-upsert': 'true', 'cache-control': '86400'})
                urllib.request.urlopen(req, timeout=120).read(); return True
            except Exception as e: last = e; time.sleep(3 * (k + 1))
        print('envoi', key, repr(last)[:120]); return False
    with cf.ThreadPoolExecutor(8) as ex: ok = sum(ex.map(send, tiles.items()))
    print(dep, 'carreaux envoyés', ok, '/', len(tiles))
    if ok == len(tiles) and ok_years:
        req = urllib.request.Request('%s/storage/v1/object/dvf/tuiles/%s/_ok.json' % (U, dep), data=json.dumps({'annees': ok_years}).encode(), method='POST',
              headers={'Authorization': 'Bearer ' + K, 'apikey': K, 'Content-Type': 'application/json', 'x-upsert': 'true'})
        urllib.request.urlopen(req, timeout=60).read()

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2].split(','))
