# Site : remplace les packs pros (10, 30, 100 rapports) par les abonnements mensuels pros
import re, glob, sys
LI = '<li><strong>Votre logo et vos coordonnées sur chaque rapport</strong></li><li>{a}</li><li>Back-office de l\'agence : collaborateurs, rapports par agent</li><li>Facture automatique à chaque échéance</li>'
def card(kind, titre, sub, prix, unit, a, feat=False, ghost=True):
    tag = '<span class="tag-top">LE PLUS CHOISI</span>' if feat else ''
    cls = 'plan feat' if feat else 'plan'
    btn = 'btn go' if not ghost else 'btn ghost go'
    return (f'<div class="{cls}" data-m="credits">{tag}<h3>{titre}</h3><p class="sub">{sub}</p><div class="amt">{prix} <small>/ mois</small></div>'
            f'<div class="unit">{unit}</div><ul class="pro-li">{LI.format(a=a)}</ul><button type="button" class="{btn}" data-kind="{kind}">S\'abonner →</button><p class="plan-err" role="alert"></p></div>')
REP = 'Rapports non utilisés reportés jusqu\'à 3 mois'
CARDS = '\n'.join([
    card('ab1', '1 rapport par mois', 'Pour un besoin ponctuel.', '9,90 €', '9,90 € le rapport', 'Engagement de 3 mois, puis résiliable à tout moment'),
    card('ab5', '5 rapports par mois', 'Pour un agent indépendant.', '19,90 €', '3,98 € le rapport', REP + ', sans engagement'),
    card('ab15', '15 rapports par mois', 'Pour une agence active.', '39,90 €', '2,66 € le rapport', REP + ', sans engagement', feat=True, ghost=False),
    card('ab30', '30 rapports par mois', 'Pour les équipes de plusieurs agents.', '69,90 €', '2,33 € le rapport', REP + ', sans engagement'),
    card('abil', 'Illimité', 'Pour les réseaux et gros volumes.', '99,90 €', 'Jusqu\'à 100 rapports par mois', 'Sans engagement, résiliable à tout moment'),
])
WRAP_OLD = '<div class="plans plans-pro">'
WRAP_NEW = '<div class="plans plans-pro" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr))">'
TXT = [
    ('<h2>Dès 6,90 € par bien en mandat</h2><p class="lede">Une seule vente sécurisée rembourse des centaines de rapports. Des crédits payés une fois, sans abonnement, partagés entre les collaborateurs de l\'agence.</p>',
     '<h2>Dès 2,33 € par bien en mandat</h2><p class="lede">Une seule vente sécurisée rembourse des années d\'abonnement. Des rapports chaque mois, partagés entre les collaborateurs de l\'agence, sans engagement dès 19,90 €.</p>'),
    ('<h2>Dès 6,90 € par projet étudié</h2><p class="lede">Un rapport coûte 7,97 € dès 30 crédits professionnels, 6,90 € dès 100 : il est rentabilisé dès la première heure de lecture du règlement évitée.</p>',
     '<h2>Dès 2,33 € par projet étudié</h2><p class="lede">Un rapport revient à 2,66 € avec 15 rapports par mois, 2,33 € avec 30 : il est rentabilisé dès la première heure de lecture du règlement évitée.</p>'),
    ('<h2>Dès 6,90 € par demande qualifiée</h2><p class="lede">Un seul déplacement évité rembourse des dizaines de rapports. Des crédits payés une fois, sans abonnement, partagés au sein du cabinet.</p>',
     '<h2>Dès 2,33 € par demande qualifiée</h2><p class="lede">Un seul déplacement évité rembourse des dizaines de rapports. Des rapports chaque mois, partagés au sein du cabinet, sans engagement dès 19,90 €.</p>'),
    ('<h2>Moins d\'un euro par dossier</h2><p class="lede">Revendu ou intégré à votre prestation, le rapport devient une source de marge. Des crédits payés une fois, sans abonnement ni engagement.</p>',
     '<h2>Dès 1 € par dossier</h2><p class="lede">Revendu ou intégré à votre prestation, le rapport devient une source de marge. Des rapports chaque mois, sans engagement dès 19,90 €.</p>'),
    ('<h2>Dès 6,90 € par dossier</h2><p class="lede">À l\'unité pour un dossier ponctuel, en crédits pour une étude active, partagés au sein de l\'étude.</p>',
     '<h2>Dès 2,33 € par dossier</h2><p class="lede">À l\'unité pour un dossier ponctuel, en abonnement pour une étude active, partagé au sein de l\'étude.</p>'),
    ('Professionnels : dès 6,90 € le rapport en crédits, sans abonnement ni engagement.</p>',
     'Professionnels : abonnement mensuel dès 9,90 €, soit dès 2,33 € le rapport.</p>'),
    ('Crédits : paiement unique, aucun prélèvement, aucun abonnement.',
     'Rapport à l\'unité : paiement unique. Abonnement pro : prélèvement mensuel, facture à chaque échéance.'),
    ('<strong>Plus de 100 rapports, un réseau d\'agences, un promoteur ?</strong>',
     '<strong>Plus de 100 rapports par mois, un réseau d\'agences, un promoteur ?</strong>'),
]
n = 0
for f in sorted(glob.glob('*.html')):
    s = open(f, encoding='utf-8').read(); o = s
    lines = s.split('\n')
    idx = [i for i, l in enumerate(lines) if re.search(r'data-kind="pro(10|30|100)"', l)]
    if idx:
        if len(idx) != 3 or idx[2] - idx[0] != 2: print('STRUCTURE', f, idx); sys.exit(1)
        lines[idx[0]:idx[2] + 1] = [CARDS]
        s = '\n'.join(lines)
        if s.count(WRAP_OLD) == 1: s = s.replace(WRAP_OLD, WRAP_NEW)
    for a, b in TXT: s = s.replace(a, b)
    if s != o: open(f, 'w', encoding='utf-8').write(s); n += 1; print('ok', f)
print(n, 'pages')
