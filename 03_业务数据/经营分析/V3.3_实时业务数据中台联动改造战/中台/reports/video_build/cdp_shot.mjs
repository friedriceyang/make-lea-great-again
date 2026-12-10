// CDP headless screenshot: one isolated Chrome, capture 9 dashboard pages full-page.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const BASE = 'D:\\makeleagreatagain\\03_业务数据\\经营分析\\V3.3_实时业务数据中台联动改造战\\中台\\reports\\video_build';
const FRAMES = join(BASE, 'frames');
const PROFILE = join(BASE, 'cdp_profile');
const PORT = 9333;
const W = 1920;

mkdirSync(FRAMES, { recursive: true });

const TABS = [
  ['p1_ov', 'ov'], ['p2_perf', 'perf'], ['p3_main', 'main'], ['p4_opp', 'opp'],
  ['p5_goods', 'goods'], ['p6_cust', 'cust'], ['p7_risk', 'risk'],
  ['p8_agent', 'agent'], ['p9_innov', 'innov'],
];

const sleep = ms => new Promise(r => setTimeout(r, ms));

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${PROFILE}`,
  `--window-size=${W},3400`, 'about:blank',
], { stdio: 'ignore' });

async function getWsUrl() {
  for (let i = 0; i < 40; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json`);
      const list = await res.json();
      const page = list.find(t => t.type === 'page');
      if (page && page.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error('CDP endpoint not reachable');
}

const wsUrl = await getWsUrl();
const ws = new WebSocket(wsUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });

let id = 0;
const pending = new Map();
ws.onmessage = ev => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
};
function send(method, params = {}) {
  return new Promise((res, rej) => {
    const mid = ++id;
    pending.set(mid, msg => {
      if (msg.error) rej(new Error(`${method}: ${JSON.stringify(msg.error)}`));
      else res(msg);
    });
    ws.send(JSON.stringify({ id: mid, method, params }));
  });
}

await send('Page.enable');
await send('Runtime.enable');

for (const [file, hash] of TABS) {
  const url = `http://127.0.0.1:8899/#${hash}`;
  await send('Page.navigate', { url });
  await sleep(1200); // let first load render
  // hash-only navigation does not reload; click the matching tab to call go()
  await send('Runtime.evaluate', {
    expression: `(function(){var t=document.querySelector('.tab[data-k="${hash}"]');if(t)t.click();return !!t;})()`,
    returnByValue: true,
  });
  await sleep(1500); // let target page charts / json render
  const h = await send('Runtime.evaluate', {
    expression: 'Math.max(document.body.scrollHeight, document.documentElement.scrollHeight)',
    returnByValue: true,
  });
  let height = Number(h.result && h.result.result && h.result.result.value);
  if (!Number.isFinite(height)) height = 1200;
  height = Math.min(3600, Math.max(900, Math.round(height)));
  const shot = await send('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: W, height, scale: 1 },
  });
  writeFileSync(join(FRAMES, `${file}.png`), Buffer.from(shot.result.data, 'base64'));
  console.log(`${file}.png  height=${height}`);
}

ws.close();
chrome.kill();
console.log('done');
