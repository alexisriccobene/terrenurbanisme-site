# Prospection : modèles mis à jour (abonnements) et priorités des cibles
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
CODE = open(__file__.replace('prospection3.py', 'prospection_code.js'), encoding='utf-8').read()
a = s.index('// Modèles des e-mails de prospection TerrenUrbanisme'); b = s.index('\nasync function villeCfg(slug) {')
s = s[:a] + CODE + s[b:]
assert s.count('globalThis.__dernierMail = msg;') == 1
open(p, 'w', encoding='utf-8').write(s); print('patch prospection 3 appliqué')
