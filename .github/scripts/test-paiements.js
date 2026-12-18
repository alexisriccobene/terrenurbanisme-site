// Ouvre chaque parcours de paiement sur le site en ligne jusqu'à la page Stripe (sans payer) et relève le montant affiché.
const { chromium } = require('playwright');
async function stripe(p, nom){
  try { await p.waitForURL(/checkout\.stripe\.com/, { timeout: 30000 }); } catch (e) { console.log(nom, ': PAS DE PAGE STRIPE, url =', p.url()); return; }
  await p.waitForTimeout(12000);
  const t = (await p.evaluate(() => document.body.innerText)).replace(/\s+/g, ' ');
  console.log(nom, 'TEXTE :', t.slice(0, 700));
  const prix = (t.match(/\d+,\d{2}\s?€/g) || []).slice(0, 4).join(' / ');
  const champs = ['Adresse', 'Comment nous avez-vous connus', 'E-mail', 'Carte', 'Apple Pay', 'Google Pay', 'Link'].filter(x => t.includes(x)).join(', ');
  console.log(nom, ': OK Stripe |', /Mode test|Test mode|TEST MODE|Environnement de test|Sandbox/.test(t) ? 'MODE TEST' : 'mode réel', '| montants :', prix, '| éléments :', champs);
}
(async () => {
  const b = await chromium.launch();
  for (const offre of ['liste', 'pack']){
    const p = await b.newPage({ viewport: { width: 1300, height: 900 }, locale: 'fr-FR' });
    p.on('pageerror', e => console.log('erreur page', e.message));
    await p.goto('https://terrenurbanisme.com/trouver-mon-terrain.html');
    await p.fill('#tt-com', 'Porto-Vecchio'); await p.waitForSelector('#tt-sug li'); await p.click('#tt-sug li');
    await p.fill('#tt-min', '500'); await p.fill('#tt-max', '1500');
    await p.click('#tt-f button[type=submit]'); await p.waitForSelector('.tt-offre button[data-offre="' + offre + '"]', { state: 'visible', timeout: 30000 });
    console.log('aperçu', offre, ':', ((await p.textContent('#tt-lock-t')) || '').trim().slice(0, 120));
    await p.click('.tt-offre button[data-offre="' + offre + '"]');
    await stripe(p, offre === 'liste' ? '10 terrains 19,90' : '10 terrains + rapport 24,90'); await p.close();
  }
  for (const kind of ['unit', 'pack3']){
    const p = await b.newPage({ viewport: { width: 1300, height: 900 }, locale: 'fr-FR' });
    await p.goto('https://terrenurbanisme.com/'); await p.waitForFunction(() => window.TUFunnel && window.TUAuth && window.TUAuth.ready, null, { timeout: 20000 }).catch(() => {});
    await p.evaluate(k => { window.TUFunnel.email(k, { insee: '2A247', commune: 'Porto-Vecchio', section: 'A', numero: '1' }); }, kind);
    await p.waitForSelector('.fm-mail input[type=email]', { timeout: 15000 });
    await p.fill('.fm-mail input[type=email]', 'verif-paiement@terrenurbanisme.com'); await p.check('.fm-mail input[name=cgv]');
    await p.click('.fm-mail button[type=submit]');
    await stripe(p, kind === 'unit' ? 'rapport 14,90' : 'lot de 3 rapports'); await p.close();
  }
  await b.close();
})().catch(e => { console.log('ERREUR', e.message); process.exit(0); });
