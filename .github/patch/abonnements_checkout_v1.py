# create-checkout v21 : nouveaux abonnements professionnels (1, 5, 15, 30 rapports par mois et formule illimitée plafonnée à 100)
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("// TerrenUrbanisme · fonction « create-checkout » (v20)",
    "// TerrenUrbanisme · fonction « create-checkout » (v21)\n// v21 : abonnements pros 9,90 € (1 rapport, engagement 3 mois), 19,90 € (5), 39,90 € (15), 69,90 € (30), 99,90 € (illimité, 100 par mois) ; rapports non utilisés reportés jusqu'à 3 mois.")
rep("  ab30: { mode: 'subscription', interval: 'month', amount: 29700, credits: 30, mois: 30, name: 'Abonnement TerrenUrbanisme · 30 rapports par mois', pro: true }",
    "  ab1: { mode: 'subscription', interval: 'month', amount: 990, credits: 1, mois: 1, name: 'Abonnement TerrenUrbanisme · 1 rapport par mois', pro: true, engagement: 3 },\n"
    "  ab5: { mode: 'subscription', interval: 'month', amount: 1990, credits: 5, mois: 5, name: 'Abonnement TerrenUrbanisme · 5 rapports par mois', pro: true },\n"
    "  ab15: { mode: 'subscription', interval: 'month', amount: 3990, credits: 15, mois: 15, name: 'Abonnement TerrenUrbanisme · 15 rapports par mois', pro: true },\n"
    "  ab30: { mode: 'subscription', interval: 'month', amount: 6990, credits: 30, mois: 30, name: 'Abonnement TerrenUrbanisme · 30 rapports par mois', pro: true },\n"
    "  abil: { mode: 'subscription', interval: 'month', amount: 9990, credits: 100, mois: 100, name: 'Abonnement TerrenUrbanisme · illimité', pro: true, illimite: true }")
rep("`${offer.credits} rapports chaque mois · rapports non utilisés reportés sur le mois suivant · votre logo sur chaque rapport · sans engagement, résiliable à tout moment`",
    "(offer.illimite ? 'Rapports illimités, dans la limite de 100 par mois · votre logo sur chaque rapport · sans engagement, résiliable à tout moment' : `${offer.credits} rapport${offer.credits > 1 ? 's' : ''} chaque mois · rapports non utilisés reportés jusqu'à 3 mois · votre logo sur chaque rapport · ` + (offer.engagement ? `engagement de ${offer.engagement} mois, puis résiliable à tout moment` : 'sans engagement, résiliable à tout moment'))")
rep("offer.mode === 'subscription' ? 'Abonnement résiliable à tout moment depuis votre espace. Facture envoyée par e-mail à chaque échéance.'",
    "offer.mode === 'subscription' ? (offer.engagement ? `Engagement de ${offer.engagement} mois, puis résiliable à tout moment depuis votre espace. Facture envoyée par e-mail à chaque échéance.` : 'Abonnement résiliable à tout moment depuis votre espace. Facture envoyée par e-mail à chaque échéance.')")
open(p, 'w', encoding='utf-8').write(s); print('create-checkout v21 appliqué')
