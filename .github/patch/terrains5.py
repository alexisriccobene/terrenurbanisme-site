"""Trouver mon terrain : paiement sans compte (comme le rapport), cle d'acces envoyee par e-mail, rapport inclus du pack credite sur l'adresse e-mail."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = s.index('// ---------- Trouver mon terrain : liste complete')
b = s.index('async function terrainsApercu(req: Request) {')
assert b > a
CODE = r'''// ---------- Trouver mon terrain : liste complete (acces paye 30 jours, sans compte obligatoire) ----------
const TERRAINS_ACCES = ['contact@terrenurbanisme.com', 'alexisriccobene04@gmail.com'];
const TERRAINS_OFFRES: Record<string, { montant: number, nom: string }> = {
  liste: { montant: 1990, nom: 'Liste des terrains constructibles du secteur' },
  pack: { montant: 2490, nom: 'Liste des terrains constructibles + 1 rapport d\'urbanisme (sur le terrain de votre choix)' } };
const TERRAINS_SITE = 'https://terrenurbanisme.com/trouver-mon-terrain.html';
async function terrainsUser(req: Request) {
  const tok = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  if (!tok || tok.split('.').length !== 3) return null;
  try { const { data: u } = await admin.auth.getUser(tok); return u && u.user && u.user.email ? u.user : null; } catch (e) { return null; }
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
function terrainsLien(ach: any) {
  return TERRAINS_SITE + '?c=' + ach.insee + '&n=' + encodeURIComponent(ach.nom || '') + '&r=' + (ach.rayon || 0) + '&min=' + (ach.smin || '') + '&max=' + (ach.smax || '') + '&t=' + (ach.type || 'tous') + '&liste=1&cle=' + ach.cle;
}
async function terrainsCompteEmail(email: string) {
  const em = email.toLowerCase();
  const { data: cp } = await admin.from('comptes').select('user_id').ilike('email', em).maybeSingle();
  if (cp && cp.user_id) return cp.user_id;
  const { data: cu, error } = await admin.auth.admin.createUser({ email: em, email_confirm: true });
  if (cu && cu.user) return cu.user.id;
  for (let pg = 1; pg <= 20; pg++) {
    const { data: l } = await admin.auth.admin.listUsers({ page: pg, perPage: 200 });
    const f = (l && l.users || []).find((x: any) => String(x.email || '').toLowerCase() === em);
    if (f) return f.id;
    if (!l || !l.users || l.users.length < 200) break;
  }
  console.error('terrains compte', error && error.message); return null;
}
async function terrainsValider(sid: string) {
  const { data: ach } = await admin.from('terrains_achats').select('*').eq('session_id', sid).maybeSingle();
  if (!ach) return null;
  if (ach.statut === 'paye') return ach;
  const r = await fetch('https://api.stripe.com/v1/checkout/sessions/' + encodeURIComponent(sid), { headers: { Authorization: `Bearer ${Deno.env.get('STRIPE_SECRET_KEY')}` } });
  if (!r.ok) return null;
  const cs = await r.json();
  if (cs.payment_status !== 'paid' || !cs.metadata || cs.metadata.tu_achat !== ach.id) return null;
  const email = String((cs.customer_details && cs.customer_details.email) || cs.customer_email || ach.email || '').toLowerCase();
  const exp = new Date(Date.now() + 30 * 86400000).toISOString();
  const { data: maj } = await admin.from('terrains_achats').update({ statut: 'paye', paye_le: new Date().toISOString(), expire_le: exp, email }).eq('id', ach.id).eq('statut', 'attente').select('*');
  if (!maj || !maj.length) { const { data: a2 } = await admin.from('terrains_achats').select('*').eq('id', ach.id).maybeSingle(); return a2; }
  const a = maj[0];
  if (a.offre === 'pack' && !a.credit_donne && email) {
    try {
      const uid = await terrainsCompteEmail(email);
      if (uid) {
        const { data: cp } = await admin.from('comptes').select('credits_achetes').eq('user_id', uid).maybeSingle();
        await upsertCompte(uid, { credits_achetes: ((cp && cp.credits_achetes) || 0) + 1, email });
        await admin.from('mouvements_credits').insert({ user_id: uid, delta: 1, compte: 'achetes', motif: 'Rapport inclus dans la liste des terrains', reference: a.id });
        await admin.from('terrains_achats').update({ credit_donne: true, credit_user: uid }).eq('id', a.id);
      }
    } catch (e) { console.error('terrains credit', String(e && e.message || e).slice(0, 200)); }
  }
  if (email) {
    const lien = terrainsLien(a), zone = (a.nom || '') + (a.rayon ? ' + ' + a.rayon + ' km' : '');
    const pk = a.offre === 'pack';
    const txt = 'Bonjour,\n\nMerci pour votre achat. Votre liste des terrains constructibles (' + zone + ') est disponible pendant 30 jours :\n' + lien + '\n\n' + (pk ? 'Votre achat comprend aussi 1 rapport d\'urbanisme, sur le terrain de votre choix. Ouvrez la liste, puis cliquez sur « Choisir ce terrain pour mon rapport » : connectez-vous avec cette adresse e-mail et le rapport est lancé.\n\n' : '') + 'À bientôt,\nTerrenUrbanisme\nhttps://terrenurbanisme.com';
    const html = '<div style="font-family:Helvetica,Arial,sans-serif;max-width:560px;margin:auto;color:#2A1D17;line-height:1.55"><p>Bonjour,</p><p>Merci pour votre achat. Votre <b>liste des terrains constructibles</b> (' + String(zone).replace(/[&<>"]/g, (x: string) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[x]) + ') est disponible pendant 30 jours.</p><p style="text-align:center;margin:26px 0"><a href="' + lien + '" style="background:#A3462C;color:#fff;text-decoration:none;font-weight:700;padding:14px 24px;border-radius:12px;display:inline-block">Ouvrir ma liste</a></p>' + (pk ? '<p>Votre achat comprend aussi <b>1 rapport d\'urbanisme</b>, sur le terrain de votre choix. Ouvrez la liste, puis cliquez sur « Choisir ce terrain pour mon rapport » : connectez-vous avec cette adresse e-mail et le rapport est lancé.</p>' : '') + '<p>À bientôt,<br>TerrenUrbanisme<br><a href="https://terrenurbanisme.com" style="color:#A3462C">terrenurbanisme.com</a></p></div>';
    try { await smtpSimple([email], 'Votre liste de terrains constructibles · ' + zone, txt, html); } catch (e) { console.error('terrains mail', String(e && e.message || e).slice(0, 160)); }
  }
  return a;
}
async function terrainsListe(req: Request) {
  const user = await terrainsUser(req);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  let cle = /^[a-f0-9]{40}$/.test(String(b.cle || '')) ? String(b.cle) : null;
  if (b.paye && /^cs_[A-Za-z0-9_]{10,200}$/.test(String(b.paye))) { const a = await terrainsValider(String(b.paye)); if (a && a.statut === 'paye') cle = a.cle; }
  const c = await terrainsCritere(b);
  if (!c) return jres({ error: 'commune' }, 400);
  if (!c.sel.length) return jres({ ok: true, couvert: false, liste: [] });
  const equipe = !!user && (TERRAINS_ACCES.includes(String(user.email).toLowerCase()) || demoIllimite(user));
  let ok = c.sel.map((x: any) => x.insee), fin: string | null = null, pack = false;
  if (!equipe) {
    const now = new Date().toISOString(), lots: any[] = [];
    if (cle) { const { data } = await admin.from('terrains_achats').select('communes, expire_le, offre').eq('cle', cle).eq('statut', 'paye').gt('expire_le', now); lots.push(...(data || [])); }
    if (user) { const { data } = await admin.from('terrains_achats').select('communes, expire_le, offre').ilike('email', String(user.email)).eq('statut', 'paye').gt('expire_le', now); lots.push(...(data || [])); }
    const permis = new Set<string>();
    for (const x of lots) { for (const i of x.communes || []) permis.add(i); if (!fin || x.expire_le > fin) fin = x.expire_le; if (x.offre === 'pack') pack = true; }
    ok = ok.filter((i: string) => permis.has(i));
    if (!ok.includes(c.insee)) return jres({ error: 'paiement' }, 402);
  }
  const { data: li, error: e2 } = await admin.rpc('terrains_liste', { p_insee: ok, p_smin: c.smin || null, p_smax: c.smax || null, p_types: c.type === 'tous' ? ['libre', 'divisible'] : [c.type] });
  if (e2) return jres({ error: 'indisponible' }, 503);
  return jres({ ok: true, couvert: true, liste: li || [], acces_jusqu: fin, pack, cle, partiel: ok.length < c.sel.length });
}
async function terrainsCheckout(req: Request) {
  const user = await terrainsUser(req);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  const offre = TERRAINS_OFFRES[String(b.offre)] ? String(b.offre) : 'liste', o = TERRAINS_OFFRES[offre];
  const c = await terrainsCritere(b);
  if (!c || !c.sel.length) return jres({ error: 'commune' }, 400);
  const cle = Array.from(crypto.getRandomValues(new Uint8Array(20))).map((x) => x.toString(16).padStart(2, '0')).join('');
  const em = user ? String(user.email) : (/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(String(b.email || '').trim()) ? String(b.email).trim().slice(0, 120) : null);
  const { data: ach, error: e1 } = await admin.from('terrains_achats').insert({ user_id: user ? user.id : null, email: em, offre, montant: o.montant, insee: c.insee, communes: c.sel.map((x: any) => x.insee), rayon: c.rayon, smin: c.smin || null, smax: c.smax || null, type: c.type, cle }).select('id').single();
  if (e1 || !ach) return jres({ error: 'indisponible' }, 503);
  const q = 'c=' + c.insee + '&n=' + encodeURIComponent(c.nom) + '&r=' + c.rayon + '&min=' + (c.smin || '') + '&max=' + (c.smax || '') + '&t=' + c.type;
  const zone = c.nom + (c.rayon ? ' + ' + c.rayon + ' km' : '');
  const f = new URLSearchParams();
  f.set('mode', 'payment'); f.set('locale', 'fr'); f.set('billing_address_collection', 'required');
  if (em) f.set('customer_email', em);
  f.set('line_items[0][quantity]', '1'); f.set('line_items[0][price_data][currency]', 'eur'); f.set('line_items[0][price_data][unit_amount]', String(o.montant));
  f.set('line_items[0][price_data][product_data][name]', o.nom);
  f.set('line_items[0][price_data][product_data][description]', 'Secteur : ' + zone + ' · accès 30 jours' + (offre === 'pack' ? ' · 1 seul rapport, sur le terrain que vous choisirez dans la liste' : ''));
  f.set('custom_fields[0][key]', 'origine'); f.set('custom_fields[0][label][type]', 'custom'); f.set('custom_fields[0][label][custom]', 'Comment nous avez-vous connus ?'); f.set('custom_fields[0][type]', 'dropdown');
  [['google', 'Recherche Google'], ['reseaux', 'Réseaux sociaux'], ['email', 'E-mail reçu'], ['bouche', 'Bouche-à-oreille'], ['pro', 'Un professionnel'], ['autre', 'Autre']].forEach((x, i) => { f.set('custom_fields[0][dropdown][options][' + i + '][value]', x[0]); f.set('custom_fields[0][dropdown][options][' + i + '][label]', x[1]); });
  f.set('custom_fields[1][key]', 'precision'); f.set('custom_fields[1][label][type]', 'custom'); f.set('custom_fields[1][label][custom]', 'Précisez (facultatif)'); f.set('custom_fields[1][type]', 'text'); f.set('custom_fields[1][optional]', 'true');
  f.set('metadata[tu_achat]', ach.id); f.set('metadata[tu_offre]', 'terrains_' + offre); f.set('payment_intent_data[metadata][tu_achat]', ach.id);
  if (b.src && typeof b.src === 'object') { try { f.set('metadata[src]', JSON.stringify(b.src).slice(0, 480)); } catch (e) {} }
  f.set('success_url', TERRAINS_SITE + '?' + q + '&liste=1&paye={CHECKOUT_SESSION_ID}'); f.set('cancel_url', TERRAINS_SITE + '?' + q);
  const r = await fetch('https://api.stripe.com/v1/checkout/sessions', { method: 'POST', headers: { Authorization: `Bearer ${Deno.env.get('STRIPE_SECRET_KEY')}`, 'Content-Type': 'application/x-www-form-urlencoded' }, body: f.toString() });
  const cs = await r.json();
  if (!r.ok || !cs.url) { console.error('terrains checkout', r.status, JSON.stringify(cs && cs.error && cs.error.message || '').slice(0, 300)); return jres({ error: 'stripe' }, 502); }
  await admin.from('terrains_achats').update({ session_id: cs.id, nom: c.nom }).eq('id', ach.id);
  return jres({ url: cs.url });
}

'''
s = s[:a] + CODE + s[b:]
assert "terrains') === 'paiement'" in s
for f in ('async function upsertCompte', 'async function smtpSimple', 'function demoIllimite'):
    assert f in s, f
open(p, 'w', encoding='utf-8').write(s); print('patch terrains5 applique')
