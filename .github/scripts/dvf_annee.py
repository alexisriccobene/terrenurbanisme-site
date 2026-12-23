# Ventes DVF de l'année en cours (fichier brut de la DGFiP, pas encore géolocalisé par Etalab) :
# conversion au format geo-dvf, géolocalisation par le centre de la parcelle (cadastre Etalab), un fichier par commune.
# Usage : dvf_annee.py prep <fichier_brut.txt> <dossier>   -> un fichier brut par département
#         dvf_annee.py dep <dep> <dossier> <annee>          -> géolocalise et envoie les fichiers des communes
import csv, gzip, io, json, os, sys, time, urllib.request, concurrent.futures as cf

def depcode(d):
    d = d.strip()
    return d.zfill(2) if len(d) < 2 else d

def prep(src, out):
    os.makedirs(out, exist_ok=True)
    fh = {}; head = None; n = 0
    with open(src, encoding='utf-8', errors='replace') as f:
        for line in f:
            if head is None:
                head = line; hs = [h.strip() for h in line.split('|')]; di = hs.index('Code departement'); continue
            parts = line.split('|')
            if len(parts) <= di: continue
            d = depcode(parts[di])
            if d not in fh:
                fh[d] = open(os.path.join(out, d + '.txt'), 'w', encoding='utf-8'); fh[d].write(head)
            fh[d].write(line); n += 1
    for h in fh.values(): h.close()
    print('lignes', n, 'départements', len(fh))
    open(os.path.join(out, '_deps.json'), 'w').write(json.dumps(sorted(fh)))

def num(s):
    s = (s or '').strip().replace(' ', '').replace(',', '.')
    try: return float(s)
    except ValueError: return 0.0

def insee_of(dep, com):
    com = com.strip()
    return dep + com.zfill(3)[-2:] if len(dep) == 3 else dep + com.zfill(3)

def dep_run(dep, out, annee):
    src = os.path.join(out, dep + '.txt')
    rows = []
    with open(src, encoding='utf-8', errors='replace') as f:
        rd = csv.reader(f, delimiter='|'); H = {h.strip(): i for i, h in enumerate(next(rd))}
        g = lambda v, k: v[H[k]].strip() if k in H and H[k] < len(v) else ''
        for v in rd:
            date = g(v, 'Date mutation')
            if len(date) != 10: continue
            date = date[6:10] + '-' + date[3:5] + '-' + date[0:2]
            insee = insee_of(dep, g(v, 'Code commune'))
            sec = g(v, 'Section'); plan = g(v, 'No plan')
            pid = insee + (g(v, 'Prefixe de section') or '000').zfill(3) + sec.zfill(2) + plan.zfill(4) if sec and plan else ''
            val = num(g(v, 'Valeur fonciere'))
            mid = '|'.join([date, insee, g(v, 'No disposition'), '%.2f' % val, g(v, 'No voie'), g(v, 'Voie')])
            rows.append({'id_mutation': mid, 'date_mutation': date, 'nature_mutation': g(v, 'Nature mutation'), 'valeur_fonciere': ('%.2f' % val) if val else '',
                         'code_commune': insee, 'nom_commune': g(v, 'Commune'), 'id_parcelle': pid, 'type_local': g(v, 'Type local'),
                         'surface_reelle_bati': g(v, 'Surface reelle bati'), 'nombre_pieces_principales': g(v, 'Nombre pieces principales'),
                         'code_nature_culture': g(v, 'Nature culture'), 'surface_terrain': g(v, 'Surface terrain')})
    need = {r['id_parcelle'] for r in rows if r['id_parcelle']}
    print(dep, 'lignes', len(rows), 'parcelles', len(need))
    # Centre des parcelles : cadastre Etalab du département, lu en flux
    import ijson
    cen = {}
    url = 'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/departements/%s/cadastre-%s-parcelles.json.gz' % (dep, dep)
    for k in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'})
            with urllib.request.urlopen(req, timeout=600) as r, gzip.GzipFile(fileobj=r) as gz:
                for ft in ijson.items(gz, 'features.item', use_float=True):
                    pid = (ft.get('properties') or {}).get('id')
                    if pid not in need: continue
                    geo = ft.get('geometry') or {}; c = geo.get('coordinates') or []
                    ring = c[0] if geo.get('type') == 'Polygon' else (c[0][0] if c and c[0] else [])
                    if ring: cen[pid] = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
            break
        except Exception as e:
            print(dep, 'cadastre essai', k + 1, repr(e)[:150]); cen = {}; time.sleep(30)
    print(dep, 'géolocalisées', len(cen), '/', len(need))
    cols = ['id_mutation', 'date_mutation', 'nature_mutation', 'valeur_fonciere', 'code_commune', 'nom_commune', 'id_parcelle', 'type_local',
            'surface_reelle_bati', 'nombre_pieces_principales', 'code_nature_culture', 'surface_terrain', 'longitude', 'latitude']
    par = {}
    for r in rows:
        c = cen.get(r['id_parcelle'])
        r['longitude'], r['latitude'] = ('%.6f' % c[0], '%.6f' % c[1]) if c else ('', '')
        par.setdefault(r['code_commune'], []).append(r)
    U = os.environ['SUPABASE_URL'].rstrip('/'); K = os.environ['SUPABASE_SERVICE_ROLE_KEY']
    def send(item):
        insee, rs = item
        buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=cols, lineterminator='\n'); w.writeheader()
        for r in sorted(rs, key=lambda x: x['date_mutation']): w.writerow(r)
        data = buf.getvalue().encode('utf-8')
        for k in range(4):
            try:
                req = urllib.request.Request('%s/storage/v1/object/dvf/%s/%s.csv' % (U, annee, insee), data=data, method='POST',
                      headers={'Authorization': 'Bearer ' + K, 'apikey': K, 'Content-Type': 'text/csv; charset=utf-8', 'x-upsert': 'true', 'cache-control': '86400'})
                urllib.request.urlopen(req, timeout=60).read(); return True
            except Exception as e:
                time.sleep(3 * (k + 1)); last = e
        print('envoi', insee, repr(last)[:120]); return False
    with cf.ThreadPoolExecutor(8) as ex: ok = sum(ex.map(send, par.items()))
    print(dep, 'communes envoyées', ok, '/', len(par))

if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep(sys.argv[2], sys.argv[3])
    else: dep_run(sys.argv[2], sys.argv[3], sys.argv[4])
