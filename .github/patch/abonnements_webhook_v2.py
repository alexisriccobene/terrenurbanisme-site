# stripe-webhook : rapports non utilisés cumulables sur 12 mois (stock maximal = 12 mois de rapports)
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("Number(cpt && cpt.credits_abonnement) || 0), 2 * PLAN_CREDITS[formule]);",
    "Number(cpt && cpt.credits_abonnement) || 0), 11 * PLAN_CREDITS[formule]);")
rep("dans la limite de 3 mois de rapports en stock", "dans la limite de 12 mois de rapports en stock")
s = s.replace("reportés jusqu'à 3 mois", "cumulables sur 12 mois").replace("reportés jusqu\\'à 3 mois", "cumulables sur 12 mois")
open(p, 'w', encoding='utf-8').write(s); print('ok')
