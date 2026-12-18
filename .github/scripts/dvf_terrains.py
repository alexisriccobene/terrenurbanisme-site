# Prix des terrains a batir par commune (DVF geolocalisees, ventes de terrains nus). Ecrit public.terrains_prix.
import os, io, csv, gzip, json, time, statistics, urllib.request
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
DEPS = os.environ.get('DEPS', '2A,2B').split(',')
if DEPS == ['TOUS']: DEPS = ['%02d' % i for i in range(1, 96) if i != 20] + ['2A', '2B', '971', '972', '973', '974']
def sql(q):
    rq = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(), headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': UA['User-Agent']}, method='POST')
    with urllib.request.urlopen(rq, timeout=180) as r: return json.loads(r.read() or b'[]')
sql("create table if not exists public.terrains_prix (insee text primary key, prix_m2 int, n int, annees text, maj date default current_date); alter table public.terrains_prix enable row level security; revoke all on public.terrains_prix from anon, authenticated;")
tot_c = 0
for dep in DEPS:
    mut, annees = {}, []
    for an in range(2019, 2027):
        u = f'https://files.data.gouv.fr/geo-dvf/latest/csv/{an}/departements/{dep}.csv.gz'
        try: raw = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
        except Exception: continue
        annees.append(an)
        for r in csv.DictReader(io.StringIO(gzip.decompress(raw).decode('utf-8'))):
            if r['nature_mutation'] not in ('Vente', 'Vente terrain à bâtir'): continue
            m = mut.setdefault(r['id_mutation'], {'insee': r['code_commune'], 'val': r['valeur_fonciere'], 'local': False, 'ab': 0.0, 'autre': 0.0, 'parcelles': set()})
            if r['type_local']: m['local'] = True
            s_ = float(r['surface_terrain'] or 0); cle = r['id_parcelle'] + r['nature_culture']
            if cle in m['parcelles']: continue
            m['parcelles'].add(cle)
            if r['nature_culture'] == 'terrains a bâtir' or r['nature_mutation'] == 'Vente terrain à bâtir': m['ab'] += s_
            else: m['autre'] += s_
        del raw
    par = {}
    for m in mut.values():
        if m['local'] or m['ab'] < 200 or m['autre'] > m['ab'] * 0.2: continue
        try: v = float(m['val'])
        except Exception: continue
        pm = v / m['ab']
        if 5 <= pm <= 3000: par.setdefault(m['insee'], []).append(pm)
    rows = [(i, int(round(statistics.median(l))), len(l)) for i, l in par.items() if len(l) >= 3]
    for k in range(0, len(rows), 400):
        vals = ','.join("('%s',%d,%d,'%s')" % (i, p_, n, '%d-%d' % (min(annees), max(annees))) for i, p_, n in rows[k:k+400])
        sql('insert into public.terrains_prix (insee,prix_m2,n,annees) values ' + vals + ' on conflict (insee) do update set prix_m2=excluded.prix_m2, n=excluded.n, annees=excluded.annees, maj=current_date')
    tot_c += len(rows); print(dep, 'communes avec prix', len(rows))
print('ok', tot_c)
