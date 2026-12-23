"""Trouver un terrain : les communes voisines viennent de terrains_voisines (rayon) au lieu de toute la vue terrains_communes, plafonnée à 1 000 lignes par l'API (25 000 communes)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = "admin.from('terrains_communes').select('insee, nom, lat, lon')"
n = s.count(a); assert n >= 1, ('ancre absente', n)
s = s.replace(a, "admin.rpc('terrains_voisines', { p_insee: insee, p_km: 25 })")
open(p, 'w', encoding='utf-8').write(s); print('patch terrains9 applique', n)
