// Modèles des e-mails de prospection TerrenUrbanisme (un par cible) : courts, visuels, orientés abonnement
const PROSPECT_TPL = (() => {
  const H = v => String(v == null ? '' : v).replace(/[<>&"]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]));
  const SITE_ = 'https://terrenurbanisme.com';
  const utm = (u, c) => SITE_ + u + (u.includes('?') ? '&' : '?') + 'utm_source=prospection&utm_medium=email&utm_campaign=' + c;
  const T = {
    agence: { objet: 'Ce terrain est-il constructible ? Répondez en 3 minutes', pre: 'Le rapport d\'urbanisme à votre logo, prêt en 3 minutes. Dès 19,90 € par mois.', eyebrow: 'Agences immobilières', titre: 'Vendez vos terrains en connaissant leur constructibilité', salut: 'Bonjour,', accroche: 'Zone du PLU, risques, servitudes, ventes du secteur : un rapport de 45 pages à votre nom, prêt en 3 minutes.', points: ['Votre logo et votre conseiller en couverture', 'Votre avis de valeur intégré au rapport', 'Envoyé au client en un clic'], page: '/agences-immobilieres.html', label: 'Voir l\'offre agences', camp: 'agences', video: 'agences' },
    mandataire: { objet: 'Un rapport d\'urbanisme à votre nom pour chaque mandat', pre: 'Le niveau d\'une grande enseigne, dès 19,90 € par mois.', eyebrow: 'Agents immobiliers indépendants', titre: 'Chaque mandat, sécurisé et à votre nom', salut: 'Bonjour,', accroche: 'Zone du PLU, risques, servitudes, ventes du secteur : un rapport de 45 pages à votre nom, prêt en 3 minutes.', points: ['Votre nom, votre photo et vos coordonnées en couverture', 'Votre avis de valeur intégré au rapport', 'Envoyé au client en un clic'], page: '/agences-immobilieres.html', label: 'Voir l\'offre', camp: 'mandataires', video: 'agences' },
    notaire: { objet: 'Maître, l\'urbanisme d\'un terrain en 3 minutes', pre: 'PLU, servitudes, risques et loi Littoral, sources officielles citées.', eyebrow: 'Notaires', titre: 'Tout l\'urbanisme de la parcelle, avant le compromis', salut: 'Maître,', accroche: 'Zone du PLU, servitudes, risques, loi Littoral : un rapport de 45 pages, sources officielles citées, prêt en 3 minutes.', points: ['Sécurise votre devoir de conseil', 'Complète le certificat d\'urbanisme, sans délai', 'À votre logo, à remettre à vos clients'], page: '/notaires.html', label: 'Voir l\'offre notaires', camp: 'notaires', video: 'rapport' },
    diagnostiqueur: { objet: 'Un service de plus à facturer à chaque diagnostic', pre: 'Les risques et l\'urbanisme du bien en 3 minutes, dès 19,90 € par mois.', eyebrow: 'Diagnostiqueurs immobiliers', titre: 'Les risques et l\'urbanisme du bien, en 3 minutes', salut: 'Bonjour,', accroche: 'Risques naturels et technologiques, argiles, radon, zone du PLU : un rapport complet à remettre avec vos diagnostics.', points: ['Un service de plus à facturer à vos clients', 'Données officielles, à jour', 'À votre logo et vos coordonnées'], page: '/diagnostiqueurs.html', label: 'Voir l\'offre diagnostiqueurs', camp: 'diagnostiqueurs', video: 'rapport' },
    architecte: { objet: 'Les règles de la parcelle, avant la première esquisse', pre: 'Emprise, hauteurs, reculs, ABF et risques en 3 minutes.', eyebrow: 'Architectes', titre: 'Le cadre réglementaire du projet, avant la première esquisse', salut: 'Bonjour,', accroche: 'Emprise, hauteurs, reculs, ABF, risques : le règlement de la zone lu pour vous, avec les extraits officiels.', points: ['Extraits du règlement de la zone', 'Surface constructible et esquisse d\'implantation', 'Ensoleillement mois par mois'], page: '/architectes.html', label: 'Voir l\'offre architectes', camp: 'architectes', video: 'rapport' },
    geometre: { objet: 'Qualifiez un terrain avant de vous déplacer', pre: 'Zone, reculs, accès, servitudes et implantation en 3 minutes.', eyebrow: 'Géomètres-experts', titre: 'Qualifiez chaque terrain avant de vous déplacer', salut: 'Bonjour,', accroche: 'Zone, reculs, accès, servitudes, risques et esquisse d\'implantation : tout l\'urbanisme de la parcelle en 3 minutes.', points: ['Division : règles de la zone et accès vérifiés', 'Surface constructible et esquisse d\'implantation', 'À votre logo, à remettre au client'], page: '/geometres.html', label: 'Voir l\'offre géomètres', camp: 'geometres', video: 'rapport' },
    expert: { objet: 'Vos expertises : l\'urbanisme de la parcelle en 3 minutes', pre: 'PLU, servitudes, risques et ventes réelles du secteur.', eyebrow: 'Experts immobiliers', titre: 'Une constructibilité bien évaluée, une expertise solide', salut: 'Bonjour,', accroche: 'Zone du PLU, servitudes, risques et ventes comparables du secteur : un rapport de 45 pages, sources officielles citées.', points: ['Sources officielles à joindre en annexe', 'Extraits du règlement pour justifier vos hypothèses', 'Ventes comparables autour de la parcelle'], page: '/tarifs.html#pro', label: 'Voir les abonnements', camp: 'experts', video: 'rapport' },
    mairie: { objet: '« Mon terrain est-il constructible ? » : la réponse, sur le site de la mairie', pre: 'Moins d\'appels au service urbanisme, des habitants mieux informés.', eyebrow: 'Communes', titre: 'Le rapport d\'urbanisme de chaque parcelle, depuis le site de la mairie', salut: 'Madame, Monsieur,', accroche: 'Vos habitants obtiennent en quelques minutes le rapport complet de leur parcelle, aux couleurs de la commune.', points: ['Moins d\'appels au service urbanisme', 'Logo et coordonnées de la mairie', 'Un espace pour suivre chaque demande'], page: '/mairies.html', label: 'Découvrir l\'offre communale', camp: 'mairies', video: 'mairies', mairie: true },
  };
  const btn = (href, t) => `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 26px"><tr><td align="center" style="background:#A3462C;border-radius:14px"><a href="${href}" style="display:block;padding:16px 20px;color:#ffffff;text-decoration:none;font-weight:700;font-size:17px">${t}</a></td></tr></table>`;
  const img = (href, src, alt, r) => `<a href="${href}" style="display:block;text-decoration:none"><img src="${SITE_}${src}" width="540" alt="${H(alt)}" style="display:block;width:100%;max-width:540px;height:auto;border:0;border-radius:${r || 14}px"></a>`;
  function build(cible, c) {
    const t = T[cible] || T.agence; c = c || {};
    const stop = c.stop || '#';
    const page = utm(t.page, t.camp), ex = utm('/exemple.html', t.camp), tarifs = utm('/tarifs.html#pro', t.camp);
    const vid = t.video === 'agences' ? [utm('/video-agences.html', t.camp), '/assets/mail/mail-video-agences.jpg', 'La démonstration en vidéo (2 min)'] : t.video === 'mairies' ? [utm('/video-mairies.html', t.camp), '/assets/videos/mairies.jpg', 'La présentation en vidéo'] : [utm('/video-rapport.html', t.camp), '/assets/mail/mail-video.jpg', 'Le rapport en vidéo'];
    const pts = t.points.map(x => `<tr><td valign="top" width="26" style="padding:0 0 10px;color:#2E7D4F;font-weight:800;font-size:17px">✓</td><td style="padding:0 0 10px;font-size:16px;font-weight:700;line-height:1.4">${H(x)}</td></tr>`).join('');
    const prix = t.mairie ? '' : `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#2A1D17;border-radius:16px;margin:0 0 26px"><tr><td align="center" style="padding:26px 22px 8px;color:#F6EEE9"><p style="margin:0 0 4px;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#E8987A;font-weight:700">Abonnement sans engagement</p><p style="margin:0;font-size:34px;font-weight:800;line-height:1.2">Dès 19,90 € <span style="font-size:18px;font-weight:600">/ mois</span></p><p style="margin:8px 0 18px;font-size:14.5px;line-height:1.5;color:#E9DDD5">5&nbsp;rapports par mois · jusqu'à 2,33&nbsp;€ le&nbsp;rapport<br>Rapports non utilisés cumulables sur 12&nbsp;mois</p></td></tr><tr><td style="padding:0 22px 22px">${btn(tarifs, 'Voir les abonnements').replace('margin:0 0 26px', 'margin:0')}</td></tr></table>`;
    const corps = `<p style="margin:0 0 6px;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#A3462C">${H(t.eyebrow)}</p><h1 style="font-size:26px;line-height:1.25;margin:0 0 12px;color:#2A1D17">${H(t.titre)}</h1><p style="font-size:16px;line-height:1.55;margin:0 0 6px;color:#4A3B33">${H(t.salut)}</p><p style="font-size:16px;line-height:1.55;margin:0 0 20px;color:#4A3B33">${H(t.accroche)}</p>`
      + `<div style="margin:0 0 18px">${img(ex, '/assets/img/email-exemple-rapport.jpg', 'Exemple de rapport TerrenUrbanisme')}</div>`
      + btn(page, H(t.label) + ' →')
      + `<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 20px">${pts}</table>`
      + `<p style="margin:0 0 10px;font-size:17px;font-weight:800;color:#2A1D17">Dans chaque rapport</p><div style="margin:0 0 26px">${img(ex, '/assets/mail/mail-contenu.jpg', 'Zonage, implantation, ensoleillement, verdict')}</div>`
      + prix
      + `<div style="margin:0 0 8px">${img(vid[0], vid[1], vid[2])}</div>`;
    const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${H(t.objet)}</title></head><body style="margin:0;background:#F9F2EE;font-family:Helvetica,Arial,sans-serif;color:#2A1D17"><div style="display:none;max-height:0;overflow:hidden;opacity:0">${H(t.pre)}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#F9F2EE;padding:20px 8px"><tr><td align="center"><table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#fff;border:1px solid #EFE6DF;border-radius:18px;overflow:hidden">
<tr><td style="background:#2A1D17;padding:16px 30px"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td><img src="${SITE_}/apple-touch-icon.png" width="32" height="32" alt="" style="display:block;border-radius:8px"></td><td style="padding-left:12px;font-size:18px;font-weight:700;color:#F6EEE9">TerrenUrbanisme</td></tr></table></td></tr>
<tr><td style="padding:26px 30px 18px">${corps}</td></tr>
<tr><td style="padding:16px 30px 20px;background:#FBF8F6;border-top:1px solid #EFE6DF;font-size:12.5px;line-height:1.7;color:#8A7D74"><a href="${SITE_}/?utm_source=prospection&amp;utm_medium=email" style="color:#A3462C;font-weight:700;text-decoration:none">terrenurbanisme.com</a> · contact@terrenurbanisme.com<br>TerrenUrbanisme · SIREN 898 332 473<br>Vous recevez ce message en tant que professionnel. <a href="${stop}" style="color:#8A7D74">Ne plus recevoir nos messages</a></td></tr></table></td></tr></table></body></html>`;
    const txt = `${t.salut}\n\n${t.titre}\n\n${t.accroche}\n\n${t.points.map(x => '- ' + x).join('\n')}\n\n${t.label} : ${page}\nExemple de rapport : ${ex}\n` + (t.mairie ? '' : `\nAbonnement sans engagement dès 19,90 € par mois (5 rapports), rapports non utilisés cumulables sur 12 mois : ${tarifs}\n`) + `\nLa vidéo : ${vid[0]}\n\nBien cordialement,\nL'équipe TerrenUrbanisme\ncontact@terrenurbanisme.com · terrenurbanisme.com\n\nNe plus recevoir nos messages : ${stop}`;
    return { objet: t.objet, html, txt };
  }
  return { build, cibles: Object.keys(T) };
})();

// Copie du message dans le dossier « Envoyés » de la boîte (IMAP), pour le retrouver comme un envoi normal
async function imapEnvoyes(raw) {
  if (!raw) return;
  const user = Deno.env.get('SMTP_USER') || 'contact@terrenurbanisme.com', pass = Deno.env.get('SMTP_PASSWORD') || '';
  const host = Deno.env.get('IMAP_HOST') || 'ssl0.ovh.net';
  const enc = new TextEncoder(), dec = new TextDecoder();
  const conn = await Deno.connectTls({ hostname: host, port: 993 });
  let buf = '';
  const until = async (re) => { const b = new Uint8Array(8192); for (let i = 0; i < 400; i++) { const m = buf.match(re); if (m) { const out = buf; buf = ''; return out; } const n = await conn.read(b); if (n === null) throw new Error('IMAP fermé'); buf += dec.decode(b.subarray(0, n)); } throw new Error('IMAP délai'); };
  const q = v => '"' + String(v).replace(/\\/g, '\\\\').replace(/"/g, '\\"') + '"';
  try {
    await until(/^\* OK/m);
    await conn.write(enc.encode('a1 LOGIN ' + q(user) + ' ' + q(pass) + '\r\n')); const r1 = await until(/^a1 (OK|NO|BAD)/m); if (!/^a1 OK/m.test(r1)) throw new Error('IMAP connexion');
    await conn.write(enc.encode('a2 LIST "" "*"\r\n')); const r2 = await until(/^a2 (OK|NO|BAD)/m);
    const L = r2.split('\r\n').filter(l => l.startsWith('* LIST'));
    const nom = l => { const m = l.match(/"([^"]*)"\s*$/) || l.match(/ (\S+)\s*$/); return m ? m[1] : ''; };
    let f = L.find(l => /\\Sent/i.test(l)); f = f ? nom(f) : (L.map(nom).find(n => /^(INBOX[./])?(sent|envoy|éléments envoyés|sent items|sent messages)/i.test(n)) || 'Sent');
    const body = enc.encode(raw.replace(/\r\n\.\r\n$/, '\r\n'));
    await conn.write(enc.encode('a3 APPEND ' + q(f) + ' (\\Seen) {' + body.length + '}\r\n')); await until(/^\+/m);
    await conn.write(body); await conn.write(enc.encode('\r\n')); const r3 = await until(/^a3 (OK|NO|BAD)/m); if (!/^a3 OK/m.test(r3)) throw new Error('IMAP copie refusée');
    try { await conn.write(enc.encode('a4 LOGOUT\r\n')); } catch (e) {}
  } finally { try { conn.close(); } catch (e) {} }
}
// ---------- Prospection directe : un e-mail à la fois depuis contact@terrenurbanisme.com ----------
async function prospCfg() { const { data } = await admin.from('prospection_cfg').select('*').eq('id', 1).maybeSingle(); return data; }
function heureParis() { const p = new Intl.DateTimeFormat('fr-FR', { timeZone: 'Europe/Paris', hour: '2-digit', minute: '2-digit', weekday: 'short', hour12: false }).formatToParts(new Date()); const g = t => (p.find(x => x.type === t) || {}).value || ''; return { h: Number(g('hour')) + Number(g('minute')) / 60, j: g('weekday') }; }
async function prospEnvoyer(P, cfg, test) {
  const stop = SITE + '/desinscription/' + P.token;
  const video = P.cible === 'mairie' ? cfg.video_mairies : cfg.video_agences;
  const m = PROSPECT_TPL.build(P.cible, { stop, video: video || null, societe: P.societe, ville: P.ville });
  const to = test ? test : P.email;
  await smtpSimple([to], m.objet, m.txt, m.html, ['List-Unsubscribe: <' + stop + '>', 'Reply-To: contact@terrenurbanisme.com']);
  try { await imapEnvoyes(globalThis.__dernierMail); } catch (e) { console.warn('copie envoyés', String(e && e.message || e).slice(0, 160)); }
  return m.objet;
}
async function handleProspection(req, url) {
  const cfg = await prospCfg(); if (!cfg || !safeEq(String(url.searchParams.get('k') || ''), cfg.cle)) return jres({ error: 'cle' }, 403);
  const op = url.searchParams.get('prospection');
  if (op === 'test') {
    // Envoi d'essai : uniquement vers la boîte TerrenUrbanisme
    const out = [];
    for (const c of PROSPECT_TPL.cibles) out.push(await prospEnvoyer({ cible: c, token: '00000000-0000-0000-0000-000000000000', email: 'contact@terrenurbanisme.com' }, cfg, 'contact@terrenurbanisme.com'));
    return jres({ ok: true, envoyes: out });
  }
  if (op === 'import') {
    const tok = Deno.env.get('GITHUB_TOKEN'); if (!tok) return jres({ error: 'token' }, 500);
    const r = await fetch('https://api.github.com/repos/alexisriccobene/terrenurbanisme-brevo/contents/export/contacts.csv', { headers: { Authorization: 'Bearer ' + tok, Accept: 'application/vnd.github.raw', 'User-Agent': 'TerrenUrbanisme' } });
    if (!r.ok) return jres({ error: 'github ' + r.status }, 502);
    const lines = (await r.text()).split(/\r?\n/).filter(Boolean); lines.shift();
    const parse = l => { const o = []; let cur = '', q = false; for (const ch of l) { if (ch === '"') q = !q; else if (ch === ',' && !q) { o.push(cur); cur = ''; } else cur += ch; } o.push(cur); return o; };
    const CIB = [['mandataire', 'mandataire'], ['mairie', 'mairie'], ['agence', 'agence'], ['expert', 'expert'], ['notaire', 'notaire'], ['diagnost', 'diagnostiqueur'], ['géom', 'geometre'], ['architect', 'architecte'], ['artisan', 'artisan'], ['courtier', 'courtier']];
    const PR = { geometre: 1, architecte: 1, diagnostiqueur: 1, mandataire: 1, notaire: 2, expert: 2, agence: 3, mairie: 9 };
    const rows = lines.map(parse).filter(a => /@/.test(a[0] || '')).map(a => { const ls = (a[1] || '').toLowerCase(); const c = (CIB.find(x => ls.includes(x[0])) || [0, 'autre'])[1]; return { email: a[0].trim().toLowerCase(), cible: c, listes: a[1] || null, societe: a[2] || null, ville: a[3] || null, departement: a[4] || null, priorite: PR[c] || 5, statut: a[7] === '1' ? 'stop' : 'attente' }; });
    let n = 0; for (let i = 0; i < rows.length; i += 500) { const { error } = await admin.from('prospects').upsert(rows.slice(i, i + 500), { onConflict: 'email', ignoreDuplicates: true }); if (error) return jres({ error: error.message, fait: n }, 500); n += Math.min(500, rows.length - i); }
    return jres({ ok: true, lignes: rows.length });
  }
  if (op !== 'tick') return jres({ error: 'op' }, 400);
  if (!cfg.actif) return jres({ ok: true, pause: true });
  const { h, j } = heureParis();
  if (/^(sam|dim)/i.test(j) || h < Number(cfg.heure_debut) || h >= Number(cfg.heure_fin)) return jres({ ok: true, hors_horaires: true });
  if (Math.random() > Number(cfg.proba)) return jres({ ok: true, attente: true });
  const debut = new Date(); debut.setUTCHours(0, 0, 0, 0);
  const { count } = await admin.from('prospects').select('email', { count: 'exact', head: true }).gte('envoye_le', debut.toISOString());
  if ((count || 0) >= cfg.quota_jour) return jres({ ok: true, quota: count });
  const { data: L } = await admin.from('prospects').select('*').eq('statut', 'attente').in('cible', cfg.cibles || []).order('priorite', { ascending: true }).limit(30);
  if (!L || !L.length) return jres({ ok: true, vide: true });
  const P = L[Math.floor(Math.random() * L.length)];
  const { data: lock } = await admin.from('prospects').update({ statut: 'envoi', envoye_le: new Date().toISOString() }).eq('email', P.email).eq('statut', 'attente').select('email');
  if (!lock || !lock.length) return jres({ ok: true, concurrence: true });
  try { await prospEnvoyer(P, cfg, null); await admin.from('prospects').update({ statut: 'envoye' }).eq('email', P.email); return jres({ ok: true, envoye: P.cible }); }
  catch (e) { const m = String(e && e.message || e).slice(0, 200); await admin.from('prospects').update({ statut: 'erreur', erreur: m }).eq('email', P.email); console.error('prospection', m); return jres({ ok: false, erreur: m }); }
}
async function handleDesinscription(tok) {
  const page = (t) => new Response(`<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TerrenUrbanisme</title></head><body style="margin:0;background:#F9F2EE;font-family:Helvetica,Arial,sans-serif;color:#2A1D17;display:flex;min-height:100vh;align-items:center;justify-content:center;padding:20px"><div style="max-width:460px;background:#fff;border:1px solid #EFE6DF;border-radius:18px;padding:32px;text-align:center"><p style="font-size:20px;font-weight:700;margin:0 0 10px">TerrenUrbanisme</p><p style="font-size:15px;line-height:1.6;margin:0">${t}</p></div></body></html>`, { headers: { 'content-type': 'text/html; charset=utf-8' } });
  if (!/^[0-9a-f-]{36}$/.test(tok)) return page('Lien invalide.');
  await admin.from('prospects').update({ statut: 'stop', stop_le: new Date().toISOString() }).eq('token', tok);
  return page('C\'est noté : vous ne recevrez plus nos messages.');
}
