# Mesure du coût IA : chaque appel à l'IA (lecture du règlement pour les rapports) enregistre sa consommation dans ia_usage.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = "    const j = await r.json();\n    if (!r.ok) throw new Error('IA ' + r.status"
if s.count(a) not in (1, 2): sys.exit('ancre ia %d' % s.count(a))
b = ("    const j = await r.json();\n"
     "    try { if (j && j.usage) admin.from('ia_usage').insert({ modele: j.model || model, contexte: 'rapport', entree: j.usage.input_tokens || 0, sortie: j.usage.output_tokens || 0, cache_lu: j.usage.cache_read_input_tokens || 0, cache_ecrit: j.usage.cache_creation_input_tokens || 0, ref: (globalThis as any).__tuRef || null }).then(() => {}, () => {}); } catch (_) {}\n"
     "    if (!r.ok) throw new Error('IA ' + r.status")
s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s); print('mesure IA : ok', s.count('ia_usage'))
