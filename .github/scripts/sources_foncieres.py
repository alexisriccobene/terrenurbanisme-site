# Sources foncières publiques : friches (Cartofriches, Cerema) et procédures collectives (BODACC, DILA).
# Usage : sources_foncieres.py friches | bodacc [jours]
# Données publiques uniquement ; aucune donnée de personne physique (entrepreneurs individuels et noms de propriétaires exclus).
import csv, io, json, os, sys, time, urllib.request, urllib.parse, datetime

U = os.environ['SUPABASE_URL'].rstrip('/'); K = os.environ['SUPABASE_SERVICE_ROLE_KEY']
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}

def get(url, timeout=300):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r: return r.read()
        except Exception as e:
            print('essai', k + 1, url[:100], repr(e)[:120]); time.sleep(10 * (k + 1))
    raise SystemExit('téléchargement impossible : ' + url)

def upsert(table, rows, key):
    n = 0
    for i in range(0, len(rows), 500):
        part = json.dumps(rows[i:i + 500]).encode()
        for k in range(4):
            try:
                req = urllib.request.Request('%s/rest/v1/%s?on_conflict=%s' % (U, table, key), data=part, method='POST',
                      headers={'Authorization': 'Bearer ' + K, 'apikey': K, 'Content-Type': 'application/json', 'Prefer': 'resolution=merge-duplicates,return=minimal'})
                urllib.request.urlopen(req, timeout=120).read(); n += len(rows[i:i + 500]); break
            except urllib.error.HTTPError as e:
                print('envoi', table, e.code, e.read()[:300]); time.sleep(5)
            except Exception as e:
                print('envoi', table, repr(e)[:150]); time.sleep(5)
    print(table, 'lignes enregistrées', n, '/', len(rows))

def num(v):
    try: return float(str(v).replace(',', '.')) if v not in (None, '') else None
    except ValueError: return None

def friches():
    d = json.loads(get('https://www.data.gouv.fr/api/1/datasets/sites-references-dans-cartofriches/'))
    res = [r for r in d['resources'] if (r.get('format') or '').lower() == 'csv']
    res.sort(key=lambda r: r.get('last_modified') or '', reverse=True)
    if not res: raise SystemExit('aucun fichier CSV Cartofriches')
    print('fichier', res[0]['title'], res[0]['last_modified'])
    raw = get(res[0]['url'], 600).decode('utf-8-sig', 'replace')
    dl = ';' if raw[:2000].count(';') > raw[:2000].count(',') else ','
    rows = []
    for r in csv.DictReader(io.StringIO(raw), delimiter=dl):
        sid = (r.get('site_id') or '').strip()
        if not sid: continue
        lat = lon = None
        g = (r.get('geompoint') or '').strip()
        if g.upper().startswith('POINT'):
            try: lon, lat = [float(x) for x in g[g.index('(') + 1:g.index(')')].split()[:2]]
            except Exception: pass
        elif ',' in g:
            try: lat, lon = [float(x) for x in g.split(',')[:2]]
            except Exception: pass
        if lat is None:
            lat, lon = num(r.get('latitude')), num(r.get('longitude'))
        rows.append({'site_id': sid, 'site_nom': r.get('site_nom') or None, 'site_type': r.get('site_type') or None, 'site_adresse': r.get('site_adresse') or None,
            'comm_insee': (r.get('comm_insee') or '').strip()[:5] or None, 'site_statut': r.get('site_statut') or None, 'bati_type': r.get('bati_type') or None,
            'bati_surface': num(r.get('bati_surface')), 'unite_fonciere_surface': num(r.get('unite_fonciere_surface')), 'unite_fonciere_refcad': r.get('unite_fonciere_refcad') or None,
            'urba_zone_type': r.get('urba_zone_type') or None, 'activite_libelle': r.get('activite_libelle') or None, 'proprio_personne': r.get('proprio_personne') or None,
            'site_url': r.get('site_url') or None, 'source_nom': r.get('source_nom') or None, 'site_actu_date': r.get('site_actu_date') or None, 'lat': lat, 'lon': lon,
            'maj': datetime.datetime.utcnow().isoformat() + 'Z'})
    print('friches lues', len(rows), 'géolocalisées', sum(1 for x in rows if x['lat'] is not None))
    upsert('friches', rows, 'site_id')

def bodacc(jours):
    depuis = (datetime.date.today() - datetime.timedelta(days=jours)).isoformat()
    where = 'familleavis="collective" AND dateparution>=date\'%s\'' % depuis
    url = 'https://bodacc-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/annonces-commerciales/exports/json?' + urllib.parse.urlencode({'where': where})
    data = json.loads(get(url, 900))
    print('annonces de procédures collectives depuis', depuis, ':', len(data))
    rows = []
    for a in data:
        try: p = json.loads(a.get('listepersonnes') or '{}').get('personne') or {}
        except Exception: p = {}
        if isinstance(p, list): p = p[0] if p else {}
        if p.get('typePersonne') != 'pm': continue  # personnes morales uniquement
        try: j = json.loads(a.get('jugement') or '{}')
        except Exception: j = {}
        ad = p.get('adresseSiegeSocial') or p.get('adresseEtablissementPrincipal') or {}
        rows.append({'id': a['id'], 'date_parution': a.get('dateparution'), 'famille': a.get('familleavis_lib'),
            'nature': j.get('nature') or a.get('typeavis_lib'), 'denomination': p.get('denomination') or a.get('commercant'),
            'siren': ((p.get('numeroImmatriculation') or {}).get('numeroIdentification') or '').replace(' ', '') or None, 'forme_juridique': p.get('formeJuridique'),
            'adresse': ' '.join(x for x in [ad.get('numeroVoie'), ad.get('typeVoie'), ad.get('nomVoie')] if x) or None, 'code_postal': ad.get('codePostal') or a.get('cp'),
            'ville': ad.get('ville') or a.get('ville'), 'departement': a.get('numerodepartement'), 'tribunal': a.get('tribunal'), 'url': a.get('url_complete'),
            'maj': datetime.datetime.utcnow().isoformat() + 'Z'})
    print('procédures de sociétés retenues', len(rows))
    upsert('bodacc_procedures', rows, 'id')

if __name__ == '__main__':
    if sys.argv[1] == 'friches': friches()
    else: bodacc(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
