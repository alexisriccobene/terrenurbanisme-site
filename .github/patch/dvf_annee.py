# DVF : l'année en cours est incluse (fichier DGFiP géolocalisé par TerrenUrbanisme tant qu'Etalab ne l'a pas publié)
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = "const y0 = new Date().getFullYear(), years = [y0 - 1, y0 - 2, y0 - 3, y0 - 4, y0 - 5];"
if s.count(a) != 1: sys.exit('ancre annees %d' % s.count(a))
s = s.replace(a, "const y0 = new Date().getFullYear(), years = [y0, y0 - 1, y0 - 2, y0 - 3, y0 - 4, y0 - 5];")
b = "      const r = await fetch(`https://files.data.gouv.fr/geo-dvf/latest/csv/${y}/communes/${depOf(c.code)}/${c.code}.csv`, { headers: UA });\n      if (!r.ok || !r.body) return;"
if s.count(b) != 1: sys.exit('ancre fetch %d' % s.count(b))
s = s.replace(b, "      let r = await fetch(`https://files.data.gouv.fr/geo-dvf/latest/csv/${y}/communes/${depOf(c.code)}/${c.code}.csv`, { headers: UA });\n"
  "      // Année pas encore géolocalisée par Etalab : fichier semestriel de la DGFiP, géolocalisé par TerrenUrbanisme (stockage dvf/<année>/)\n"
  "      if (!r.ok) { try { await r.body?.cancel(); } catch (e) {} r = await fetch(`${Deno.env.get('SUPABASE_URL')}/storage/v1/object/public/dvf/${y}/${c.code}.csv`); }\n"
  "      if (!r.ok || !r.body) return;")
c = "  const ys = [...gotYears].sort();\n  const res = { radius, ecartees, commune: nomC, communes: comms.length, period: ys.length ? (ys[0] === ys[ys.length - 1] ? String(ys[0]) : ys[0] + ' à ' + ys[ys.length - 1]) : '',"
if s.count(c) != 1: sys.exit('ancre periode %d' % s.count(c))
s = s.replace(c, "  const ys = [...gotYears].sort();\n"
  "  // Année en cours partielle : dernier mois publié (1er semestre en octobre, année complète en avril suivant)\n"
  "  let lastY0 = ''; for (const m of muts.values()) if (String(m.date || '').startsWith(String(y0)) && m.date > lastY0) lastY0 = m.date;\n"
  "  const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];\n"
  "  const partiel = gotYears.has(y0) && lastY0 ? (Number(lastY0.slice(5, 7)) <= 6 ? ` (${y0} : ventes du 1er semestre, dernières publiées)` : ` (${y0} : ventes publiées jusqu'en ${MOIS[Number(lastY0.slice(5, 7)) - 1]})`) : '';\n"
  "  const res = { radius, ecartees, commune: nomC, communes: comms.length, period: ys.length ? (ys[0] === ys[ys.length - 1] ? String(ys[0]) : ys[0] + ' à ' + ys[ys.length - 1]) + partiel : '',")
d = "text('Source : demandes de valeurs foncières géolocalisées (DGFiP, Etalab)."
if s.count(d) != 1: sys.exit('ancre source %d' % s.count(d))
s = s.replace(d, "text('Source : demandes de valeurs foncières (DGFiP), géolocalisées par Etalab ; ventes de l\\'année en cours : dernier fichier semestriel publié par la DGFiP.")
open(p, 'w', encoding='utf-8').write(s); print('DVF année en cours : ok')
