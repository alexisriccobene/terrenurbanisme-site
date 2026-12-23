const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1300, height: 900 } });
  const errs = []; p.on('pageerror', e => errs.push('pageerror ' + e.message));
  const fake = [{idu:'2A288000H0045',commune:'Sotta',section:'H',numero:'45',surface:31494,surface_libre:21065,statut:'divisible',zone:'AU2a',lat:41.55,lon:9.18},
    {idu:'2A288000B1824',commune:'Sotta',section:'B',numero:'1824',surface:600,surface_libre:600,statut:'libre',zone:'U3',lat:41.56,lon:9.19,pm_nom:'SCI TEST',pm_siren:'123456789'},
    {idu:'2A272000C0840',commune:'Figari',section:'C',numero:'840',surface:2400,surface_libre:2400,statut:'libre',zone:'AU1',lat:41.50,lon:9.13}];
  await p.route(/terrains=liste/, r => r.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify({ ok: true, couvert: true, liste: fake }) }));
  await p.goto('https://terrenurbanisme.com/trouver-mon-terrain.html');
  await p.evaluate(() => { window.TUAuth.client.auth.getSession = () => Promise.resolve({ data: { session: { access_token: 'x' } } }); });
  await p.fill('#tt-com', 'Sotta'); await p.waitForSelector('#tt-sug li'); await p.click('#tt-sug li');
  await p.click('#tt-f button[type=submit]'); await p.waitForSelector('#tt-res:not([hidden])', { timeout: 20000 });
  await p.click('#tt-buy'); await p.waitForTimeout(2500);
  const refs = async () => (await p.locator('#tt-ex tr td:first-child b').allTextContents()).join(', ');
  console.log('titre:', await p.textContent('#tt-h3'), '| ordre:', await refs());
  await p.selectOption('#f-tri', 'sd'); console.log('decroissant:', await refs());
  await p.selectOption('#f-pro', 'soc'); console.log('societes:', await refs());
  await p.selectOption('#f-pro', ''); await p.selectOption('#f-com', 'Figari'); console.log('Figari:', await refs());
  await p.selectOption('#f-com', ''); await p.fill('#f-min', '2000'); await p.waitForTimeout(500); console.log('min 2000:', await refs());
  await p.click('#tt-ex tr:first-child'); await p.waitForTimeout(1500);
  console.log('zoom:', await p.evaluate(() => document.querySelector('.leaflet-popup-content') ? document.querySelector('.leaflet-popup-content').textContent : 'pas de popup'));
  console.log(errs.join('\n') || 'aucune erreur');
  await b.close();
})().catch(e => { console.log('ERREUR', e.message); process.exit(0); });
