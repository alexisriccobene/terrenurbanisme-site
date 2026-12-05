# Foncier entreprises v2 : règlement du PLU lu pour chaque site (activité admise, emprise, hauteur, reculs),
# risques Géorisques, prix des ventes réelles du secteur (DVF), comparatif des sites.
import sys, re, os
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n: print('ANCRE', c, old[:80]); sys.exit(1)
    s = s.replace(old, new)
ENR = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foncier_v2_enrich.js'), encoding='utf-8').read()
if 'async function enrichir(' in s: print('déjà appliqué'); sys.exit(1)

# 1. Fonctions d'enrichissement, avant le PDF
rep("// ---------- PDF ----------", ENR + "\n// ---------- PDF ----------")

# 2. Appel dans la génération
rep("const X = await secteur(row, depList, sites).catch((e: any) => { console.error('secteur', e); return {}; });",
    "const X: any = await secteur(row, depList, sites).catch((e: any) => { console.error('secteur', e); return {}; });\n"
    "    const E = await enrichir(row, sites, depList).catch((e: any) => { console.error('enrichir', e); return null; });\n"
    "    if (E) X.prix = E.prix;")

# 3. Textes des fiches
rep("  const ficheTxt = (f: any) =>",
r"""  const usageL = String(q.usage || '').trim();
  const eur = (v: number) => nb(v) + ' €';
  const eurT = (v: number) => v >= 1e6 ? String(Math.round(v / 1e5) / 10).replace('.', ',') + ' M€' : nb(Math.round(v / 1000)) + ' k€';
  const actTxt = (s: any) => {
    const v = s.reg && s.reg.verdict; if (!v || !usageL || /^autre$/i.test(usageL)) return '';
    const t = String(v.t || '').replace(/\s+/g, ' ').trim(), tc = t.length > 170 ? t.slice(0, 170).replace(/\s+\S*$/, '') + '…' : t;
    if (v.v === 'oui') return 'Autorisée : le règlement de la zone admet « ' + usageL.toLowerCase() + ' ».';
    if (v.v === 'cond') return 'Admise sous conditions : ' + tc;
    return 'Interdite dans cette zone (' + tc.replace(/^interdits?\s*:\s*/i, '') + '). Ce site ne convient pas, sauf évolution du PLU.';
  };
  const regTxt = (s: any) => {
    const r = s.reg; if (!r) return '';
    const t: string[] = [];
    if (r.emp != null) t.push('Emprise au sol : ' + r.emp + ' % maximum' + (r.empM2 ? ', soit ' + nb(r.empM2) + ' m² de construction au sol sur ce terrain' : '') + '.');
    else if (r.empLibre) t.push('Emprise au sol non limitée par le PLU.');
    if (r.haut != null) t.push('Hauteur : ' + String(r.haut).replace('.', ',') + ' m ' + r.hautType + '.');
    if (r.rv != null || r.rl != null) t.push('Reculs : ' + [r.rv != null ? String(r.rv).replace('.', ',') + ' m des voies' : '', r.rl != null ? String(r.rl).replace('.', ',') + ' m des limites' : ''].filter(Boolean).join(', ') + '.');
    if (r.ev != null) t.push('Espaces verts : ' + r.ev + ' % du terrain.');
    return t.join(' ');
  };
  const risqTxt = (s: any) => {
    const r = s.risques; if (!r || !r.ok) return '';
    const t = r.liste.length ? r.liste.join(', ') + '.' : 'Aucun risque naturel ou technologique recensé à cette adresse.';
    const ic = r.icpe ? ' ' + r.icpe + ' installation' + (r.icpe > 1 ? 's classées' : ' classée') + ' à moins de 1 km' + (r.seveso.length ? ', dont Seveso : ' + r.seveso.join(', ') : '') + '.' : '';
    return t + ic;
  };
  const PX: any = X.prix || null;
  const valTxt = (s: any) => {
    if (!PX) return '';
    if (s.bati && PX.loc) return 'Locaux d\'activité vendus dans le secteur : ' + eur(PX.loc.p25) + ' à ' + eur(PX.loc.p75) + ' le m². Ordre de grandeur pour ' + nb(s.bati) + ' m² bâtis : ' + eurT(s.bati * PX.loc.p25) + ' à ' + eurT(s.bati * PX.loc.p75) + '.';
    if (!s.bati && s.surface && PX.terr) return 'Terrains de plus de 1 000 m² vendus dans le secteur : ' + eur(PX.terr.p25) + ' à ' + eur(PX.terr.p75) + ' le m². Ordre de grandeur pour ce terrain : ' + eurT(s.surface * PX.terr.p25) + ' à ' + eurT(s.surface * PX.terr.p75) + ', à négocier selon la viabilisation.';
    return '';
  };
  const ficheTxt = (f: any) =>""")

# Zone : libellé long du PLU quand il est connu
rep("    const z = String(s.zone || '').trim();\n    if (!z) return",
    "    const z = String(s.zone || '').trim();\n    const zl = s.gpu && s.gpu.long && s.gpu.long.toUpperCase() !== z.toUpperCase() ? ' (' + s.gpu.long.replace(/\\s+/g, ' ').slice(0, 90) + ')' : '';\n    if (!z) return")
rep("if (s.activite) return 'Zone ' + z + ' : zone d", "if (s.activite) return 'Zone ' + z + zl + ' : zone d")
rep("if (/^\\d*\\s*AU/i.test(z)) return 'Zone ' + z + ' : zone à urbaniser. Constructible une fois la voirie et les réseaux réalisés, souvent par une opération d\\'ensemble. Vérifiez dans le règlement que votre activité y est admise.';",
    "if (/^\\d*\\s*AU/i.test(z)) return 'Zone ' + z + zl + ' : zone à urbaniser. Constructible une fois la voirie et les réseaux réalisés, souvent par une opération d\\'ensemble.' + (s.reg ? '' : ' Vérifiez dans le règlement que votre activité y est admise.');")
rep("if (/^U/i.test(z)) return 'Zone ' + z + ' : zone urbaine à dominante d\\'habitat ou mixte. Une activité n\\'y est admise que si le règlement l\\'autorise ; entrepôts et industries y sont souvent interdits.';",
    "if (/^U/i.test(z)) return 'Zone ' + z + zl + ' : zone urbaine à dominante d\\'habitat ou mixte.' + (s.reg ? '' : ' Une activité n\\'y est admise que si le règlement l\\'autorise ; entrepôts et industries y sont souvent interdits.');")

# 4. Lignes des fiches
rep("        ['Zone du PLU', zoneTxt(s), C.ink, F],\n",
    "        ['Zone du PLU', zoneTxt(s), C.ink, F],\n"
    "        ...(actTxt(s) ? [['Votre activité', actTxt(s), s.reg.verdict.v === 'non' ? C.non : s.reg.verdict.v === 'oui' ? C.ok : C.ink, s.reg.verdict.v === 'cond' ? F : B]] as any : []),\n"
    "        ...(regTxt(s) ? [['Règles du PLU', regTxt(s), C.ink, F]] as any : []),\n"
    "        ...(risqTxt(s) ? [['Risques', risqTxt(s), s.risques.liste.length || s.risques.seveso.length ? C.ink : C.ok, F]] as any : []),\n"
    "        ...(valTxt(s) ? [['Valeur indicative', valTxt(s), C.ink, F]] as any : []),\n")
# Verdict : activité interdite
rep("const pr = prio(s), vd = pr ? 'Piste prioritaire' : 'À étudier';",
    "const interdit = !!(s.reg && s.reg.verdict && s.reg.verdict.v === 'non'), pr = prio(s) && !interdit, vd = interdit ? 'Activité interdite' : pr ? 'Piste prioritaire' : 'À étudier';")
rep("pill(page, vd, M, y0 - TH - 8, pr ? C.okbg : C.soft2, pr ? C.ok : C.th);",
    "pill(page, vd, M, y0 - TH - 8, interdit ? C.nonbg : pr ? C.okbg : C.soft2, interdit ? C.non : pr ? C.ok : C.th);")

# 5. Comparatif en tête des fiches
rep("    const TW = 150, TH = 112, LW = 86;\n    TOP.forEach((s, i) => {",
r"""    {
      const vL = (s: any) => { const v = s.reg && s.reg.verdict && s.reg.verdict.v; return v === 'oui' ? 'Autorisée' : v === 'cond' ? 'Sous conditions' : v === 'non' ? 'Interdite' : '–'; };
      h3('Comparatif des sites');
      table([
        { label: 'N°', w: 0.05, bold: true }, { label: 'SITE', w: 0.22, bold: true }, { label: 'TERRAIN', w: 0.1 }, { label: 'ZONE', w: 0.09 },
        { label: usageL && !/^autre$/i.test(usageL) ? 'VOTRE ACTIVITÉ' : 'ACTIVITÉ', w: 0.13 }, { label: 'AU SOL (PLU)', w: 0.12 }, { label: 'RISQUES', w: 0.19 }, { label: 'DIST.', w: 0.1 }
      ], TOP.map((s, i) => [String(i + 1), parcL(s), s.surface ? nb(s.surface) + ' m²' : '–', s.zone || '–', vL(s),
        s.reg ? (s.reg.empM2 ? nb(s.reg.empM2) + ' m²' : s.reg.empLibre ? 'Non limitée' : '–') : '–',
        s.risques && s.risques.ok ? (s.risques.liste.length ? s.risques.liste.slice(0, 3).join(', ') : 'Aucun recensé') : '–', km(s.dist)]),
        { color: (r: any[], i: number) => i === 4 ? (r[4] === 'Interdite' ? C.non : r[4] === 'Autorisée' ? C.ok : null) : null });
      y -= 6;
    }
    const TW = 150, TH = 112, LW = 86;
    TOP.forEach((s, i) => {""")

# 6. Prix du secteur, avant les entreprises en liquidation
rep("  // =================== 04 ENTREPRISES EN LIQUIDATION ===================",
r"""  // =================== PRIX DU SECTEUR ===================
  if (PX && (PX.terr || PX.loc)) {
    section('Prix des terrains et des locaux du secteur', `Ventes réellement signées entre ${PX.annees} dans un rayon de ${q.rayon_km} km autour de ${commune}, d'après les actes enregistrés par la DGFiP (fichier DVF). Ce sont des prix de vente, pas des prix affichés.`);
    const tuile = (x: number, yt: number, w: number, titre: string, st: any) => {
      rrect(page, x, yt, w, 92, 12, { color: rgb(C.white), borderColor: rgb(C.ligne), borderWidth: 0.8 });
      page.drawText(clean(titre), { x: x + 14, y: yt - 20, size: 9, font: B, color: rgb(C.muet) });
      page.drawText(clean(eur(st.med) + ' / m²'), { x: x + 14, y: yt - 46, size: 20, font: B, color: rgb(C.t) });
      page.drawText(clean('prix médian · ' + eur(st.p25) + ' à ' + eur(st.p75) + ' pour la moitié des ventes'), { x: x + 14, y: yt - 64, size: 8, font: F, color: rgb(C.ink) });
      page.drawText(clean(nb(st.n) + ' vente' + (st.n > 1 ? 's' : '')), { x: x + 14, y: yt - 78, size: 8, font: F, color: rgb(C.muet) });
    };
    const lst = [PX.terr ? ['Terrains à bâtir de plus de 1 000 m²', PX.terr] : null, PX.loc ? ['Locaux d\'activité, entrepôts, commerces', PX.loc] : null].filter(Boolean) as any[];
    const w2 = lst.length > 1 ? (CW - 12) / 2 : CW;
    ensure(100); lst.forEach(([t, st], i) => tuile(M + i * (w2 + 12), y, w2, t, st)); y -= 108;
    const cols2 = [{ label: 'COMMUNE', w: 0.3, bold: true }, { label: 'DATE', w: 0.14 }, { label: 'SURFACE', w: 0.18 }, { label: 'PRIX', w: 0.2 }, { label: 'PRIX / M²', w: 0.18 }];
    const ligne = (x: any) => [String(x.commune || ''), dateF(x.date), nb(x.surf) + ' m²', eur(Math.round(x.val)), eur(Math.round(x.pm2))];
    if (PX.terrL && PX.terrL.length) { h3('Dernières ventes de terrains'); table(cols2, PX.terrL.map(ligne)); }
    if (PX.locL && PX.locL.length) { h3('Dernières ventes de locaux d\'activité'); table(cols2.map((c, i) => i === 2 ? { ...c, label: 'SURFACE BÂTIE' } : c), PX.locL.map(ligne)); }
    note('Ordre de grandeur pour préparer une négociation, pas une évaluation : le prix d\'un site dépend de sa viabilisation, de son accès, de son zonage et de l\'urgence du vendeur. Un bien vendu par un liquidateur se négocie souvent sous ces prix.');
  }

  // =================== 04 ENTREPRISES EN LIQUIDATION ===================""")

# 7. Méthode
rep("    ['Électricité', 'Postes électriques recensés dans OpenStreetMap.'],",
    "    ['Règles du PLU', 'Zone de chaque site lue sur le Géoportail de l\\'urbanisme ; règlement écrit de la zone analysé article par article (destinations interdites ou soumises à conditions, emprise au sol, hauteur, reculs, espaces verts).'],\n"
    "    ['Risques', 'Géorisques (ministère de la Transition écologique) : risques naturels et technologiques à l\\'adresse du site, installations classées dans un rayon de 1 km.'],\n"
    "    ['Prix', 'Demandes de valeurs foncières (DVF, DGFiP) des trois dernières années : ventes de terrains à bâtir d\\'au moins 1 000 m² et de locaux d\\'activité, dans le rayon de recherche.'],\n"
    "    ['Électricité', 'Postes électriques recensés dans OpenStreetMap.'],")

# 8. Synthèse : sites où l'activité est admise
rep("      [sites.filter(prio).length, 'pistes prioritaires'],",
    "      [sites.filter((s: any) => prio(s) && !(s.reg && s.reg.verdict && s.reg.verdict.v === 'non')).length, 'pistes prioritaires'], [usageL && !/^autre$/i.test(usageL) ? TOP.filter((s: any) => s.reg && s.reg.verdict && s.reg.verdict.v !== 'non').length : 0, 'sites où le PLU admet votre activité'],")
rep("const prio = (s: any) => enLiq(s)", "const prio = (s: any) => enLiq(s)")
open(p, 'w', encoding='utf-8').write(s); print('foncier v2 appliqué')
