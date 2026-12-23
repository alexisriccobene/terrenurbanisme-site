"""Assistant : connaissance de l'offre « Trouver un terrain constructible » et de l'espace « Mes terrains »."""
import sys, json
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
TXT = """

OFFRE « TROUVER UN TERRAIN CONSTRUCTIBLE » (page /trouver-mon-terrain.html, aussi depuis l'accueil, onglet vert « Trouver un terrain constructible ») :
- Le client indique une commune, un rayon (commune seule, +5, +10 ou +20 km) et une surface minimum et maximum. Il voit tout de suite, sans payer, le nombre de terrains constructibles du secteur et leur carte.
- Les terrains sont repérés en croisant le cadastre, le plan local d'urbanisme (zones U et AU) et les bâtiments de l'IGN : terrains nus et terrains bâtis divisibles (une maison existe mais la surface libre permet de détacher un lot). La liste comprend aussi des terrains qui ne sont pas à vendre : c'est l'intérêt, contacter le propriétaire avant tout le monde.
- Deux offres : 10 terrains pour 19,90 € ; 10 terrains + 1 rapport d'urbanisme sur le terrain de son choix pour 24,90 € (au lieu de 34,80 €). Les 10 terrains sont ceux qui correspondent le mieux à sa surface, en commençant par ceux sans contrainte majeure. Chaque nouvel achat donne 10 nouveaux terrains, jamais les mêmes. Paiement par carte sur Stripe, sans créer de compte.
- Pour chaque terrain : référence cadastrale et position exacte sur photo satellite, surface et surface libre, zone du PLU, valeur estimée d'après les ventes réelles de terrains à bâtir (indication, pas une expertise), feu vert / orange / rouge (bande des 100 m du rivage, plans de prévention des risques, pente, et PADDUC en Corse), propriétaire quand c'est une société (nom, SIREN, siège, dirigeant). Pour un particulier, le nom n'est pas donné (vie privée) : un bouton ouvre la parcelle sur France Cadastre pour demander l'identité du propriétaire. Téléchargement PDF et Excel.
- Accès à vie dans l'espace « Mes terrains » (/mes-terrains.html), ouvert par le lien reçu par e-mail ou en se connectant avec l'e-mail du paiement (« Mot de passe oublié » la première fois). Pour chaque terrain, le client suit son avancement : terrain visité, propriétaire contacté, courrier envoyé, offre d'achat faite, terrain acheté, et ses notes. Il peut commander le rapport d'urbanisme d'un terrain (14,90 €) en un clic.
- Couverture : toute la France, chaque commune dont le plan d'urbanisme est publié ; si une commune n'a pas encore de terrains, conseiller d'élargir le rayon. Recherche « autour de moi » par géolocalisation : /terrain-constructible-autour-de-moi.html.
- La liste ne vaut pas certificat d'urbanisme : avant une offre, vérifier le terrain retenu avec son rapport d'urbanisme, puis demander un certificat d'urbanisme à la mairie.
- Pour l'aider à contacter un propriétaire : guides /guides/trouver-proprietaire-terrain.html et modèle de lettre /guides/lettre-proprietaire-terrain.html. Ne jamais proposer de retrouver l'identité d'un particulier par un autre moyen (listes électorales, recoupements) : c'est interdit.
- Si le client cherche un terrain (et non à vérifier le sien), oriente-le vers cette offre et donne le lien /trouver-mon-terrain.html."""
a = "  let sysTxt = ASSISTANT_SYS;"
assert s.count(a) == 1, ('ancre', s.count(a))
s = s.replace(a, "  let sysTxt = ASSISTANT_SYS + ASSISTANT_TERRAINS;")
b = "const ASSISTANT_SYS = "
assert s.count(b) == 1, ('ancre2', s.count(b))
s = s.replace(b, "const ASSISTANT_TERRAINS = " + json.dumps(TXT, ensure_ascii=False) + ";\n" + b)
open(p, 'w', encoding='utf-8').write(s); print('patch terrains8 applique')
