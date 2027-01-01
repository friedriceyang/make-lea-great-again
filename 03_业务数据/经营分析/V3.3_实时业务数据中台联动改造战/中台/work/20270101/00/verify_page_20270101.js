const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/LEA/.cache/TeleAgent/npm-cache/_npx/dd6c45a6a1785775/node_modules/playwright');
const ZT = 'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台';
const OUT = path.join(ZT, 'work', '20270101', '00');
const URL = 'http://127.0.0.1:8899/';
const CHROME = 'C:/Users/LEA/AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe';
const collect = JSON.parse(fs.readFileSync(path.join(ZT, 'data', 'inquiry_collect_20270101.json'), 'utf8'));
const snap = JSON.parse(fs.readFileSync(path.join(ZT, 'data', 'snapshot.json'), 'utf8'));
const genAt = snap.meta.generated_at;
const ver = snap.meta.data_version;
const newIds = new Set(collect.new_verified_ids || []);
const newItems = (collect.web_collected || []).filter(q => newIds.has(q.inq_id));

function extractFeed(html) {
  const key = '"feed":[';
  let i = html.indexOf(key);
  if (i < 0) return null;
  let j = html.indexOf('[', i);
  let depth = 0, inStr = false, esc = false;
  for (let k = j; k < html.length; k++) {
    const ch = html[k];
    if (inStr) {
      if (esc) esc = false;
      else if (ch === '\\') esc = true;
      else if (ch === '"') inStr = false;
    } else {
      if (ch === '"') inStr = true;
      else if (ch === '[') depth++;
      else if (ch === ']') { depth--; if (depth === 0) { try { return JSON.parse(html.slice(j, k + 1)); } catch (e) { return null; } } }
    }
  }
  return null;
}

(async () => {
  const checks = [];
  const add = (name, pass, detail) => checks.push({ name, pass: !!pass, detail: detail || '' });
  const errors = [], pageErrors = [];
  const res = { url: URL, expected: { version: ver, chip: 'SNAPSHOT ' + genAt.slice(0, 16) }, checks: {}, items: checks };
  const b = await chromium.launch({ headless: true, executablePath: CHROME });
  const pg = await b.newPage({ viewport: { width: 1680, height: 1050 } });
  pg.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  pg.on('pageerror', e => pageErrors.push(String(e)));
  const resp = await pg.goto(URL, { waitUntil: 'load', timeout: 60000 });
  res.http_status = resp ? resp.status() : null;
  await pg.waitForTimeout(2600);
  res.title = await pg.title();
  const body0 = await pg.innerText('body');
  add('HTTP 200', res.http_status === 200, String(res.http_status));
  add('版本 ' + ver, body0.includes(ver), ver);
  add('快照 chip 与 snapshot 一致', body0.includes(res.expected.chip), res.expected.chip);
  await pg.screenshot({ path: path.join(OUT, 'accept_home_20270101.png'), fullPage: false });

  await pg.click('.tab[data-k="opp"]');
  await pg.waitForTimeout(1300);
  const text = await pg.innerText('#view');
  res.opp_text_len = text.length;
  res.opp_head = text.split('\n').filter(x => /条|户|M1|M2|线索|库内/.test(x)).slice(0, 24);
  add('商机标签已激活', await pg.evaluate(() => !!document.querySelector('.tab[data-k="opp"].on')), 'tab.on');

  const html = await pg.content();
  const feed = extractFeed(html);
  add('页面内嵌 feed 可解析', Array.isArray(feed) && feed.length >= 200, feed ? String(feed.length) : 'null');
  res.feed_len = feed ? feed.length : null;
  const matchedNew = [], mismatches = [];
  for (const it of newItems) {
    const f = (feed || []).find(x => x.n === it.name);
    if (!f) { mismatches.push(it.inq_id + ' 缺 feed'); continue; }
    const ok = f.b === it.buyer && f.p === it.province && Math.abs(Number(f.bg) - Number(it.budget)) < 0.01
      && f.dl_raw === it.deadline && f.src === '联网核验' && f.expired === false;
    if (!ok) mismatches.push(it.inq_id + ' 字段不符 ' + JSON.stringify({ f: [f.b, f.p, f.bg, f.dl_raw, f.src, f.expired], it: [it.buyer, it.province, it.budget, it.deadline] }));
    matchedNew.push(it.inq_id);
  }
  add('40条新增公告逐条在feed且字段与台账一致', matchedNew.length === 40 && mismatches.length === 0,
    'matched=' + matchedNew.length + ' mismatches=' + mismatches.slice(0, 3).join(';'));
  add('新增公告来源均标联网核验', (feed || []).filter(x => newItems.some(it => it.name === x.n)).every(x => x.src === '联网核验'), 'src=联网核验');
  add('无 console error', errors.length === 0, errors.slice(0, 2).join(' | '));
  add('无 pageerror', pageErrors.length === 0, pageErrors.slice(0, 2).join(' | '));
  add('1680 无横向滚动', await pg.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), 'scrollWidth');
  await pg.screenshot({ path: path.join(OUT, 'accept_opp_20270101.png'), fullPage: true });

  const pg2 = await b.newPage({ viewport: { width: 390, height: 844 } });
  const err2 = [];
  pg2.on('pageerror', e => err2.push(String(e)));
  await pg2.goto(URL, { waitUntil: 'load', timeout: 60000 });
  await pg2.waitForTimeout(1800);
  await pg2.click('.tab[data-k="opp"]');
  await pg2.waitForTimeout(700);
  res.mobile390_scrollWidth = await pg2.evaluate(() => document.documentElement.scrollWidth);
  add('390 无横向滚动', res.mobile390_scrollWidth <= 391, String(res.mobile390_scrollWidth));
  add('390 无 pageerror', err2.length === 0, err2.slice(0, 2).join(' | '));
  await b.close();

  res.console_errors = errors; res.page_errors = pageErrors;
  res.checks_map = {};
  for (const c of checks) res.checks_map[c.name] = c.pass;
  res.passed = checks.every(c => c.pass);
  res.failed_checks = checks.filter(c => !c.pass).map(c => c.name + '：' + c.detail);
  res.items = checks; res.feed_matched_new = matchedNew; res.feed_mismatches = mismatches; res.new_items_checked = newItems.length;
  res.accept_at = new Date().toISOString();
  fs.writeFileSync(path.join(OUT, 'accept_page_20270101.json'), JSON.stringify(res, null, 2), 'utf8');
  console.log(JSON.stringify({ http_status: res.http_status, title: res.title, version_ok: checks[1].pass, checks_total: checks.length, passed: res.passed, failed: res.failed_checks, feed_len: res.feed_len, new_checked: res.new_items_checked, mismatches: mismatches.slice(0, 3), opp_head: res.opp_head }, null, 1));
  if (!res.passed) process.exit(2);
})().catch(e => { console.error(e); process.exit(1); });