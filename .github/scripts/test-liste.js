const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1300, height: 900 } });
  const errs = []; p.on('pageerror', e => errs.push('pageerror ' + e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console ' + m.text()); });
  p.on('response', r => { if (r.url().includes('terrains=')) errs.push('reponse ' + r.status() + ' ' + r.url().split('?')[1]); });
  await p.goto('https://terrenurbanisme.com/trouver-mon-terrain.html');
  console.log('auth:', await p.evaluate(() => !!(window.TUAuth && window.TUAuth.client)));
  await p.fill('#tt-com', 'Sotta'); await p.waitForSelector('#tt-sug li', { timeout: 10000 }); await p.click('#tt-sug li');
  await p.selectOption('#tt-r', '0'); await p.click('#tt-f button[type=submit]');
  await p.waitForSelector('#tt-res:not([hidden])', { timeout: 20000 });
  await p.click('#tt-buy'); await p.waitForTimeout(5000);
  console.log('url:', p.url());
  console.log(errs.join('\n'));
  await b.close();
})().catch(e => { console.log('ERREUR', e.message); process.exit(0); });
