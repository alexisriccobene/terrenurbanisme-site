# Prospection : e-mails agences et mandataires recentrés sur la version client (photos, description, avis de valeur, au nom du client) ; prix pros 6,90 €.
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def sub(pat, rep, n_ok=(1,)):
    global s
    n = len(re.findall(pat, s, flags=re.S))
    if n not in n_ok: print('ANCRE', n, pat[:60]); sys.exit(1)
    s = re.sub(pat, lambda m: rep, s, flags=re.S)

AGENCE = r"""    agence: c => ({
      objet: 'Un dossier à votre nom pour chaque vendeur : urbanisme, photos et avis de valeur',
      pre: 'Préparé en quelques minutes, adressé à votre client, envoyé en un clic.',
      eyebrow: 'Agences immobilières',
      titre: 'Le dossier qui fait la différence au rendez-vous vendeur',
      corps: P('Bonjour,') +
        P('Face à un vendeur, l\'agence qui arrive avec un dossier complet sur son bien remporte le mandat. Celle qui se trompe sur une zone du PLU ou une servitude peut voir la vente tomber chez le notaire.') +
        P('<strong>TerrenUrbanisme</strong> établit en quelques minutes le rapport d\'urbanisme complet de n\'importe quelle parcelle en France : zone et règlement du PLU lus dans le texte, risques, servitudes, loi Littoral et loi Montagne, réseaux et ventes réelles du secteur.') +
        `<p style="font-size:15px;font-weight:700;margin:0 0 10px">Nouveau : vous en faites le dossier de votre client.</p>` +
        li(['Adressé à votre client : son nom sur la couverture, avec votre logo et votre conseiller', 'Vos photos du bien et sa description, rédigée automatiquement à partir de la fiche, que vous ajustez', 'Votre avis de valeur : fourchette, prix recommandé, honoraires et prix net vendeur, à côté de notre analyse des ventes du secteur', 'Vous choisissez les rubriques montrées, vous l\'envoyez en un clic et vous êtes prévenu dès que votre client l\'ouvre : le bon moment pour l\'appeler']) +
        box('<strong>Le dossier d\'une grande enseigne, prêt en quelques minutes.</strong> Avec 100 crédits, le rapport revient à 6,90 € : bien moins qu\'un mandat perdu.') +
        `<p style="margin:0 0 8px">${btn(utm('https://terrenurbanisme.com/video-agences.html', 'agences'), 'Voir la vidéo (2 min)')}${btn('https://terrenurbanisme.com/exemple-rapport-agence.pdf', 'Voir un exemple de rapport', true)}</p>` +
        P('Prêt à l\'essayer sur l\'un de vos mandats ? <a href="' + utm('https://terrenurbanisme.com/tarifs.html', 'agences') + '" style="color:#A3462C;font-weight:700">Créez votre espace agence</a> en deux minutes, ou répondez simplement à ce message.'),
    }),
"""
MANDA = r"""    mandataire: c => ({
      objet: 'Agent indépendant : un dossier à votre nom pour chaque vendeur',
      pre: 'Urbanisme, photos et avis de valeur, adressés à votre client en quelques minutes.',
      eyebrow: 'Agents immobiliers indépendants',
      titre: 'Présentez-vous au vendeur avec le dossier d\'une grande enseigne',
      corps: P('Bonjour,') +
        P('En indépendant, pas de service juridique pour vérifier un PLU avant de rentrer un mandat, ni de service marketing pour préparer un beau dossier. Pourtant, c\'est sur ce dossier que le vendeur vous choisit, et c\'est votre responsabilité qui est engagée si un terrain annoncé constructible ne l\'est pas.') +
        P('<strong>TerrenUrbanisme</strong> établit en quelques minutes le rapport d\'urbanisme complet de la parcelle : zone et règlement du PLU, risques, servitudes, loi Littoral et loi Montagne, réseaux, ventes réelles du secteur.') +
        `<p style="font-size:15px;font-weight:700;margin:0 0 10px">Nouveau : vous en faites le dossier de votre client.</p>` +
        li(['Son nom sur la couverture, avec votre nom, votre photo et vos coordonnées', 'Vos photos du bien et sa description, rédigée automatiquement, que vous ajustez', 'Votre avis de valeur, vos honoraires et le prix net vendeur, à côté de notre analyse du marché', 'L\'envoi en un clic, avec une alerte dès que votre client ouvre le dossier']) +
        box('<strong>Quelques minutes au lieu d\'une demi-journée.</strong> Avec 100 crédits, le rapport revient à 6,90 € : un mandat sécurisé et un vendeur rassuré.') +
        `<p style="margin:0 0 8px">${btn(utm('https://terrenurbanisme.com/video-agences.html', 'mandataires'), 'Voir la vidéo (2 min)')}${btn('https://terrenurbanisme.com/exemple-rapport-agence.pdf', 'Voir un exemple de rapport', true)}</p>` +
        P('<a href="' + utm('https://terrenurbanisme.com/tarifs.html', 'mandataires') + '" style="color:#A3462C;font-weight:700">Créez votre espace</a> en deux minutes, ou répondez à ce message pour toute question.'),
    }),
"""
sub(r"    agence: c => \(\{.*?\n    \}\),\n(?=    mandataire: c => \(\{)", AGENCE)
sub(r"    mandataire: c => \(\{.*?\n    \}\),\n(?=    mairie: c => \(\{)", MANDA)
sub(r"Avec un pack de 50 crédits, le rapport revient à 5 €", "Avec 100 crédits, le rapport revient à 6,90 €", tuple(range(0, 8)))
sub(r"un rapport qui revient à 5 € avec un pack de 50 crédits", "un rapport qui revient à 6,90 € avec 100 crédits", tuple(range(0, 8)))
sub(r"qui revient à 5 € avec un pack de 50 crédits", "qui revient à 6,90 € avec 100 crédits", tuple(range(0, 8)))
left = len(re.findall(r"50 crédits|revient à 5 €", s))
open(p, 'w', encoding='utf-8').write(s); print('prospection v5 ; restes 5 € :', left)
