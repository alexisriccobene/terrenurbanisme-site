# create-checkout : rapports non utilisés cumulables sur 12 mois
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = "rapports non utilisés reportés jusqu'à 3 mois"
if s.count(old) < 1: print('ANCRE 0'); sys.exit(1)
s = s.replace(old, "rapports non utilisés cumulables sur 12 mois")
open(p, 'w', encoding='utf-8').write(s); print('ok')
