# Ventes autour du terrain : lecture par carreaux d'environ 2 km (préparés par TerrenUrbanisme), rapide même dans les grandes villes ;
# à défaut, lecture des fichiers communaux comme avant.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
a = "  for (let i = 0; i < jobs.length; i += 3) await Promise.all(jobs.slice(i, i + 3).map(run));\n  // 3. Classement des ventes"
if s.count(a) != 1: sys.exit('ancre lecture %d' % s.count(a))
s = s.replace(a, """  let tuiles = null;
  const SUt = Deno.env.get('SUPABASE_URL');
  try { const rp = await fetch(`${SUt}/storage/v1/object/public/dvf/tuiles/_pret.json`); if (rp.ok) tuiles = await rp.json(); } catch (e) {}
  if (tuiles && Array.isArray(tuiles.deps) && tuiles.deps.includes(depOf(insee))) {
    const T = 50, la0 = Math.floor(center[1] * T), lo0 = Math.floor(center[0] * T), urls = [];
    for (let a2 = la0 - 1; a2 <= la0 + 1; a2++) for (let b2 = lo0 - 1; b2 <= lo0 + 1; b2++) urls.push(`${SUt}/storage/v1/object/public/dvf/tuiles/${depOf(insee)}/${a2}_${b2}.csv`);
    await Promise.all(urls.map(async (u) => {
      try {
        const r = await fetch(u); if (!r.ok) { try { await r.body?.cancel(); } catch (e) {} return; }
        const txt = await r.text(); let H = null;
        for (const line of txt.split('\\n')) {
          if (!line) continue;
          const v = parseCSV(line)[0]; if (!v) continue;
          if (!H) { H = {}; v.forEach((h, i) => H[h] = i); continue; }
          if (v[H.code_commune] !== insee) continue;
          handle(v, H);
        }
      } catch (e) {}
    }));
    (tuiles.annees || []).forEach(y => gotYears.add(Number(y)));
  } else for (let i = 0; i < jobs.length; i += 3) await Promise.all(jobs.slice(i, i + 3).map(run));
  // 3. Classement des ventes""")
c = "sales: arr.slice().sort((a, b) => b.iso.localeCompare(a.iso)).slice(0, 10) };"
if s.count(c) != 1: sys.exit('ancre ventes %d' % s.count(c))
s = s.replace(c, "sales: arr.slice().sort((a, b) => b.iso.localeCompare(a.iso)).slice(0, 5) };")
e = ".slice(0, 12).sort((a, b) => b.iso.localeCompare(a.iso));"
if s.count(e) != 1: sys.exit('ancre ventes2 %d' % s.count(e))
s = s.replace(e, ".slice(0, 5).sort((a, b) => b.iso.localeCompare(a.iso));")
open(p, 'w', encoding='utf-8').write(s); print('DVF par carreaux, 5 ventes : ok')
