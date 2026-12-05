# Foncier entreprises v7 : ventes aberrantes écartées (prix symboliques, lots atypiques)
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("""  const stat = (L: any[]) => {""", """  // Ventes symboliques ou atypiques écartées : moins de 5 000 €, ou prix au m² hors de 1/4 à 4 fois la médiane
  const trim = (L: any[]) => {
    const v = L.filter((x) => x.val >= 5000 && x.pm2 > 0 && isFinite(x.pm2)).map((x) => x.pm2).sort((a, b) => a - b);
    if (!v.length) return [];
    const md = v[Math.floor(v.length / 2)];
    return L.filter((x) => x.val >= 5000 && x.pm2 >= md / 4 && x.pm2 <= md * 4);
  };
  const terr0 = trim(terr), loc0 = trim(loc);
  terr.length = 0; terr.push(...terr0); loc.length = 0; loc.push(...loc0);
  const stat = (L: any[]) => {""")
open(p, 'w', encoding='utf-8').write(s); print('foncier v7 appliqué')
