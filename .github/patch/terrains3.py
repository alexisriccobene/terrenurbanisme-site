"""Trouver mon terrain : liste complete (?terrains=liste), reservee aux comptes autorises (paiement a brancher)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, ('ancre', a[:90], s.count(a)); s = s.replace(a, b)
CODE = r'''
// ---------- Trouver mon terrain : liste complete (references, proprietaire societe) ----------
const TERRAINS_ACCES = ['contact@terrenurbanisme.com', 'alexisriccobene04@gmail.com'];
async function terrainsListe(req: Request) {
  const tok = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  if (!tok) return jres({ error: 'connexion' }, 401);
  const { data: u } = await admin.auth.getUser(tok);
  const em = String(u && u.user && u.user.email || '').toLowerCase();
  if (!em) return jres({ error: 'connexion' }, 401);
  if (!(TERRAINS_ACCES.includes(em) || demoIllimite(u.user))) return jres({ error: 'acces' }, 403);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  const insee = String(b.insee || '').toUpperCase().slice(0, 5);
  if (!/^(?:\d{2}|2[AB])\d{3}$/.test(insee)) return jres({ error: 'commune' }, 400);
  const rayon = [0, 5, 10, 20].includes(Number(b.rayon)) ? Number(b.rayon) : 0;
  const smin = Math.max(0, Math.min(1000000, Number(b.smin) || 0)), smax = Math.max(0, Math.min(10000000, Number(b.smax) || 0));
  const type = ['libre', 'divisible', 'tous'].includes(String(b.type)) ? String(b.type) : 'tous';
  const { data: cs } = await admin.from('terrains_communes').select('insee, nom, lat, lon');
  const c0 = (cs || []).find((c: any) => c.insee === insee);
  if (!c0) return jres({ ok: true, couvert: false, liste: [] });
  const R = 6371, rad = (x: number) => x * Math.PI / 180;
  const dist = (a: any) => { const dl = rad(a.lat - c0.lat), dg = rad(a.lon - c0.lon); const h = Math.sin(dl / 2) ** 2 + Math.cos(rad(c0.lat)) * Math.cos(rad(a.lat)) * Math.sin(dg / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
  const sel = (cs || []).map((c: any) => ({ ...c, d: dist(c) })).filter((c: any) => c.insee === insee || (rayon && c.d <= rayon)).sort((a: any, b: any) => a.d - b.d).slice(0, 40);
  const { data: li, error: e2 } = await admin.rpc('terrains_liste', { p_insee: sel.map((c: any) => c.insee), p_smin: smin || null, p_smax: smax || null, p_types: type === 'tous' ? ['libre', 'divisible'] : [type] });
  if (e2) return jres({ error: 'indisponible' }, 503);
  return jres({ ok: true, couvert: true, liste: li || [] });
}
'''
a = s.index('async function terrainsApercu(req: Request) {')
s = s[:a] + CODE + s[a:]
rep("  if (req.method === 'POST' && url.searchParams.get('terrains') === 'apercu') return await terrainsApercu(req);",
    "  if (req.method === 'POST' && url.searchParams.get('terrains') === 'apercu') return await terrainsApercu(req);\n  if (req.method === 'POST' && url.searchParams.get('terrains') === 'liste') return await terrainsListe(req);")
open(p, 'w', encoding='utf-8').write(s); print('patch terrains3 applique')
