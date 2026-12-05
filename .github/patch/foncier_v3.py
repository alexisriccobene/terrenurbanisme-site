# Foncier entreprises v3 : risques à l'adresse (et non à la commune), valeur indicative sur des ventes de taille comparable,
# carte communale et RNU, verdict d'activité plus lisible.
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:90]); sys.exit(1)
    s = s.replace(old, new)

# 1. Risques : seulement ceux qualifiés à l'adresse du site (hors aléa faible)
rep("""      const st = String(v.libelleStatutAdresse || v.libelleStatutCommune || '');
      if (/non (concern|expos)|absence|aucun/i.test(st)) continue;""",
"""      const st = String(v.libelleStatutAdresse || '');
      if (!/^\\s*risque existant/i.test(st) || /faible/i.test(st)) continue;""")
rep("  return { liste: out, icpe: L.length,", "  return { url: j && j.url ? String(j.url) : '', liste: out, icpe: L.length,")

# 2. Ventes conservées pour comparer à la taille de chaque site
rep("  return { terr: stat(terr), loc: stat(loc),",
    "  return { terrA: terr.map((x) => [x.surf, x.pm2]), locA: loc.map((x) => [x.surf, x.pm2]), terr: stat(terr), loc: stat(loc),")
rep("""  const valTxt = (s: any) => {
    if (!PX) return '';""",
"""  const compar = (A: any[], S: number) => {
    const v = (A || []).filter((x: any) => x[0] >= S / 3 && x[0] <= S * 3 && x[1] > 0).map((x: any) => x[1]).sort((a: number, b: number) => a - b);
    if (v.length < 3) return null;
    const qt = (p0: number) => v[Math.min(v.length - 1, Math.max(0, Math.round(p0 * (v.length - 1))))];
    return { n: v.length, p25: qt(0.25), p75: qt(0.75) };
  };
  const valTxt = (s: any) => {
    if (!PX) return '';
    if (s.bati) { const c = compar(PX.locA, s.bati); return c ? 'D\\'après ' + c.n + ' ventes de locaux d\\'activité de taille comparable dans le secteur (' + eur(c.p25) + ' à ' + eur(c.p75) + ' le m²) : ' + eurT(s.bati * c.p25) + ' à ' + eurT(s.bati * c.p75) + '.' : ''; }
    if (s.surface) { const c = compar(PX.terrA, s.surface); return c ? 'D\\'après ' + c.n + ' ventes de terrains de taille comparable dans le secteur (' + eur(c.p25) + ' à ' + eur(c.p75) + ' le m²) : ' + eurT(s.surface * c.p25) + ' à ' + eurT(s.surface * c.p75) + ', à ajuster selon la viabilisation.' : ''; }
    return '';""")
rep("""    if (s.bati && PX.loc) return 'Locaux""", """    if (false) return 'Locaux""")
rep("""    if (!s.bati && s.surface && PX.terr) return 'Terrains""", """    if (false) return 'Terrains""")

# 3. Libellé long de la zone : seulement s'il est court et complet
rep("const zl = s.gpu && s.gpu.long && s.gpu.long.toUpperCase() !== z.toUpperCase() ? ' (' + s.gpu.long.replace(/\\s+/g, ' ').slice(0, 90) + ')' : '';",
    "const zl0 = s.gpu && s.gpu.long ? String(s.gpu.long).replace(/\\s+/g, ' ').replace(/^[A-Za-z0-9 _-]{1,12}:\\s*/, '').trim() : '', zl = zl0 && zl0.length <= 70 && zl0.toUpperCase() !== z.toUpperCase() && !s.activite ? ' (' + zl0 + ')' : '';")

# 4. Carte communale et RNU
rep("""  for (let i = 0; i < K.length; i += 6) await Promise.all(K.slice(i, i + 6).map(async (s: any) => { const z = await zoneGPU(s.lat, s.lon).catch(() => null); if (z) { s.gpu = z; if (z.lib) s.zone = z.lib; } }));""",
"""  const rnu = new Map<string, any>();
  for (let i = 0; i < K.length; i += 6) await Promise.all(K.slice(i, i + 6).map(async (s: any) => {
    const z = await zoneGPU(s.lat, s.lon).catch(() => null);
    if (z && z.lib) { s.gpu = z; s.zone = z.lib; return; }
    const g = encodeURIComponent(JSON.stringify({ type: 'Point', coordinates: [s.lon, s.lat] }));
    const cc = await getJ('https://apicarto.ign.fr/api/gpu/secteur-cc?geom=' + g, 20000);
    const f = cc && cc.features && cc.features[0];
    if (f) { const pr = f.properties || {}; s.gpu = { cc: true, lib: String(pr.libelle || '').trim(), type: String(pr.typesect || '') }; return; }
    const ins = String(s.id || '').slice(0, 5);
    if (/^[0-9][0-9AB]\\d{3}$/.test(ins)) { if (!rnu.has(ins)) rnu.set(ins, getJ('https://apicarto.ign.fr/api/gpu/municipality?insee=' + ins, 20000)); const m = await rnu.get(ins); const mp = m && m.features && m.features[0] && m.features[0].properties; if (mp && mp.is_rnu) s.rnu = true; }
  }));""")
rep("""    if (!z) return 'Non renseignée""",
"""    if (!z && s.gpu && s.gpu.cc) return 'Carte communale' + (s.gpu.lib ? ', secteur ' + s.gpu.lib : '') + ' : ' + (s.gpu.type === '02' ? 'secteur réservé aux activités, favorable à une entreprise.' : s.gpu.type === '01' ? 'secteur constructible ; une activité y est admise si elle est compatible avec le voisinage. Les demandes sont instruites selon le règlement national d\\'urbanisme.' : 'secteur où les constructions ne sont en principe pas admises.');
    if (!z && s.rnu) return 'La commune n\\'a ni PLU ni carte communale : le règlement national d\\'urbanisme s\\'applique. On ne peut construire que dans les parties déjà urbanisées de la commune ; un certificat d\\'urbanisme opérationnel est indispensable avant tout engagement.';
    if (!z) return 'Non renseignée""")

# 5. Verdict : citer la destination interdite plutôt que toute la liste
rep("""    return 'Interdite dans cette zone (' + tc.replace(/^interdits?\\s*:\\s*/i, '') + '). Ce site ne convient pas, sauf évolution du PLU.';""",
"""    const kw0 = actKw(usageL), mm = kw0 ? t.match(new RegExp('[^;,:()]*' + kw0.source + '[^;,()]*', 'i')) : null;
    const quoi = mm ? mm[0].replace(/^\\s*(interdits?|sont interdit[e]?s)\\s*:?\\s*/i, '').trim() : '';
    return 'Interdite : le règlement de la zone exclut ' + (quoi ? '« ' + quoi.charAt(0).toLowerCase() + quoi.slice(1) + ' »' : 'cette activité') + '. Ce site ne convient pas, sauf évolution du PLU.';""")
# Une mention « administrations » ne vaut pas autorisation pour une entreprise
rep("  for (const t of au) if (kw.test(t)) return { v: 'oui', t };",
    "  for (const t of au) if (kw.test(t) && !/administrations? publiques?/i.test(t)) return { v: 'oui', t };")

# 6. Lien vers le rapport Géorisques du site
rep("      if (s.siren) ct.push({ k: 'web', v: typeProprio(s) === 'collectivite'",
    "      if (s.risques && s.risques.url) ct.push({ k: 'web', v: 'Risques du site', uri: s.risques.url });\n      if (s.siren) ct.push({ k: 'web', v: typeProprio(s) === 'collectivite'")
rep("const t = r.liste.length ? r.liste.join(', ') + '.' : 'Aucun risque naturel ou technologique recensé à cette adresse.';",
    "const t = r.liste.length ? 'À l\\'adresse du site : ' + r.liste.join(', ').toLowerCase() + '.' : 'Aucun risque important identifié à l\\'adresse du site.';")
rep("s.risques && s.risques.ok ? (s.risques.liste.length ? s.risques.liste.slice(0, 3).join(', ') : 'Aucun recensé') : '–'",
    "s.risques && s.risques.ok ? (s.risques.liste.length ? s.risques.liste.slice(0, 3).join(', ') : 'Aucun important') : '–'")
open(p, 'w', encoding='utf-8').write(s); print('foncier v3 appliqué')
