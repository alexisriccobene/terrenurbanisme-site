# Observatoire TerrenUrbanisme : ventes de terrains à bâtir (DVF) par département et par commune.
# Usage : observatoire.py <dossier_donnees> <sortie.json> <deps séparés par des virgules>
import csv, gzip, json, os, statistics as st, sys
from collections import defaultdict

def num(s):
    s = (s or '').strip().replace(' ', '').replace(',', '.')
    try: return float(s)
    except ValueError: return 0.0

def lire_geo(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            yield r

def lire_brut(path, deps):
    with open(path, encoding='utf-8', errors='replace') as f:
        rd = csv.reader(f, delimiter='|'); H = {h.strip(): i for i, h in enumerate(next(rd))}
        g = lambda v, k: v[H[k]].strip() if k in H and H[k] < len(v) else ''
        for v in rd:
            dep = g(v, 'Code departement')
            if dep not in deps: continue
            d = g(v, 'Date mutation')
            if len(d) != 10: continue
            date = d[6:10] + '-' + d[3:5] + '-' + d[0:2]
            insee = dep + g(v, 'Code commune').zfill(3)
            val = num(g(v, 'Valeur fonciere'))
            sec = g(v, 'Section'); plan = g(v, 'No plan')
            yield {'id_mutation': '|'.join([date, insee, g(v, 'No disposition'), '%.2f' % val, g(v, 'No voie'), g(v, 'Voie')]),
                   'date_mutation': date, 'nature_mutation': g(v, 'Nature mutation'), 'valeur_fonciere': str(val),
                   'code_commune': insee, 'nom_commune': g(v, 'Commune'), 'id_parcelle': insee + sec + plan,
                   'type_local': g(v, 'Type local'), 'code_nature_culture': g(v, 'Nature culture'), 'surface_terrain': g(v, 'Surface terrain')}

def ventes_terrains(rows):
    mut = defaultdict(list)
    for r in rows:
        if r.get('nature_mutation') != 'Vente': continue
        mut[r['id_mutation']].append(r)
    out = []
    for rs in mut.values():
        if any((r.get('type_local') or '').strip() for r in rs): continue
        if not any((r.get('code_nature_culture') or '') == 'AB' for r in rs): continue
        vu = set(); surf = 0.0
        for r in rs:
            k = (r.get('id_parcelle'), r.get('code_nature_culture'), r.get('surface_terrain'))
            if k in vu: continue
            vu.add(k); surf += num(r.get('surface_terrain'))
        val = num(rs[0].get('valeur_fonciere'))
        if val < 5000 or surf < 100 or surf > 20000: continue
        pm2 = val / surf
        if pm2 < 5 or pm2 > 3000: continue
        out.append({'date': rs[0]['date_mutation'], 'insee': rs[0]['code_commune'], 'commune': rs[0].get('nom_commune', ''),
                    'prix': val, 'surface': surf, 'pm2': pm2})
    return out

def resume(v):
    if not v: return {'n': 0}
    return {'n': len(v), 'pm2_median': round(st.median(x['pm2'] for x in v)), 'prix_median': round(st.median(x['prix'] for x in v), -2),
            'surface_mediane': round(st.median(x['surface'] for x in v))}

def main():
    dossier, sortie, deps = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
    toutes = []
    for an in range(2020, 2026):
        for d in deps:
            p = os.path.join(dossier, '%s-%s.csv.gz' % (an, d))
            if os.path.exists(p): toutes += ventes_terrains(lire_geo(p))
    b = os.path.join(dossier, 'brut2026.txt')
    if os.path.exists(b): toutes += ventes_terrains(lire_brut(b, set(deps)))
    res = {'source': 'DVF (DGFiP), ventes de terrains à bâtir seuls, prix entre 5 et 3 000 €/m², surface 100 à 20 000 m²', 'deps': {}}
    for d in deps + ['ensemble']:
        v = [x for x in toutes if d == 'ensemble' or x['insee'].startswith(d)]
        par_an = {an: resume([x for x in v if x['date'][:4] == str(an)]) for an in range(2021, 2027)}
        s1 = {an: resume([x for x in v if x['date'][:4] == str(an) and x['date'][5:7] <= '06']) for an in range(2021, 2027)}
        com = defaultdict(list); noms = {}
        for x in v:
            n = x['commune']
            if n and (x['insee'] not in noms or (noms[x['insee']].isupper() and not n.isupper())): noms[x['insee']] = n
            if x['date'] >= '2025-07-01': com[x['insee']].append(x)
        communes = sorted(({'insee': k, 'commune': noms.get(k, k), **resume(w)} for k, w in com.items() if len(w) >= 5), key=lambda c: -c['pm2_median'])
        glis = {'12m_2025_07_2026_06': resume([x for x in v if '2025-07-01' <= x['date'] <= '2026-06-30']),
                '12m_2024_07_2025_06': resume([x for x in v if '2024-07-01' <= x['date'] <= '2025-06-30']),
                '12m_2020_07_2021_06': resume([x for x in v if '2020-07-01' <= x['date'] <= '2021-06-30']),
                'annuel_juillet_juin': {'%d-%d' % (y, y + 1): resume([x for x in v if '%d-07-01' % y <= x['date'] <= '%d-06-30' % (y + 1)]) for y in range(2020, 2026)}}
        der = max((x['date'] for x in v), default='')
        res['deps'][d] = {'glissant': glis, 'par_annee': par_an, 'premier_semestre': s1, 'communes_12_mois': communes, 'derniere_vente': der}
    json.dump(res, open(sortie, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({d: res['deps'][d]['glissant'] for d in res['deps']}, ensure_ascii=False))

main()
