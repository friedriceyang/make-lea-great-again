// Generated from dashboard code. No browser code or dynamic evaluation.
const GEO={p:[{"n": "台湾"}, {"n": "河北"}, {"n": "山西"}, {"n": "内蒙古"}, {"n": "辽宁"}, {"n": "吉林"}, {"n": "黑龙江"}, {"n": "江苏"}, {"n": "浙江"}, {"n": "安徽"}, {"n": "福建"}, {"n": "江西"}, {"n": "山东"}, {"n": "河南"}, {"n": "湖北"}, {"n": "湖南"}, {"n": "广东"}, {"n": "广西"}, {"n": "海南"}, {"n": "四川"}, {"n": "贵州"}, {"n": "云南"}, {"n": "西藏"}, {"n": "陕西"}, {"n": "甘肃"}, {"n": "青海"}, {"n": "宁夏"}, {"n": "新疆"}, {"n": "北京"}, {"n": "天津"}, {"n": "上海"}, {"n": "重庆"}, {"n": "香港"}, {"n": "澳门"}]},num=x=>Number(x).toLocaleString('zh-CN'),sum=(a,k)=>a.reduce((s,x)=>s+x[k],0)
export function analyze(s){
 const runDay=s?.gen?.slice(0,10),runAt=s?.gen
 const fromFile=true,actions={},mode=0,periodRows=null,local=true
function time(s){let m=String(s).match(/^(\d{4})-(\d\d)-(\d\d)[ T](\d\d):(\d\d)(?::(\d\d))?$/);if(!m)return NaN;let t=Date.parse(s.replace(' ','T')+'+08:00');return isFinite(t)&&new Date(t+28800000).toISOString().slice(0,16)==s.slice(0,16).replace(' ','T')?t:NaN}
const states=['待研判','跟进中','已搁置','已完成'],status=x=>actions[x.key]?.status||states[0],working=x=>states.indexOf(status(x))<2,match=x=>x.match?.level||'未匹配',due=x=>x.expired?'已截止':!isFinite(x.h)?'待核时点':x.h<=0?'已截止':x.h<1?'不足 1 小时':x.h<=48?Math.ceil(x.h)+' 小时内':Math.floor(x.h/24)+' 天后',eligible=x=>x.h>0&&!x.expired,priority=x=>eligible(x)&&x.match&&working(x),ranked=()=>active.filter(priority).sort((a,b)=>a.h-b.h)
const mapNames=new Set(GEO.p.map(p=>p.n))
function shortProv(v){
 if(typeof v!=='string')return ''
 let p=v.trim().replace(/(?:壮族自治区|维吾尔自治区|回族自治区|自治区|特别行政区|省|市)$/,'')
 return mapNames.has(p)?p:''
}
function customerRegion(c){
 let name=c.n.trim()
 if(!name||['未署名客户','未署名订单','未分类'].includes(name))return {p:'未归省',basis:'归属待核'}
 let direct=shortProv(c.p)
 if(direct)return {p:direct,basis:'客户档案'}
 let g=data.fy_geo&&Object.hasOwn(data.fy_geo,c.n)?data.fy_geo[c.n]:null,p=shortProv(g?.p)
 return p?{p,basis:String(g.basis).includes('推断')?'推断归省':'原版归属表'}:{p:'未归省',basis:'归属待核'}
}
function regionData(type=mode){
 const areas=new Map([...mapNames,'未归省'].map(p=>[p,{p,v:0,clients:[],missing:0}]))
 if(type){
  data.cust.forEach((c,id)=>{
   let {p,basis}=customerRegion(c),o=typeof c.o==='string'&&/^\d+$/.test(c.o.trim())?+c.o:c.o,x=areas.get(p)
   if(!Number.isSafeInteger(o)||o<0){o=null;x.missing++}
   x.clients.push({id,o,basis})
   x.v+=o??0
  })
 }else for(let x of active)areas.get(shortProv(x.p)||'未归省').v++
 const sorted=[...areas.values()].filter(x=>x.p!=='未归省').sort((x,y)=>y.v-x.v||x.p.localeCompare(y.p,'zh-CN'))
 const list=sorted.filter(x=>x.v),other=areas.get('未归省'),total=sum(sorted,'v')+other.v,missing=sum(sorted,'missing')+other.missing
 return {areas,sorted,list,other,total,missing,unit:type?'单':'条'}
}
const newsCats={m:'军事',pp:'政策',c:'科技',o:'影视',g:'游戏',y:'AI'}
const fieldCat=x=>Object.hasOwn(newsCats,x.cat)?newsCats[x.cat]:String(x.cat||'其他')
const asList=x=>Array.isArray(x)?x:[]
function streams(){return [data.frontier||[],data.innov?.items||[],data.daily_push?.items||[],data.cust]}
const detailsText=x=>String(x.summary||x.desc_zh||x.desc||x.content||'')
const pathsK=[
 ['采购与政策','#54ebf2','采购路径','先核对采购主体、适用范围和时间，再判断能否参与。把公告原文、补充文件和核验日期放在一起。',[
 ['入围与成交','框架入围后，销售预测应该怎样记？',['直接计为成交额','标记资格，另跟踪实际订单'],1,'入围说明具备后续参与机会。把有效期、后续通知和成交凭证分开记录。'],
 ['变更核对','两个版本的交货日期不同，先做什么？',['回查发布渠道并记录变更','选更宽松的日期'],0,'核对项目编号、发布时间、变更条目及生效范围，保留原始文件。'],
 ['主体核验','两家单位简称相同就可以合并客户档案吗？',['可以，便于排名','核对全称和稳定标识后再决定'],1,'同名不等于同一主体，先并列候选，再根据可核验信息归并。']]],
 ['销售与谈判','#a794ff','需求访谈','把客户抽象的要求拆成场景、约束、责任人和下一次确认时间。',[
 ['澄清需求','客户说交付要快，最有用的追问是？',['哪天、何地、以哪一步为完成？','您觉得我们服务好吗？'],0,'发货、到货、签收、验收是不同的时间节点。'],
 ['价格异议','客户说另一个方案便宜 8%，先比较什么？',['立即同幅度降价','规格、税运、交付与售后范围'],1,'先核对可比范围，再讨论哪项服务或条件可以调整。'],
 ['推进下一步','哪个回访记录最便于后续跟进？',['客户挺有意向','周三由交付岗确认两地到货时间'],1,'写清日期、责任人和可交付的证据，减少重复沟通。']]],
 ['财务与供应链','#ffbe76','经营测算','比较同口径的收入和成本，把运输、交付与售后单独列出。',[
 ['毛利率','销售收入 100，商品成本 80。只计这两项时毛利率是多少？',['20%','25%'],0,'毛利率以销售收入为分母，20 除以 100 等于 20%。'],
 ['多点配送','订单收入 1 万，货品成本 8,800，另付三地运费各 200。扣除这些成本后还剩多少？',['1,200 元','600 元'],1,'三地运费共 600，按题设剩余 600，其他费用还需另算。'],
 ['账期起点','交付后 10 天验收，通过后再等 30 天付款。按题设从交付到付款多久？',['40 天','30 天'],0,'把交付到验收的等待时间也算入资金占用周期。']]],
 ['产品与品牌','#ff89b5','产品选型','比较使用场景、关键参数、配套耗材、兼容性与全周期成本。',[
 ['等效替代','同品牌新机替代老型号前，先拿什么证据？',['同一系列的宣传页','关键参数对照与兼容性测试'],1,'替代风险常来自接口、耗材与已有系统，需逐项验证。'],
 ['耗材成本','一支耗材 450 元，标称 3,000 页。按标称值每页多少钱？',['0.15 元','0.45 元'],0,'450 除以 3,000 等于 0.15，实际消耗还受覆盖率影响。'],
 ['服务范围','承诺全国售后，客户有偏远网点，应先核实什么？',['总部服务电话','具体地址、响应时间与备件能力'],1,'把笼统承诺转换为按地点验证的服务清单。']]],
 ['AI 与自动化','#5cafff','工具评估','先设计一组有人工答案的样本，比较漏报、误报和复核耗时。',[
 ['抽取复核','模型提取公告交期，怎样加速复查？',['同时给出原文片段与位置','只保留模型结论'],0,'保留出处能帮助判断起算时间、单位和适用范围。'],
 ['召回率','人工找到 20 个相关项目，系统正确找出其中 15 个，召回率是多少？',['80%','75%'],1,'15 除以 20 等于 75%。另查误报才能计算精确率。'],
 ['试点验收','哪个指标更适合评估销售自动化？',['生成文字总量','准确性达标后的净节省工时'],1,'净节省工时要扣除配置、复核和返工时间。']]],
 ['商业与决策','#8de58d','判断质量','记录当时的判断、证据和可改变判断的条件，事后再对照结果。',[
 ['样本偏差','只分析成交客户，能解释丢单原因吗？',['还需对照同类未成交案例','可以，成交案例最完整'],0,'只看成功记录容易忽略未成交客户遇到的约束。'],
 ['结构变化','两个品类各自成交率都上升，总成交率可能下降吗？',['不会','可能，品类权重会变'],1,'低成交率品类占比增大时，总体指标可能向下。先分组再比较。'],
 ['反向验证','判断一个地区值得开拓，最需要补哪类信息？',['会推翻判断的准入或履约限制','只找支持判断的案例'],0,'预先写下什么证据会使你改变决定，有助于避免确认偏误。']]]
]
const seaNames=['重点开拓','重点维护','挖掘复购','持续观察','资料待核'],seaColors=['#ff6b79','#ffc15d','#479cf6','#40566b','#74668c']
function seaStats(){
 const bids=regionData(0),orders=regionData(1),known=periodRows
 const rows=[...mapNames].map(p=>{
  let a=bids.areas.get(p),o=orders.areas.get(p),r=known?.areas.get(p)
  return {p,b:known?r?.b??null:a.v,o:known?r?.o??null:(!o.clients.length||o.missing?null:o.v),clients:o.clients}
 })
 const mid=k=>{let v=rows.map(x=>x[k]).filter(n=>n>0).sort((a,b)=>a-b);return v.length?(v[Math.floor((v.length-1)/2)]+v[Math.floor(v.length/2)])/2:Infinity}
 let B=mid('b'),O=mid('o')
 for(let x of rows)x.q=x.o==null||x.b==null||!isFinite(B)||!isFinite(O)?4:x.b>=B?(x.o>=O?1:0):(x.o>=O?2:3)
 rows.sort((a,b)=>a.q-b.q||(b.b??-1)-(a.b??-1)||(a.o??-1)-(b.o??-1))
 return {rows,B,O,ub:bids.other.v,uo:orders.other.v}
}
const seaNum=n=>n==null?'—':num(n)
const seaPeriod=()=>periodRows?periodRows.start+' 至 '+periodRows.end:'在窗商机 × 历史订单'
 if(fromFile){JSON.stringify(s,(k,v)=>{if(v&&typeof v==='object'&&(Object.hasOwn(v,'toString')||Object.hasOwn(v,'valueOf')))throw Error('快照字段异常');return v})}

 if(!s||!Array.isArray(s.feed)||!Array.isArray(s.cust)||!Array.isArray(s.backend?.monthly)||!s.backend.monthly.length||!isFinite(time(s.gen))||!Array.isArray(s.inq_match_groups)||!s.task_board||s.feed.length>15000||!s.feed.every(x=>x&&typeof x.n==='string'&&typeof x.p==='string'&&typeof x.dl_raw==='string'&&isFinite(+x.bg)&&+x.bg>=0&&(!x.c||typeof x.c==='string'))||!s.cust.every(x=>typeof x.n==='string'&&(!x.t||typeof x.t==='string'))||!s.backend.monthly.every(x=>/^\d{4}-\d{2}$/.test(x.period)&&['cnt','amt','finished_amt','intransit_amt','canceled_amt'].every(k=>Number.isFinite(x[k])))||!s.inq_match_groups.every(g=>typeof g.name==='string'&&Array.isArray(g.items)&&g.items.every(x=>x&&typeof x.title==='string'))||!Object.values(s.task_board).every(t=>Array.isArray(t.items)&&t.items.every(i=>i&&typeof i.title==='string'))||![s.frontier,s.innov?.items,s.daily_push?.items,s.metrics,s.opp_list,s.cat_stats].every(a=>a==null||Array.isArray(a)&&a.every(x=>x&&typeof x==='object')))throw Error('请选择 nightcity/data/snapshot.json，检查时间、标讯、客户、月报与任务字段。')
 let asof=time(runAt||s.gen),key=x=>JSON.stringify([x.n,x.dl_raw,+x.bg]),pool=s.inq_match_groups.flatMap(g=>g.items.map(i=>({...i,customer:g.name}))),freq=new Map()
 for(let x of s.feed)freq.set(key(x),(freq.get(key(x))||0)+1)
 let poolIndex=new Map()
 for(let i of pool){let k=key({n:i.title,dl_raw:i.deadline,bg:i.budget});if(!poolIndex.has(k))poolIndex.set(k,[]);poolIndex.get(k).push(i)}
 let raw=s.feed.map((x,id)=>{let matches=poolIndex.get(key(x))||[],ambig=matches.length>1||freq.get(key(x))>1
 return {...x,p:shortProv(x.p)||x.p,id,key:JSON.stringify([x.n,x.b,x.p,x.dl_raw,x.bg,id]),bg:+x.bg,h:(time(x.dl_raw)-asof)/36e5,match:!ambig?matches[0]:null,ambig}})
 if(s.v37m!=null&&(!Array.isArray(s.v37m)||s.v37m.some(m=>!m||typeof m.period!=='string'||!Number.isFinite(m.amt))))throw Error('V37 月表格式错误。')
 if(s.backend.monthly.some(m=>+m.period.slice(-2)<1||+m.period.slice(-2)>12))throw Error('月份无效')
 if(new Set(s.backend.monthly.map(m=>m.period)).size!==s.backend.monthly.length)throw Error('月表期间重复，请核实。')
 s={...s,backend:{...s.backend,monthly:[...s.backend.monthly].sort((a,b)=>a.period.localeCompare(b.period))}}
 const data=s,active=raw.filter(eligible)
function morning(){
 const day=runDay||data.gen.slice(0,10),stamp=Date.parse(day),tick=Math.floor(stamp/86400000),jobs=ranked().slice(0,3)
 const stale=data.cust.map((c,i)=>({c,i,days:Math.floor((stamp-Date.parse(String(c.ld||'').slice(0,10)))/86400000)})).filter(v=>v.days>=90&&Number.isFinite(v.days)&&v.c.o>0).sort((a,b)=>b.c.o-a.c.o||b.days-a.days).slice(0,3)
 const pool=seaStats().rows,region=pool.find(r=>r.q===0)||pool.filter(r=>r.b>0).sort((a,b)=>b.b-a.b)[0]
 const [feed,git,daily]=streams()
 const sortNews=(a,b)=>String(b.x.time||b.x.date||'').localeCompare(String(a.x.time||a.x.date||''))
 const news=feed.map((x,i)=>({x,i})).sort(sortNews)
 const headline=news.find(z=>['政策','科技','AI'].includes(fieldCat(z.x)))||news[0]
 const lesson=daily.map((x,i)=>({x,i})).sort(sortNews)[0]
 let tools=git.map((x,i)=>({x,i})).filter(z=>/技能|办公|工单|投屏|视频|模型|知识|AI |自动化|Codex/i.test(z.x.repo+' '+detailsText(z.x))).sort((a,b)=>b.x.stars-a.x.stars)
 const tool=tools[tick%tools.length],id=tick%18
 let entries=[
 ['今日优先',jobs.map(x=>[x.n,x.p+' · '+due(x)+' · '+x.match.customer,'bid:'+x.id]),'暂无可直接推进的在窗匹配，去雷达核对其他项目。','nav:1'],
 ['客户回访',stale.map(v=>[v.c.n,v.days+' 天未交易 · 历史 '+v.c.o+' 单','visit:'+v.i]),'没有同时满足有历史订单、最近交易已满 90 天的档案。','news:3'],
 ['市场机会',region?[[region.p+' · '+seaNames[region.q],seaPeriod()+' · '+seaNum(region.b)+' 条 / '+seaNum(region.o)+' 单','morningArea:'+region.p]]:[],'缺少可比较的商机。','hub:1'],
 ['行业观察',headline?[[headline.x.title,[fieldCat(headline.x),headline.x.source,headline.x.time].filter(Boolean).join(' · '),'morningRead:0-'+headline.i]]:[],'当前快照暂无资讯。','news:0'],
 ['今日学习',lesson?[[lesson.x.title,(lesson.x.date||'')+' · '+asList(lesson.x.questions).length+' 道自测','morningRead:2-'+lesson.i]]:[],'可在星图里完成一次自测。','hub:2'],
 ['今日工具',tool?[[tool.x.repo,detailsText(tool.x).slice(0,80)+' · 采集于 '+String(data.innov?.fetched_at||'未标注').slice(0,10),'morningRead:1-'+tool.i]]:[],'没有匹配业务关键词的项目，查看全部仓库。','news:1'],
 ['今日思考',[[pathsK[Math.floor(id/3)][4][id%3][1],'选择答案，点亮知识星图','quiz:'+id]],'','hub:2']
 ]
 let due48=active.filter(x=>x.h<=48).length
 const summary='按快照时点统计，在窗商机 '+active.length+' 条，48 小时内截止 '+due48+' 条，待核实匹配 '+ranked().length+' 条。'
 let text=['# 炒炒军团 · CEO 晨报',data.gen+' · '+'本地快照',summary,...entries.flatMap(([h,a,t])=>['','## '+h,...(a.length?a.map(([n,k])=>'- '+n+'　'+k):[t])])].join('\n')
 return {entries,summary,text}
}

 const a=morning(),day=runDay||s.gen.slice(0,10),lines=a.text.split('\n')
 const sourceTimes=(s.freshness?.modules||[]).map(z=>z.label+' 截至 '+z.as_of+(z.stale?' · 待更新':''))
 const roles=Object.keys(s.task_board).sort()
 const work=roles.map(k=>{
   const events=s.task_board[k].items.filter(x=>String(x.at).startsWith(day))
   return '- '+k+'　'+(events.length?events.map(x=>x.title).join('、'):'未见当日回填')
 })
 const brief=[lines[0],lines[1]+' · 北京时间','按快照回放，行动前请复核公告及截止时间。',...sourceTimes,...lines.slice(2),'','## 七岗回填',...work].join('\n')
 const summary={
   snapshotTime:s.gen, timeZone:'Asia/Shanghai', total:s.feed.length,
   active:active.length, due48h:active.filter(x=>x.h<=48).length,
   uniqueMatches:ranked().length, ambiguousActive:active.filter(x=>x.ambig).length,
   customers:s.cust.length, roles:roles.length
 }
 return {summary,brief}
}
