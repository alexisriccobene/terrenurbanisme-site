import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = "analysis: { zone_trouvee: false, trop_lourd: true, raison: why, at: Date.now(), github: okd }"
if s.count(a) != 1: sys.exit('ancre 1 %d' % s.count(a))
s = s.replace(a, "analysis: { zone_trouvee: false, trop_lourd: true, raison: why, at: Date.now(), github: okd, url: docUrl, commune: commune || '', typeLabel: (zone && zone.typeLabel) || '' }")
b = "analysis: { ...cached.analysis, at: Date.now(), github: okd }"
if s.count(b) != 1: sys.exit('ancre 2 %d' % s.count(b))
s = s.replace(b, "analysis: { ...cached.analysis, at: Date.now(), github: okd, url: docUrl, commune: commune || '' }")
open(p, 'w', encoding='utf-8').write(s); print('url du règlement mémorisée : ok')
