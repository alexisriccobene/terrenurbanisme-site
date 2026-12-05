# Foncier entreprises v6 : correspondance des noms de zone (1AUb / AUb), formulation « zone d'activités économiques »
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("""    const g = s.gpu; const a = g && A.get(g.partition)?.get(g.lib);""",
    """    const g = s.gpu, M0 = g && A.get(g.partition);
    const a = M0 && (M0.get(g.lib) || M0.get(String(g.lib).replace(/^\\d+\\s*/, '')) || M0.get(String(g.lib).replace(/[-\\s]/g, '')) || [...M0.keys()].map((k) => k).filter((k) => k.toUpperCase() === String(g.lib).toUpperCase()).map((k) => M0.get(k))[0]);""")
rep("""  for (const s of K) { const g = s.gpu; if (!g || !g.partition || !g.lib || !/^(U|AUc)/i.test(g.type)) continue; if (!A.get(g.partition)?.has(g.lib)) {""",
    """  for (const s of K) { const g = s.gpu; if (!g || !g.partition || !g.lib || !/^(U|AUc)/i.test(g.type)) continue; const M1 = A.get(g.partition); if (!(M1 && (M1.has(g.lib) || M1.has(String(g.lib).replace(/^\\d+\\s*/, ''))))) {""")
rep("""    if (v.v === 'oui') return 'Autorisée : le règlement de la zone admet « ' + usageL.toLowerCase() + ' ».';""",
    """    if (v.v === 'oui') return /activit[ée]s? (?:[ée]conomiques?|industrielles?|artisanales?)|zone d.activit/i.test(t) && !actKw(usageL)?.test(t) ? 'Autorisée : la zone est réservée aux activités économiques, et le règlement n\\'exclut pas « ' + usageL.toLowerCase() + ' ».' : 'Autorisée : le règlement de la zone admet « ' + usageL.toLowerCase() + ' ».';""")
open(p, 'w', encoding='utf-8').write(s); print('foncier v6 appliqué')
