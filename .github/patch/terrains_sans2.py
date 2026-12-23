# Achat et liste des terrains : même correctif que l'aperçu pour une commune sans terrain recensé (recherche élargie aux voisines).
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = """  const { data: cs } = await admin.rpc('terrains_voisines', { p_insee: insee, p_km: 25 });
  const c0 = (cs || []).find((c: any) => c.insee === insee);
  if (!c0) return { insee, rayon, smin, smax, type, sel: [], nom: '' };
"""
b = """  let { data: cs } = await admin.rpc('terrains_voisines', { p_insee: insee, p_km: 25 });
  let c0: any = (cs || []).find((c: any) => c.insee === insee);
  if (!c0) {
    if (!rayon) return { insee, rayon, smin, smax, type, sel: [], nom: '' };
    let ce: any = null; try { const rr = await fetch('https://geo.api.gouv.fr/communes/' + insee + '?fields=centre,nom'); if (rr.ok) ce = await rr.json(); } catch (_) {}
    const co = ce && ce.centre && ce.centre.coordinates;
    if (!co) return { insee, rayon, smin, smax, type, sel: [], nom: '' };
    c0 = { insee, nom: ce.nom, lat: co[1], lon: co[0] };
    const r2 = await admin.rpc('terrains_autour', { p_lat: c0.lat, p_lon: c0.lon, p_km: 25 });
    cs = r2.data || [];
  }
"""
if s.count(a) != 1: sys.exit('ancre critere')
s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s); print('critere : ok')
