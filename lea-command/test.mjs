import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync, mkdtempSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {spawnSync} from 'node:child_process'
import {runInNewContext} from 'node:vm'
import {analyze} from './logic.mjs'

const file = name => fileURLToPath(new URL(name, import.meta.url))
const sample = JSON.parse(readFileSync(file('sample.json'), 'utf8'))
const template = readFileSync(file('index.html'), 'utf8')
const cli = (...args) => spawnSync(process.execPath, [file('agent.mjs'), ...args], {encoding:'utf8'})

test('命令行与模块摘要一致，晨报带快照时间', () => {
  const result = cli('summary', file('sample.json'))
  assert.equal(result.status, 0)
  const {summary, brief} = analyze(sample)
  assert.deepEqual(JSON.parse(result.stdout), summary)
  assert.equal(summary.active, 1)
  assert.equal(summary.uniqueMatches, 1)
  assert.equal(summary.due48h, 1)
  assert.ok(brief.includes(sample.gen))
  assert.equal(cli('brief', file('sample.json')).stdout.trim(), brief)
})
test('唯一匹配、截止边界与重复记录', () => {
  const s = structuredClone(sample)
  s.feed.push({...s.feed[0]})
  assert.equal(analyze(s).summary.uniqueMatches, 0)
  assert.equal(analyze(s).summary.ambiguousActive, 2)
  s.feed[0].dl_raw = s.gen
  s.feed[2].dl_raw = '2026-12-31 09:00'
  assert.equal(analyze(s).summary.due48h, 1)
  s.feed[2].dl_raw = '2026-12-31 09:01'
  assert.equal(analyze(s).summary.due48h, 0)
})
test('异常月份和空快照被拒绝', () => {
  const s = structuredClone(sample)
  s.backend.monthly[0].period = '2026-13'
  assert.throws(() => analyze(s))
  assert.throws(() => analyze({}))
})
test('本地输出不会覆盖现有文件或将 JSON 解释为脚本', t => {
  const dir = mkdtempSync(join(tmpdir(), 'lea-v7-'))
  t.after(() => rmSync(dir,{recursive:true,force:true}))
  const input = join(dir, 'input.json'), output = join(dir, 'out.html')
  const data = {...sample, note:'</script><script>test()</script>$&'}
  writeFileSync(input, JSON.stringify(data))
  const result = cli('html', input, output)
  assert.equal(result.status, 0, result.stderr)
  const html = readFileSync(output, 'utf8')
  const match = html.match(/id="lea-snapshot">([^<]+)<\/script>/)
  assert.deepEqual(JSON.parse(match[1]), data)
  assert.notEqual(cli('html', input, output).status, 0)
  assert.equal(readFileSync(output, 'utf8'), html)
})

// Run the bundled UI functions with a minimal DOM. Canvas drawing is skipped.
test('演示与导入模式下七个页面、四个总览入口和晨报均可渲染', () => {
  const el = {classList:{toggle(){}}, scrollIntoView(){}, dataset:{}, style:{},
    showModal(){}, close(){}, addEventListener(){}, getBoundingClientRect(){}}
  const document = {body:el, querySelector:()=>el, addEventListener(){}, getElementById:()=>null}
  const script = template.split('<script>')[1].split('</script>')[0]
  assert.ok(template.includes("connect-src 'none'"))
  runInNewContext(script + `
    for (const input of [null, sample]) {
      if (input) load(input,true)
      assert.equal(navs.length,7)
      for (let i=0;i<7;i++) { go(i); assert.ok($('main').innerHTML.length) }
      for (let i=0;i<4;i++) jumpHub(i)
      showCatalog()
      assert.equal(liveCatalog.length,16)
      assert.equal(active.length, input ? 1 : 180)
      assert.ok(morning().text.includes('今日优先'))
    }
  `, {document, sample, assert, matchMedia:()=>({matches:false}), scrollTo(){}, location:{protocol:'file:'}})
})
