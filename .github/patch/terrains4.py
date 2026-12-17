"""Trouver mon terrain : paiement de la liste (19,90 EUR) ou du pack liste + 1 rapport (24,90 EUR), acces 30 jours."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, ('ancre', a[:90], s.count(a)); s = s.replace(a, b)
a = s.index('// ---------- Trouver mon terrain : liste complete')
b = s.index('async function terrainsApercu(req: Request) {')
assert b > a
CODE = r'''// ---------- Trouver mon terrain : liste complete (acces paye 30 jours, ou comptes de l'equipe) ----------
const TERRAINS_ACCES = ['contact@terrenurbanisme.com', 'alexisriccobene04@gmail.com'];
const TERRAINS_OFFRES: Record<string, { montant: number, nom: string }> = {
  liste: { montant: 1990, nom: 'Liste des terrains constructibles' },
  pack: { montant: 2490, nom: 'Liste des terrains constructibles + 1 rapport d\'urbanisme' } };
async function terrainsUser(req: Request) {
  const tok = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  if (!tok) return null;
  const { data: u } = await admin.auth.getUser(tok);
  return u && u.user && u.user.email ? u.user : null;
}
async function terrainsCritere(b: any) {
  const insee = String(b.insee || '').toUpperCase().slice(0, 5);
  if (!/^(?:\d{2}|2[AB])\d{3}$/.test(insee)) return null;
  const rayon = [0, 5, 10, 20].includes(Number(b.rayon)) ? Number(b.rayon) : 0;
  const smin = Math.max(0, Math.min(1000000, Number(b.smin) || 0)), smax = Math.max(0, Math.min(10000000, Number(b.smax) || 0));
  const type = ['libre', 'divisible', 'tous'].includes(String(b.type)) ? String(b.type) : 'tous';
  const { data: cs } = await admin.from('terrains_communes').select('insee, nom, lat, lon');
  const c0 = (cs || []).find((c: any) => c.insee === insee);
  if (!c0) return { insee, rayon, smin, smax, type, sel: [], nom: '' };
  const R = 6371, rad = (x: number) => x * Math.PI / 180;
  const dist = (a: any) => { const dl = rad(a.lat - c0.lat), dg = rad(a.lon - c0.lon); const h = Math.sin(dl / 2) ** 2 + Math.cos(rad(c0.lat)) * Math.cos(rad(a.lat)) * Math.sin(dg / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
  const sel = (cs || []).map((c: any) => ({ ...c, d: dist(c) })).filter((c: any) => c.insee === insee || (rayon && c.d <= rayon)).sort((a: any, b: any) => a.d - b.d).slice(0, 40);
  return { insee, rayon, smin, smax, type, sel, nom: c0.nom };
}
async function terrainsValider(user: any, sid: string) {
  const { data: ach } = await admin.from('terrains_achats').select('*').eq('session_id', sid).maybeSingle();
  if (!ach || ach.user_id !== user.id || ach.statut === 'paye') return;
  const r = await fetch('https://api.stripe.com/v1/checkout/sessions/' + encodeURIComponent(sid), { headers: { Authorization: `Bearer ${Deno.env.get('STRIPE_SECRET_KEY')}` } });
  if (!r.ok) return;
  const cs = await r.json();
  if (cs.payment_status !== 'paid' || !cs.metadata || cs.metadata.tu_achat !== ach.id) return;
  const exp = new Date(Date.now() + 30 * 86400000).toISOString();
  const { data: maj } = await admin.from('terrains_achats').update({ statut: 'paye', paye_le: new Date().toISOString(), expire_le: exp }).eq('id', ach.id).eq('statut', 'attente').select('id');
  if (maj && maj.length && ach.offre === 'pack' && !ach.credit_donne) {
    const { data: cp } = await admin.from('comptes').select('credits_achetes').eq('user_id', user.id).maybeSingle();
    await upsertCompte(user.id, { credits_achetes: ((cp && cp.credits_achetes) || 0) + 1 });
    await admin.from('terrains_achats').update({ credit_donne: true }).eq('id', ach.id);
  }
}
async function terrainsListe(req: Request) {
  const user = await terrainsUser(req);
  if (!user) return jres({ error: 'connexion' }, 401);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  if (b.paye && /^cs_[A-Za-z0-9_]{10,200}$/.test(String(b.paye))) await terrainsValider(user, String(b.paye));
  const c = await terrainsCritere(b);
  if (!c) return jres({ error: 'commune' }, 400);
  if (!c.sel.length) return jres({ ok: true, couvert: false, liste: [] });
  const equipe = TERRAINS_ACCES.includes(String(user.email).toLowerCase()) || demoIllimite(user);
  let ok = c.sel.map((x: any) => x.insee), fin = null;
  if (!equipe) {
    const { data: ach } = await admin.from('terrains_achats').select('communes, expire_le').eq('user_id', user.id).eq('statut', 'paye').gt('expire_le', new Date().toISOString());
    const permis = new Set<string>(); for (const x of ach || []) { for (const i of x.communes || []) permis.add(i); if (!fin || x.expire_le > fin) fin = x.expire_le; }
    ok = ok.filter((i: string) => permis.has(i));
    if (!ok.includes(c.insee)) return jres({ error: 'paiement' }, 402);
  }
  const { data: li, error: e2 } = await admin.rpc('terrains_liste', { p_insee: ok, p_smin: c.smin || null, p_smax: c.smax || null, p_types: c.type === 'tous' ? ['libre', 'divisible'] : [c.type] });
  if (e2) return jres({ error: 'indisponible' }, 503);
  return jres({ ok: true, couvert: true, liste: li || [], acces_jusqu: fin, partiel: ok.length < c.sel.length });
}
async function terrainsCheckout(req: Request) {
  const user = await terrainsUser(req);
  if (!user) return jres({ error: 'connexion' }, 401);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  const offre = TERRAINS_OFFRES[String(b.offre)] ? String(b.offre) : 'liste', o = TERRAINS_OFFRES[offre];
  const c = await terrainsCritere(b);
  if (!c || !c.sel.length) return jres({ error: 'commune' }, 400);
  const { data: ach, error: e1 } = await admin.from('terrains_achats').insert({ user_id: user.id, email: user.email, offre, montant: o.montant, insee: c.insee, communes: c.sel.map((x: any) => x.insee), rayon: c.rayon, smin: c.smin || null, smax: c.smax || null, type: c.type }).select('id').single();
  if (e1 || !ach) return jres({ error: 'indisponible' }, 503);
  const site = 'https://terrenurbanisme.com/trouver-mon-terrain.html';
  const q = 'c=' + c.insee + '&n=' + encodeURIComponent(c.nom) + '&r=' + c.rayon + '&min=' + (c.smin || '') + '&max=' + (c.smax || '') + '&t=' + c.type;
  const zone = c.nom + (c.rayon ? ' + ' + c.rayon + ' km' : '');
  const f = new URLSearchParams();
  f.set('mode', 'payment'); f.set('customer_email', user.email); f.set('locale', 'fr');
  f.set('line_items[0][quantity]', '1'); f.set('line_items[0][price_data][currency]', 'eur'); f.set('line_items[0][price_data][unit_amount]', String(o.montant));
  f.set('line_items[0][price_data][product_data][name]', o.nom); f.set('line_items[0][price_data][product_data][description]', 'Secteur : ' + zone + ' · accès 30 jours');
  f.set('metadata[tu_achat]', ach.id); f.set('metadata[tu_offre]', 'terrains_' + offre); f.set('payment_intent_data[metadata][tu_achat]', ach.id);
  f.set('success_url', site + '?' + q + '&liste=1&paye={CHECKOUT_SESSION_ID}'); f.set('cancel_url', site + '?' + q);
  const r = await fetch('https://api.stripe.com/v1/checkout/sessions', { method: 'POST', headers: { Authorization: `Bearer ${Deno.env.get('STRIPE_SECRET_KEY')}`, 'Content-Type': 'application/x-www-form-urlencoded' }, body: f.toString() });
  const cs = await r.json();
  if (!r.ok || !cs.url) { console.error('terrains checkout', r.status, JSON.stringify(cs).slice(0, 300)); return jres({ error: 'stripe' }, 502); }
  await admin.from('terrains_achats').update({ session_id: cs.id }).eq('id', ach.id);
  return jres({ url: cs.url });
}

'''
s = s[:a] + CODE + s[b:]
rep("  if (req.method === 'POST' && url.searchParams.get('terrains') === 'liste') return await terrainsListe(req);",
    "  if (req.method === 'POST' && url.searchParams.get('terrains') === 'liste') return await terrainsListe(req);\n  if (req.method === 'POST' && url.searchParams.get('terrains') === 'paiement') return await terrainsCheckout(req);")
assert 'async function upsertCompte' in s or 'function upsertCompte' in s, 'upsertCompte absent'
open(p, 'w', encoding='utf-8').write(s); print('patch terrains4 applique')
