"""Trouver un terrain : acces a vie, compte cree a chaque achat, espace de suivi « Mes terrains » (liste + suivi par terrain)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('ancre', a[:100], s.count(a)); s = s.replace(a, b)
rep("  const exp = new Date(Date.now() + 30 * 86400000).toISOString();", "  const exp = '2099-12-31T00:00:00.000Z';")
rep("const TERRAINS_SITE = 'https://terrenurbanisme.com/trouver-mon-terrain.html';",
    "const TERRAINS_SITE = 'https://terrenurbanisme.com/trouver-mon-terrain.html';\nconst TERRAINS_ESPACE = 'https://terrenurbanisme.com/mes-terrains.html';")
# compte cree pour chaque achat (liste ou pack)
rep("  if (a.offre === 'pack' && !a.credit_donne && email) {",
"""  if (!a.user_id && email) {
    try { const uid0 = await terrainsCompteEmail(email); if (uid0) { a.user_id = uid0; await admin.from('terrains_achats').update({ user_id: uid0 }).eq('id', a.id); } } catch (e) { console.error('terrains compte achat', String(e && e.message || e).slice(0, 160)); }
  }
  if (a.offre === 'pack' && !a.credit_donne && email) {""")
# e-mail : acces a vie + espace de suivi
rep("    const lien = terrainsLien(a), zone =", "    const lien = TERRAINS_ESPACE + '?cle=' + a.cle, zone =")
rep(" sont disponibles pendant 30 jours :\\n'", " vous attendent dans votre espace « Mes terrains », accessible à vie. Vous y suivez chaque terrain : visite, contact du propriétaire, courrier, offre, achat.\\n'")
rep(") sont disponibles pendant 30 jours.</p>", ") vous attendent dans votre espace <b>Mes terrains</b>, accessible à vie. Vous y suivez chaque terrain : visite, contact du propriétaire, courrier, offre, achat.</p>")
rep(">Voir mes terrains</a>", ">Ouvrir mon espace Mes terrains</a>")
rep("Ouvrez la liste, puis cliquez sur « Choisir ce terrain pour mon rapport » : connectez-vous avec cette adresse e-mail et le rapport est lancé.\\n\\n'",
    "Ouvrez votre espace, puis cliquez sur « Choisir ce terrain pour mon rapport ».\\n\\nPour retrouver votre espace depuis n\\'importe quel appareil : connectez-vous sur terrenurbanisme.com avec cette adresse e-mail (lien « Mot de passe oublié » pour choisir votre mot de passe la première fois).\\n\\n'")
rep("Ouvrez la liste, puis cliquez sur « Choisir ce terrain pour mon rapport » : connectez-vous avec cette adresse e-mail et le rapport est lancé.</p>' : '')",
    "Ouvrez votre espace, puis cliquez sur « Choisir ce terrain pour mon rapport ».</p>' : '') + '<p style=\"font-size:14px;color:#6B5A50\">Pour retrouver votre espace depuis n\\'importe quel appareil, connectez-vous sur terrenurbanisme.com avec cette adresse e-mail (lien « Mot de passe oublié » pour choisir votre mot de passe la première fois).</p>'")
# checkout : description
rep("' · surface de ' + c.smin + ' à ' + c.smax + ' m² · accès 30 jours'", "' · surface de ' + c.smin + ' à ' + c.smax + ' m² · accès à vie dans votre espace de suivi'")
# routes « mes » et « suivi » via l'appel liste
rep("""  const user = await terrainsUser(req);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  let cle =""", """  const user = await terrainsUser(req);
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  if (b.mode === 'mes' || b.mode === 'suivi') return await terrainsEspace(user, b);
  let cle =""")
CODE = r'''
async function terrainsLots(user: any, b: any) {
  const cles = (Array.isArray(b.cles) ? b.cles : []).map(String).filter((k: string) => /^[a-f0-9]{40}$/.test(k)).slice(0, 50);
  const champs = 'id, email, offre, insee, nom, rayon, smin, smax, type, paye_le, idus, cle';
  const lots: any[] = [];
  if (cles.length) { const { data } = await admin.from('terrains_achats').select(champs).in('cle', cles).eq('statut', 'paye'); lots.push(...(data || [])); }
  if (user && user.email) { const { data } = await admin.from('terrains_achats').select(champs).ilike('email', String(user.email)).eq('statut', 'paye'); lots.push(...(data || [])); }
  const vus = new Set<string>();
  return lots.filter((x: any) => !vus.has(x.id) && vus.add(x.id)).sort((x: any, y: any) => String(y.paye_le).localeCompare(String(x.paye_le)));
}
async function terrainsEspace(user: any, b: any) {
  const lots = await terrainsLots(user, b);
  if (!lots.length) return jres({ error: 'aucun' }, 404);
  const proprio: Record<string, string> = {};
  for (const x of lots) for (const i of x.idus || []) if (!proprio[i]) proprio[i] = String(x.email || '').toLowerCase();
  if (b.mode === 'suivi') {
    const idu = String(b.idu || '');
    const em = proprio[idu]; if (!em) return jres({ error: 'terrain' }, 403);
    const row: any = { email: em, idu, maj: new Date().toISOString() };
    for (const k of ['visite', 'contact', 'courrier', 'offre', 'achete']) if (typeof b[k] === 'boolean') row[k] = b[k];
    if (typeof b.note === 'string') row.note = b.note.slice(0, 2000);
    const { error } = await admin.from('terrains_suivi').upsert(row, { onConflict: 'email,idu' });
    if (error) return jres({ error: 'indisponible' }, 503);
    return jres({ ok: true });
  }
  const idus = Object.keys(proprio);
  const { data: li, error } = await admin.rpc('terrains_detail', { p_idus: idus });
  if (error) return jres({ error: 'indisponible' }, 503);
  const ems = Array.from(new Set(Object.values(proprio)));
  const { data: su } = await admin.from('terrains_suivi').select('email, idu, visite, contact, courrier, offre, achete, note, maj').in('email', ems).in('idu', idus);
  const suivi: Record<string, any> = {};
  for (const r of su || []) if (proprio[r.idu] === r.email) suivi[r.idu] = r;
  return jres({ ok: true, achats: lots.map((x: any) => ({ id: x.id, offre: x.offre, insee: x.insee, nom: x.nom, rayon: x.rayon, smin: x.smin, smax: x.smax, type: x.type, paye_le: x.paye_le, idus: x.idus || [], cle: x.cle })), terrains: li || [], suivi, email: user ? user.email : null });
}
'''
rep("async function terrainsCheckout(req: Request) {", CODE + "async function terrainsCheckout(req: Request) {")
open(p, 'w', encoding='utf-8').write(s); print('patch terrains7 applique')
