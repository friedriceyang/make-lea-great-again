const { chromium } = require('C:/Users/LEA/.cache/TeleAgent/npm-cache/_npx/dd6c45a6a1785775/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ headless: true, executablePath: 'C:/Users/LEA/AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe' });
  const pg = await b.newPage({ viewport: { width: 1680, height: 1050 } });
  await pg.goto('http://127.0.0.1:8899/', { waitUntil: 'load', timeout: 60000 });
  await pg.waitForTimeout(2500);
  console.log('TITLE', await pg.title());
  console.log('BODY0', (await pg.innerText('body')).slice(0, 1200));
  console.log('TABS', await pg.$$eval('.tab', els => els.map(e => [e.dataset.k, e.innerText])));
  await pg.click('.tab[data-k="opp"]');
  await pg.waitForTimeout(1200);
  console.log('OPP_TEXT', (await pg.innerText('#view')).slice(0, 6000));
  await b.close();
})();