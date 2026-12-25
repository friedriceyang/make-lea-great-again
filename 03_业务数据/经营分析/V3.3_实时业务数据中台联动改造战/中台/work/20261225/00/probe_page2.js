const { chromium } = require('C:/Users/LEA/.cache/TeleAgent/npm-cache/_npx/dd6c45a6a1785775/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ headless: true, executablePath: 'C:/Users/LEA/AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe' });
  const pg = await b.newPage({ viewport: { width: 1680, height: 1050 } });
  await pg.goto('http://127.0.0.1:8899/', { waitUntil: 'load', timeout: 60000 });
  await pg.waitForTimeout(2500);
  await pg.click('.tab[data-k="opp"]');
  await pg.waitForTimeout(1200);
  const txt = await pg.innerText('#view');
  console.log('LEN', txt.length);
  console.log(txt.slice(0, 3600));
  const tables = await pg.$$eval('#view table', ts => ts.map(t => t.tHead ? {head: t.tHead.innerText.slice(0,120), rows: [...t.tBodies[0].rows].slice(0,4).map(r=>[...r.cells].map(c=>c.innerText.trim()))} : null));
  console.log('TABLES', JSON.stringify(tables, null, 1).slice(0, 4000));
  await b.close();
})();