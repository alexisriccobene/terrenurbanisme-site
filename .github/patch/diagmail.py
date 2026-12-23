"""Diagnostic : envoi immédiat du résultat par e-mail (?diagmail=1) ; relance J+1 remplacée par un modèle court et visuel à -10 %."""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, ('ancre', a[:90], s.count(a))
    s = s.replace(a, b)

COMMON = r'''
// ---------- Modèle commun des e-mails courts (diagnostic, relance) ----------
const MF = "font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;";
function mailCadre(titre: string, pre: string, corps: string, des: string) {
  const T = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"';
  return '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="x-apple-disable-message-reformatting"><meta name="format-detection" content="telephone=no,address=no,email=no"><title>' + escH(titre) + '</title></head><body style="margin:0;padding:0;background:#F4EFEC">'
    + '<div style="display:none;max-height:0;overflow:hidden">' + escH(pre) + '</div>'
    + T + ' bgcolor="#F4EFEC"><tr><td align="center" style="padding:20px 10px">'
    + T + ' style="max-width:600px;background:#FFFFFF;border-radius:22px;overflow:hidden">'
    + '<tr><td align="center" style="padding:26px 24px 12px"><img src="' + REM_SITE + '/assets/presse/terrenurbanisme-logo.png" width="170" alt="TerrenUrbanisme" style="display:block;width:170px;max-width:55%;height:auto;border:0"></td></tr>'
    + '<tr><td style="padding:10px 28px 8px;' + MF + 'color:#2A1D17">' + corps + '</td></tr>'
    + '<tr><td align="center" style="padding:18px 24px;background:#FBF8F6;border-top:1px solid #EFE6DF;' + MF + 'font-size:12.5px;line-height:1.7;color:#8A7D74">terrenurbanisme.com · contact@terrenurbanisme.com<br>TerrenUrbanisme · SIREN 898 332 473 · <a href="' + des + '" style="color:#8A7D74;text-decoration:underline">Se désabonner</a></td></tr>'
    + '</table></td></tr></table></body></html>';
}
function mailBtn(href: string, t: string) {
  return '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 14px"><tr><td align="center" bgcolor="#A3462C" style="border-radius:14px"><a href="' + href + '" style="display:block;padding:17px 18px;' + MF + 'font-size:17px;font-weight:bold;color:#FFFFFF;text-decoration:none;border-radius:14px">' + t + '</a></td></tr></table>';
}
'''

RELANCE = r'''function relanceMail(tk: string, r: any) {
  const lien = REM_SITE + '/offre.html?r=' + encodeURIComponent(tk);
  const des = REM_SITE + '/desinscription.html?r=' + encodeURIComponent(tk);
  const parc = r.commune && r.section && r.numero ? escH(r.commune) + ' · section ' + escH(r.section) + ' · parcelle ' + escH(r.numero) : '';
  const corps = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#FBEEE8" style="margin:4px 0 20px;border-radius:20px"><tr><td align="center" style="padding:26px 18px;' + MF + '">'
    + '<div style="font-size:24px;font-weight:bold;line-height:1.25;color:#2A1D17">Votre terrain cache-t-il une mauvaise surprise&nbsp;?</div>'
    + '<table role="presentation" cellpadding="0" cellspacing="0" border="0" align="center" style="margin:18px auto 0"><tr><td align="center" valign="middle" width="150" height="150" bgcolor="#A3462C" style="width:150px;height:150px;border-radius:75px;' + MF + 'color:#FFFFFF;font-size:38px;font-weight:bold;text-align:center;vertical-align:middle">&minus;&#8201;10&nbsp;%</td></tr></table>'
    + (parc ? '<div style="margin-top:14px;font-size:15px;color:#6E625A">' + parc + '</div>' : '')
    + '</td></tr></table>'
    + '<p style="margin:0 0 16px;font-size:16px;line-height:1.6;color:#3A2E28">' + (parc ? 'Le rapport complet de votre parcelle' : 'Le rapport d\'urbanisme complet') + ' vous dit ce que vous pouvez y construire, et ce qui peut bloquer votre projet : zone, règles, risques, servitudes.</p>'
    + '<p style="margin:0 0 18px;font-size:22px;font-weight:bold;text-align:center;color:#2A1D17">&minus;&#8201;10&nbsp;% sur le rapport à 14,90&nbsp;€</p>'
    + mailBtn(lien, 'J’active ma remise de &minus;&#8201;10&nbsp;%')
    + '<p style="margin:0 0 20px;text-align:center;font-size:13px;font-style:italic;color:#6E625A">Offre valable 48 heures, ensuite elle disparaît.</p>'
    + '<img src="' + REM_SITE + '/assets/mail/mail-contenu.jpg" width="544" alt="Zonage, implantation, ensoleillement, verdict" style="display:block;width:100%;max-width:544px;height:auto;border:0;border-radius:12px;margin:0 0 20px">';
  const html = mailCadre('-10 % sur le rapport de votre terrain', '-10 % sur le rapport de votre parcelle, pendant 48 heures.', corps, des);
  const txt = ['Votre terrain cache-t-il une mauvaise surprise ?', '', (parc ? 'Votre terrain : ' + r.commune + ', section ' + r.section + ', parcelle ' + r.numero : ''), '',
    'Le rapport complet vous dit ce que vous pouvez y construire, et ce qui peut bloquer votre projet.', '', '-10 % sur le rapport à 14,90 € : ' + lien, 'Offre valable 48 heures.', '',
    'L\'équipe TerrenUrbanisme', 'Se désabonner : ' + des].filter((x, i, a) => !(x === '' && a[i - 1] === '')).join('\n');
  return { html, txt, des };
}
'''

DIAG = r'''
// ---------- Diagnostic : résultat envoyé par e-mail ----------
const DIAG_V: Record<string, string[]> = { U: ['#E8F3EC', '#1F6B42', 'Zone urbaine : constructible, sous conditions'], AU: ['#FFF4E0', '#8A5A00', 'Zone à urbaniser : constructible sous conditions d\'ouverture'], A: ['#FBE9E7', '#9B2C1E', 'Zone agricole : construction nouvelle très limitée'], N: ['#FBE9E7', '#9B2C1E', 'Zone naturelle : construction nouvelle très limitée'], rnu: ['#FFF4E0', '#8A5A00', 'Règlement national : constructibilité limitée aux parties déjà urbanisées'], noz: ['#FFF4E0', '#8A5A00', 'Zone à confirmer en mairie'], x: ['#FFF4E0', '#8A5A00', 'Constructibilité à confirmer'] };
const DIAG_P: Record<string, string[]> = { nopub: ['Zonage non publié en ligne par la commune', 'la zone est à vérifier en mairie'], littoral: ['Loi Littoral', 'bande des 100 m, espaces proches du rivage'], montagne: ['Loi Montagne', 'construction en continuité de l\'existant'], padduc: ['PADDUC', 'espaces remarquables et terres agricoles stratégiques'], ac1: ['Monument historique à proximité', 'avis de l\'architecte des Bâtiments de France'], ppr: ['Plan de prévention des risques', 'zone réglementée sur la parcelle'], zone: ['Règles de la zone', 'hauteur, emprise au sol, reculs, aspect'], risques: ['Risques et coûts cachés', 'pente, accès, assainissement, réseaux'] };
async function diagMail(req: Request) {
  let b: any = {}; try { b = JSON.parse(await req.text()); } catch (e) { return jres({ error: 'format' }, 400); }
  const t = (v: any, n: number) => String(v == null ? '' : v).replace(/[\u0000-\u001f]+/g, ' ').trim().slice(0, n);
  if (t(b.site_web, 10)) return jres({ ok: true });
  const email = t(b.email, 120).toLowerCase();
  if (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(email)) return jres({ error: 'email' }, 400);
  const insee = t(b.insee, 5).toUpperCase();
  if (!/^(?:\d{2}|2[AB])\d{3}$/.test(insee)) return jres({ error: 'parcelle' }, 400);
  const section = t(b.section, 2).toUpperCase(), numero = t(b.numero, 4).replace(/^0+/, '');
  if (!/^[0-9A-Z]{1,2}$/.test(section) || !/^\d{1,4}$/.test(numero)) return jres({ error: 'parcelle' }, 400);
  const commune = t(b.commune, 60); if (!/^[\p{L}][\p{L}\s'’\-]*$/u.test(commune)) return jres({ error: 'parcelle' }, 400);
  const zone = /^[A-Za-z0-9]{1,8}$/.test(t(b.zone, 8)) ? t(b.zone, 8) : '';
  const surf = /^\d{1,9}$/.test(t(b.surface, 9)) ? Number(t(b.surface, 9)) : 0;
  const v = DIAG_V[t(b.v, 4)] ? t(b.v, 4) : 'x';
  const codes: string[] = []; for (const c of (Array.isArray(b.vig) ? b.vig : []).slice(0, 10)) { const k = t(c, 10); if ((DIAG_P[k] || /^multi[23]$/.test(k)) && !codes.includes(k)) codes.push(k); }
  if (!codes.includes('risques')) codes.push('risques');
  // Limites : 150 envois par heure au total, un seul envoi par adresse et par parcelle
  const depuis = new Date(Date.now() - 3600000).toISOString();
  const { count } = await admin.from('leads').select('email', { count: 'exact', head: true }).eq('source', 'diagnostic').gte('premiere_visite', depuis);
  if ((count || 0) >= 150) return jres({ error: 'limite' }, 429);
  if (!(await onceOnly('mails/diag_' + (await sha(email + '|' + insee + section + numero))))) return jres({ ok: true });
  const ref = escH(commune) + ' · section ' + escH(section) + ' · parcelle ' + escH(numero);
  const lien = REM_SITE + '/?commune=' + encodeURIComponent(insee) + '&section=' + encodeURIComponent(section) + '&numero=' + encodeURIComponent(numero) + '&utm_source=diagnostic&utm_medium=email';
  const des = 'mailto:contact@terrenurbanisme.com?subject=' + encodeURIComponent('Désinscription ' + email);
  const blur = '<span style="display:inline-block;width:110px;height:12px;border-radius:6px;background:#D9CFC8;vertical-align:middle"></span>';
  const pts = codes.map(k => { const m = /^multi([23])$/.exec(k); const x = m ? ['Terrain à cheval sur ' + m[1] + ' zones', 'les règles changent selon la partie du terrain'] : k === 'zone' && zone ? ['Règles de la zone ' + zone, DIAG_P.zone[1]] : DIAG_P[k]; return '<tr><td style="padding:9px 0;border-top:1px solid #F1D9C9;' + MF + 'font-size:15px;line-height:1.45;color:#2A1D17"><b>' + escH(x[0]) + '</b> · <span style="color:#6E625A">' + escH(x[1]) + '</span> : ' + blur + '</td></tr>'; }).join('');
  const V = DIAG_V[v];
  const n = codes.length, nTxt = n + (n > 1 ? ' points à vérifier' : ' point à vérifier');
  const corps = '<p style="margin:0 0 4px;font-size:13px;font-weight:bold;letter-spacing:.06em;color:#A3462C">VOTRE DIAGNOSTIC</p>'
    + '<h1 style="margin:0 0 6px;' + MF + 'font-size:24px;line-height:1.25;color:#2A1D17">' + ref + '</h1>'
    + (surf ? '<p style="margin:0 0 18px;font-size:14px;color:#6E625A">' + surf.toLocaleString('fr-FR').replace(/ /g, ' ') + ' m²</p>' : '<div style="height:12px"></div>')
    + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 18px"><tr><td bgcolor="' + V[0] + '" style="border-radius:14px;padding:16px 18px;' + MF + 'font-size:18px;font-weight:bold;color:' + V[1] + '">' + escH(V[2]) + '</td></tr></table>'
    + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#FFF7EF" style="margin:0 0 20px;border:2px solid #F0C9A8;border-radius:16px"><tr><td style="padding:16px 18px 8px;' + MF + '">'
    + '<div style="font-size:17px;font-weight:bold;margin-bottom:6px;color:#2A1D17">' + nTxt + ' avant d\'acheter ou de construire</div>'
    + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">' + pts + '</table>'
    + '<div style="padding:10px 0 6px;font-size:13.5px;color:#6E625A">Le détail et leurs conséquences pour votre projet sont dans le rapport complet.</div></td></tr></table>'
    + mailBtn(lien, 'Voir ce que je peux construire · 14,90&nbsp;€')
    + '<p style="margin:0 0 20px;text-align:center;font-size:13.5px;color:#6E625A">Rapport d\'environ 45 pages, envoyé par e-mail en quelques minutes · paiement sécurisé</p>'
    + '<a href="' + lien + '" style="display:block;text-decoration:none"><img src="' + REM_SITE + '/assets/img/email-exemple-rapport.jpg" width="544" alt="Exemple de rapport TerrenUrbanisme" style="display:block;width:100%;max-width:544px;height:auto;border:0;border-radius:12px;margin:0 0 20px"></a>'
    + '<p style="margin:0 0 22px;font-size:15px;line-height:1.6;color:#3A2E28">Un terrain payé au prix du constructible peut se révéler impossible à bâtir : zone agricole, recul, risque, servitude. Le rapport vous dit exactement ce que vous pouvez construire, et pourquoi.</p>';
  const html = mailCadre('Votre diagnostic : ' + commune, 'Le résultat de votre parcelle, et les ' + nTxt + ' avant d\'acheter.', corps, des);
  const txt = ['VOTRE DIAGNOSTIC', commune + ' · section ' + section + ' · parcelle ' + numero, '', V[2], '', nTxt + ' avant d\'acheter ou de construire :',
    ...codes.map(k => { const m = /^multi([23])$/.exec(k); return '- ' + (m ? 'Terrain à cheval sur ' + m[1] + ' zones' : k === 'zone' && zone ? 'Règles de la zone ' + zone : DIAG_P[k][0]); }), '',
    'Voir ce que je peux construire (14,90 €) : ' + lien, '', 'L\'équipe TerrenUrbanisme', 'Se désabonner : répondez STOP à cet e-mail.'].join('\n');
  try { await smtpSimple([email], 'Votre diagnostic : ' + commune + ', section ' + section + ', parcelle ' + numero, txt, html, ['List-Unsubscribe: <' + des + '>']); }
  catch (e) { console.error('diag mail', String((e as any)?.message || e).slice(0, 160)); return jres({ error: 'envoi' }, 502); }
  return jres({ ok: true });
}
'''

# 1. Remplacer le modèle de relance
a = s.index('function relanceMail(tk: string, r: any) {'); bb = s.index('async function relancesAchat(')
assert a < bb
s = s[:a] + COMMON + RELANCE + DIAG + s[bb:]
# 2. Remise de relance : 10 %, sujet, et pas de relance si une remise est déjà en cours
n0 = len(re.findall(r"taux: 1[05], motif: 'relance'", s)); assert n0 == 1, n0
s = re.sub(r"taux: 1[05], motif: 'relance'", "taux: 10, motif: 'relance'", s)
m = re.findall(r"  const SUJ = '[^']*';\n", s); assert len(m) == 1, m
s = s.replace(m[0], "  const SUJ = 'Votre terrain : -10 % sur le rapport, pendant 48 heures';\n")
m = re.findall(r"      if \(!\(await onceOnly\('mails/relance\d+_' \+ \(await sha\(email\)\)\)\)\) continue;\n", s); assert len(m) == 1, m
s = s.replace(m[0], "      const { count: act } = await admin.from('remises').select('id', { count: 'exact', head: true }).eq('email', email).is('utilise_le', null).gt('expire_le', new Date().toISOString());\n      if ((act || 0) > 0) continue;\n" + m[0])
# 3. Route
rep("  if (req.method === 'POST' && url.searchParams.get('remise') === '1') return await remiseInscription(req);",
    "  if (req.method === 'POST' && url.searchParams.get('diagmail') === '1') return await diagMail(req);\n  if (req.method === 'POST' && url.searchParams.get('remise') === '1') return await remiseInscription(req);")
assert 'async function onceOnly' in s or 'function onceOnly' in s
assert 'function escH' in s or 'const escH' in s
open(p, 'w', encoding='utf-8').write(s); print('patch diagmail appliqué')
