# Ventes autour du terrain pour toute la France (lecture par carreaux, rapide) ; statistiques de la commune en secours
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = "isCorse(INS) ? safe(withTimeoutC(remoteJob('market', { center: centroid, insee: INS }), 45000), null) : safe(communeStats(INS), null)"
if s.count(a) != 1: sys.exit('ancre marche %d' % s.count(a))
s = s.replace(a, "safe(withTimeoutC(remoteJob('market', { center: centroid, insee: INS }), 45000), null).then(r => r || safe(communeStats(INS), null))")
open(p, 'w', encoding='utf-8').write(s); print('ventes autour du terrain, toute la France : ok')
