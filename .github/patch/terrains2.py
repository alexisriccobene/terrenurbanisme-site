"""Trouver mon terrain : aperçu calculé en base (fonction terrains_apercu), sans limite de 1000 lignes."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = s.index("  let q = admin.from('terrains_dispo').select('insee, commune, surface, surface_libre, statut, zone, typezone, lat, lon')")
b = s.index("  return jres({ ok: true, couvert: true, total: (rows || []).length", a)
b = s.index('\n', b) + 1
NEW = r'''  const { data: ap, error: e2 } = await admin.rpc('terrains_apercu', { p_insee: sel.map((c: any) => c.insee), p_smin: smin || null, p_smax: smax || null, p_types: type === 'tous' ? ['libre', 'divisible'] : [type] });
  if (e2 || !ap) return jres({ error: 'indisponible' }, 503);
  const km: Record<string, number> = {}; for (const c of sel) km[c.insee] = Math.round(c.d);
  const communes = (ap.communes || []).map((c: any) => ({ ...c, km: km[c.insee] || 0 }));
  return jres({ ok: true, couvert: true, total: ap.total || 0, communes, points: ap.points || [], exemples: ap.exemples || [], centre: [c0.lat, c0.lon] });
'''
s = s[:a] + NEW + s[b:]
open(p, 'w', encoding='utf-8').write(s); print('patch terrains2 applique')
