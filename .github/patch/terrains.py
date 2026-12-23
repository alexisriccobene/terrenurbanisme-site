"""Trouver mon terrain : aperçu public (?terrains=apercu) des terrains constructibles d'une commune et de son rayon."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, ('ancre', a[:90], s.count(a)); s = s.replace(a, b)
CODE = r'''
// ---------- Trouver mon terrain : aperçu (nombre, carte floutée, extraits sans référence) ----------
async function terrainsApercu(req: Request) {
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  const insee = String(b.insee || '').toUpperCase().slice(0, 5);
  if (!/^(?:\d{2}|2[AB])\d{3}$/.test(insee)) return jres({ error: 'commune' }, 400);
  const rayon = [0, 5, 10, 20].includes(Number(b.rayon)) ? Number(b.rayon) : 0;
  const smin = Math.max(0, Math.min(1000000, Number(b.smin) || 0)), smax = Math.max(0, Math.min(10000000, Number(b.smax) || 0));
  const type = ['libre', 'divisible', 'tous'].includes(String(b.type)) ? String(b.type) : 'tous';
  const { data: cs, error: e1 } = await admin.from('terrains_communes').select('insee, nom, lat, lon');
  if (e1 || !cs) return jres({ error: 'indisponible' }, 503);
  const c0 = cs.find((c: any) => c.insee === insee);
  if (!c0) return jres({ ok: true, couvert: false });
  const R = 6371, rad = (x: number) => x * Math.PI / 180;
  const dist = (a: any) => { const dl = rad(a.lat - c0.lat), dg = rad(a.lon - c0.lon); const h = Math.sin(dl / 2) ** 2 + Math.cos(rad(c0.lat)) * Math.cos(rad(a.lat)) * Math.sin(dg / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
  const sel = cs.map((c: any) => ({ ...c, d: dist(c) })).filter((c: any) => c.insee === insee || (rayon && c.d <= rayon)).sort((a: any, b: any) => a.d - b.d).slice(0, 40);
  let q = admin.from('terrains_dispo').select('insee, commune, surface, surface_libre, statut, zone, typezone, lat, lon').in('insee', sel.map((c: any) => c.insee)).in('statut', type === 'tous' ? ['libre', 'divisible'] : [type]);
  if (smin) q = q.gte('surface', smin); if (smax) q = q.lte('surface', smax);
  const { data: rows, error: e2 } = await q.limit(20000);
  if (e2) return jres({ error: 'indisponible' }, 503);
  const par: Record<string, any> = {};
  for (const c of sel) par[c.insee] = { insee: c.insee, nom: c.nom, km: Math.round(c.d), libres: 0, divisibles: 0 };
  const pts = new Set<string>();
  for (const r of rows || []) { const c = par[r.insee]; if (!c) continue; if (r.statut === 'libre') c.libres++; else c.divisibles++; pts.add((Math.round(r.lat * 100) / 100).toFixed(2) + ',' + (Math.round(r.lon * 100) / 100).toFixed(2)); }
  const ex = (rows || []).slice().sort((a: any, b: any) => b.surface - a.surface).filter((_: any, i: number, a: any[]) => i % Math.max(1, Math.floor(a.length / 6)) === 0).slice(0, 6)
    .map((r: any) => ({ commune: r.commune, surface: r.surface, libre: r.surface_libre, statut: r.statut, zone: r.zone, typezone: r.typezone }));
  return jres({ ok: true, couvert: true, total: (rows || []).length, communes: Object.values(par).filter((c: any) => c.libres + c.divisibles > 0), points: [...pts].slice(0, 600).map(x => x.split(',').map(Number)), exemples: ex, centre: [c0.lat, c0.lon] });
}
'''
a = s.index('async function diagMail(req: Request) {')
s = s[:a] + CODE + s[a:]
rep("  if (req.method === 'POST' && url.searchParams.get('diagmail') === '1') return await diagMail(req);",
    "  if (req.method === 'POST' && url.searchParams.get('terrains') === 'apercu') return await terrainsApercu(req);\n  if (req.method === 'POST' && url.searchParams.get('diagmail') === '1') return await diagMail(req);")
open(p, 'w', encoding='utf-8').write(s); print('patch terrains applique')
