# Foncier entreprises v5 : lecture du règlement plus fine (zones d'activités économiques, zones à liste fermée), zones 2AU fermées
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("""  if (au.some((t) => /non interdits ni (conditionn|soumis)/i.test(t))) return { v: 'oui', t: 'Les destinations qui ne sont ni interdites ni soumises à conditions sont autorisées.' };
  return null;""",
"""  // Zone dédiée aux activités économiques sans exclusion de l'activité demandée
  const ECO = /activit[ée]s? (?:[ée]conomiques?|industrielles?|artisanales?)|zone d.activit|parc d.activit|activit[ée]s? de production/i;
  const eco = au.find((t) => ECO.test(t) && !/administrations? publiques?/i.test(t));
  if (eco) return { v: 'oui', t: eco };
  // Zone à liste fermée : tout ce qui n'est pas expressément prévu est interdit
  const ferme = ic.find((t) => /(toutes|les) (les )?(occupations|constructions)[^.]{0,80}autres que[^.]{0,120}(sont )?interdit/i.test(t) || /^\\s*interdit[^:]*:\\s*(toutes )?(les )?constructions? (à usage )?autres? que/i.test(t));
  if (ferme) return { v: 'non', t: au[0] ? 'seules sont admises : ' + au[0] : ferme, ferme: true };
  if (au.some((t) => /non interdits ni (conditionn|soumis)/i.test(t))) return { v: 'oui', t: 'Les destinations qui ne sont ni interdites ni soumises à conditions sont autorisées.' };
  return null;""")
# Texte « interdite » pour une zone à liste fermée
rep("""    const kw0 = actKw(usageL), mm = kw0 ? t.match(""", """    if (v.ferme) return 'Interdite : le règlement n\\'admet dans cette zone que les constructions qu\\'il énumère (' + tc.replace(/^seules sont admises\\s*:\\s*/i, '').replace(/\\s*\\(art[^)]*\\)\\s*$/i, '') + '). Ce site ne convient pas, sauf évolution du PLU.';
    const kw0 = actKw(usageL), mm = kw0 ? t.match(""")
# Zones 2AU : fermées à l'urbanisation
rep("    if (/^\\d*\\s*AU/i.test(z)) return",
    "    if (/^2\\s*AU/i.test(z)) return 'Zone ' + z + zl + ' : zone à urbaniser fermée. Elle ne deviendra constructible qu\\'après une modification ou une révision du PLU, ce qui prend souvent plusieurs années. Une piste de long terme, à discuter avec la mairie.';\n    if (/^\\d*\\s*AU/i.test(z)) return")
rep("  // 4. Risques (Géorisques) des 20 premiers",
    "  for (const s of K) if (/^2\\s*AU/i.test(String(s.zone || ''))) s.score -= 50;\n  // 4. Risques (Géorisques) des 20 premiers")
open(p, 'w', encoding='utf-8').write(s); print('foncier v5 appliqué')
