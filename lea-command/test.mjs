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
test('演示与导入模式下八个页面、九个总览入口和晨报均可渲染', () => {
  const el = {classList:{toggle(){}}, scrollIntoView(){}, dataset:{}, style:{},
    showModal(){}, close(){}, addEventListener(){}, getBoundingClientRect(){}}
  const document = {body:el, querySelector:()=>el, addEventListener(){}, getElementById:()=>null}
  const script = template.split('<script>')[1].split('</script>')[0]
  assert.ok(template.includes("connect-src 'none'"))
  runInNewContext(script + `
    for (const input of [null, sample]) {
      if (input) load(input,true)
      assert.equal(navs.length,8)
      for (let i=0;i<8;i++) { go(i); assert.ok($('main').innerHTML.length) }
      for (let i=0;i<9;i++) jumpHub(i)
      showCatalog()
      assert.equal(liveCatalog.length,16)
      assert.equal(active.length, input ? 1 : 180)
      assert.ok(morning().text.includes('今日优先'))
    }
  `, {document, sample, assert, matchMedia:()=>({matches:false}), scrollTo(){}, location:{protocol:'file:'}})
})

function exercise(body){
  const el={classList:{toggle(){}},style:{},dataset:{},scrollIntoView(){},close(){},addEventListener(){}}
  const document={body:el,querySelector:()=>el,addEventListener(){},getElementById:()=>null}
  const s=template.split('<script>')[1].split('</script>')[0]
  return runInNewContext(s+body,{assert,sample,document,URL,matchMedia:()=>({matches:false}),scrollTo(){},location:{protocol:'file:'}})
}
test('试算按占款天数计息，拦截空字段、超额让利及负费率',()=>exercise(`
 assert.equal(calc8([10,100,70,10,100,365,10]).profit,20)
 assert.equal(calc8([10,100,70,100,100,365,10]).rate,null)
 for (const v of ['',101,-1])assert.equal(calc8([1,100,70,v,0,0,0]),null)
`))
test('中标样本去重、校验和快照隔离',()=>exercise(`
 const record={day:'2026-12-20',region:'江苏',buyer:'演示学校',winner:'演示中标方',item:'第 1 包',amount:8900,source:'https://example.org/1'}
 assert.equal(clean8([record,record]).length,1)
 for(const x of [{source:'javascript:alert(1)'},{amount:0},{day:'2026-02-30'}])assert.throws(()=>clean8([{...record,...x}]))
 load({...sample,awards:[record]},true)
 assert.ok(graph8().includes('演示中标方'))
 load(sample,true)
 assert.equal(awards8.length,0)
 tab8=1;assert.ok(market8().includes('未提供中标结果'))
`))
test('三种角色各三轮离线训练，承诺风险单列',()=>exercise(`
 ;(async()=>{
  for(let i=0;i<3;i++){
   restart8(i)
   for(const answer of hints8[i]){talk8.draft=answer;await say8()}
   assert.equal(talk8.log.filter(x=>x.ok).length,3)
  }
  restart8(0);talk8.draft='保证没问题，规格一致';await say8()
  assert.ok(talk8.log[0].warn&&!talk8.log[0].ok)
 })()
`))
test('原方案八个主入口的顺序与四类风险',()=>exercise(`
 load(sample,true)
 assert.equal(menu9.map(i=>navs[i]).join('/'),'指挥总览/商机雷达/客户档案/经营分析/主营及商品/风险与决策/七岗协同/情报站')
 const x={...all[0],expired:true,h:6,bg:0,ambig:true}
 assert.equal(issue9(x).join('/'),'时点冲突/预算待核/重复候选')
 assert.ok(risk9().includes('同单异额'))
 assert.ok(risk9().includes('待补来源'))
 assert.equal(issue9({...x,h:NaN})[0],'时点待核')
`))
test('授权日期按快照日计算，缺失与明确阻断分列',()=>exercise(`
 load(sample,true)
 assert.equal(status9({expires:'2026-12-28'})[1],'red')
 assert.equal(status9({expires:'2026-12-31',delivery:'2027-01-01'})[1],'red')
 assert.equal(status9({expires:'',delivery:'2027-01-01'})[1],'warn')
 assert.throws(()=>normalize9([{sku:'A',expires:'2026-02-30'}]))
 assert.ok(authority9('').includes('没有可定位的到期日'))
`))
test('月表按期间排序，不补造缺失月份的金额',()=>{
 const row=sample.backend.monthly[0]
 assert.throws(()=>analyze({...sample,backend:{monthly:[row,row]}}),/期间重复/)
 exercise(`
  const m=sample.backend.monthly[0]
  load({...sample,backend:{monthly:[m,{...m,period:'2026-10'}]}},true)
  assert.equal(data.backend.monthly[0].period,'2026-10')
  assert.ok(chart().includes('2026-11 无数据'))
 `)
})
test('七岗复查只用明确时间，创新卡给出验证问题',()=>exercise(`
 load(sample,true)
 const x={title:'核实库存',at:'2026-12-28 10:00',status:'阻断中'}
 assert.ok(task9(x).includes('缺少有效起止时点'))
 assert.ok(task9({...x,blocked_at:'2026-12-29 07:15',review_result:'待核库存'}).includes('1 小时 45 分钟'))
 assert.ok(lens9({repo:'demo/pdf',desc:'文档'}).includes('验证问题'))
 assert.ok(timeNote9({...all[0],previous:{deadline:'2026-12-29 07:15'}}).includes('原截止'))
 assert.ok(detail9(sample.cust[0],0).includes('距最近交易'))
`))
test('首页晶体始终在业务指标前，切换定位保留晶体',()=>{
 const elements=new Map(),events={}
 const get=k=>{
  if(!elements.has(k))elements.set(k,{style:{},dataset:{},classList:{toggle(){}},close(){},focus(){},scrollIntoView(){this.seen=true}})
  return elements.get(k)
 }
 const document={body:get('body'),querySelector:get,getElementById:()=>null,addEventListener:(k,fn)=>{(events[k]??=[]).push(fn)}}
 const history={scrollRestoration:'auto'}
 const click=a=>events.click.forEach(fn=>fn({target:{closest:s=>s==='[data-a]'?{dataset:{a}}:null}}))
 assert.ok(template.indexOf('id="crystalHero"')<template.indexOf('id="heading"'))
 runInNewContext(template.split('<script>')[1].split('</script>')[0]+`
  for(const s of [null,sample]){
   if(s)load(s,true)
   const orig=$('#crystalHero').innerHTML
   assert.ok(orig.includes('id="energyCanvas"'))
   assert.ok(orig.indexOf('财年晶体汇报')<orig.indexOf('日常指挥'))
   click('daily9')
   assert.ok($('#dailyDesk').seen)
   assert.equal($('#crystalHero').innerHTML,orig)
   click('report9')
   go(1);assert.equal($('#crystalHero').innerHTML,'')
   jumpHub(0);assert.equal($('#crystalHero').innerHTML,orig)
  }
 `,{document,history,click,assert,sample,matchMedia:()=>({matches:false}),scrollTo(){},location:{protocol:'file:'}})
 assert.equal(history.scrollRestoration,'manual')
})
