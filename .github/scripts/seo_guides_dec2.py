# Référencement 07/12 (2) : guide « consulter le PLU en ligne », guides zones du PLU et zone inondable renforcés.
import re, json, html, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DATE = '2026-12-07'

def faq_ld(qas):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'<[^>]+>', '', a)}} for q, a in qas]}, ensure_ascii=False) + '</script>'
def faq_html(qas):
    return '<h2>Questions fréquentes</h2>\n' + '\n'.join(f'<h3>{html.escape(q)}</h3>\n<p>{a}</p>' for q, a in qas)

def retitle(s, old_t, new_t, old_d, new_d):
    assert s.count(old_t) >= 2, old_t
    s = s.replace(old_t, new_t)
    for a, b in [(old_d, new_d), (old_d.replace("'", '&#x27;'), new_d.replace("'", '&#x27;'))]:
        s = s.replace(a, b)
    s = re.sub(r'"dateModified": "[0-9-]+"', '"dateModified": "%s"' % DATE, s)
    return s

def get_meta(s, name):
    m = re.search(r'<meta name="description" content="([^"]*)"', s); return html.unescape(m.group(1))

# ---------- 1. Zones du PLU ----------
f = 'guides/zones-plu.html'; s = open(f, encoding='utf-8').read()
d0 = get_meta(s, 'description')
s = retitle(s, 'Les zones du PLU : U, AU, A et N | TerrenUrbanisme', 'Zones du PLU : UA, UB, UC, UE, 1AU, 2AU, A, N… ce que veut dire chaque code | TerrenUrbanisme',
            d0, "Que signifie la zone UA, UB, UC, UE, 1AU, 2AU, A ou N de votre terrain ? Les codes des zones du PLU expliqués, ce qu'on peut y construire et où trouver le règlement.")
QZ = [("Que veut dire zone UA ?", "En général, la zone UA couvre le centre ancien ou le cœur de bourg : constructions denses, souvent à l'alignement de la rue, hauteur calée sur l'existant. Le règlement de votre commune en donne la définition exacte."),
      ("Que veut dire zone UE ?", "Selon les communes, UE désigne une zone d'activités économiques ou une zone d'équipements publics (écoles, sport, services). Seul le règlement de votre PLU le précise : lisez l'article qui présente le caractère de la zone."),
      ("Peut-on construire en zone 2AU ?", "Non, pas directement : une zone 2AU est fermée à l'urbanisation. Elle ne devient constructible qu'après une modification ou une révision du PLU, ce qui prend souvent plusieurs années."),
      ("Peut-on construire une maison en zone N ou A ?", "En principe non. Seules sont admises les constructions nécessaires à l'exploitation agricole ou forestière, des extensions et annexes limitées des maisons existantes, et des constructions dans les petits secteurs délimités par le PLU (STECAL).")]
CODES = """<h2>Que veut dire le code de ma zone ?</h2>
<p>Chaque commune choisit ses propres codes : les définitions ci-dessous sont les plus courantes, mais seul le règlement de votre PLU fait foi. La lettre minuscule qui suit parfois le code (UBa, 1AUh) désigne un secteur avec des règles particulières.</p>
<div class="tbl"><table><thead><tr><th>Code</th><th>Signification habituelle</th><th>Construire une maison</th></tr></thead><tbody>
<tr><td>UA</td><td>Centre ancien, cœur de bourg, bâti dense</td><td>Oui, selon le règlement</td></tr>
<tr><td>UB</td><td>Extensions du centre, faubourgs</td><td>Oui, selon le règlement</td></tr>
<tr><td>UC, UD</td><td>Quartiers pavillonnaires moins denses</td><td>Oui, selon le règlement</td></tr>
<tr><td>UE, UI, UX, UY, UZ</td><td>Activités économiques, ou équipements publics selon les communes</td><td>En général non, sauf logement de fonction</td></tr>
<tr><td>UL, UT</td><td>Loisirs, tourisme, hébergement</td><td>Rarement</td></tr>
<tr><td>1AU</td><td>À urbaniser, ouverte : constructible avec la voirie, les réseaux et le schéma d'aménagement (OAP)</td><td>Oui, sous conditions</td></tr>
<tr><td>2AU</td><td>À urbaniser, fermée</td><td>Non, il faut d'abord modifier le PLU</td></tr>
<tr><td>A, Ap</td><td>Agricole ; agricole protégée</td><td>Non, sauf exceptions</td></tr>
<tr><td>N, Nh, Nt</td><td>Naturelle ; secteurs bâtis ou touristiques délimités</td><td>Non, sauf exceptions</td></tr>
</tbody></table></div>
<p>Pour connaître la zone exacte de votre parcelle, consultez le PLU en ligne : <a href="/guides/consulter-plu-en-ligne.html">consulter le PLU en ligne, pas à pas</a>. Le <a href="/blog/zone-au-a-urbaniser.html">guide des zones AU</a> détaille la différence entre 1AU et 2AU.</p>
""" + faq_html(QZ) + "\n"
a = '<div class="box">En Corse, une zone U ou AU ne garantit pas'
assert s.count(a) == 1; s = s.replace(a, CODES + a)
s = s.replace('</head>', faq_ld(QZ) + '\n</head>', 1)
open(f, 'w', encoding='utf-8').write(s)

# ---------- 2. Zone inondable ----------
f = 'guides/zone-inondable-ppr.html'; s = open(f, encoding='utf-8').read()
d0 = get_meta(s, 'description')
s = retitle(s, 'Zone inondable et PPR | TerrenUrbanisme', 'Terrain en zone inondable : comment le savoir, PPRi et constructibilité | TerrenUrbanisme',
            d0, "Comment savoir si un terrain est en zone inondable : Géorisques, plan de prévention des risques (zones rouge et bleue), atlas des zones inondables. Ce qu'on peut encore construire.")
QI = [("Le cadastre indique-t-il si un terrain est inondable ?", "Non. Le plan cadastral ne mentionne aucun risque. Il faut superposer la parcelle aux cartes du plan de prévention des risques, de l'atlas des zones inondables ou du rapport Géorisques de l'adresse."),
      ("Peut-on construire en zone rouge d'un PPRi ?", "En principe non : la zone rouge interdit les constructions nouvelles, sauf rares exceptions prévues par le règlement du plan (certains aménagements, extensions très limitées)."),
      ("Peut-on construire en zone bleue ?", "Oui, en respectant les prescriptions du plan : plancher surélevé au-dessus de la cote de référence, pas de sous-sol, matériaux adaptés, emprise limitée selon les cas."),
      ("Que faire si la commune n'a pas de PPR ?", "L'atlas des zones inondables, les études hydrauliques et la connaissance des crues passées peuvent suffire à refuser un permis pour risque. Vérifiez auprès de la mairie et de la direction départementale des territoires.")]
HOW = """<h2>Comment savoir si mon terrain est en zone inondable</h2>
<ol><li><strong>Le rapport Géorisques de l'adresse.</strong> Sur georisques.gouv.fr, la rubrique « Connaître les risques près de chez moi » indique pour une adresse les risques identifiés, dont l'inondation, avec le niveau connu à l'adresse.</li>
<li><strong>Le plan de prévention des risques d'inondation (PPRi).</strong> S'il existe, sa carte classe les terrains en zones rouges (en principe inconstructibles) et bleues (constructibles avec prescriptions). Il est consultable en mairie, en préfecture et souvent sur le Géoportail de l'urbanisme, parmi les servitudes.</li>
<li><strong>L'atlas des zones inondables.</strong> Il n'a pas la force d'un PPR, mais la mairie peut s'en servir pour refuser ou encadrer un permis.</li>
<li><strong>Le PLU.</strong> Le règlement et ses cartes reportent souvent les secteurs inondables et les règles qui s'y appliquent.</li></ol>
""" + faq_html(QI) + "\n"
a = '<div class="box">Le dossier TerrenUrbanisme indique si votre parcelle'
assert s.count(a) == 1; s = s.replace(a, HOW + a)
s = s.replace('</head>', faq_ld(QI) + '\n</head>', 1)
open(f, 'w', encoding='utf-8').write(s)

# ---------- 3. Nouveau guide « Consulter le PLU en ligne » (gabarit : guide PLU) ----------
base = open('guides/plu.html', encoding='utf-8').read()
P_T = 'Consulter le PLU en ligne : le Géoportail de l\'urbanisme pas à pas'
P_TITLE = P_T + ' | TerrenUrbanisme'
P_D = "Comment consulter gratuitement le PLU de votre commune en ligne : trouver sa parcelle sur le Géoportail de l'urbanisme, lire sa zone, télécharger le règlement et repérer les servitudes."
d0 = get_meta(base, 'description')
p = base.replace("Qu'est-ce qu'un PLU ? | TerrenUrbanisme", P_TITLE).replace("Qu&#x27;est-ce qu&#x27;un PLU ? | TerrenUrbanisme", html.escape(P_TITLE, quote=True).replace('&#x27;', '&#x27;'))
p = p.replace(d0, P_D).replace(d0.replace("'", '&#x27;'), P_D.replace("'", '&#x27;'))
p = p.replace('https://terrenurbanisme.com/guides/plu.html', 'https://terrenurbanisme.com/guides/consulter-plu-en-ligne.html')
p = re.sub(r'"headline": "[^"]*"', '"headline": "%s"' % P_T.replace('"', ''), p, count=1)
p = re.sub(r'("position": 3, "name": )"[^"]*"', lambda m: m.group(1) + '"Consulter le PLU en ligne"', p, count=1)
p = re.sub(r'"datePublished": "[0-9-]+", "dateModified": "[0-9-]+"', '"datePublished": "%s", "dateModified": "%s"' % (DATE, DATE), p)
img = re.search(r'<img src="(/assets/blog/[^"]+)"', p.split('<main>')[1]).group(1)
QC = [("Le PLU en ligne est-il le document officiel ?", "Les communes doivent publier leur document d'urbanisme sur le Géoportail de l'urbanisme. En cas de doute sur la version en vigueur, la mairie fait foi : demandez-lui la date de la dernière modification."),
      ("Ma commune n'apparaît pas sur le Géoportail : que faire ?", "Soit elle n'a pas encore publié son document, soit elle relève d'une carte communale ou du règlement national d'urbanisme. Le service urbanisme de la mairie vous indiquera le document applicable."),
      ("Comment trouver la référence cadastrale de ma parcelle ?", "Elle figure sur l'acte de propriété et l'avis de taxe foncière. Sinon, cherchez l'adresse sur cadastre.gouv.fr : la section et le numéro s'affichent en cliquant sur la parcelle."),
      ("Consulter le PLU en ligne est-il gratuit ?", "Oui, le Géoportail de l'urbanisme est un service public gratuit. La lecture et l'interprétation du règlement restent à votre charge ; c'est ce que fait le rapport TerrenUrbanisme pour votre parcelle.")]
MAIN = f"""<main>
<section class="page-head"><div class="wrap"><div class="crumb"><a href="/">Accueil</a> › <a href="/guides/">Guides</a> › Consulter le PLU en ligne</div><h1>{html.escape(P_T)}</h1><p class="lede">Le plan local d'urbanisme de la plupart des communes se consulte gratuitement en ligne. Voici comment trouver sa parcelle, lire sa zone et récupérer le bon règlement.</p><figure class="bh-img gimg"><img src="{img}" width="1600" height="900" alt="Consulter le PLU en ligne" fetchpriority="high"><figcaption>Photographie aérienne et parcellaire · © IGN</figcaption></figure></div></section>
<div class="wrap article"><div class="prose"><p>Le Géoportail de l'urbanisme, service public de l'État, rassemble les documents d'urbanisme publiés par les communes et les intercommunalités : plans locaux d'urbanisme (PLU et PLUi), cartes communales et servitudes. Encore faut-il savoir où cliquer et quoi lire.</p>
<div class="box"><strong>En bref.</strong> Ouvrez geoportail-urbanisme.gouv.fr, cherchez l'adresse ou la commune, cliquez sur votre parcelle : la fiche affiche la zone (UA, UB, 1AU, A, N…) et le lien vers le règlement écrit. Lisez ensuite, dans ce règlement, le chapitre de votre zone. Le <a href="/#recherche">diagnostic TerrenUrbanisme</a> donne la zone de votre parcelle à partir de sa référence cadastrale.</div>
<h2>1. Ouvrir le Géoportail de l'urbanisme</h2>
<p>Rendez-vous sur geoportail-urbanisme.gouv.fr et saisissez l'adresse ou le nom de la commune dans la barre de recherche. La carte se centre sur la commune et affiche le zonage si un document a été publié.</p>
<h2>2. Trouver sa parcelle</h2>
<p>Zoomez jusqu'à voir les limites cadastrales. Si vous ne connaissez pas l'emplacement exact, retrouvez d'abord la section et le numéro de la parcelle sur cadastre.gouv.fr ou sur votre avis de taxe foncière. <a href="/guides/cadastre-corse.html">Lire le cadastre</a>.</p>
<h2>3. Lire la zone</h2>
<p>Un clic sur la parcelle ouvre une fiche : nom de la zone (par exemple UB ou 1AUa), libellé, date du document et lien vers le règlement. Une parcelle peut être à cheval sur deux zones : chaque partie suit le règlement de sa zone. <a href="/guides/zones-plu.html">Que veut dire le code de ma zone ?</a></p>
<h2>4. Télécharger et lire le règlement</h2>
<p>Le règlement écrit est un document PDF, souvent de plus de cent pages. Repérez les dispositions générales, puis le chapitre de votre zone : destinations interdites ou soumises à conditions, implantation, hauteur, emprise au sol, aspect, stationnement, espaces verts.</p>
<h2>5. Vérifier les servitudes et prescriptions</h2>
<p>Activez les couches « prescriptions » et « servitudes d'utilité publique » : emplacements réservés, espaces boisés classés, abords de monuments historiques, plans de prévention des risques. Elles s'ajoutent au règlement de la zone. <a href="/blog/servitudes-utilite-publique-terrain.html">Les servitudes d'utilité publique</a>.</p>
<h2>6. Confirmer en mairie</h2>
<p>Une modification récente peut ne pas encore être en ligne. Pour un achat ou un projet, demandez un <a href="/guides/certificat-urbanisme.html">certificat d'urbanisme</a> : il fige les règles applicables pendant 18 mois.</p>
{faq_html(QC)}
<div class="box">Le rapport TerrenUrbanisme fait ce travail pour votre parcelle : zone exacte, extrait du règlement lu article par article, servitudes, risques, lois Littoral et Montagne.</div></div>"""
i, j = p.find('<main>'), p.find('<aside class="aside">')
assert 0 < i < j
p = p[:i] + MAIN + p[j:]
p = p.replace('</head>', faq_ld(QC) + '\n</head>', 1)
open('guides/consulter-plu-en-ligne.html', 'w', encoding='utf-8').write(p)

# ---------- 4. Liens, sitemap ----------
s = open('guides/plu.html', encoding='utf-8').read()
a = "TerrenUrbanisme vous indique la zone de votre parcelle et le lien vers son règlement.</p>"
assert s.count(a) == 1
s = s.replace(a, a.replace('</p>', ' <a href="/guides/consulter-plu-en-ligne.html">Consulter le PLU en ligne, pas à pas</a>.</p>'))
open('guides/plu.html', 'w', encoding='utf-8').write(s)
g = open('guides/index.html', encoding='utf-8').read()
m = re.search(r'<a class="doc" href="/guides/terrain-piscinable\.html".*?</a>', g, re.S)
card = m.group(0).replace('/guides/terrain-piscinable.html', '/guides/consulter-plu-en-ligne.html').replace('Mon terrain est-il piscinable ?', 'Consulter le PLU en ligne, pas à pas')
if 'consulter-plu-en-ligne' not in g: g = g.replace(m.group(0), m.group(0) + card, 1)
open('guides/index.html', 'w', encoding='utf-8').write(g)
sm = open('sitemap.xml', encoding='utf-8').read()
for u in ['guides/zones-plu.html', 'guides/zone-inondable-ppr.html', 'guides/plu.html']:
    sm = re.sub(r'(<loc>https://terrenurbanisme.com/%s</loc><lastmod>)[0-9-]+' % re.escape(u), r'\g<1>' + DATE, sm)
if 'consulter-plu-en-ligne' not in sm:
    sm = sm.replace('</urlset>', '<url><loc>https://terrenurbanisme.com/guides/consulter-plu-en-ligne.html</loc><lastmod>%s</lastmod><priority>0.7</priority></url>\n</urlset>' % DATE)
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('ok')
