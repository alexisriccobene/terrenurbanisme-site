# Rapport raté : nouvel essai automatique au lieu d'un échec immédiat ; échec définitif = client prévenu,
# crédit restitué (paiement par crédit) ou rapport offert (paiement par carte), administrateur alerté.
import re, sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()

helper = r'''// Échec définitif d'un rapport (une seule fois par commande) : crédit restitué ou rapport offert, client et administrateur prévenus
async function echecRapport(r, raison) {
  if (!(await onceOnly('mails/echec_' + r.stripe_session_id))) return;
  const parCredit = !!(r.origine && String(r.origine).startsWith('credit_'));
  let paye = parCredit, uid = r.user_id || null, credite = false;
  try { const { data: dz } = await admin.from('dossiers').select('amount_total, user_id').eq('stripe_session_id', r.stripe_session_id).maybeSingle(); if (dz) { paye = paye || Number(dz.amount_total) > 0; uid = uid || dz.user_id || null; } } catch (e) {}
  try {
    if (paye && !uid && r.email) uid = await compteParEmail(r.email);
    if (paye && uid) { await crediter(uid, r.origine === 'credit_abonnement' ? 'abonnement' : 'achat', 1, parCredit ? 'Rapport non généré : crédit restitué' : 'Rapport non généré : rapport offert en compensation', 'refund_' + r.stripe_session_id); credite = true; }
  } catch (e) { console.error('echec credit', e); }
  const ref = [r.commune, r.section, r.numero].filter(Boolean).join(' ');
  if (r.email) {
    const p2 = !paye ? 'Notre équipe reprend votre demande et vous adresse le rapport dès qu\'il est prêt.'
      : parCredit ? (credite ? 'Le crédit utilisé vous a été restitué : il est de nouveau disponible dans votre espace.' : 'Le crédit utilisé va vous être restitué dans votre espace.')
      : (credite ? 'Un rapport vous a été crédité dans votre espace TerrenUrbanisme. Vous pouvez l\'utiliser quand vous le souhaitez, y compris pour cette même parcelle.' : 'Un rapport va vous être crédité dans votre espace TerrenUrbanisme.');
    const p3 = paye && !parCredit ? 'Notre équipe a été prévenue et vérifie votre dossier. Si vous préférez être remboursé, il vous suffit de répondre à ce message.' : 'Notre équipe a été prévenue et vérifie votre dossier. Pour toute question, il vous suffit de répondre à ce message.';
    try { await sendSimple(r.email, 'Votre rapport d\'urbanisme' + (ref ? ' ' + ref : '') + ' : information', 'Votre rapport n\'a pas pu être finalisé', ['Bonjour,', 'Malgré plusieurs tentatives automatiques, la génération de votre rapport d\'urbanisme' + (ref ? ' pour la parcelle ' + ref : '') + ' n\'a pas abouti.', p2, p3, 'Nous vous prions de nous excuser pour ce contretemps.'], ['Accéder à mon espace', SITE + '/espace.html']); } catch (e) { console.error('echec mail client', e); }
  }
  try { await sendSimple('contact@terrenurbanisme.com', 'Rapport non généré : ' + (r.order_ref || r.stripe_session_id), 'Un rapport n\'a pas pu être généré', [`Commande ${r.order_ref || r.stripe_session_id} (${ref || '?'}), client ${r.email || '?'}, origine ${r.origine || 'paiement par carte'}.`, 'Cause : ' + String(raison || '?').slice(0, 300), !paye ? 'Rapport gratuit : aucun crédit donné.' : credite ? (parCredit ? 'Le crédit du client a été restitué.' : 'Un rapport a été crédité sur le compte du client.') + ' Le client a été prévenu par e-mail.' : 'ATTENTION : aucun crédit n\'a pu être donné, à traiter à la main.']); } catch (e) {}
}

'''
a = "// ---------- Relance automatique des rapports bloqués ----------"
if s.count(a) != 1: sys.exit('ancre relance %d' % s.count(a))
s = s.replace(a, helper + a)

# Échec définitif dans la relance automatique : une seule fonction
lines = s.split('\n'); out = []; i = 0; done = 0
while i < len(lines):
    l = lines[i]
    if l.startswith("      if (r.origine && String(r.origine).startsWith('credit_')) { try { await crediter(r.user_id") and i + 1 < len(lines) and lines[i + 1].startswith("      try { await sendSimple('contact@terrenurbanisme.com', 'Rapport non généré : ' + r.order_ref"):
        out.append("      await echecRapport(r, 'rapport non généré après 4 essais (dont serveur de secours)');"); i += 2; done += 1; continue
    out.append(l); i += 1
if done != 1: sys.exit('ancre echec relance %d' % done)
s = '\n'.join(out)

# Échec pendant la génération : nouvel essai par la relance (4 essais au total) avant l'échec définitif
b = """    console.error('rapport', e);
    await admin.from('dossiers').update({ status: 'error', error: String(e && e.message || e).slice(0, 500), updated_at: new Date().toISOString() }).eq('stripe_session_id', sessionId);
    // Échec de génération : le crédit utilisé est restitué automatiquement
    if (origine && origine.startsWith('credit_')) { try { await crediter(m.user_id, origine === 'credit_abonnement' ? 'abonnement' : 'achat', 1, 'Rapport non généré : crédit restitué', 'refund_' + sessionId); } catch (e2) { console.error('refund', e2); } }"""
if s.count(b) != 1: sys.exit('ancre catch %d' % s.count(b))
s = s.replace(b, """    console.error('rapport', e);
    const msg = String(e && e.message || e).slice(0, 500);
    // Échec de génération : nouvel essai par la relance automatique (4 essais au total, dont le serveur de secours), puis échec définitif
    const { data: dz } = await admin.from('dossiers').select('relances').eq('stripe_session_id', sessionId).maybeSingle();
    if (dz && (dz.relances || 0) < 3) {
      await admin.from('dossiers').update({ status: 'pending', error: msg, updated_at: new Date(Date.now() - 200000).toISOString() }).eq('stripe_session_id', sessionId).neq('status', 'ready');
    } else {
      await admin.from('dossiers').update({ status: 'error', error: msg, updated_at: new Date().toISOString() }).eq('stripe_session_id', sessionId);
      if (dz) await echecRapport({ stripe_session_id: sessionId, user_id: m.user_id, email, origine, order_ref: orderRef, commune: m.commune, section: m.section, numero: m.numero }, msg);
    }""")
open(p, 'w', encoding='utf-8').write(s); print('rapport raté : ok')
