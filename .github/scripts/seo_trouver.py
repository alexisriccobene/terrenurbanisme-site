# Référencement « Trouver un terrain » (18/12/2026) : 5 guides + 1 page pro, bouton de menu sur tout le site,
# liens internes depuis les guides existants, plan du site.
import re, json, html, os, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DATE = '2026-12-18'
TPL = open('guides/acheter-terrain.html', encoding='utf-8').read()
OUTIL = '/trouver-mon-terrain.html'
T0 = 'Acheter un terrain : les 10 vérifications avant de signer'
D0 = "Avant une promesse de vente, dix points à contrôler pour éviter d'acheter un terrain sur lequel votre projet ne pourra pas se faire."

def faq_ld(qas):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'<[^>]+>', '', a)}} for q, a in qas]}, ensure_ascii=False) + '</script>'

ASIDE = '''<aside class="aside"><h3>Trouvez votre terrain constructible</h3><p>Une commune, un rayon, une surface : nous listons les terrains à bâtir du secteur, nus ou divisibles, avec leur référence cadastrale.</p><a class="btn" href="%s">Trouver un terrain</a><ul><li><a href="/guides/trouver-terrain-constructible.html">Comment trouver un terrain constructible</a></li><li><a href="/guides/trouver-proprietaire-terrain.html">Trouver le propriétaire d'un terrain</a></li><li><a href="/guides/terrain-hors-annonces.html">Trouver un terrain hors annonces</a></li><li><a href="/guides/lettre-proprietaire-terrain.html">Lettre au propriétaire d'un terrain : modèle</a></li><li><a href="/guides/terrain-divisible.html">Repérer un terrain divisible</a></li><li><a href="/prospection-fonciere.html">Prospection foncière pour les professionnels</a></li><li><a href="/guides/terrain-constructible.html">Comment savoir si un terrain est constructible</a></li><li><a href="/guides/prix-terrain.html">Estimer le prix d'un terrain</a></li></ul></aside>''' % OUTIL

def page(path, title, h1, desc, lede, body, qas, crumb_label=None, guide=True):
    s = TPL
    s = s.replace(T0 + ' | TerrenUrbanisme', title)
    s = s.replace(T0, h1)
    for d in (D0, D0.replace("'", '&#x27;')):
        s = s.replace(d, desc if d == D0 else desc.replace("'", '&#x27;'))
    s = s.replace('https://terrenurbanisme.com/guides/acheter-terrain.html', 'https://terrenurbanisme.com/' + path)
    s = s.replace('"datePublished": "2026-11-02", "dateModified": "2026-11-02"', '"datePublished": "%s", "dateModified": "%s"' % (DATE, DATE))
    if not guide:
        s = s.replace('<a href="/guides/">Guides</a> › ', '')
        s = s.replace('{"@type": "ListItem", "position": 2, "name": "Guides", "item": "https://terrenurbanisme.com/guides/"}, {"@type": "ListItem", "position": 3,', '{"@type": "ListItem", "position": 2,')
        s = s.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
    # image : visuel aérien des terrains
    s = re.sub(r'<figure class="bh-img gimg">.*?</figure>', '<figure class="bh-img gimg"><img src="/assets/img/tt-hero.jpg" width="1600" height="889" alt="%s" fetchpriority="high"><figcaption>Terrains constructibles repérés sur photographie aérienne · © IGN</figcaption></figure>' % html.escape(h1, quote=True), s, flags=re.S)
    s = s.replace('/assets/blog/g-acheter-terrain.jpg', 'https://terrenurbanisme.com/assets/img/tt-hero.jpg') if '/assets/blog/g-acheter-terrain.jpg' in s else s
    lede0 = re.search(r'<p class="lede">.*?</p>', s).group(0)
    s = s.replace(lede0, '<p class="lede">' + lede + '</p>', 1)
    a = s.index('<div class="wrap article"><div class="prose">') + len('<div class="wrap article"><div class="prose">')
    b = s.index('</div><aside class="aside">')
    faq = '<h2>Questions fréquentes</h2>\n' + '\n'.join('<h3>%s</h3>\n<p>%s</p>' % (html.escape(q), r) for q, r in qas)
    s = s[:a] + body + faq + s[b:]
    s = re.sub(r'<aside class="aside">.*?</aside>', ASIDE, s, count=1, flags=re.S)
    s = s.replace('</head>', faq_ld(qas) + '\n</head>', 1)
    open(path, 'w', encoding='utf-8').write(s)
    return path

CTA = '<div class="box"><strong>Gagnez des semaines de recherche.</strong> Indiquez une commune, un rayon et la surface voulue : <a href="%s">TerrenUrbanisme liste les terrains constructibles du secteur</a>, nus ou bâtis divisibles, avec leur référence cadastrale, leur position exacte, la valeur estimée et le propriétaire lorsqu\'il s\'agit d\'une société.</div>' % OUTIL

P = []
# 1
P.append(page('guides/trouver-terrain-constructible.html',
 'Comment trouver un terrain constructible : 7 méthodes efficaces | TerrenUrbanisme',
 'Comment trouver un terrain constructible : 7 méthodes efficaces',
 "Trouver un terrain constructible sans y passer des mois : annonces, mairie, cadastre, PLU, notaires, terrains divisibles et recherche par commune. Les méthodes qui marchent, et comment les combiner.",
 "Les meilleurs terrains à bâtir partent souvent avant d'être publiés. Voici les sept méthodes pour les trouver, de la plus courante à la plus efficace.",
 '''<p>Chercher un terrain constructible demande souvent des semaines d'annonces, de repérages sur place et de démarches en mairie. Le problème est simple : la plupart des terrains à bâtir ne sont jamais mis en vente sur les sites d'annonces, et ceux qui le sont partent vite. Les méthodes ci-dessous permettent de sortir de cette impasse.</p>
<h2>1. Les sites d'annonces et les agences</h2>
<p>C'est le point de départ, mais pas le meilleur. Les terrains publiés sont visibles de tous, la concurrence est forte et les prix sont souvent au plus haut. Créez des alertes sur plusieurs sites et contactez les agences du secteur : elles connaissent parfois des terrains avant leur publication.</p>
<h2>2. Le plan local d'urbanisme de la commune</h2>
<p>Le PLU indique où l'on peut construire : les zones <strong>U</strong> (urbaines) et <strong>AU</strong> (à urbaniser) sont constructibles, les zones A et N le sont rarement. Consulter le zonage permet de cibler les secteurs où chercher. <a href="/guides/zones-plu.html">Comprendre les zones du PLU</a>.</p>
<h2>3. Le cadastre, parcelle par parcelle</h2>
<p>En croisant le cadastre et le zonage, on repère les parcelles non bâties situées en zone constructible : ce sont les terrains à bâtir potentiels, qu'ils soient à vendre ou non. Fait à la main, ce travail prend des jours pour une seule commune.</p>
<h2>4. Les terrains bâtis divisibles</h2>
<p>Une grande parcelle qui porte déjà une maison peut souvent être divisée pour détacher un lot à bâtir. Ces terrains ne sont presque jamais annoncés et offrent les meilleures opportunités. <a href="/guides/terrain-divisible.html">Repérer un terrain divisible</a>.</p>
<h2>5. Le contact direct avec les propriétaires</h2>
<p>Une fois la parcelle repérée, il reste à joindre son propriétaire : par un courrier, par la mairie, ou en demandant un relevé de propriété. <a href="/guides/trouver-proprietaire-terrain.html">Trouver le propriétaire d'un terrain</a> et <a href="/guides/lettre-proprietaire-terrain.html">le modèle de lettre à lui envoyer</a>.</p>
<h2>6. Les notaires, géomètres et constructeurs</h2>
<p>Les notaires règlent des successions, les géomètres réalisent les divisions, les constructeurs cherchent du foncier pour leurs clients : tous connaissent des terrains avant qu'ils ne soient vendus.</p>
<h2>7. La recherche par commune et par rayon</h2>
<p>C'est la méthode la plus rapide : choisir une commune, un rayon et une surface, et obtenir directement la liste des terrains constructibles du secteur, avec leur référence cadastrale et leur position sur la carte.</p>
''' + CTA + '''
<h2>Avant d'acheter : vérifier</h2>
<p>Un terrain en zone constructible n'est pas forcément constructible pour votre projet : servitudes, risques, loi Littoral, réseaux. Faites vérifier la parcelle avant toute offre. <a href="/guides/terrain-constructible.html">Comment savoir si un terrain est constructible</a>.</p>
''',
 [("Comment trouver un terrain constructible rapidement ?", "Ciblez les zones U et AU du plan local d'urbanisme, puis repérez les parcelles non bâties ou divisibles. Une recherche par commune et par rayon sur TerrenUrbanisme donne directement la liste des terrains constructibles du secteur."),
  ("Comment trouver un terrain à bâtir qui n'est pas en vente ?", "En croisant le cadastre et le zonage du PLU pour repérer les parcelles constructibles, puis en contactant leurs propriétaires par courrier ou après une demande de relevé de propriété."),
  ("Où trouver un terrain constructible pas cher ?", "Les terrains non annoncés et les lots issus d'une division sont souvent moins chers que les terrains vendus en lotissement ou par agence. Comparez toujours avec les ventes réelles du secteur."),
  ("Un terrain en zone U est-il forcément constructible ?", "Non. La zone U autorise en principe la construction, mais des servitudes, des risques, la loi Littoral ou l'absence de réseaux peuvent l'empêcher. Il faut vérifier chaque parcelle.")]))
# 2
P.append(page('guides/trouver-proprietaire-terrain.html',
 "Trouver le propriétaire d'un terrain : les démarches légales | TerrenUrbanisme",
 "Trouver le propriétaire d'un terrain : les démarches légales",
 "Comment connaître le propriétaire d'un terrain ou d'une parcelle : relevé de propriété, mairie, centre des impôts fonciers, sociétés propriétaires. Les démarches légales et leurs limites.",
 "Vous avez repéré un terrain et vous voulez l'acheter : voici comment identifier son propriétaire, légalement, et le contacter.",
 '''<p>Le nom du propriétaire d'une parcelle figure dans la matrice cadastrale. Toute personne peut en obtenir un extrait, appelé relevé de propriété, sur le fondement de l'article L. 107 A du livre des procédures fiscales. Cette communication reste ponctuelle, pour protéger la vie privée.</p>
<h2>1. Repérer la référence cadastrale</h2>
<p>Toute demande commence par la référence de la parcelle : la commune, la section (une ou deux lettres) et le numéro. Elle se lit sur le plan cadastral, ou directement dans <a href="''' + OUTIL + '''">la liste des terrains de TerrenUrbanisme</a>.</p>
<h2>2. Demander un relevé de propriété</h2>
<p>La demande se fait auprès du centre des impôts fonciers dont dépend la commune, ou de la mairie, par écrit ou avec le formulaire n° 6815-EM-SD (Cerfa n° 11565). Le relevé remis à un tiers indique l'identité et l'adresse du propriétaire, sans certaines informations personnelles.</p>
<p>Les demandes sont limitées : cinq par semaine et dix par mois au plus, une commune et un propriétaire par demande. Des services en ligne, comme France Cadastre, se chargent de cette démarche pour vous.</p>
<h2>3. Lorsque le propriétaire est une société</h2>
<p>Les parcelles détenues par des sociétés (SCI, promoteurs, entreprises) sont publiées par l'administration fiscale. Le nom de la société et son SIREN permettent ensuite de trouver l'adresse du siège et le dirigeant dans les registres publics. Dans la liste TerrenUrbanisme, ces informations s'affichent directement.</p>
<h2>4. Les autres pistes</h2>
<ul><li><strong>La mairie</strong> connaît souvent les propriétaires et peut transmettre un courrier.</li><li><strong>Les voisins</strong> savent fréquemment à qui appartient un terrain.</li><li><strong>Le notaire</strong> peut faire une recherche auprès du service de publicité foncière dans le cadre d'un projet.</li></ul>
<h2>Ce qui est interdit</h2>
<p>Les listes électorales ne peuvent pas être utilisées à des fins commerciales, et la communication des relevés de propriété reste ponctuelle. Contacter un propriétaire pour lui proposer d'acheter son terrain est légitime ; constituer des fichiers de particuliers ne l'est pas.</p>
''' + CTA,
 [("Comment savoir à qui appartient un terrain ?", "En demandant un relevé de propriété au centre des impôts fonciers ou à la mairie, à partir de la référence cadastrale de la parcelle. Si le propriétaire est une société, son nom est publié par l'administration fiscale."),
  ("Le relevé de propriété est-il payant ?", "La demande auprès de l'administration ne coûte rien. Les services en ligne qui font la démarche pour vous peuvent facturer leur intervention."),
  ("Combien de demandes peut-on faire ?", "Cinq par semaine et dix par mois au plus auprès d'un même service, une commune et un propriétaire par demande."),
  ("Peut-on trouver le propriétaire avec le cadastre en ligne ?", "Le cadastre en ligne donne la référence et la surface des parcelles, mais pas le nom des propriétaires particuliers. Il faut passer par une demande de relevé de propriété.")]))
# 3
P.append(page('guides/terrain-hors-annonces.html',
 'Trouver un terrain à bâtir hors annonces (off-market) | TerrenUrbanisme',
 'Trouver un terrain à bâtir hors annonces',
 "Les meilleurs terrains ne sont jamais publiés. Comment repérer les terrains à bâtir hors marché, contacter leurs propriétaires et acheter avant la concurrence.",
 "Une grande partie des terrains à bâtir se vendent sans jamais passer par une annonce. Voici comment les trouver avant tout le monde.",
 '''<p>Successions, propriétaires âgés, terrains hérités en indivision, grandes parcelles jamais divisées : beaucoup de terrains constructibles dorment sans être à vendre. Leurs propriétaires n'ont simplement jamais été sollicités.</p>
<h2>Pourquoi chercher hors annonces</h2>
<ul><li><strong>Moins de concurrence</strong> : vous êtes souvent le seul acheteur.</li><li><strong>Un prix négocié</strong> en direct, sans surenchère.</li><li><strong>Plus de choix</strong> : vous ciblez exactement la commune et la surface que vous voulez.</li></ul>
<h2>La méthode en quatre étapes</h2>
<ol><li><strong>Repérer</strong> les parcelles non bâties ou divisibles situées en zone constructible.</li><li><strong>Vérifier</strong> les contraintes : risques, servitudes, pente, loi Littoral.</li><li><strong>Identifier</strong> le propriétaire. <a href="/guides/trouver-proprietaire-terrain.html">Les démarches légales</a>.</li><li><strong>Écrire</strong> au propriétaire avec une proposition claire. <a href="/guides/lettre-proprietaire-terrain.html">Le modèle de lettre</a>.</li></ol>
''' + CTA + '''
<h2>Les bons réflexes</h2>
<p>Restez courtois et concret, montrez que vous connaissez le terrain et les règles qui s'y appliquent, et laissez le temps au propriétaire de réfléchir. Une réponse peut arriver des mois plus tard.</p>
''',
 [("Qu'est-ce qu'un terrain off-market ?", "Un terrain qui se vend sans annonce publique, directement entre le propriétaire et l'acheteur, ou par l'intermédiaire d'un professionnel."),
  ("Comment convaincre un propriétaire de vendre son terrain ?", "Avec une proposition claire et sérieuse : votre projet, votre capacité de financement, un prix argumenté par les ventes du secteur, et le respect de son rythme."),
  ("Est-il légal de contacter un propriétaire qui ne vend pas ?", "Oui, proposer d'acheter un bien est légal. Il faut seulement obtenir ses coordonnées par des voies légales et ne pas le harceler.")]))
# 4
P.append(page('guides/lettre-proprietaire-terrain.html',
 "Lettre au propriétaire d'un terrain pour l'acheter : modèle | TerrenUrbanisme",
 "Lettre au propriétaire d'un terrain pour l'acheter : modèle",
 "Modèle de lettre pour proposer d'acheter un terrain à son propriétaire : structure, ton, informations à donner, erreurs à éviter. À adapter et envoyer.",
 "Vous avez repéré un terrain et identifié son propriétaire : voici comment lui écrire pour lui proposer de l'acheter.",
 '''<p>La lettre est souvent le premier contact avec le propriétaire. Elle doit être courte, sincère et précise : il doit comprendre en une minute qui vous êtes, quel terrain vous intéresse et pourquoi.</p>
<h2>Ce que la lettre doit contenir</h2>
<ul><li>La <strong>référence du terrain</strong> : commune, section et numéro de parcelle.</li><li><strong>Votre projet</strong> : construire votre résidence principale, un projet familial, une opération.</li><li><strong>Votre sérieux</strong> : financement prévu, délais, accompagnement par un notaire.</li><li><strong>Vos coordonnées</strong> : téléphone et e-mail.</li></ul>
<h2>Modèle de lettre</h2>
<div class="box"><p>Madame, Monsieur,</p><p>Je me permets de vous écrire au sujet de votre terrain situé à [commune], cadastré section [section], numéro [numéro].</p><p>Je recherche un terrain pour y construire [la maison de ma famille / mon projet], et votre parcelle correspond exactement à ce que je cherche. Si vous envisagiez de la vendre, aujourd'hui ou plus tard, je serais heureux d'en discuter avec vous, sans engagement de votre part.</p><p>Mon financement est prévu et la vente se ferait chez le notaire de votre choix.</p><p>Vous pouvez me joindre au [téléphone] ou par e-mail à [adresse].</p><p>Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.</p><p>[Prénom Nom]</p></div>
<h2>Les erreurs à éviter</h2>
<ul><li>Annoncer un prix trop bas dès le premier courrier.</li><li>Envoyer une lettre impersonnelle, sans référence du terrain.</li><li>Relancer trop souvent : une relance au bout de quelques semaines suffit.</li></ul>
''' + CTA,
 [("Faut-il indiquer un prix dans la lettre ?", "Pas forcément. Mieux vaut ouvrir la discussion et proposer un prix argumenté ensuite, en vous appuyant sur les ventes réelles du secteur."),
  ("Comment obtenir l'adresse du propriétaire ?", "Par une demande de relevé de propriété auprès du centre des impôts fonciers ou de la mairie. Pour une société, l'adresse du siège figure dans les registres publics."),
  ("Lettre simple ou recommandée ?", "Une lettre simple suffit : le recommandé peut paraître agressif pour une première prise de contact.")]))
# 5
P.append(page('guides/terrain-divisible.html',
 'Terrain divisible : comment repérer un lot à bâtir | TerrenUrbanisme',
 'Terrain divisible : comment repérer un lot à bâtir',
 "Repérer une grande parcelle bâtie dont on peut détacher un lot à bâtir : surface libre, règles du PLU, accès, réseaux. La méthode et les vérifications avant de proposer un achat.",
 "Une grande parcelle déjà bâtie cache souvent un terrain à bâtir. Voici comment le repérer et vérifier que la division est possible.",
 '''<p>Les terrains bâtis divisibles sont l'un des gisements de foncier les plus intéressants : le propriétaire garde sa maison et vend une partie de son jardin. Ces lots sont rarement annoncés.</p>
<h2>Les signes d'un terrain divisible</h2>
<ul><li>Une parcelle grande au regard du quartier, souvent plus de 2 000 m².</li><li>Une surface libre importante, loin de la maison existante.</li><li>Un accès possible depuis la voie publique.</li><li>Une zone constructible du PLU.</li></ul>
<h2>Les vérifications indispensables</h2>
<ul><li>Les règles du PLU : surface minimale, emprise au sol, reculs, accès.</li><li>Les réseaux : eau, électricité, assainissement.</li><li>La procédure : déclaration préalable ou permis d'aménager. <a href="/guides/diviser-terrain.html">Diviser un terrain</a>.</li><li>Le bornage par un géomètre-expert.</li></ul>
''' + CTA.replace('nus ou bâtis divisibles', 'dont les terrains bâtis divisibles avec leur surface libre'),
 [("Quelle surface faut-il pour diviser un terrain ?", "Aucune surface minimale nationale n'existe, mais le PLU fixe des règles d'emprise, de recul et d'accès qui rendent souvent nécessaire une grande parcelle."),
  ("Faut-il une autorisation pour diviser ?", "Oui : une déclaration préalable dans la plupart des cas, un permis d'aménager si la division crée des voies ou espaces communs ou si le secteur est protégé."),
  ("Comment trouver des terrains divisibles ?", "En repérant les grandes parcelles bâties en zone constructible dont la surface libre est importante. La recherche TerrenUrbanisme les identifie automatiquement.")]))
# 6 page pro
P.append(page('prospection-fonciere.html',
 'Prospection foncière : trouvez du foncier constructible en quelques minutes | TerrenUrbanisme',
 'Prospection foncière : le foncier constructible, commune par commune',
 "Outil de prospection foncière pour agents immobiliers, promoteurs, marchands de biens et constructeurs : terrains nus et divisibles en zone constructible, propriétaires sociétés, valeur estimée, contraintes.",
 "Agents immobiliers, promoteurs, marchands de biens, constructeurs : repérez le foncier constructible de votre secteur avant la concurrence.",
 '''<p>La prospection foncière classique consiste à croiser le cadastre, le PLU et le terrain, commune par commune. C'est long, et le foncier repéré l'est souvent aussi par vos concurrents. TerrenUrbanisme fait ce travail pour vous.</p>
<h2>Ce que vous obtenez</h2>
<ul><li><strong>Les terrains nus et bâtis divisibles</strong> situés en zone constructible, avec leur surface et leur surface libre.</li><li><strong>La référence cadastrale et la position exacte</strong>, sur photo satellite avec les limites cadastrales.</li><li><strong>Le propriétaire</strong> lorsqu'il s'agit d'une société, avec le siège et le dirigeant.</li><li><strong>La valeur estimée</strong> d'après les ventes réelles de terrains à bâtir.</li><li><strong>Un feu vert, orange ou rouge</strong> : bande littorale, risques, pente.</li><li><strong>Un export PDF et Excel</strong> pour votre suivi.</li></ul>
<h2>Pour qui</h2>
<ul><li><strong>Agents immobiliers</strong> : obtenir des mandats exclusifs sur des terrains non annoncés.</li><li><strong>Promoteurs et lotisseurs</strong> : identifier les grandes emprises et les terrains divisibles.</li><li><strong>Marchands de biens</strong> : repérer les divisions parcellaires rentables.</li><li><strong>Constructeurs</strong> : proposer un terrain à vos clients qui n'en ont pas.</li></ul>
''' + CTA + '''
<p>Chaque terrain peut ensuite être vérifié en détail avec <a href="/#recherche">le rapport d'urbanisme TerrenUrbanisme</a>. Vous êtes un professionnel ? <a href="/contact.html">Contactez-nous</a> pour un volume de recherches adapté.</p>
''',
 [("Qu'est-ce que la prospection foncière ?", "C'est la recherche de terrains constructibles, souvent non mis en vente, pour un projet de construction, de lotissement ou de promotion, suivie du contact avec leurs propriétaires."),
  ("Quelles données utilise TerrenUrbanisme ?", "Le cadastre, les plans locaux d'urbanisme publiés sur le Géoportail de l'Urbanisme, les bâtiments de l'IGN, les ventes de terrains enregistrées par l'administration fiscale et le fichier des propriétaires personnes morales."),
  ("Peut-on obtenir le nom des propriétaires particuliers ?", "Non : leur identité est protégée. Le nom des sociétés propriétaires est affiché ; pour un particulier, un lien direct permet de faire la demande sur France Cadastre.")], guide=False))
print('pages', P)

# ---------- Bouton « Trouver un terrain » dans le menu de tout le site ----------
VER = '<a class="btn" href="/#recherche">Vérifier un terrain</a></nav>'
NEW = '<a class="btn btn-find" href="/trouver-mon-terrain.html">Trouver un terrain</a><a class="btn" href="/#recherche">Vérifier un terrain</a></nav>'
n = 0
for f in glob.glob('**/*.html', recursive=True):
    s = open(f, encoding='utf-8').read()
    if VER in s and 'btn-find' not in s:
        s = s.replace(VER, NEW); open(f, 'w', encoding='utf-8').write(s); n += 1
print('menus', n)

# ---------- Liens depuis les guides existants ----------
LIEN = '<p class="tool-warn"><strong>Vous cherchez un terrain ?</strong> <a href="/trouver-mon-terrain.html">Trouvez les terrains constructibles d\'une commune</a> · <a href="/guides/trouver-terrain-constructible.html">7 méthodes pour trouver un terrain</a>.</p>'
for f in ['guides/acheter-terrain.html', 'guides/terrain-constructible.html', 'guides/diviser-terrain.html', 'guides/prix-terrain.html', 'guides/acheter-terrain-corse.html', 'guides/prix-terrain-corse.html', 'guides/diviser-terrain-corse.html']:
    if not os.path.exists(f): continue
    s = open(f, encoding='utf-8').read()
    if 'Vous cherchez un terrain ?' in s: continue
    k = s.index('<div class="wrap article"><div class="prose">') + len('<div class="wrap article"><div class="prose">')
    s = s[:k] + LIEN + s[k:]; open(f, 'w', encoding='utf-8').write(s)

# ---------- Plan du site ----------
sm = open('sitemap.xml', encoding='utf-8').read()
add = ''.join('<url><loc>https://terrenurbanisme.com/%s</loc><lastmod>%s</lastmod></url>\n' % (p, DATE) for p in P if 'https://terrenurbanisme.com/' + p + '<' not in sm)
sm = sm.replace('</urlset>', add + '</urlset>'); open('sitemap.xml', 'w', encoding='utf-8').write(sm)
if os.path.exists('sitemap-prioritaire.xml'):
    sp = open('sitemap-prioritaire.xml', encoding='utf-8').read()
    add = ''.join('<url><loc>https://terrenurbanisme.com/%s</loc><lastmod>%s</lastmod></url>\n' % (p, DATE) for p in P if 'https://terrenurbanisme.com/' + p + '<' not in sp)
    sp = sp.replace('</urlset>', add + '</urlset>'); open('sitemap-prioritaire.xml', 'w', encoding='utf-8').write(sp)
print('ok')
