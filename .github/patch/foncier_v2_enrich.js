
// ---------- Enrichissement des meilleurs sites : règlement du PLU, risques, prix du secteur ----------
const ACT_KW: Record<string, RegExp> = {
  'Logistique, entrepôt': /entrep[ôo]t|logisti|stockage|commerce de gros/i,
  'Industrie, production': /industri/i,
  'Artisanat': /artisanat/i,
  'Data center': /entrep[ôo]t|industri|centre de donn/i,
  'Commerce': /commerce de d[ée]tail|artisanat et commerce|\bcommerces?\b/i,
  'Bureaux': /bureaux?\b/i
};
const actKw = (u: string) => ACT_KW[u] || null;
// Verdict du règlement pour l'activité demandée : oui, cond (sous conditions), non, ou null (non précisé)
function verdictActivite(a: any, kw: RegExp | null) {
  if (!a || !kw) return null;
  const ic: string[] = (a.interdit_ou_conditionne || []).map((x: any) => String(x));
  const au: string[] = (a.autorise || []).map((x: any) => String(x));
  for (const t of ic) if (/^\s*interdit/i.test(t) && kw.test(t)) return { v: 'non', t };
  for (const t of ic) if (!/^\s*(interdit|dispositions g)/i.test(t) && kw.test(t)) return { v: /interdit/i.test(t) && !/admis|autoris|condition/i.test(t) ? 'non' : 'cond', t };
  for (const t of au) if (kw.test(t)) return { v: 'oui', t };
  if (au.some((t) => /non interdits ni (conditionn|soumis)/i.test(t))) return { v: 'oui', t: 'Les destinations qui ne sont ni interdites ni soumises à conditions sont autorisées.' };
  return null;
}
const nombre = (v: any) => typeof v === 'number' && isFinite(v) ? v : null;
async function zoneGPU(lat: number, lon: number) {
  const j = await getJ('https://apicarto.ign.fr/api/gpu/zone-urba?geom=' + encodeURIComponent(JSON.stringify({ type: 'Point', coordinates: [lon, lat] })), 20000);
  const f = j && j.features && j.features[0];
  if (!f) return null;
  const p = f.properties || {};
  return { lib: String(p.libelle || '').trim(), long: String(p.libelong || '').trim(), type: String(p.typezone || ''), partition: String(p.partition || '') };
}
async function lireAnalyses(partition: string) {
  const { data } = await admin.from('analyses_reglement').select('doc_key,zone,analysis').like('doc_key', partition + '/%').limit(1000);
  const m = new Map<string, any>();
  for (const x of data || []) {
    const a = x.analysis || {};
    if (a.zone_trouvee === false || !a.regles) continue;
    const z = String(x.zone || '').split('|')[0];
    const prev = m.get(z);
    if (!prev || String(x.zone).includes('|v2')) m.set(z, a);
  }
  return m;
}
async function risquesSite(lat: number, lon: number, log = false) {
  const out: string[] = [];
  const j = await getJ(`https://georisques.gouv.fr/api/v1/resultats_rapport_risque?latlon=${lon},${lat}`, 25000);
  if (log) console.log('georisques', JSON.stringify(j || {}).slice(0, 1800));
  if (j) for (const g of ['risquesNaturels', 'risquesTechnologiques']) {
    const R = j[g] || {};
    for (const k of Object.keys(R)) {
      const v = R[k]; if (!v || v.present !== true) continue;
      const st = String(v.libelleStatutAdresse || v.libelleStatutCommune || '');
      if (/non (concern|expos)|absence|aucun/i.test(st)) continue;
      const lab = String(v.libelle || k).replace(/\s+/g, ' ').trim();
      if (lab && !out.includes(lab)) out.push(lab);
    }
  }
  const ic = await getJ(`https://georisques.gouv.fr/api/v1/installations_classees?latlon=${lon},${lat}&rayon=1000&page=1&page_size=100`, 20000);
  if (log) console.log('icpe', JSON.stringify(ic || {}).slice(0, 900));
  const L = (ic && ic.data) || [];
  const seveso = L.filter((x: any) => /seveso/i.test(String(x.statutSeveso || '')) && !/non seveso/i.test(String(x.statutSeveso || '')));
  return { liste: out, icpe: L.length, seveso: seveso.map((x: any) => String(x.raisonSociale || '').trim()).filter(Boolean).slice(0, 3), ok: !!j };
}
// Ventes réelles (DVF, data.gouv) : terrains à bâtir et locaux d'activité dans le rayon de recherche
async function prixSecteur(q: any, depList: string[]) {
  const y0 = new Date().getFullYear(), dLat = q.rayon_km / 111, dLon = q.rayon_km / (111 * Math.cos(q.lat * Math.PI / 180));
  const muts = new Map<string, any>();
  for (const dep of depList.slice(0, 4)) for (const yr of [y0 - 1, y0 - 2, y0 - 3]) {
    try {
      const r = await fetch(`https://files.data.gouv.fr/geo-dvf/latest/csv/${yr}/departements/${dep}.csv.gz`, { signal: AbortSignal.timeout(240000) });
      if (!r.ok || !r.body) { console.log('dvf', dep, yr, r.status); continue; }
      const rd = r.body.pipeThrough(new DecompressionStream('gzip')).pipeThrough(new TextDecoderStream()).getReader();
      let buf = '', H: string[] | null = null, n = 0;
      const ix: any = {};
      const ligne = (l: string) => {
        if (!H) { H = l.split(','); H.forEach((h, i) => ix[h] = i); return; }
        const c = l.split(',');
        const la = Number(c[ix.latitude]), lo = Number(c[ix.longitude]);
        if (!(Math.abs(la - q.lat) <= dLat && Math.abs(lo - q.lon) <= dLon)) return;
        if (c[ix.nature_mutation] !== 'Vente') return;
        const id = c[ix.id_mutation], val = Number(c[ix.valeur_fonciere]);
        if (!(val > 0)) return;
        let m = muts.get(id);
        if (!m) { m = { id, date: c[ix.date_mutation], val, commune: c[ix.nom_commune], lat: la, lon: lo, locaux: 0, act: 0, sbat: 0, ab: 0, sterr: 0, parcelles: new Set() }; muts.set(id, m); }
        const tl = c[ix.type_local], pid = c[ix.id_parcelle];
        if (tl) { const kl = 'L' + pid + '|' + tl + '|' + c[ix.surface_reelle_bati] + '|' + c[ix.lot1_numero]; if (!m.parcelles.has(kl)) { m.parcelles.add(kl); m.locaux++; if (/industriel/i.test(tl)) { m.act++; m.sbat += Number(c[ix.surface_reelle_bati]) || 0; } } }
        const kc = 'C' + pid + '|' + c[ix.code_nature_culture] + '|' + c[ix.code_nature_culture_speciale] + '|' + c[ix.surface_terrain];
        if (pid && c[ix.surface_terrain] && !m.parcelles.has(kc)) { m.parcelles.add(kc); const st = Number(c[ix.surface_terrain]) || 0; m.sterr += st; if (c[ix.code_nature_culture] === 'AB') m.ab += st; }
        n++;
      };
      for (;;) {
        const { value, done } = await rd.read();
        if (done) break;
        buf += value;
        let k: number;
        while ((k = buf.indexOf('\n')) >= 0) { ligne(buf.slice(0, k)); buf = buf.slice(k + 1); }
      }
      if (buf) ligne(buf);
      console.log('dvf', dep, yr, 'lignes retenues', n);
    } catch (e) { console.error('dvf', dep, yr, String(e).slice(0, 120)); }
  }
  const terr: any[] = [], loc: any[] = [];
  for (const m of muts.values()) {
    if (hav(q.lat, q.lon, m.lat, m.lon) > q.rayon_km) continue;
    if (m.locaux === 0 && m.ab >= 1000 && m.ab >= m.sterr * 0.8) terr.push({ ...m, pm2: m.val / m.sterr, surf: m.sterr });
    if (m.act === 1 && m.locaux === 1 && m.sbat >= 100) loc.push({ ...m, pm2: m.val / m.sbat, surf: m.sbat });
  }
  const stat = (L: any[]) => {
    const v = L.map((x) => x.pm2).filter((x) => x > 0 && isFinite(x)).sort((a, b) => a - b);
    if (v.length < 3) return null;
    const qt = (p: number) => v[Math.min(v.length - 1, Math.max(0, Math.round(p * (v.length - 1))))];
    return { n: v.length, med: qt(0.5), p25: qt(0.25), p75: qt(0.75) };
  };
  const recent = (L: any[]) => L.slice().sort((a, b) => String(b.date).localeCompare(String(a.date))).slice(0, 8).map((x) => ({ commune: x.commune, date: x.date, surf: x.surf, val: x.val, pm2: x.pm2 }));
  return { terr: stat(terr), loc: stat(loc), terrL: recent(terr.filter((x) => x.pm2 > 1)), locL: recent(loc), annees: `${y0 - 3}-${y0 - 1}` };
}
async function enrichir(q: any, sites: any[], depList: string[]) {
  const t0 = Date.now(), K = sites.slice(0, 30), kw = actKw(String(q.usage || ''));
  // 1. Zone exacte du PLU (Géoportail de l'urbanisme)
  for (let i = 0; i < K.length; i += 6) await Promise.all(K.slice(i, i + 6).map(async (s: any) => { const z = await zoneGPU(s.lat, s.lon).catch(() => null); if (z) { s.gpu = z; if (z.lib) s.zone = z.lib; } }));
  // 2. Règlement de chaque zone : analyses existantes, sinon analyse demandée et attendue
  const parts = [...new Set(K.map((s: any) => s.gpu && s.gpu.partition).filter(Boolean))] as string[];
  const A = new Map<string, Map<string, any>>();
  for (const p of parts) A.set(p, await lireAnalyses(p));
  const manque = new Map<string, any>();
  for (const s of K) { const g = s.gpu; if (!g || !g.partition || !g.lib || !/^(U|AUc)/i.test(g.type)) continue; if (!A.get(g.partition)?.has(g.lib)) { const k = g.partition + '|' + g.lib; if (!manque.has(k)) manque.set(k, s); } }
  const SU = (Deno.env.get('SUPABASE_URL') || '').replace(/\/$/, ''), SK = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || '';
  if (manque.size && Deno.env.get('TU_LOCAL')) {
    let n = 0;
    for (const [k, s] of manque) {
      if (n >= 12) break;
      const id = String(s.id || '');
      const parcelle = { insee: id.slice(0, 5), section: String(s.section || id.slice(8, 10)).replace(/^0+(?=[A-Z])/, ''), numero: String(s.numero || id.slice(10)), commune: String(s.commune || '') };
      try { const r = await fetch(SU + '/functions/v1/stripe-webhook?zones_regles=1', { method: 'POST', headers: { Authorization: 'Bearer ' + SK, 'content-type': 'application/json' }, body: JSON.stringify({ parcelle }), signal: AbortSignal.timeout(60000) }); console.log('analyse demandée', k, r.status); n++; } catch (e) { console.error('analyse', k, String(e).slice(0, 100)); }
      await new Promise((r) => setTimeout(r, 8000));
    }
    const fin = Date.now() + 22 * 60000;
    while (Date.now() < fin) {
      await new Promise((r) => setTimeout(r, 45000));
      for (const p of parts) A.set(p, await lireAnalyses(p));
      const rest = [...manque.keys()].filter((k) => { const [p, z] = k.split('|'); return !A.get(p)?.has(z); });
      console.log('règles reçues', manque.size - rest.length, '/', manque.size);
      if (!rest.length) break;
    }
  }
  // 3. Lecture du règlement pour chaque site
  for (const s of K) {
    const g = s.gpu; const a = g && A.get(g.partition)?.get(g.lib);
    if (!a) continue;
    const ch = a.chiffres || {}, R: any = {};
    for (const r of a.regles || []) R[r.critere] = String(r.regle || '');
    const emp = nombre(ch.emprise_sol_max_pct), hf = nombre(ch.hauteur_facade_max_m), hft = nombre(ch.hauteur_faitage_max_m);
    s.reg = {
      verdict: verdictActivite(a, kw),
      emp, empLibre: emp == null && /non r[ée]glement|sans objet|n.est pas r[ée]glement/i.test(R['Emprise au sol'] || ''),
      empM2: emp != null && s.surface ? Math.round(s.surface * emp / 100) : null,
      haut: hf ?? hft, hautType: hf != null ? 'à l\'égout du toit' : hft != null ? 'au faîtage' : '',
      rv: nombre(ch.recul_voies_m), rl: nombre(ch.recul_limites_min_m), ev: nombre(ch.espaces_verts_min_pct),
      caractere: String(a.caractere || '').slice(0, 400)
    };
    const v = s.reg.verdict && s.reg.verdict.v;
    if (v === 'non') s.score -= 80; else if (v === 'oui') s.score += 15; else if (v === 'cond') s.score += 5;
  }
  // 4. Risques (Géorisques) des 20 premiers
  const R20 = sites.slice().sort((a, b) => b.score - a.score).slice(0, 20);
  for (let i = 0; i < R20.length; i += 4) await Promise.all(R20.slice(i, i + 4).map(async (s: any, k: number) => { s.risques = await risquesSite(s.lat, s.lon, i + k === 0).catch(() => null); }));
  // 5. Prix du secteur (ventes réelles)
  const prix = await prixSecteur(q, depList).catch((e) => { console.error('prix', e); return null; });
  sites.sort((a, b) => b.score - a.score);
  console.log('enrichissement', { zones: manque.size, analyses: K.filter((s: any) => s.reg).length, ms: Date.now() - t0, prix: prix && { terr: prix.terr, loc: prix.loc } });
  return { prix };
}
