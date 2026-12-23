# Terrains disponibles : parcelles non bâties (ou divisibles) en zone constructible, par commune.
# Sources publiques : cadastre Etalab, Géoportail de l'Urbanisme (API Carto), fichiers DGFiP des personnes morales.
# Écrit une ligne compacte par commune dans la table privée terrains_blob (Supabase), avec le feu tricolore de chaque terrain.
# N'affiche que des totaux dans le journal.
import functools, builtins
print = functools.partial(builtins.print, flush=True)
import os, sys, json, gzip, time, math, re, urllib.request, urllib.parse, io
from shapely.geometry import shape, box, mapping, Point
from shapely.ops import unary_union, transform
from shapely.strtree import STRtree
from pyproj import Transformer
UA = {'User-Agent': 'TerrenUrbanisme/1.0 (contact@terrenurbanisme.com)'}
REF = os.environ['REF']; TOK = os.environ['SUPABASE_ACCESS_TOKEN']
T = Transformer.from_crs(4326, 2154, always_xy=True).transform

def get(u, t=90, raw=False):
    last = None
    for a in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t) as r:
                b = r.read()
                if raw: return b
                if u.endswith('.gz'): b = gzip.decompress(b)
                return json.loads(b)
        except Exception as e:
            last = e; time.sleep(3 + 4 * a)
    raise last

def sql(q):
    rq = urllib.request.Request(f'https://api.supabase.com/v1/projects/{REF}/database/query', data=json.dumps({'query': q}).encode(),
                                headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json', 'User-Agent': UA['User-Agent']}, method='POST')
    for a in range(9):
        try:
            with urllib.request.urlopen(rq, timeout=180) as r: return json.loads(r.read() or b'[]')
        except urllib.error.HTTPError as e:
            if a == 8: raise RuntimeError('sql %s %s' % (e.code, e.read()[:300]))
            time.sleep(min(90, 5 * 2 ** a) if e.code == 429 else 5)
            continue
        except Exception:
            if a == 8: raise
            time.sleep(5)

sql("""create table if not exists public.terrains_blob (insee text primary key, nom text, lat double precision, lon double precision,
 n_libre int, n_div int, data text, maj date default current_date);
alter table public.terrains_blob enable row level security;""")

# Propriétaires personnes morales (fichier unifié DGFiP, parquet) : chargés département par département
PMCON = None
def charger_pm(dep):
    global PMCON
    out = {}
    try:
        if os.environ.get('PM', '1') == '0': return out
        import duckdb
        if PMCON is None:
            rq = urllib.request.Request('https://www.data.gouv.fr/api/1/datasets/r/913b0f65-3a22-4049-beb0-c33e5084df79', headers=UA, method='HEAD')
            with urllib.request.urlopen(rq, timeout=60) as r: pq = r.geturl()
            loc = '/tmp/pm.parquet'
            if not os.path.exists(loc):
                t1 = time.time(); urllib.request.urlretrieve(pq, loc); print('fichier PM telecharge', int(time.time()-t1), 's')
            pq = loc
            con = duckdb.connect()
            cols = [c[0] for c in con.execute(f"describe select * from '{pq}'").fetchall()]
            low = {c.lower(): c for c in cols}
            def col(*keys):
                for k in keys:
                    for l, c in low.items():
                        if k in l: return c
            PMCON = (con, pq, cols, col('idu', 'id_parcelle', 'idpar'), col('denomination', 'dénomination', 'nom'), col('siren'), col('forme_juridique_abregee', 'forme'), col('departement', 'dep'), col('code_commune', 'commune'), col('prefixe', 'préfixe'), col('section'), col('plan', 'numero', 'num'))
        con, pq, cols, c_idu, c_nom, c_siren, c_forme, c_dep, c_com, c_pre, c_sec, c_num = PMCON
        where = f"cast(\"{c_dep}\" as varchar) = '{dep}'" if c_dep else 'true'
        for r in con.execute(f"select * from '{pq}' where {where}").fetchall():
            d = dict(zip(cols, r))
            if c_idu and d.get(c_idu): idu = str(d[c_idu]).replace(' ', '')
            else:
                try:
                    dd = str(d[c_dep]).zfill(2); com = str(d[c_com]).zfill(3)[-3:]; pre = str(d.get(c_pre) or '000').zfill(3)
                    idu = (dd + com + pre + str(d[c_sec]).strip().rjust(2, '0') + str(d[c_num]).strip().zfill(4)).upper()
                except Exception: continue
            if len(idu) != 14: continue
            out.setdefault(idu, (str(d.get(c_nom) or '')[:120], str(d.get(c_siren) or '')[:9], str(d.get(c_forme) or '')[:20]))
    except Exception as e:
        print('PM indisponible', dep, str(e)[:150])
    return out
PM = {}

CONSTR = {'U', 'AUC'}

def bdtopo(bb):
    # Bâtiments de la BD TOPO (IGN, repérés sur photos aériennes) : rattrape les constructions récentes absentes du cadastre
    out, start = [], 0
    while True:
        q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': 'BDTOPO_V3:batiment', 'outputFormat': 'application/json', 'srsName': 'EPSG:4326', 'count': 5000, 'startIndex': start, 'bbox': '%f,%f,%f,%f,EPSG:4326' % bb}
        f = get('https://data.geopf.fr/wfs/ows?' + urllib.parse.urlencode(q), t=180).get('features', [])
        out += f
        if len(f) < 5000 or start > 200000: return out
        start += 5000

def wfs(base, typ, bb=None):
    feats, start = [], 0
    while True:
        q = {'service': 'WFS', 'version': '2.0.0', 'request': 'GetFeature', 'typeNames': typ, 'outputFormat': 'application/json', 'srsName': 'EPSG:4326', 'count': 5000, 'startIndex': start}
        if bb: q['bbox'] = '%f,%f,%f,%f,EPSG:4326' % bb
        f = get(base + '?' + urllib.parse.urlencode(q), t=300).get('features', [])
        feats += f
        if len(f) < 5000: return feats
        start += 5000
CORSE = any(d in ('2A', '2B') for d in os.environ.get('DEPTS', '').split())
def couche(typ):
    g = []
    for f in wfs('https://georchestra.dreal-corse.din.developpement-durable.gouv.fr/geoserver/ows', typ):
        try: g.append(transform(T, shape(f['geometry'])).buffer(0))
        except Exception: pass
    return g, STRtree(g)
ERC, tERC = couche('dreal:espaces_remarquables_caracteristiques') if CORSE else ([], None)
ESA, tESA = couche('dreal:espaces_strategiques_agricoles') if CORSE else ([], None)
def touche(tree, geoms, g):
    return bool(tree) and sum(geoms[i].intersection(g).area for i in tree.query(g)) > 0.3 * g.area
def feux(bb, rows, geoms):
    # bb = (lon min, lat min, lon max, lat max) ; rows = [(idu, lat, lon)] ; geoms en Lambert 93
    cote = []
    try:
        for f in wfs('https://data.geopf.fr/wfs/ows', 'BDTOPO_V3:limite_terre_mer', (bb[0] - .01, bb[1] - .01, bb[2] + .01, bb[3] + .01)):
            try: cote.append(transform(T, shape(f['geometry'])))
            except Exception: pass
    except Exception: pass
    tC = STRtree(cote) if cote else None
    pm = []
    poly = {'type': 'Polygon', 'coordinates': [[[bb[0], bb[1]], [bb[2], bb[1]], [bb[2], bb[3]], [bb[0], bb[3]], [bb[0], bb[1]]]]}
    try:
        for f in get('https://apicarto.ign.fr/api/gpu/assiette-sup-s?geom=' + urllib.parse.quote(json.dumps(poly)), t=180).get('features', []):
            if str(f['properties'].get('suptype') or '').lower()[:3] in ('pm1', 'pm2', 'pm3'):
                try:
                    gg = transform(T, shape(f['geometry'])).buffer(0)
                    if gg.area < 3e6: pm.append(gg)
                except Exception: pass
    except Exception: pass
    tPM = STRtree(pm) if pm else None
    alt = {}
    for k in range(0, len(rows), 40):
        lot = rows[k:k + 40]; lo, la = [], []
        for idu, lat, lon in lot:
            dl, dg = 20 / 111320, 20 / (111320 * math.cos(math.radians(lat)))
            for a, b in ((0, 0), (dl, 0), (-dl, 0), (0, dg), (0, -dg)): la.append(lat + a); lo.append(lon + b)
        try:
            z = get('https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json?' + urllib.parse.urlencode({'lon': '|'.join('%.6f' % x for x in lo), 'lat': '|'.join('%.6f' % x for x in la), 'resource': 'ign_rge_alti_wld', 'zonly': 'true'}), t=120).get('elevations', [])
            for n, (idu, lat, lon) in enumerate(lot):
                e = z[n * 5:(n + 1) * 5]
                if len(e) == 5 and min(e) > -100: alt[idu] = int(round(max(abs(e[1] - e[2]), abs(e[3] - e[4])) / 40 * 100))
        except Exception: pass
    out = []
    for (idu, lat, lon), g in zip(rows, geoms):
        erc = touche(tERC, ERC, g); esa = touche(tESA, ESA, g)
        riv = bool(tC) and any(cote[i].distance(g) < 100 for i in tC.query(g.buffer(100)))
        ppr = bool(tPM) and any(pm[i].intersects(g) for i in tPM.query(g))
        pe = alt.get(idu)
        feu = 'r' if (erc or riv) else 'o' if (esa or ppr or (pe is not None and pe >= 25)) else 'v'
        out.append((feu, (1 if erc else 0) | (2 if esa else 0) | (4 if ppr else 0) | (8 if riv else 0), pe))
    return out

DB_MAX = int(os.environ.get('DB_MAX_MB', '470'))
def place_ok():
    try:
        r = sql("select pg_database_size(current_database())/1048576 as mb")
        return r[0]['mb'] < DB_MAX, r[0]['mb']
    except Exception: return True, 0
nb_com = 0
STOP = False
DEBUT = time.time(); MAX_S = int(os.environ.get('MAX_MIN', '330')) * 60
FAITES = set()
if not os.environ.get('INSEE', '').strip() and os.environ.get('REPRISE', '1') == '1':
    sql("create table if not exists public.terrains_passes (insee text primary key, statut text, maj date default current_date); alter table public.terrains_passes enable row level security; revoke all on public.terrains_passes from anon, authenticated;")
    FAITES = {r['insee'] for r in sql("select insee from terrains_blob union select insee from terrains_passes")}
    print('communes deja calculees', len(FAITES))
EXCLU = re.compile(r'\b(SNCF|AUTOROUTES?|COPROPRIETAIRES|COPROPRIETE|ASSOCIATION SYNDICALE|ASS SYNDICALE|ASL|AFUL|CONSERVATOIRE DU LITTORAL|VOIES NAVIGABLES|ENEDIS|GRDF|AEROPORTS?|GRAND PORT|PORT AUTONOME)\b')
def exclu(pm):
    # personnes publiques (SIREN 1… ou 2…), copropriétés, associations syndicales de lotissement, réseaux et ports : terrains non achetables
    return bool(pm) and (bool(re.match(r'^[12]\d{8}$', str(pm[1] or ''))) or bool(EXCLU.search(str(pm[0] or '').upper())))
PUBLIC = {'COM', 'DEPT', 'COLL', 'ETAT', 'REG', 'CTC', 'EPCI', 'CC', 'CA', 'SIVU', 'SIVOM', 'SMIX', 'SYND', 'EPA', 'EPIC'}
def zones(bb):
    # Grandes communes : l'API renvoie au plus 500 objets par appel ; on découpe la commune en carreaux
    # et on dédoublonne (une zone à cheval sur deux carreaux revient deux fois).
    x0, y0, x1, y1 = bb
    n = 1 if (x1 - x0) * (y1 - y0) < 0.004 else 3
    out, cc, vus = [], [], set()
    for i in range(n):
        for k in range(n):
            g = json.dumps(mapping(box(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * k / n, x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (k + 1) / n)))
            for typ, dest in (('zone-urba', out), ('secteur-cc', cc)):
                st = 0
                for _ in range(20):
                    f = get(f'https://apicarto.ign.fr/api/gpu/{typ}?' + urllib.parse.urlencode({'geom': g, '_limit': 500, '_start': st})).get('features', [])
                    neuf = 0
                    for z in f:
                        cle = (typ, z.get('id') or json.dumps(z.get('properties'), sort_keys=True)[:300])
                        if cle in vus: continue
                        vus.add(cle); dest.append(z); neuf += 1
                    if len(f) < 500 or not neuf: break
                    st += 500
    return out, cc

tot = {'communes': 0, 'sans_zonage': 0, 'libre': 0, 'divisible': 0, 'public': 0, 'erreurs': 0}
for dep in os.environ.get('DEPTS', '2A 2B').split():
    comms = get(f'https://geo.api.gouv.fr/departements/{dep}/communes?fields=code,nom')
    only = os.environ.get('INSEE', '').split()
    ci, cn = int(os.environ.get('CHUNK', '0')), int(os.environ.get('CHUNKS', '1'))
    comms = [c for k, c in enumerate(sorted(comms, key=lambda x: x['code'])) if k % cn == ci]
    if only: comms = [c for c in comms if c['code'] in only]
    if not comms or STOP: continue
    if all(c['code'] in FAITES for c in comms): continue
    PM = charger_pm(dep)
    for c in comms:
        if STOP: break
        insee, nom = c['code'], c['nom']
        if only and insee not in only: continue
        if insee in FAITES: continue
        if time.time() - DEBUT > MAX_S: print('ARRET : limite de temps atteinte, reprise au prochain lancement'); STOP = True; break
        try:
            t0 = time.time()
            # Paris, Lyon, Marseille : le cadastre est publié par arrondissement ; on les réunit sous le code de la commune
            ARR = {'75056': range(75101, 75121), '69123': range(69381, 69390), '13055': range(13201, 13217)}
            par, bat = [], []
            for code in (ARR[insee] if insee in ARR else [insee]):
                par += get(f'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/{dep}/{code}/cadastre-{code}-parcelles.json.gz')['features']
                bat += get(f'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/{dep}/{code}/cadastre-{code}-batiments.json.gz').get('features', [])
            if not par: continue
            geoms = [shape(f['geometry']) for f in par]
            bb = unary_union([g.envelope for g in geoms]).bounds
            print(insee, 'cadastre', len(par), 'parcelles', len(bat), 'batiments', int(time.time()-t0), 's')
            zu, cc = zones(bb)
            print(insee, 'zones', len(zu), 'secteurs cc', len(cc), int(time.time()-t0), 's')
            zl = []
            for z in zu:
                p = z['properties']; tz = str(p.get('typezone') or '').upper()
                if tz in CONSTR and str(p.get('insee') or insee)[:5] in (insee, ''): zl.append((transform(T, shape(z['geometry'])).buffer(0), p.get('libelle') or tz, tz))
            for z in cc:
                p = z['properties']
                if str(p.get('typesect') or '') in ('01', '1'): zl.append((transform(T, shape(z['geometry'])).buffer(0), 'Carte communale', 'CC'))
            loc = sql(f"select count(*) n from public.zonage_local where insee='{insee}'")
            if loc and loc[0]['n']:
                zl = []
                # PLU absent du Géoportail de l'Urbanisme : zonage numérisé par nos soins (table zonage_local)
                for z in sql(f"select libelle, typezone, geom from public.zonage_local where insee='{insee}'"):
                    tz = str(z.get('typezone') or '').upper()
                    if tz in CONSTR and z.get('geom'):
                        g = z['geom'] if isinstance(z['geom'], dict) else json.loads(z['geom'])
                        try: zl.append((transform(T, shape(g.get('geometry', g))).buffer(0), z.get('libelle') or tz, tz))
                        except Exception: pass
                if zl: print(insee, 'zonage local', len(zl))
            tot['communes'] += 1
            if not zl: tot['sans_zonage'] += 1; print(f'{insee} {nom} : pas de zone constructible publiée'); sql(f"insert into public.terrains_passes (insee, statut) values ('{insee}', 'sans_zonage') on conflict (insee) do update set statut = excluded.statut, maj = current_date"); continue
            zt = STRtree([z[0] for z in zl])
            nb_com += 1
            if nb_com % 25 == 1:
                ok_place, mb = place_ok()
                if not ok_place: print(f'ARRET : base de données à {mb} Mo, limite {DB_MAX} Mo'); STOP = True; break
            try: bat = list(bat) + bdtopo((bb[0] - .001, bb[1] - .001, bb[2] + .001, bb[3] + .001))
            except Exception as e: print(insee, 'bdtopo indisponible', str(e)[:100])
            bl = []
            for b in bat:
                try:
                    if b.get('geometry'): bl.append(transform(T, shape(b['geometry'])).buffer(0))
                except Exception: pass
            bt = STRtree(bl) if bl else None
            rows, rg = [], []
            for f, g0 in zip(par, geoms):
                pr = f['properties']; g = transform(T, g0).buffer(0); a = g.area
                if a < 300: continue
                best, inter = None, 0.0
                for i in zt.query(g):
                    x = g.intersection(zl[i][0]).area; inter += x
                    if not best or x > best[0]: best = (x, zl[i])
                if inter / a < 0.6: continue
                built = sum(g.intersection(bl[i]).area for i in bt.query(g)) if bt else 0.0
                if built < 20 and built < 0.03 * a: statut, libre = 'libre', a
                else:
                    if a < 2000: continue
                    fp = unary_union([bl[i].buffer(5) for i in bt.query(g)]) if bt else None
                    libre = g.difference(fp).area if fp else a
                    if libre < 1000: continue
                    statut = 'divisible'
                idu = pr['id']; c0 = g0.representative_point(); pm = PM.get(idu)
                if pm and ((pm[2] or '').upper() in PUBLIC or exclu(pm)): continue
                rows.append((idu, insee, nom, pr.get('section'), pr.get('numero'), int(round(pr.get('contenance') or a)), int(libre), statut, str(best[1][1])[:40], best[1][2], round(c0.y, 6), round(c0.x, 6), pm[0] if pm else None, pm[1] if pm else None, pm[2] if pm else None)); rg.append(g)
                tot[statut] += 1
            fx = feux(bb, [(r[0], r[10], r[11]) for r in rows], rg) if rows else []
            data = [[r[0], r[5], r[6], 'l' if r[7] == 'libre' else 'd', r[8], r[10], r[11], r[12], r[13], x[0], x[1], x[2]] for r, x in zip(rows, fx)]
            q = lambda v: 'null' if v is None or v == '' else ("'" + str(v).replace("'", "''") + "'" if isinstance(v, str) else str(v))
            nl = sum(1 for r in rows if r[7] == 'libre'); nd = len(rows) - nl
            if rows:
                la = sum(r[10] for r in rows) / len(rows); lo = sum(r[11] for r in rows) / len(rows)
                sql("insert into public.terrains_blob (insee, nom, lat, lon, n_libre, n_div, data, maj) values (" + ','.join([q(insee), q(nom), str(round(la, 6)), str(round(lo, 6)), str(nl), str(nd), q(json.dumps(data, ensure_ascii=False, separators=(',', ':')))]) + ", current_date) on conflict (insee) do update set nom=excluded.nom, lat=excluded.lat, lon=excluded.lon, n_libre=excluded.n_libre, n_div=excluded.n_div, data=excluded.data, maj=current_date")
            else:
                sql(f"delete from public.terrains_blob where insee = '{insee}'"); sql(f"insert into public.terrains_passes (insee, statut) values ('{insee}', 'aucun') on conflict (insee) do update set statut = excluded.statut, maj = current_date")
            print(f"{insee} {nom} : {sum(1 for r in rows if r[7]=='libre')} libres, {sum(1 for r in rows if r[7]=='divisible')} divisibles")
        except Exception as e:
            tot['erreurs'] += 1; print(f'{insee} {nom} : erreur {str(e)[:150]}')
print('TOTAL', json.dumps(tot))
