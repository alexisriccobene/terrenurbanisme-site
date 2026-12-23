"""Trouver mon terrain : selection de 10 terrains par achat (19,90 EUR) ou 10 terrains + 1 rapport (24,90 EUR) ; achats suivants = 10 nouveaux terrains."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('ancre', a[:100], s.count(a)); s = s.replace(a, b)
rep("""  liste: { montant: 1990, nom: 'Liste des terrains constructibles du secteur' },
  pack: { montant: 2490, nom: 'Liste des terrains constructibles + 1 rapport d\\'urbanisme (sur le terrain de votre choix)' } };""",
"""  liste: { montant: 1990, nom: 'Sélection de 10 terrains constructibles' },
  pack: { montant: 2490, nom: 'Sélection de 10 terrains constructibles + 1 rapport d\\'urbanisme (sur le terrain de votre choix)' } };
const TERRAINS_NB = 10;""")
# selection au paiement
rep("""  const a = maj[0];
  if (a.offre === 'pack' && !a.credit_donne && email) {""",
"""  const a = maj[0];
  try {
    const { data: deja } = await admin.from('terrains_achats').select('idus').ilike('email', email || '-').eq('statut', 'paye').neq('id', a.id);
    const exclure = Array.from(new Set((deja || []).flatMap((x: any) => x.idus || [])));
    const { data: sel } = await admin.rpc('terrains_selection', { p_insee: a.communes, p_smin: a.smin || null, p_smax: a.smax || null, p_types: a.type === 'tous' ? ['libre', 'divisible'] : [a.type], p_exclure: exclure, p_n: TERRAINS_NB });
    a.idus = sel || [];
    await admin.from('terrains_achats').update({ idus: a.idus }).eq('id', a.id);
  } catch (e) { console.error('terrains selection', String(e && e.message || e).slice(0, 200)); }
  if (a.offre === 'pack' && !a.credit_donne && email) {""")
rep("Votre liste des terrains constructibles (' + zone + ') est disponible pendant 30 jours :\\n'", "Vos ' + ((a.idus || []).length || TERRAINS_NB) + ' terrains constructibles (' + zone + ') sont disponibles pendant 30 jours :\\n'")
rep("Votre <b>liste des terrains constructibles</b> (' + ", "Vos <b>' + ((a.idus || []).length || TERRAINS_NB) + ' terrains constructibles</b> (' + ")
rep(") est disponible pendant 30 jours.</p>", ") sont disponibles pendant 30 jours.</p>")
rep(">Ouvrir ma liste</a>", ">Voir mes terrains</a>")
rep("'Votre liste de terrains constructibles · ' + zone", "'Vos terrains constructibles · ' + zone")
# liste : acheteurs -> leurs terrains
a0 = s.index("  if (!equipe) {\n    const now = new Date().toISOString(), lots: any[] = [];")
a1 = s.index("  return jres({ ok: true, couvert: true, liste: li || [], acces_jusqu: fin, pack, cle, partiel: ok.length < c.sel.length });")
a1 = s.index("\n", a1) + 1
s = s[:a0] + """  if (!equipe) {
    const now = new Date().toISOString(), lots: any[] = [];
    if (cle) { const { data } = await admin.from('terrains_achats').select('id, communes, expire_le, offre, idus').eq('cle', cle).eq('statut', 'paye').gt('expire_le', now); lots.push(...(data || [])); }
    if (user) { const { data } = await admin.from('terrains_achats').select('id, communes, expire_le, offre, idus').ilike('email', String(user.email)).eq('statut', 'paye').gt('expire_le', now); lots.push(...(data || [])); }
    const vus = new Set<string>(), idus = new Set<string>();
    for (const x of lots) {
      if (vus.has(x.id) || !(x.communes || []).includes(c.insee)) continue; vus.add(x.id);
      for (const i of x.idus || []) idus.add(i);
      if (!fin || x.expire_le > fin) fin = x.expire_le; if (x.offre === 'pack') pack = true;
    }
    if (!vus.size) return jres({ error: 'paiement' }, 402);
    const { data: li, error: e3 } = await admin.rpc('terrains_detail', { p_idus: Array.from(idus) });
    if (e3) return jres({ error: 'indisponible' }, 503);
    return jres({ ok: true, couvert: true, selection: true, liste: li || [], acces_jusqu: fin, pack, cle, achats: vus.size });
  }
  const { data: li, error: e2 } = await admin.rpc('terrains_liste', { p_insee: ok, p_smin: c.smin || null, p_smax: c.smax || null, p_types: c.type === 'tous' ? ['libre', 'divisible'] : [c.type] });
  if (e2) return jres({ error: 'indisponible' }, 503);
  return jres({ ok: true, couvert: true, liste: li || [], acces_jusqu: fin, pack, cle });
""" + s[a1:]
# surfaces obligatoires au paiement
rep("""  const c = await terrainsCritere(b);
  if (!c || !c.sel.length) return jres({ error: 'commune' }, 400);
  const cle = Array.from(""", """  const c = await terrainsCritere(b);
  if (!c || !c.sel.length) return jres({ error: 'commune' }, 400);
  if (!c.smin || !c.smax || c.smax <= c.smin) return jres({ error: 'surface' }, 400);
  const cle = Array.from(""")
rep("""'Secteur : ' + zone + ' · accès 30 jours' + (offre === 'pack' ? ' · 1 seul rapport, sur le terrain que vous choisirez dans la liste' : '')""",
"""'Secteur : ' + zone + ' · surface de ' + c.smin + ' à ' + c.smax + ' m² · accès 30 jours' + (offre === 'pack' ? ' · 1 seul rapport, sur le terrain que vous choisirez parmi les 10' : '')""")
open(p, 'w', encoding='utf-8').write(s); print('patch terrains6 applique')
