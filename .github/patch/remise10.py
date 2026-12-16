"""Remise de bienvenue (fenêtre du site) : 10 % au lieu de 15 %."""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = s.index('function remiseMail('); b = s.index('async function remiseInfo(', a)
seg = s[a:b]
n = len(re.findall(r'15(&nbsp;| )%', seg)); assert n >= 3, n
seg = re.sub(r'15(&nbsp;| )%', r'10\1%', seg)
k = "const r: any = { email, ip, motif:"
assert seg.count(k) == 1
seg = seg.replace(k, "const r: any = { email, ip, taux: 10, motif:")
s = s[:a] + seg + s[b:]
assert '15 %' not in s[a:a+len(seg)] and '15&nbsp;%' not in s[a:a+len(seg)]
open(p, 'w', encoding='utf-8').write(s); print('remise 10 % : %d mentions corrigées' % n)
