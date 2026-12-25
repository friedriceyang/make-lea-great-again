const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/LEA/.cache/TeleAgent/npm-cache/_npx/dd6c45a6a1785775/node_modules/playwright');
const ZT = 'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台';
const OUT = path.join(ZT, 'work', '20261225', '00');
const URL = 'http://127.0.0.1:8899/';
const CHROME = 'C:/Users/LEA/AppData/Local/ms-playwright/chromium-1260/chrome-win64/chrome.exe';
const ledger = JSON.parse(fs.readFileSync(path.join(ZT, 'data', 'public_bid_ledger_20261225.json'), 'utf8'));
const snap = JSON.parse(fs.readFileSync(path.join(ZT, 'data', 'snapshot.json'), 'utf8'));
const genAt = snap.meta.generated_at;
const newItems = ledger.new_verified;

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
  const res = { url: URL, expected: {
    version: 'V3.4-2026-12-25', chip: 'SNAPSHOT ' + genAt.slice(0, 16),
    public: '282条', caliber: '库内 170 + 联网核验 112', matched: '5条 · 5 户',
    levels: 'M1 0 · M2 5', leads: '62条', foot: '线索层 10 条不计入',
  }, checks: {}, items: checks };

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
  add('版本 V3.4-2026-12-25', body0.includes(res.expected.version), res.expected.version);
  add('快照 chip 与 snapshot 一致', body0.includes(res.expected.chip), res.expected.chip);
  add('首页当月晶体 296.74万 / 103户', body0.includes('296.74万') && body0.includes('103 户'), '12月晶体');
  await pg.screenshot({ path: path.join(OUT, 'accept_home_20261225.png'), fullPage: false });

  await pg.click('.tab[data-k="opp"]');
  await pg.waitForTimeout(1200);
  const text = await pg.innerText('#view');
  res.opp_text_len = text.length;
  add('商机标签已激活', await pg.evaluate(() => !!document.querySelector('.tab[data-k="opp"].on')), 'tab.on');
  add('公开标讯 282条', text.includes('282条'), '282条');
  add('口径 库内170 + 联网核验112', text.includes('库内 170 + 联网核验 112'), '页面口径');
  add('已匹配 5条·5户', text.includes('5条 · 5 户'), '5条 · 5 户');
  add('等级 M1 0 · M2 5', text.includes('M1 0 · M2 5'), 'M1 0 · M2 5');
  add('线索 62条 + 线索层10不计入', text.includes('62条') && text.includes('线索层 10 条不计入'), '62条');
  add('数据版本与快照一致', (await pg.innerText('body')).includes('SNAPSHOT ' + genAt.slice(0, 16)), genAt);

  const topRows = await pg.$$eval('#view table', els => {
    const t = els.find(e => e.tHead && e.tHead.innerText.includes('剩余'));
    return t ? [...t.tBodies[0].rows].map(r => [...r.cells].map(c => c.innerText.trim())) : [];
  });
  res.top12_count = topRows.length;
  res.top12_first5 = topRows.slice(0, 5);
  add('最新匹配池 Top12 行数=12', topRows.length === 12, String(topRows.length));

  const topExpect = [
    ['大湾区大学（滨海湾校区）一期学生宿舍家具采购项目', '广东', '13,876,050', '25 天'],
    ['师宗县教育体育局各学校智慧黑板一体机及学生电脑采购项目（二次）', '云南', '6,410,000', '21 天'],
    ['耀州区高级职业中学智慧图书馆建设（图书档案设备）', '陕西', '889,723', '21 天'],
    ['鹰潭市余江区看守所空调办公家具厨房设备采购项目', '江西', '671,200', '21 天'],
    ['中国地质大学（武汉）学生宿舍家具更换（五期）南望山校区学二组团', '湖北', '5,580,000', '21 天'],
  ];
  for (const [name, prov, budget, rem] of topExpect) {
    const row = topRows.find(r => r[0].includes(name.slice(0, 18)));
    add('Top12 可见 ' + name.slice(0, 14), !!(row && row[1] === prov && row[2] === budget && row[3] === rem),
      row ? row.slice(0, 4).join(' | ') : 'NOT FOUND');
  }

  // 浏览器实际 DOM 中内嵌的 feed：21 条新增逐条与台账比对名称/采购方/省份/预算/截止/来源
  const html = await pg.content();
  const feed = extractFeed(html);
  add('页面内嵌 feed 可解析', Array.isArray(feed) && feed.length >= 282, feed ? String(feed.length) : 'null');
  res.feed_len = feed ? feed.length : null;
  const matchedNew = [];
  const mismatches = [];
  for (const it of newItems) {
    const f = (feed || []).find(x => x.n === it.name);
    if (!f) { mismatches.push(it.inq_id + ' 缺 feed'); continue; }
    const ok = f.b === it.buyer && f.p === it.province && Math.abs(Number(f.bg) - Number(it.budget)) < 0.01
      && f.dl_raw === it.deadline && f.src === '联网核验' && f.expired === false;
    if (!ok) mismatches.push(it.inq_id + ' 字段不符');
    matchedNew.push(it.inq_id);
  }
  add('21条新增公告逐条在 feed 且字段与台账一致', matchedNew.length === 21 && mismatches.length === 0,
    'matched=' + matchedNew.length + ' mismatches=' + mismatches.slice(0, 3).join(';'));
  add('新增公告来源均标联网核验', (feed || []).filter(x => newItems.some(it => it.name === x.n)).every(x => x.src === '联网核验'), 'src=联网核验');

  add('无 console error', errors.length === 0, errors.slice(0, 2).join(' | '));
  add('无 pageerror', pageErrors.length === 0, pageErrors.slice(0, 2).join(' | '));
  add('1680 无横向滚动', await pg.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), 'scrollWidth');
  await pg.screenshot({ path: path.join(OUT, 'accept_opp_20261225.png'), fullPage: true });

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
  await pg2.screenshot({ path: path.join(OUT, 'accept_opp_390_20261225.png'), fullPage: false });
  await b.close();

  res.console_errors = errors;
  res.page_errors = pageErrors;
  res.checks_map = {};
  for (const c of checks) res.checks_map[c.name] = c.pass;
  res.passed = checks.every(c => c.pass);
  res.failed_checks = checks.filter(c => !c.pass).map(c => c.name + '：' + c.detail);
  res.items = checks;
  res.feed_matched_new = matchedNew;
  res.feed_mismatches = mismatches;
  fs.writeFileSync(path.join(OUT, 'accept_page_20261225.json'), JSON.stringify(res, null, 2), 'utf8');
  console.log(JSON.stringify({ http_status: res.http_status, title: res.title, checks_total: checks.length, passed: res.passed, failed: res.failed_checks, top12_count: res.top12_count, feed_len: res.feed_len }, null, 1));
  if (!res.passed) process.exit(2);
})().catch(e => { console.error(e); process.exit(1); });