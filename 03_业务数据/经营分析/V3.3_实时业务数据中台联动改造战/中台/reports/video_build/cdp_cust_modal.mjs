// Capture one customer profile modal (seven sections), full box.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const BASE = 'D:\\makeleagreatagain\\03_业务数据\\经营分析\\V3.3_实时业务数据中台联动改造战\\中台\\reports\\video_build';
const FRAMES = join(BASE, 'frames');
const PROFILE = join(BASE, 'cdp_profile2');
const PORT = 9334;
const W = 1920;
mkdirSync(FRAMES, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${PROFILE}`,
  `--window-size=${W},1080`, 'about:blank',
], { stdio: 'ignore' });

async function getWsUrl() {
  for (let i = 0; i < 40; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json`);
      const list = await res.json();
      const page = list.find(t => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error('CDP unreachable');
}

const ws = new WebSocket(await getWsUrl());
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 0; const pending = new Map();
ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
function send(method, params = {}) {
  return new Promise(res => { const mid = ++id; pending.set(mid, res); ws.send(JSON.stringify({ id: mid, method, params })); });
}
await send('Page.enable'); await send('Runtime.enable');
await send('Page.navigate', { url: 'http://127.0.0.1:8899/#cust' });
await sleep(1200);
await send('Runtime.evaluate', { expression: `document.querySelector('.tab[data-k="cust"]').click()` });
await sleep(1200);
const clicked = await send('Runtime.evaluate', {
  expression: `(function(){var r=document.querySelector('.cust-row');if(r){r.click();return true;}return false;})()`,
  returnByValue: true,
});
console.log('row clicked:', JSON.stringify(clicked.result));
await sleep(1200);
// top half: plain viewport shot, no scroll
const shot = await send('Page.captureScreenshot', { format: 'png' });
writeFileSync(join(FRAMES, 'p6b_cust_modal.png'), Buffer.from(shot.result.data, 'base64'));
console.log('saved p6b_cust_modal.png');
ws.close(); chrome.kill();
