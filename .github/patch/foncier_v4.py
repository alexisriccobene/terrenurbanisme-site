# Foncier entreprises v4 : finitions (logistique = entrepôt, forêt, années, document non publié, attente des analyses bornée)
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("'Logistique, entrepôt': /entrep[ôo]t|logisti|stockage|commerce de gros/i,", "'Logistique, entrepôt': /entrep[ôo]t|logisti/i,")
rep("const lab = String(v.libelle || k).replace(/\\s+/g, ' ').trim();", "const lab = String(v.libelle || k).replace(/\\s+/g, ' ').replace(/for[eê]t/i, 'forêt').trim();")
rep("annees: `${y0 - 3}-${y0 - 1}`", "annees: `${y0 - 3} et ${y0 - 1}`")
# Document d'urbanisme existant mais non publié sur le Géoportail
rep("if (mp && mp.is_rnu) s.rnu = true;", "if (mp && mp.is_rnu) s.rnu = true; else if (mp) s.nonPublie = true;")
rep("    if (!z) return 'Non renseignée",
    "    if (!z && s.nonPublie) return 'Le document d\\'urbanisme de la commune n\\'est pas publié sur le Géoportail de l\\'urbanisme : demandez en mairie le règlement de la zone avant toute démarche.';\n    if (!z) return 'Non renseignée")
# Attente des analyses : arrêt si plus rien n'arrive pendant 6 minutes
rep("""    const fin = Date.now() + 22 * 60000;
    while (Date.now() < fin) {""", """    const fin = Date.now() + 22 * 60000;
    let dernier = -1, depuis = Date.now();
    while (Date.now() < fin && Date.now() - depuis < 6 * 60000) {""")
rep("""      console.log('règles reçues', manque.size - rest.length, '/', manque.size);""",
    """      console.log('règles reçues', manque.size - rest.length, '/', manque.size);
      if (rest.length !== dernier) { dernier = rest.length; depuis = Date.now(); }""")
# Singulier de la tuile
rep("'sites où le PLU admet votre activité'],", "'sites où le PLU admet votre activité'].map((x: any, i: number) => i === 1 && x === 'sites où le PLU admet votre activité' && TOP.filter((s: any) => s.reg && s.reg.verdict && s.reg.verdict.v !== 'non').length === 1 ? 'site où le PLU admet votre activité' : x) as any,")
open(p, 'w', encoding='utf-8').write(s); print('foncier v4 appliqué')
