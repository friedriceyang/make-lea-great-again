// Generic CDP screenshot: HTML frames and SVG assets.
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const BASE = 'D:\\makeleagreatagain\\03_业务数据\\经营分析\\V3.3_实时业务数据中台联动改造战\\中台\\reports\\video_build';
const FRAMES = join(BASE, 'frames');
const ASSETS = 'D:\\makeleagreatagain\\03_业务数据\\经营分析\\V3.3_实时业务数据中台联动改造战\\中台\\reports\\video_assets';
const PROFILE = join(BASE, 'cdp_profile3');
const PORT = 9335;
mkdirSync(FRAMES, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));

const tasks = [
  { url: 'file:///' + join(FRAMES, 'frame_s1.html').replace(/\\/g, '/'), out: 'frame_s1.png', w: 1920, h: 1080 },
  { url: 'file:///' + join(FRAMES, 'frame_s2.html').replace(/\\/g, '/'), out: 'frame_s2.png', w: 1920, h: 1080 },
  { url: 'file:///' + join(FRAMES, 'frame_s8.html').replace(/\\/g, '/'), out: 'frame_s8.png', w: 1920, h: 1080 },
  { url: 'file:///' + join(ASSETS, '炒炒军团_七岗架构图.svg').replace(/\\/g, '/'), out: 'arch.png', w: 1200, h: 780 },
  { url: 'file:///' + join(ASSETS, '炒炒军团_调用链路图.svg').replace(/\\/g, '/'), out: 'flow.png', w: 1200, h: 760 },
];

const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${PROFILE}`,
  '--window-size=1920,1080', 'about:blank',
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

for (const t of tasks) {
  await send('Page.navigate', { url: t.url });
  await sleep(900);
  const shot = await send('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: t.w, height: t.h, scale: 1 },
  });
  writeFileSync(join(FRAMES, t.out), Buffer.from(shot.result.data, 'base64'));
  console.log('saved', t.out);
}
ws.close(); chrome.kill(); console.log('done');
