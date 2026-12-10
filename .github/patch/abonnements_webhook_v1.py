# stripe-webhook : nouveaux abonnements pros (ab1, ab5, ab15, ab30, abil), report des rapports jusqu'à 3 mois, engagement de 3 mois sur ab1
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
# 1. Rapports par formule et libellés
rep("const PLAN_CREDITS = { essentiel: 15,", "const PLAN_CREDITS = { ab1: 1, ab5: 5, ab15: 15, ab30: 30, abil: 100, essentiel: 15,")
rep("ab500_an: '500 rapports par mois (annuel)' }", "ab500_an: '500 rapports par mois (annuel)', ab1: '1 rapport par mois', ab5: '5 rapports par mois', ab15: '15 rapports par mois', ab30: '30 rapports par mois', abil: 'Illimité (100 rapports par mois)' }")
# 2. Report des rapports non utilisés : stock maximal de 3 mois (formule illimitée : pas de report)
rep("    dotation += Math.min(Math.max(0, Number(cpt && cpt.credits_abonnement) || 0), PLAN_CREDITS[formule]);",
    "    dotation += Math.min(Math.max(0, Number(cpt && cpt.credits_abonnement) || 0), 2 * PLAN_CREDITS[formule]);")
rep("  // Rapports de la période ; formules mensuelles : les rapports non utilisés du mois précédent sont reportés une seule fois",
    "  // Rapports de la période ; formules mensuelles : les rapports non utilisés sont reportés, dans la limite de 3 mois de rapports en stock")
# 3. E-mail de bienvenue : engagement de 3 mois sur la formule à 9,90 €
rep("'L\\'abonnement est sans engagement : vous pouvez le résilier à tout moment depuis votre espace, bouton « Gérer mon abonnement ». Il reste alors actif jusqu\\'à la fin de la période payée. Votre facture vous est adressée séparément.'",
    "(formule === 'ab1' ? 'L\\'abonnement comporte un engagement de 3 mois. Au-delà, vous pouvez le résilier à tout moment depuis votre espace, bouton « Gérer mon abonnement » ; il reste alors actif jusqu\\'à la fin de la période payée. Votre facture vous est adressée séparément.' : 'L\\'abonnement est sans engagement : vous pouvez le résilier à tout moment depuis votre espace, bouton « Gérer mon abonnement ». Il reste alors actif jusqu\\'à la fin de la période payée. Votre facture vous est adressée séparément.')")
# 4. Engagement : une résiliation demandée avant 3 mois prend effet à la fin de l'engagement
rep("""  const { data: before } = await admin.from('comptes').select('resiliation_prevue').eq('user_id', userId).maybeSingle();
  await upsertCompte(userId, { statut_abonnement: sub.status, resiliation_prevue: !!sub.cancel_at_period_end, fin_periode: periodEnd(sub) });
  if (sub.cancel_at_period_end && !(before && before.resiliation_prevue)) {
    const fin = periodEnd(sub);""",
"""  // Engagement de 3 mois (formule à 9,90 €) : une résiliation demandée avant le terme prend effet à la fin de l'engagement
  if (sub.metadata && sub.metadata.kind === 'ab1' && sub.cancel_at_period_end && sub.start_date) {
    const d = new Date(sub.start_date * 1000); d.setUTCMonth(d.getUTCMonth() + 3);
    const finEng = Math.floor(d.getTime() / 1000), pe = sub.current_period_end || (sub.items && sub.items.data && sub.items.data[0] && sub.items.data[0].current_period_end) || 0;
    if (pe && pe < finEng - 3600) {
      const r = await fetch('https://api.stripe.com/v1/subscriptions/' + encodeURIComponent(sub.id), { method: 'POST', headers: { Authorization: `Bearer ${Deno.env.get('STRIPE_SECRET_KEY')}`, 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ cancel_at: String(finEng), proration_behavior: 'none' }) });
      if (r.ok) sub = await r.json(); else console.error('engagement', r.status, (await r.text()).slice(0, 300));
    }
  }
  const resil = !!sub.cancel_at_period_end || !!sub.cancel_at;
  const finR = sub.cancel_at ? new Date(sub.cancel_at * 1000).toISOString() : periodEnd(sub);
  const { data: before } = await admin.from('comptes').select('resiliation_prevue').eq('user_id', userId).maybeSingle();
  await upsertCompte(userId, { statut_abonnement: sub.status, resiliation_prevue: resil, fin_periode: finR });
  if (resil && !(before && before.resiliation_prevue)) {
    const fin = finR;""")
# 5. Proposition d'abonnement dans les devis : nouvelle grille
rep("const ab = n <= 10 ? [10, 129] : n <= 30 ? [30, 297] : null;", "const ab = n <= 5 ? [5, 19.9] : n <= 15 ? [15, 39.9] : n <= 30 ? [30, 69.9] : null;")
open(p, 'w', encoding='utf-8').write(s); print('stripe-webhook abonnements appliqué')
