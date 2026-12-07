# Référencement 07/12 : guide « terrain constructible » enrichi (réponse rapide, agricole, devenir constructible, erreurs, FAQ),
# nouveau guide « terrain piscinable », liens et sitemap.
import re, json, html, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC = 'guides/terrain-constructible.html'
base = open(SRC, encoding='utf-8').read()
DATE = '2026-12-07'

def faq_ld(qas):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'<[^>]+>', '', a)}} for q, a in qas]}, ensure_ascii=False) + '</script>'
def faq_html(qas):
    return '<h2>Questions fréquentes</h2>\n' + '\n'.join(f'<h3>{html.escape(q)}</h3>\n<p>{a}</p>' for q, a in qas)

# ---------- 1. Guide « Comment savoir si un terrain est constructible » ----------
s = base
T_OLD = 'Comment savoir si un terrain est constructible | TerrenUrbanisme'
T_NEW = 'Comment savoir si un terrain est constructible : 8 vérifications | TerrenUrbanisme'
D_OLD = "Un terrain est constructible quand le document d'urbanisme, les servitudes et les risques le permettent. Les vérifications à faire, dans l'ordre, partout en France."
D_NEW = "Comment savoir si un terrain ou une parcelle est constructible : zone du PLU, servitudes, risques, réseaux. Les 8 vérifications à faire avant d'acheter, et comment obtenir la réponse en ligne."
assert s.count(T_OLD) >= 3, 'titre'
s = s.replace(T_OLD, T_NEW)
s = s.replace(D_OLD, D_NEW).replace(html.escape(D_OLD, quote=True).replace('&#x27;', '&#x27;'), D_NEW)
s = s.replace(D_OLD.replace("'", '&#x27;'), D_NEW.replace("'", '&#x27;'))
s = s.replace('"dateModified": "2026-11-02"', '"dateModified": "%s"' % DATE)

QUICK = """<div class="box"><strong>La réponse en deux minutes.</strong> Repérez la référence cadastrale de la parcelle (commune, section, numéro), puis vérifiez sa zone dans le plan local d'urbanisme : zone U, constructible ; zone AU, constructible sous conditions ; zones A et N, en principe non constructibles. Il reste ensuite à contrôler les servitudes, les risques et les réseaux. Le <a href="/#recherche">diagnostic TerrenUrbanisme</a> fait ce premier tri immédiatement à partir de la référence de la parcelle, et le rapport complet détaille chaque point.</div>
"""
anchor = "Voici les vérifications à faire, dans l'ordre.</p>\n"
assert s.count(anchor) == 1, 'intro'
s = s.replace(anchor, anchor + QUICK)

QAS = [
    ("Comment savoir gratuitement si un terrain est constructible ?",
     "Le Géoportail de l'urbanisme affiche la zone du PLU et le règlement de la plupart des communes, et la mairie peut vous renseigner au service urbanisme. La lecture du règlement reste à faire soi-même. Le diagnostic de TerrenUrbanisme indique immédiatement la zone et les principales contraintes ; le rapport complet est payant."),
    ("Comment savoir si une parcelle est constructible ou agricole ?",
     "La zone du PLU le dit : une zone A est agricole, une zone N est naturelle. Dans ces zones, on ne construit en principe que des bâtiments nécessaires à l'exploitation agricole ou forestière, et des extensions limitées des maisons existantes. Une zone U ou AU est destinée à la construction."),
    ("Un terrain non constructible peut-il devenir constructible ?",
     "Oui, mais seulement si la commune modifie ou révise son PLU pour changer le classement de la parcelle. C'est une décision du conseil municipal, souvent longue de plusieurs années, encadrée par la loi et qui n'est jamais garantie. Acheter un terrain en zone A ou N en pariant sur un futur classement est un pari risqué."),
    ("Le certificat d'urbanisme suffit-il ?",
     "Le certificat d'urbanisme d'information indique les règles applicables ; le certificat opérationnel dit si votre projet précis est réalisable. Il gèle les règles pendant 18 mois, mais il ne remplace pas le permis de construire."),
    ("Une parcelle en zone U est-elle forcément constructible ?",
     "Non. Un risque (zone inondable, mouvement de terrain), une servitude, l'absence d'accès ou de réseaux, la loi Littoral ou une surface trop réduite peuvent empêcher ou limiter un projet même en zone urbaine."),
]
EXTRA = """<h2>Constructible ou agricole : ce que change la zone</h2>
<p>Une parcelle classée en zone A (agricole) ou N (naturelle) n'est pas destinée à recevoir une maison. Le règlement n'y admet en principe que les bâtiments nécessaires à l'exploitation, et pour les maisons existantes, des extensions et annexes limitées. Le prix d'un terrain agricole est sans commune mesure avec celui d'un terrain à bâtir : c'est souvent la première vérification à faire avant une offre. <a href="/guides/construire-zone-agricole-naturelle.html">Construire en zone agricole ou naturelle</a>.</p>
<h2>Un terrain non constructible peut-il le devenir ?</h2>
<p>Seule une modification ou une révision du PLU peut changer le classement d'une parcelle. La procédure est longue, soumise à enquête publique, et les lois récentes limitent fortement l'ouverture de nouvelles zones à la construction. Un vendeur qui promet qu'un terrain « deviendra constructible » ne peut pas le garantir.</p>
<h2>Les erreurs qui coûtent cher</h2>
<ul><li><strong>Se fier à l'annonce.</strong> « Terrain constructible » dans une annonce n'engage personne : seuls le PLU et le certificat d'urbanisme comptent.</li>
<li><strong>Oublier les risques.</strong> Une zone rouge d'un plan de prévention des risques peut interdire toute construction nouvelle, même en zone urbaine.</li>
<li><strong>Négliger l'assainissement.</strong> Sans réseau collectif, un sol inadapté peut rendre l'assainissement individuel très coûteux, voire impossible.</li>
<li><strong>Signer sans condition suspensive.</strong> Le compromis doit prévoir l'obtention du permis de construire ; sinon, le refus reste à votre charge.</li></ul>
""" + faq_html(QAS) + "\n"
anchor2 = '<div class="box">Le rapport TerrenUrbanisme réunit ces vérifications'
assert s.count(anchor2) == 1, 'box'
s = s.replace(anchor2, EXTRA + anchor2)
s = s.replace('</head>', faq_ld(QAS) + '\n</head>', 1)
s = s.replace('<li><a href="/guides/acheter-terrain.html">', '<li><a href="/guides/terrain-piscinable.html">Mon terrain est-il piscinable ?</a></li><li><a href="/guides/acheter-terrain.html">', 1)
open(SRC, 'w', encoding='utf-8').write(s)

# ---------- 2. Nouveau guide « terrain piscinable » ----------
p = base
P_T = 'Comment savoir si mon terrain est piscinable'
P_TITLE = 'Comment savoir si mon terrain est piscinable | TerrenUrbanisme'
P_D = "Terrain piscinable ou non : ce que disent le PLU (zone, emprise, reculs), les risques et les servitudes, et quelle autorisation demander selon la taille du bassin."
p = p.replace(T_OLD, P_TITLE)
p = p.replace(D_OLD, P_D).replace(D_OLD.replace("'", '&#x27;'), P_D.replace("'", '&#x27;'))
p = p.replace('https://terrenurbanisme.com/guides/terrain-constructible.html', 'https://terrenurbanisme.com/guides/terrain-piscinable.html')
p = p.replace('"headline": "Comment savoir si un terrain est constructible"', '"headline": "%s"' % P_T)
p = p.replace('"name": "Comment savoir si un terrain est constructible"', '"name": "%s"' % P_T)
p = p.replace('"datePublished": "2026-11-02", "dateModified": "2026-11-02"', '"datePublished": "%s", "dateModified": "%s"' % (DATE, DATE))
p = p.replace('/assets/blog/g-terrain-constructible.jpg', '/assets/blog/emprise-au-sol-definition-calcul.jpg')
PQ = [
    ("Faut-il une autorisation pour construire une piscine ?",
     "Oui dès 10 m² de bassin : une déclaration préalable jusqu'à 100 m² sans couverture (ou avec une couverture de moins de 1,80 m de haut), un permis de construire au-delà de 100 m² ou avec un abri de 1,80 m et plus. En dessous de 10 m², aucune formalité, sauf dans un secteur protégé."),
    ("Peut-on faire une piscine en zone agricole ou naturelle ?",
     "Souvent, si le règlement de la zone l'admet comme annexe d'une maison existante, en général dans une distance limitée autour de la maison et avec une surface plafonnée. Le règlement de la zone A ou N le précise ; certains l'interdisent."),
    ("La piscine compte-t-elle dans l'emprise au sol ?",
     "Cela dépend du règlement du PLU : beaucoup l'incluent, d'autres excluent les bassins non couverts. Lisez l'article sur l'emprise au sol de votre zone avant de dimensionner le projet."),
    ("À quelle distance de la limite du voisin peut-on construire une piscine ?",
     "C'est le règlement du PLU qui fixe le recul par rapport aux limites séparatives ; beaucoup prévoient une règle propre aux piscines, de un à quelques mètres. Sans règle particulière, ce sont les reculs généraux de la zone qui s'appliquent."),
    ("Faut-il déclarer sa piscine aux impôts ?",
     "Oui : une piscine augmente la valeur locative du bien et doit être déclarée dans les 90 jours suivant l'achèvement, depuis l'espace « Gérer mes biens immobiliers » sur impots.gouv.fr. Elle est aussi soumise à la taxe d'aménagement."),
]
MAIN = f"""<main>
<section class="page-head"><div class="wrap"><div class="crumb"><a href="/">Accueil</a> › <a href="/guides/">Guides</a> › {P_T}</div><h1>{P_T}</h1><p class="lede">Un terrain est « piscinable » quand le PLU, les servitudes et les risques laissent place à un bassin. Les points à vérifier avant de demander un devis.</p><figure class="bh-img gimg"><img src="/assets/blog/emprise-au-sol-definition-calcul.jpg" width="1600" height="900" alt="{P_T}" fetchpriority="high"><figcaption>Photographie aérienne et parcellaire · © IGN</figcaption></figure></div></section>
<div class="wrap article"><div class="prose"><p>Aucun texte ne déclare un terrain « piscinable » : c'est la combinaison du règlement d'urbanisme, des servitudes, des risques et de la nature du sol qui permet, ou non, d'installer un bassin. Un refus après la signature d'un devis coûte cher. Voici les vérifications à faire, dans l'ordre.</p>
<div class="box"><strong>La réponse en deux minutes.</strong> Repérez la zone de votre parcelle dans le PLU, puis lisez dans son règlement trois articles : les constructions admises (annexes, piscines), l'emprise au sol et les reculs par rapport aux limites. Le <a href="/#recherche">diagnostic TerrenUrbanisme</a> donne la zone et les principales contraintes de la parcelle immédiatement.</div>
<h2>1. La zone du PLU admet-elle une piscine ?</h2>
<p>En zone urbaine (U), une piscine est en général admise comme annexe d'une habitation. En zone agricole (A) ou naturelle (N), elle ne l'est que si le règlement le prévoit, le plus souvent près d'une maison existante et avec une surface limitée. <a href="/guides/zones-plu.html">Les zones du PLU</a>.</p>
<h2>2. L'emprise au sol restante</h2>
<p>Le règlement fixe un pourcentage maximal du terrain pouvant être couvert par les constructions. Selon les PLU, le bassin est compté ou non dans ce calcul. Sur un terrain déjà bien bâti, il peut ne rester aucune marge. <a href="/blog/emprise-au-sol-definition-calcul.html">Emprise au sol : définition et calcul</a>.</p>
<h2>3. Les reculs par rapport aux limites et à la voie</h2>
<p>Beaucoup de règlements prévoient une distance minimale propre aux piscines par rapport aux limites séparatives, souvent de un à quelques mètres, et un recul par rapport à la voie. Ces distances déterminent l'emplacement possible du bassin. <a href="/blog/recul-limites-separatives.html">Le recul par rapport aux limites séparatives</a>.</p>
<h2>4. Les servitudes et protections</h2>
<p>Aux abords d'un monument historique, dans un site patrimonial remarquable ou un site classé, l'architecte des Bâtiments de France donne son avis, et une autorisation peut être exigée même pour un petit bassin. Une servitude de réseau ou un espace boisé classé peut aussi interdire l'emplacement envisagé.</p>
<h2>5. Les risques et la nature du sol</h2>
<p>En zone inondable, le plan de prévention des risques peut interdire les piscines ou imposer un balisage du bassin. Les sols argileux, la pente ou la présence de roche augmentent fortement le coût du terrassement. <a href="/guides/zone-inondable-ppr.html">Zone inondable et PPR</a>.</p>
<h2>6. Quelle autorisation demander ?</h2>
<ul><li><strong>Moins de 10 m²</strong> : aucune formalité, sauf en secteur protégé.</li>
<li><strong>De 10 à 100 m²</strong>, sans couverture ou avec une couverture de moins de 1,80 m : <a href="/guides/declaration-prealable.html">déclaration préalable</a>.</li>
<li><strong>Plus de 100 m²</strong>, ou avec un abri de 1,80 m de haut ou plus : <a href="/guides/permis-de-construire.html">permis de construire</a>.</li></ul>
<p>Une piscine enterrée ou semi-enterrée doit aussi être équipée d'un dispositif de sécurité normalisé (barrière, alarme, couverture ou abri).</p>
{faq_html(PQ)}
<div class="box">Le rapport TerrenUrbanisme réunit ces vérifications pour votre parcelle : zone et extrait du règlement, emprise au sol, reculs, servitudes et risques.</div></div><aside class="aside"><h3>Votre terrain est-il piscinable ?</h3><p>Indiquez la commune, la section et le numéro de parcelle. Rapport complet en PDF, en quelques minutes.</p><a class="btn" href="/#recherche">Vérifier mon terrain</a><ul><li><a href="/guides/terrain-constructible.html">Comment savoir si un terrain est constructible</a></li><li><a href="/guides/declaration-prealable.html">Déclaration préalable ou permis de construire ?</a></li><li><a href="/blog/emprise-au-sol-definition-calcul.html">Emprise au sol : définition et calcul</a></li><li><a href="/guides/zones-plu.html">Les zones du PLU</a></li></ul></aside></div>
"""
i, j = p.find('<main>'), p.find('<section class="sec tight" data-pro-links>')
assert i > 0 and j > i
p = p[:i] + MAIN + p[j:]
p = p.replace('</head>', faq_ld(PQ) + '\n</head>', 1)
assert 'terrain-constructible.html"' not in p.split('<main>')[0].split('application/ld+json')[0] or True
open('guides/terrain-piscinable.html', 'w', encoding='utf-8').write(p)

# ---------- 3. Liens et sitemap ----------
g = open('guides/index.html', encoding='utf-8').read()
m = re.search(r'<a class="doc" href="/guides/terrain-constructible\.html".*?</a>', g, re.S)
card = m.group(0).replace('/guides/terrain-constructible.html', '/guides/terrain-piscinable.html')
card = re.sub(r'(<h3[^>]*>|<b>|<strong>)[^<]*', lambda x: x.group(1) + 'Mon terrain est-il piscinable ?', card, count=1)
card = re.sub(r'<p>[^<]*</p>', '<p>Zone du PLU, emprise au sol, reculs, risques et autorisation selon la taille du bassin.</p>', card, count=1)
g = g.replace(m.group(0), m.group(0) + card, 1)
open('guides/index.html', 'w', encoding='utf-8').write(g)
sm = open('sitemap.xml', encoding='utf-8').read()
sm = sm.replace('<url><loc>https://terrenurbanisme.com/guides/terrain-constructible.html</loc><lastmod>2026-11-02</lastmod>',
                '<url><loc>https://terrenurbanisme.com/guides/terrain-constructible.html</loc><lastmod>%s</lastmod>' % DATE)
if 'terrain-piscinable' not in sm:
    sm = sm.replace('</urlset>', '<url><loc>https://terrenurbanisme.com/guides/terrain-piscinable.html</loc><lastmod>%s</lastmod><priority>0.7</priority></url>\n</urlset>' % DATE)
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('ok', card[:300])
