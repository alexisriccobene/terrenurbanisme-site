# Recherche de terrains : une commune sans terrain recensé (aucun terrain libre, ou pas de plan d'urbanisme numérique)
# renvoyait « couvert: false » et bloquait aussi la recherche élargie aux communes voisines.
# Désormais : centre de la commune via geo.api.gouv.fr, communes voisines par terrains_autour, et statut renvoyé au site.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = """  const { data: cs, error: e1 } = await admin.rpc('terrains_voisines', { p_insee: insee, p_km: 25 });
  if (e1 || !cs) return jres({ error: 'indisponible' }, 503);
  const c0 = cs.find((c: any) => c.insee === insee);
  if (!c0) return jres({ ok: true, couvert: false });
"""
b = """  let { data: cs, error: e1 } = await admin.rpc('terrains_voisines', { p_insee: insee, p_km: 25 });
  if (e1 || !cs) return jres({ error: 'indisponible' }, 503);
  let c0: any = cs.find((c: any) => c.insee === insee), statut: any = null;
  if (!c0) {
    try { const { data: tp } = await admin.from('terrains_passes').select('statut').eq('insee', insee).maybeSingle(); statut = (tp && tp.statut) || 'inconnu'; } catch (_) { statut = 'inconnu'; }
    let ce: any = null; try { const rr = await fetch('https://geo.api.gouv.fr/communes/' + insee + '?fields=centre,nom'); if (rr.ok) ce = await rr.json(); } catch (_) {}
    const co = ce && ce.centre && ce.centre.coordinates;
    if (!co) return jres({ ok: true, couvert: false, statut });
    c0 = { insee, nom: ce.nom, lat: co[1], lon: co[0] };
    if (!rayon) return jres({ ok: true, couvert: true, total: 0, communes: [], points: [], exemples: [], centre: [c0.lat, c0.lon], statut });
    const r2 = await admin.rpc('terrains_autour', { p_lat: c0.lat, p_lon: c0.lon, p_km: 25 });
    if (r2.error || !r2.data) return jres({ error: 'indisponible' }, 503);
    cs = r2.data;
  }
"""
if s.count(a) != 1: sys.exit('ancre centre')
s = s.replace(a, b)
a2 = "  const sel = cs.map((c: any) => ({ ...c, d: dist(c) })).filter((c: any) => c.insee === insee || (rayon && c.d <= rayon)).sort((a: any, b: any) => a.d - b.d).slice(0, 40);\n"
if s.count(a2) != 1: sys.exit('ancre sel')
s = s.replace(a2, a2 + "  if (!sel.length) return jres({ ok: true, couvert: true, total: 0, communes: [], points: [], exemples: [], centre: [c0.lat, c0.lon], statut });\n")
a3 = "  return jres({ ok: true, couvert: true, total: ap.total || 0, communes, points: ap.points || [], exemples: ap.exemples || [], centre: [c0.lat, c0.lon] });\n}"
if s.count(a3) != 1: sys.exit('ancre retour')
s = s.replace(a3, "  return jres({ ok: true, couvert: true, total: ap.total || 0, communes, points: ap.points || [], exemples: ap.exemples || [], centre: [c0.lat, c0.lon], statut });\n}")
open(p, 'w', encoding='utf-8').write(s); print('recherche sans terrain : ok')
