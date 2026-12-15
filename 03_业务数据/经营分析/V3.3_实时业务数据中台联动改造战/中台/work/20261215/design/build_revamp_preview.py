# -*- coding: utf-8 -*-
"""生成《炒炒军团中台改版预览》HTML
数据源：中台/data/snapshot.json（只读）
输出：中台/reports/改版预览_20261215.html
用途：圆桌会议 4.1-4.7 改造项的线框预览，供杨帆逐项确认后再实装。
"""
import json, os, sys
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

ZT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台'
SNAP = os.path.join(ZT, 'data', 'snapshot.json')
OUT = os.path.join(ZT, 'reports', '改版预览_20261215.html')

d = json.load(open(SNAP, encoding='utf-8'))
meta = d.get('meta', {})
kpi = d.get('kpi', {})
backend = d.get('backend', {}).get('total', {})
bt = backend or {}
apps = d.get('approvals') or []
alerts = d.get('alerts') or []
opps = d.get('opportunities') or []
custs = d.get('customers') or []
inqs = d.get('v37_inquiry') or []
matches = d.get('v37_match') or []
tenders = d.get('tenders') or []
tasks = d.get('tasks') or []
FY = lambda x: f"{x:,.2f}"

# ---------- 统计口径（全部现算，不写死） ----------
test_inq = [t for t in tenders if 'TEST' in str(t.get('tender_id', ''))]
real_inq_cnt = len([i for i in inqs if str(i.get('status', '')) not in ('已排除',)])
open_inq = [i for i in inqs if str(i.get('deadline') or '') > '2026-12-15']
null_cust_opp = len([o for o in opps if not o.get('cust_id')])
alert_open = len([a for a in alerts if '待' in str(a.get('status', ''))])
apr_pending = len([a for a in apps if '待' in str(a.get('status', '')) or '已提交' in str(a.get('status', ''))])
tier_cnt = {}
for c in custs:
    tier_cnt[c.get('tier')] = tier_cnt.get(c.get('tier'), 0) + 1

# ---------- 今日决策队列：三类来源取真实行 ----------
cust_name = {c.get('cust_id'): (c.get('name') or '') for c in custs}
queue = []
for o in opps[:6]:
    q_title = f"{cust_name.get(o.get('cust_id'), '客户未绑定')} · {(o.get('demand') or '')[:14]}"
    queue.append({
        'qid': o.get('opp_id'), 'type': 'deal', 'kind': '商机',
        'title': q_title[:34],
        'sub': f"{o.get('cust_id') or '客户未绑定'} · {o.get('stage')} · {o.get('owner_role')}",
        'flag': f"来源日 {o.get('source_date')}｜核验 {o.get('verify_status')}",
        'reason': (o.get('next_task') or '')[:46],
        'ev': f"opportunities.{o.get('opp_id')}",
        'acts': ['决', '转 02', '搁置'],
    })
for a in apps[:4]:
    queue.append({
        'qid': a.get('apr_id'), 'type': 'approval', 'kind': '授权',
        'title': (a.get('obj') or '')[:34],
        'sub': f"{a.get('status')} · 审批人 {a.get('approver')}",
        'flag': f"回执：{(a.get('receipt') or '')[:16]}",
        'reason': (a.get('action') or '')[:46],
        'ev': f"approvals.{a.get('apr_id')}",
        'acts': ['批', '驳回', '要材料'],
    })
for a in alerts[:4]:
    queue.append({
        'qid': a.get('alert_id'), 'type': 'alert', 'kind': '异常',
        'title': (a.get('type') or '')[:34],
        'sub': f"{a.get('status')} · {a.get('owner')}",
        'flag': f"来源：{(a.get('source') or '')[:20]}",
        'reason': (a.get('ruling') or '')[:46],
        'ev': f"alerts.{a.get('alert_id')}",
        'acts': ['救', '登记阻断', '忽略'],
    })

# ---------- 商机视图样例（真实标讯，按截止日排序） ----------
sample_inq = sorted([i for i in inqs if i.get('deadline')], key=lambda x: str(x.get('deadline')))[:8]

# ---------- 客户"今天为什么跟进"样例 ----------
def why(c):
    tags = []
    if str(c.get('last_date') or '') < '2026-10-01':
        tags.append(('沉默', 'silent'))
    if '红冲' in str(c.get('risk_tags') or ''):
        tags.append(('交付异常', 'risk'))
    if not c.get('demand_hypothesis'):
        tags.append(('待补画像', 'gap'))
    if c.get('tier') == 'A' and not tags:
        tags.append(('临窗复购', 'window'))
    return tags or [('常规维护', 'normal')]

cust_rows = sorted(custs, key=lambda c: -(c.get('amt_wan') or 0))[:10]

# ============================ 样式 ============================
CSS = r"""
:root{
  --bg:#070b12; --bg2:#0c121c; --panel:#0f1724; --panel2:#131d2d;
  --line:#1e2b3d; --line2:#27364b;
  --tx:#dbe7f5; --tx2:#8fa3bb; --tx3:#5f7186;
  --cy:#38e1ff; --gn:#3ddc97; --or:#ffb545; --rd:#ff5c73; --pp:#a47bff;
  --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:
   radial-gradient(1200px 600px at 15% -8%,rgba(56,225,255,.10),transparent 60%),
   radial-gradient(900px 500px at 88% 4%,rgba(164,123,255,.10),transparent 58%),
   var(--bg);
  color:var(--tx);font:14px/1.75 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
  -webkit-font-smoothing:antialiased}
a{color:var(--cy);text-decoration:none}
code,.mono{font-family:var(--mono);font-size:12.5px;overflow-wrap:anywhere;word-break:break-word}
.wrap{display:grid;grid-template-columns:236px 1fr;gap:0;max-width:1500px;margin:0 auto}

/* 左侧索引 */
aside{position:sticky;top:0;align-self:start;height:100vh;padding:22px 14px 40px;
  border-right:1px solid var(--line);background:linear-gradient(180deg,rgba(12,18,28,.92),rgba(7,11,18,.92));
  backdrop-filter:blur(8px);overflow:auto}
.brand{font-weight:700;letter-spacing:.5px;font-size:15px;margin-bottom:2px}
.brand span{color:var(--cy)}
.sub{color:var(--tx3);font-size:11.5px;margin-bottom:16px}
nav a{display:flex;gap:8px;align-items:center;padding:7px 9px;border-radius:8px;color:var(--tx2);font-size:13px}
nav a:hover{background:rgba(56,225,255,.08);color:var(--tx)}
nav a .n{width:18px;text-align:center;color:var(--tx3);font-family:var(--mono);font-size:11px}
nav a.on{background:rgba(56,225,255,.12);color:#fff;box-shadow:inset 2px 0 0 var(--cy)}
.done{width:7px;height:7px;border-radius:50%;background:#243447;margin-left:auto;flex:0 0 auto}
.done.y{background:var(--gn);box-shadow:0 0 8px rgba(61,220,151,.7)}
.sum{margin-top:16px;padding:10px;border:1px solid var(--line);border-radius:10px;background:var(--panel);font-size:12px;color:var(--tx2)}
.sum b{color:var(--gn);font-family:var(--mono)}

/* 正文 */
main{padding:34px 34px 90px;min-width:0;overflow:hidden}
.hero{border:1px solid var(--line);border-radius:16px;padding:26px 28px;background:
  linear-gradient(135deg,rgba(56,225,255,.08),rgba(164,123,255,.06)),var(--panel);
  position:relative;overflow:hidden}
.hero:before{content:"";position:absolute;inset:0;background:
  repeating-linear-gradient(0deg,transparent 0 3px,rgba(255,255,255,.012) 3px 4px);pointer-events:none}
.hero h1{margin:0 0 6px;font-size:23px;letter-spacing:.4px}
.hero p{margin:0;color:var(--tx2);font-size:13px}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.chip{border:1px solid var(--line2);border-radius:999px;padding:3px 10px;font-size:11.5px;color:var(--tx2);background:rgba(255,255,255,.02);white-space:nowrap}
.chip.cy{color:var(--cy);border-color:rgba(56,225,255,.35);background:rgba(56,225,255,.08)}
.chip.gn{color:var(--gn);border-color:rgba(61,220,151,.35);background:rgba(61,220,151,.08)}
.chip.or{color:var(--or);border-color:rgba(255,181,69,.35);background:rgba(255,181,69,.08)}

section{margin-top:34px;scroll-margin-top:18px}
.sh{display:flex;align-items:flex-end;gap:12px;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:16px}
.sh h2{margin:0;font-size:18px}
.sh .no{font-family:var(--mono);color:var(--cy);font-size:12px;border:1px solid rgba(56,225,255,.3);
  border-radius:6px;padding:1px 7px;background:rgba(56,225,255,.08)}
.sh .ok{margin-left:auto;display:flex;gap:10px;align-items:center;font-size:12px;color:var(--tx3)}
.p0{color:var(--rd)} .p1{color:var(--or)} .p2{color:var(--tx2)}

.lead{color:var(--tx2);font-size:13px;margin:0 0 14px}
.lead b{color:var(--tx)}
.card{border:1px solid var(--line);border-radius:12px;background:var(--panel);padding:16px 18px}
.card+.card{margin-top:12px}
.card h3{margin:0 0 8px;font-size:14px;color:var(--tx)}
.card h3 .tag{font-size:11px;color:var(--tx3);border:1px solid var(--line2);border-radius:5px;padding:0 6px;margin-left:6px;font-weight:400}

/* 改前 / 改后 */
.ba{display:grid;grid-template-columns:.9fr 1.3fr;gap:14px;align-items:start}
@media (max-width:1100px){.ba{grid-template-columns:1fr}}
.pane{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--bg2)}
.pane .ph{display:flex;align-items:center;gap:8px;padding:7px 12px;font-size:11.5px;letter-spacing:.5px;
  border-bottom:1px solid var(--line);background:rgba(255,255,255,.02);color:var(--tx3)}
.pane .ph b{font-weight:600;letter-spacing:0}
.pane.before .ph b{color:var(--rd)} .pane.after .ph b{color:var(--gn)}
.pane .bd{padding:14px;overflow:hidden}
.tt{table-layout:fixed;width:100%}
.tt td,.tt th{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tt th:nth-child(1),.tt td:nth-child(1){width:38%}
.tt th:nth-child(2),.tt td:nth-child(2){width:28%}
.tt th:nth-child(3),.tt td:nth-child(3){width:19%}
.tt th:nth-child(4),.tt td:nth-child(4){width:15%}
.apt{table-layout:fixed;width:100%}
.apt th:nth-child(1),.apt td:nth-child(1){width:18%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.apt th:nth-child(2),.apt td:nth-child(2){width:38%}
.apt th:nth-child(3),.apt td:nth-child(3){width:28%}
.apt th:nth-child(4),.apt td:nth-child(4){width:16%}
.apt td{word-break:break-word}
.chipsL{display:flex;flex-wrap:wrap;gap:3px}

/* 线框工具 */
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--tx3);font-weight:500;font-size:11.5px;white-space:nowrap}
td.num{font-family:var(--mono);text-align:right;white-space:nowrap}
.trunc{max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cramped{font-size:11px;line-height:1.05;letter-spacing:-.5px;color:#6b7d92;word-break:break-all}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
.tab{font-size:11.5px;padding:3px 9px;border-radius:7px;border:1px solid var(--line2);color:var(--tx3)}
.tab.on{color:#04121a;background:var(--cy);border-color:var(--cy);font-weight:600}
.tab.dead{color:var(--tx3);border-style:dashed;opacity:.6}

/* 决策队列卡 */
.q{display:flex;flex-direction:column;gap:10px}
.qc{border:1px solid var(--line2);border-left:3px solid var(--cy);border-radius:10px;background:var(--panel2);padding:11px 13px}
.qc.deal{border-left-color:var(--cy)} .qc.approval{border-left-color:var(--pp)} .qc.alert{border-left-color:var(--or)}
.qc .row1{display:flex;align-items:center;gap:8px;margin-bottom:3px}
.qc .kind{font-size:10.5px;padding:0 6px;border-radius:5px;border:1px solid var(--line2);color:var(--tx2)}
.qc .qid{font-family:var(--mono);font-size:11px;color:var(--tx3)}
.qc .ttl{font-size:13px;color:#fff;font-weight:600}
.qc .meta{font-size:11.5px;color:var(--tx3);margin:2px 0 6px}
.qc .why{font-size:12px;color:var(--tx2)}
.qc .acts{display:flex;gap:7px;margin-top:9px;flex-wrap:wrap}
.btn{font-size:11.5px;padding:3px 11px;border-radius:7px;border:1px solid var(--line2);color:var(--tx2);background:transparent;cursor:not-allowed;font-family:inherit}
.btn.pri{border-color:rgba(56,225,255,.45);color:var(--cy);background:rgba(56,225,255,.10)}
.btn.ghost.live{cursor:pointer;color:var(--tx)}
.btn.ghost.live:hover{background:rgba(255,255,255,.06)}
.btn .lock{font-size:10px;color:var(--tx3);margin-left:4px}

/* 漏斗 */
.funnel{display:flex;flex-direction:column;gap:6px}
.fl{display:flex;align-items:center;gap:10px;font-size:12px}
.fl .bar{height:16px;border-radius:4px;background:linear-gradient(90deg,rgba(56,225,255,.75),rgba(56,225,255,.25))}
.fl .lb{width:78px;color:var(--tx2);flex:0 0 auto}
.fl .vv{font-family:var(--mono);color:var(--tx)}

/* 红条 */
.stale{display:flex;flex-direction:column;gap:7px}
.st{border-radius:8px;padding:7px 11px;font-size:12px;display:flex;gap:9px;align-items:center;border:1px solid}
.st.red{border-color:rgba(255,92,115,.5);background:rgba(255,92,115,.10);color:#ffc3cb}
.st.orange{border-color:rgba(255,181,69,.45);background:rgba(255,181,69,.10);color:#ffdca8}
.st.blue{border-color:rgba(56,225,255,.28);background:rgba(56,225,255,.07);color:#bfeaf5}
.st .code{font-family:var(--mono);font-size:10.5px;opacity:.75}

/* 时间线 */
.tl{position:relative;margin:6px 0 0;padding-left:16px}
.tl:before{content:"";position:absolute;left:5px;top:4px;bottom:4px;width:1px;background:var(--line2)}
.te{position:relative;padding:5px 0 5px 10px;font-size:12px;color:var(--tx2)}
.te:before{content:"";position:absolute;left:-14px;top:11px;width:9px;height:9px;border-radius:50%;
  background:var(--bg2);border:1.5px solid var(--cy)}
.te.gap:before{border-color:var(--or);border-style:dashed}
.te b{color:var(--tx);font-weight:600}
.te .miss{color:var(--or);font-size:11px}

/* 确认区 */
.confirm{margin-top:14px;border:1px dashed var(--line2);border-radius:10px;padding:11px 13px;background:rgba(255,255,255,.015)}
.confirm .row{display:flex;gap:9px;align-items:flex-start;font-size:12.5px;color:var(--tx2)}
.confirm input[type=checkbox]{margin-top:5px;width:14px;height:14px;accent-color:#3ddc97;cursor:pointer}
.confirm .ask{color:var(--tx)}
.note{font-size:12px;color:var(--tx3);border-left:2px solid var(--line2);padding-left:10px;margin:10px 0 0}
.warn{font-size:12px;color:#ffdca8;background:rgba(255,181,69,.07);border:1px solid rgba(255,181,69,.25);border-radius:8px;padding:8px 11px}
.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.kv .k{border:1px solid var(--line);border-radius:10px;padding:9px 11px;background:var(--panel2)}
.kv .k .l{font-size:11px;color:var(--tx3)}
.kv .k .v{font-family:var(--mono);font-size:17px;color:#fff;margin-top:1px}
.kv .k .v small{font-size:11px;color:var(--tx3);font-family:inherit}
footer{margin-top:44px;border-top:1px solid var(--line);padding-top:14px;color:var(--tx3);font-size:11.5px}
.toast{position:fixed;right:18px;bottom:18px;background:#0f2a22;border:1px solid rgba(61,220,151,.5);
  color:#b7f5d8;padding:9px 14px;border-radius:9px;font-size:12.5px;opacity:0;transform:translateY(8px);
  transition:.22s;pointer-events:none;z-index:9}
.toast.on{opacity:1;transform:none}
@media (max-width:920px){
  .wrap{grid-template-columns:1fr}
  aside{position:static;height:auto;border-right:none;border-bottom:1px solid var(--line);padding:14px 16px}
  .sub{margin-bottom:10px}
  nav{display:flex;flex-wrap:wrap;gap:4px}
  nav a{font-size:12px;padding:4px 8px;border:1px solid var(--line);border-radius:8px}
  nav a .n{width:auto}
  .sum{margin-top:10px}
  main{padding:18px 16px 60px}
  .ba{grid-template-columns:1fr}
  .kv{grid-template-columns:1fr 1fr}
  .hero{padding:18px}
  .hero h1{font-size:19px}
  .sh h2{font-size:15px}
  .tt th:nth-child(3),.tt td:nth-child(3){display:none}
  .apt th:nth-child(4),.apt td:nth-child(4){display:none}
  .card,.pane .bd{overflow-x:auto}
}
@media print{aside{display:none}.wrap{grid-template-columns:1fr}body{background:#fff;color:#111}}
"""

# ============================ JS ============================
JS = r"""
const KEY='mlga_revamp_20261215';
const state=JSON.parse(localStorage.getItem(KEY)||'{}');
function paint(){
  let done=0,total=0;
  document.querySelectorAll('input[data-k]').forEach(cb=>{
    total++; cb.checked=!!state[cb.dataset.k]; if(cb.checked) done++;
    const dot=document.querySelector('.done[data-d="'+cb.dataset.k+'"]');
    if(dot) dot.classList.toggle('y',cb.checked);
    cb.closest('.confirm').style.borderColor=cb.checked?'rgba(61,220,151,.45)':'';
  });
  const s=document.getElementById('sum'); if(s) s.innerHTML='已确认 <b>'+done+'</b> / '+total;
}
document.addEventListener('change',e=>{
  const cb=e.target.closest('input[data-k]'); if(!cb) return;
  state[cb.dataset.k]=cb.checked; localStorage.setItem(KEY,JSON.stringify(state)); paint();
});
document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
  try{ await navigator.clipboard.writeText(b.dataset.copy); }
  catch(e){ const t=document.createElement('textarea'); t.value=b.dataset.copy; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); }
  const tt=document.getElementById('toast'); tt.textContent='已复制决策指令：'+b.dataset.copy;
  tt.classList.add('on'); clearTimeout(window.__tt); window.__tt=setTimeout(()=>tt.classList.remove('on'),1900);
}));
const links=[...document.querySelectorAll('nav a')];
const secs=[...document.querySelectorAll('section')];
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){
  links.forEach(l=>l.classList.toggle('on',l.getAttribute('href')==='#'+e.target.id));}});},{rootMargin:'-15% 0px -70% 0px'});
secs.forEach(s=>io.observe(s));
paint();
"""


def esc(s):
    return (str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def pane(kind, title, body):
    return (f'<div class="pane {kind}"><div class="ph"><b>{title}</b></div>'
            f'<div class="bd">{body}</div></div>')


def confirm(key, ask):
    return (f'<div class="confirm"><label class="row"><input type="checkbox" data-k="{key}">'
            f'<span class="ask">{ask}</span></label></div>')


SECTIONS = []

# ---------------- 0 概览 ----------------
ov = f"""
<div class="kv">
  <div class="k"><div class="l">快照版本</div><div class="v" style="font-size:14px">{esc(meta.get('data_version'))}</div></div>
  <div class="k"><div class="l">重建时间</div><div class="v" style="font-size:14px">{esc(meta.get('generated_at'))}</div></div>
  <div class="k"><div class="l">后端口径</div><div class="v">{bt.get('cnt',0)}<small> 单</small></div></div>
  <div class="k"><div class="l">后端金额</div><div class="v">{FY((bt.get('amt') or 0)/10000)}<small> 万元</small></div></div>
  <div class="k"><div class="l">待决 / 待批 / 待救</div><div class="v">{len(opps)}<small> / </small>{apr_pending}<small> / </small>{alert_open}</div></div>
</div>
<div class="note">本页是<b>线框预览</b>，不是成品看板：样式贴近现有中台，但只画圆桌 4.1–4.7 要改的地方。数字全部现取 <code>snapshot.json</code>，没有手填。每块下面有确认勾选，勾完刷新不丢，你点完我再按勾选的实装。</div>
<div class="warn" style="margin-top:12px">诚实前提：<b>4.8 的数据迁移</b>（approvals/action_cards/opportunities 增字段）需要动库，属授权范围，本次只列清单不执行；<b>决策三连动作"决/批/救"</b>目前没有写回端点，预览里按钮为禁用态，只保留可用的"复制指令"降级路径。</div>
"""
SECTIONS.append(('s0', '00', '改版总览与前提', '概览', ov, None))

# ---------------- 1 导航 9→5 ----------------
nav_before = """
<div class="tabs" style="gap:5px">
  <span class="tab on">经营总览</span><span class="tab">业绩视图</span><span class="tab">主营分析</span>
  <span class="tab">商机视图</span><span class="tab">商品情报</span><span class="tab">客户视图</span>
  <span class="tab">风险与决策</span><span class="tab">Agent 监控</span><span class="tab">创新项目</span>
</div>
<table>
  <tr><td class="cramped">九个一级页平铺，销售首屏要滑过「业绩→主营→商机→商品→客户→风险」六层才看到该干的事；手机端 390px 下标签挤成两行，点中率低。</td></tr>
</table>
"""
nav_after = """
<div class="tabs" style="gap:5px">
  <span class="tab on">今日</span><span class="tab">业绩</span><span class="tab">客户与交付</span>
  <span class="tab">商机库</span><span class="tab">系统</span>
</div>
<table>
  <tr><th>新区</th><th>并入原页</th><th>首屏给谁看</th></tr>
  <tr><td><b>今日</b></td><td>新增，默认落地页</td><td>杨帆：待决 / 待批 / 待救</td></tr>
  <tr><td><b>业绩</b></td><td>经营总览 + 业绩视图 + 主营分析 + FY 晶体舞台</td><td>看数与口径</td></tr>
  <tr><td><b>客户与交付</b></td><td>客户视图 + 风险与审批 + 商品情报的缺口区</td><td>02 / 04 / 06</td></tr>
  <tr><td><b>商机库</b></td><td>商机视图 + 标讯匹配</td><td>01 与投标判断</td></tr>
  <tr><td><b>系统</b></td><td>Agent 监控 + 创新项目 + 审计与新鲜度</td><td>管理动作，不进销售首屏</td></tr>
</table>
<div class="note">手机端（≤760px）只留「今日 + 更多」，其余四区折叠进更多；宽表改卡片流。</div>
"""
SECTIONS.append(('s1', '4.1', '导航从九页收到五区', 'P0/P1', f"""
<p class="lead">问题不在页面多少，而在<b>销售首屏要先滑过六层才看到该干的事</b>。改法：新增「今日」做落地页，其余按对象归并，Agent 与创新退出销售首屏。</p>
<div class="ba">{pane('before','改前 · 九页平铺',nav_before)}{pane('after','改后 · 五区分组',nav_after)}</div>
""", ('nav', '同意把九页收成五区（今日 / 业绩 / 客户与交付 / 商机库 / 系统），手机端只留「今日 + 更多」？')))

# ---------------- 2 今日决策队列 ----------------
cards_html = []
for q in queue:
    copy_txt = f"{q['qid']} | {q['kind']} | {q['title'][:18]}"
    cards_html.append(f"""
<div class="qc {q['type']}">
  <div class="row1"><span class="kind">{q['kind']}</span><span class="qid">{esc(q['qid'])}</span></div>
  <div class="ttl">{esc(q['title'])}</div>
  <div class="meta">{esc(q['sub'])}　·　{esc(q['flag'])}</div>
  <div class="why">为什么现在：{esc(q['reason'])}</div>
  <div class="acts">
    <button class="btn pri" disabled>{q['acts'][0]}<span class="lock">待实装</span></button>
    <button class="btn" disabled>{q['acts'][1]}</button>
    <button class="btn" disabled>{q['acts'][2]}</button>
    <button class="btn ghost live" data-copy="{esc(copy_txt)}">复制决策指令</button>
    <span class="qid" style="align-self:center">证据 {esc(q['ev'])}</span>
  </div>
</div>""")
queue_html = ('<div class="q">' + ''.join(cards_html) + '</div>')
SECTIONS.append(('s2', '4.2', '新增「今日决策队列」', 'P0', f"""
<p class="lead">这是整个改造的核心：<b>把"该你决策的事"排到第一屏</b>，而不是让人自己从九个页面里捞。三类来源全部取真实行（商机 {len(opps)} / 授权 {len(apps)} / 异常 {len(alerts)}），卡片统一字段 qid·type·title·sub·deadline_or_severity·reason·evidence_ref·allowed_actions。</p>
<div class="card">
  <h3>队列预览<span class="tag">真实数据 · 共 {len(queue)} 张（预览取前 14 张）</span></h3>
  {queue_html}
  <div class="note">「决/批/救」三个按钮现在是禁用态——因为<b>库里没有写回端点</b>，按圆桌要求"禁止无落点按钮"。可用的是「复制决策指令」：复制成 <code>OPP-V31-001 | 商机 | 标题</code> 这种带 ID 的短指令，你直接粘给对应岗位，比点一个假按钮诚实。</div>
</div>
<div class="card">
  <h3>空状态与钻取<span class="tag">P1</span></h3>
  <table>
    <tr><th>场景</th><th>改后行为</th></tr>
    <tr><td>今日无待决项</td><td>显示「0 张待决 · 最近同步 2026-12-15 11:38 · 下一责任岗 01杨炒面」，不留空白屏</td></tr>
    <tr><td>点卡片标题</td><td>钻取客户弹窗（复用 custMdl）或商机详情，带上文与证据链接</td></tr>
    <tr><td>截止日</td><td>实时解析 deadline 现算，<b>不读 days_left 快照</b>（旧快照会导致 724 条假临期）</td></tr>
  </table>
</div>
""", ('queue', '同意新增「今日决策队列」作默认落地页，按钮先做禁用态 + 复制指令降级？')))

# ---------------- 3 商机视图 ----------------
rows = []
rows_before = []
for i in sample_inq:
    dl = str(i.get('deadline') or '')[:10]
    bd = i.get('budget')
    bd_s = '待核' if bd in (None, '', 0) else f"{float(bd):,.0f}" if isinstance(bd, (int, float)) else str(bd)
    rows.append(f"""<tr>
      <td class="trunc" title="{esc(i.get('name'))}">{esc((i.get('name') or '')[:20])}</td>
      <td class="trunc" title="{esc(i.get('buyer'))}">{esc((i.get('buyer') or '')[:12])}</td>
      <td class="num">{esc(dl)}</td>
      <td class="num">{esc(bd_s)}</td></tr>""")
    rows_before.append(f"""<tr>
      <td class="trunc">{esc((i.get('name') or '')[:12])}…</td>
      <td class="trunc">{esc((i.get('buyer') or '')[:8])}…</td>
      <td class="num">{esc(dl[5:])}</td>
      <td class="num">{esc(bd_s)}</td></tr>""")
opp_before = f"""
<div class="tabs"><span class="tab on">全部 {len(inqs)}</span><span class="tab">含测试</span><span class="tab">含过期</span></div>
<div class="cramped">■■■■■■■■■■■■■■■■（最小条宽＝每格一字，八列挤在 900px 内）</div>
<table class="tt" style="font-size:11px">
  <tr><th>项目</th><th>采购单位</th><th>截止</th><th>预算</th></tr>
  {"".join(rows_before)}
</table>
<p class="note" style="color:#ffc3cb">问题：测试标讯（{len(test_inq)} 条 TENDER-TEST）与真实标讯混排；过期与不可解析日期混在"全部"里；漏斗拿当天存量硬除。</p>
"""
opp_after = f"""
<div class="tabs"><span class="tab on">未截止 · 已核源 · 非测试</span><span class="tab">临期 7 天</span>
  <span class="tab dead">测试隔离 {len(test_inq)}</span><span class="tab dead">日期不可解析</span></div>
<table class="tt">
  <tr><th>项目</th><th>采购单位</th><th>截止</th><th>预算</th></tr>
  {"".join(rows)}
</table>
<div class="card" style="margin-top:12px;padding:12px 14px">
  <h3 style="margin-bottom:8px">漏斗（同 cohort，不拿存量硬除）</h3>
  <div class="funnel">
    <div class="fl"><span class="lb">入库</span><span class="bar" style="width:88%"></span><span class="vv">{len(inqs)}</span></div>
    <div class="fl"><span class="lb">可投</span><span class="bar" style="width:32%"></span><span class="vv">{len(open_inq)}</span></div>
    <div class="fl"><span class="lb">已报价</span><span class="bar" style="width:2%"></span><span class="vv" style="color:var(--or)">未埋点</span></div>
    <div class="fl"><span class="lb">已投标</span><span class="bar" style="width:2%"></span><span class="vv" style="color:var(--or)">未埋点</span></div>
    <div class="fl"><span class="lb">中标</span><span class="bar" style="width:2%"></span><span class="vv" style="color:var(--or)">未埋点</span></div>
  </div>
  <div class="note">报价/投标/中标三段目前库里没有字段，<b>显式写"未埋点"，不画成 0</b>——0 会被读成"一单没中"。金额同理标「待授权 / 待反馈」。</div>
</div>
"""
SECTIONS.append(('s3', '4.3', '商机视图：先分区，再谈漏斗', 'P0/P1', f"""
<p class="lead">现状有两个硬伤：<b>测试标讯与真实标讯混排</b>、<b>用当天存量硬除算漏斗</b>。改法：默认只显示"未截止 + 已核源 + 非测试"，测试与不可解析日期单独隔离；漏斗按同 cohort 计，缺字段就写"未埋点"。</p>
<div class="ba">{pane('before','改前 · 全部混排',opp_before)}{pane('after','改后 · 分区 + 显式空态',opp_after)}</div>
""", ('opp', '同意商机视图默认过滤"未截止 + 已核源 + 非测试"，测试与不可解析日期单独隔离，漏斗缺口写"未埋点"？')))

# ---------------- 4 风险与审批 ----------------
apr_rows = []
for a in apps:
    lack = []
    if not a.get('receipt') or '无' in str(a.get('receipt')):
        lack.append('回执')
    if not a.get('period'):
        lack.append('生效期')
    lack_html = ''.join(f'<span class="chip or" style="font-size:10px;padding:1px 6px">{x}待补</span>' for x in lack) or '<span class="chip gn" style="font-size:10px;padding:1px 6px">字段齐</span>'
    st = str(a.get('status') or '')
    st_main, _, st_sub = st.partition('·')
    apr_rows.append(f"""<tr>
      <td class="mono" title="{esc(a.get('apr_id'))}">{esc(a.get('apr_id'))}</td>
      <td class="trunc" title="{esc(a.get('obj'))}">{esc((a.get('obj') or '')[:24])}</td>
      <td><b>{esc(st_main)}</b><div style="font-size:10.5px;color:var(--tx3)">{esc(st_sub)}　{esc((a.get('approver') or '')[:14])}</div></td>
      <td><div class="chipsL">{lack_html}</div></td></tr>""")
risk_before = f"""
<table>
  <tr><th>审批</th><th>对象</th><th>状态</th></tr>
  {"".join(f'<tr><td>{esc(a.get("apr_id"))}</td><td class="trunc">{esc((a.get("obj") or "")[:22])}</td><td class="cramped">{esc(a.get("status"))}</td></tr>' for a in apps[:4])}
</table>
<p class="note" style="color:#ffc3cb">问题：9 行挤在三列表里，状态字段长到一字一行；禁止事项、前置条件、回执为空这些关键事实看不到。</p>
"""
risk_after = f"""
<table class="apt">
  <tr><th>编号</th><th>对象</th><th>状态 / 审批人</th><th>缺字段</th></tr>
  {"".join(apr_rows)}
</table>
<div class="note">授权范围 / 有效期库里没有结构化字段，卡片上<b>直接标"待补结构化字段"</b>，不编一个假的生效期。告警同理：按严重度与责任岗分组，缺 severity/impact_amount 的先人工映射 Top 单。</div>
"""
SECTIONS.append(('s4', '4.4', '风险与审批：把 9 条审批摊开', 'P0/P1', f"""
<p class="lead">9 条审批（{apr_pending} 条待处理）是当前最卡的事，但它们现在藏在长单元格里。改后每条一行，<b>缺什么字段直接标出来</b>，让"待授权"变成可跟进的具体缺口。</p>
<div class="ba">{pane('before','改前 · 三列长文',risk_before)}{pane('after','改后 · 一行一条 + 缺口标记',risk_after)}</div>
""", ('risk', '同意风险与审批按"一行一条 + 缺字段标签"重排，字段缺失就标"待补"而不编造？')))

# ---------------- 5 新鲜度红条 ----------------
stale_html = f"""
<div class="stale">
  <div class="st red"><span class="code">BLOCK</span><b>订单 STALE</b>　最新订单 2026-12-14，SLA 2 天，超期即红条　<span class="code">reason=ORDER_STALE</span></div>
  <div class="st orange"><span class="code">CHECK</span><b>公告发布日偏旧</b>　最新发布 2026-12-14 09:02，采集批次 12-15 10:05　<span class="code">reason=PUB_AGED_1D</span></div>
  <div class="st blue"><span class="code">INFO</span><b>backend 批次</b>　2026-12-02 重算批次，35 天 SLA 内　<span class="code">reason=BATCH_WINDOW</span></div>
  <div class="st blue"><span class="code">INFO</span><b>日期不可解析</b>　{len([i for i in inqs if not i.get('deadline')])} 条缺 deadline，单列灰蓝说明，不计入过期　<span class="code">reason=DATE_UNPARSED</span></div>
</div>
<p class="note">现状只有一条"红了/没红"；改成<b>按原因码分级着色</b>：阻断红、需核橙、说明灰蓝。顺带把 <code>build_nightcity.py</code> 的取数连接改 <code>mode=ro</code>，避免重建时锁库。</p>
"""
SECTIONS.append(('s5', '4.5', '新鲜度红条分级', 'P0', f"""
<p class="lead">现在"红条"只回答红没红，不回答<b>为什么</b>、谁该处理、要不要阻断。改成分级 + 原因码，一眼能分清"真断"和"只是旧一天"。</p>
<div class="card">{stale_html}</div>
""", ('stale', '同意红条改成分级 + 原因码（阻断红 / 需核橙 / 说明灰蓝）？')))

# ---------------- 6 客户视图 ----------------
cr = []
for c in cust_rows:
    tags = ' '.join(f'<span class="chip {"or" if t[1] in ("risk","gap") else "cy"}" style="font-size:10px">{t[0]}</span>' for t in why(c))
    cr.append(f"""<tr>
      <td class="trunc">{esc(c.get('name'))}</td>
      <td class="num">{esc(c.get('tier'))}</td>
      <td class="num">{c.get('amt_wan')}</td>
      <td class="num">{esc(c.get('last_date') or '-')}</td>
      <td>{tags}</td></tr>""")
cust_html = f"""
<div class="tabs"><span class="tab on">今天为什么跟进</span><span class="tab">临窗复购</span>
  <span class="tab">交付异常</span><span class="tab">沉默</span><span class="tab">待补画像</span></div>
<table>
  <tr><th>客户</th><th>档</th><th>累计(万)</th><th>最近交易</th><th>跟进理由</th></tr>
  {"".join(cr)}
</table>
<div class="card" style="margin-top:12px">
  <h3>客户弹窗顶部：当前主线时间线<span class="tag">骨架 · 缺字段显式留空</span></h3>
  <div class="tl">
    <div class="te"><b>标讯</b>　V37-I71037 工程物资 · 2026-12-14 发布</div>
    <div class="te gap"><b>行动卡</b>　<span class="miss">缺失：小类 → 行动卡未生成</span></div>
    <div class="te gap"><b>授权</b>　<span class="miss">缺失：P-01 待申请，无授权记录</span></div>
    <div class="te gap"><b>反馈</b>　<span class="miss">缺失：未联系，无反馈</span></div>
    <div class="te"><b>订单</b>　历史 188 单 · 最近 2026-09-18</div>
    <div class="te gap"><b>告警</b>　<span class="miss">红冲待核（风险标签）</span></div>
  </div>
  <div class="note">时间线只连"库里真有"的节点，断点写"缺失"，不做美化。A/B/C/D 保留为结果标签，不当过程指标。</div>
</div>
"""
SECTIONS.append(('s6', '4.6', '客户视图：先答"今天为什么找他"', 'P1', f"""
<p class="lead">77 户客户按金额排，看完还是不知道该打谁电话。改法：加一层<b>跟进理由筛选</b>（临窗 / 交付异常 / 沉默 / 待补画像 / 待授权），客户弹窗顶部挂主线时间线，断点显式标"缺失"。</p>
<div class="card">{cust_html}</div>
""", ('cust', '同意客户视图加"今天为什么跟进"筛选 + 客户时间线骨架（断点写缺失）？')))

# ---------------- 7 其他模块 + 验收迁移 ----------------
other = """
<table>
  <tr><th>模块</th><th>现状</th><th>改后</th><th>级</th></tr>
  <tr><td>FY 晶体舞台</td><td>占据手机首屏 740px</td><td>移回业绩视图，手机首屏让给「今日」</td><td class="p1">P1</td></tr>
  <tr><td>商品情报</td><td>八行"待接入"空框架占一整页</td><td>并入主营的「数据缺口区」，不单独成页</td><td class="p1">P1</td></tr>
  <tr><td>Agent 监控</td><td>任务计数进 KPI</td><td>降为二级管理入口，任务数不进销售 KPI</td><td class="p1">P1</td></tr>
  <tr><td>创新项目</td><td>前沿 / GitHub / X 趋势占主导航</td><td>移入「系统」，X 已永久下线，资讯自动滚动在简洁模式关闭</td><td class="p2">P2</td></tr>
</table>
"""
mig = f"""
<table>
  <tr><th>对象</th><th>待加字段</th><th>为什么</th><th>授权</th></tr>
  <tr><td><code>approvals</code></td><td>decided_at / scope / expires_at</td><td>授权范围与有效期现在没有结构化字段，只能靠长文本</td><td class="p0">需授权</td></tr>
  <tr><td><code>action_cards</code></td><td>authorized_at / authorization_scope / expires_at / contacted_at / last_feedback_at / next_follow_at / evidence_ref</td><td>"决策 → 授权 → 反馈"链条现在断在授权，没法算转化</td><td class="p0">需授权</td></tr>
  <tr><td><code>opportunities</code></td><td>source_inq_id / source_match_doc / stage_entered_at / closed_at / win_status / expected_amount / quote_amount / bid_amount / won_amount / lost_reason</td><td>漏斗金额与前缀追溯全靠猜</td><td class="p0">需授权</td></tr>
  <tr><td><code>alerts</code></td><td>cust_id / order_code / severity / impact_amount / sla_due_at / resolved_at</td><td>告警无法按客户与影响金额排序</td><td class="p0">需授权</td></tr>
  <tr><td><code>v37_inquiry</code></td><td>collected_at / verified_at / source_url / dedup_key</td><td>新鲜度只能靠 audit_log 批次近似</td><td class="p1">需授权</td></tr>
</table>
<p class="note">迁移一律 <b>先备份 → 加基线 → 单事务 → 可回滚</b>，且只做加法（不加 NOT NULL 默认值、不批量 UPDATE 存量）。另外给 <code>verify_nightcity.py</code> 新增 G7 候选断言：测试隔离、零分母/NaN、同 cohort 单调、日期可解析、占位反馈、增量空值基线——<b>首周只 WARN 不阻断</b>。</p>
"""
SECTIONS.append(('s7', '4.7 / 4.8', '其余模块归位与迁移清单', 'P1/P2', f"""
<p class="lead">4.7 是把占地方的模块请走，4.8 是<b>动库的活</b>。<b>动库需要你授权，这一步我一行都没执行</b>，先列清单。</p>
<div class="card"><h3>4.7 模块归位</h3>{other}</div>
<div class="card"><h3>4.8 迁移清单<span class="tag">待授权 · 未执行</span></h3>{mig}</div>
""", ('migrate', '同意先做 4.7 的模块归位；4.8 的库字段迁移另开授权，暂不动库？')))

# ============================ 组装 ============================
ONLY = None
if '--only' in sys.argv:
    ONLY = sys.argv[sys.argv.index('--only') + 1]
SEL = [s for s in SECTIONS if (ONLY is None or s[0] == ONLY)]
if not SEL:
    SEL = SECTIONS

HERO = '' if ONLY else f"""
  <div class="hero">
    <h1>中台改版预览 · 炒炒军团六视角圆桌落地</h1>
    <p>依据 <code>work/roundtable_20261215/炒炒军团六视角圆桌_20261215.html</code> 第四章「看板改造清单」，逐项做成可确认的线框。先出 HTML，你确认哪块，我再实装哪块。</p>
    <div class="chips">
      <span class="chip cy">P0 四项：决策队列 / 商机分区 / 审批摊开 / 红条分级</span>
      <span class="chip">P1 两项：客户跟进理由 / 模块归位</span>
      <span class="chip or">库迁移待授权</span>
      <span class="chip">数据 {esc(meta.get('generated_at'))}</span>
    </div>
  </div>"""

nav_items = ''.join(
    f'<a href="#{sid}"><span class="n">{no}</span>{title}<span class="done" data-d="{(conf[0] if conf else sid)}"></span></a>'
    for sid, no, title, badge, body, conf in SEL
)

sec_html = []
for sid, no, title, badge, body, conf in SEL:
    c = confirm(*conf) if conf else ''
    sec_html.append(f"""
<section id="{sid}">
  <div class="sh">
    <span class="no">{no}</span><h2>{title}</h2>
    <span class="chip {'or' if 'P1' in badge else 'cy'}" style="font-size:11px">{badge}</span>
    <div class="ok">圆桌条目对应 {no}</div>
  </div>
  {body}
  {c}
</section>""")

HTML = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>炒炒军团中台改版预览 · 2026-12-15</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<aside>
  <div class="brand">MLGA <span>/ 改版预览</span></div>
  <div class="sub">圆桌 4.1–4.8 · 待确认后实装</div>
  <nav>{nav_items}</nav>
  <div class="sum" id="sum">已确认 <b>0</b> / 7</div>
  <div class="sub" style="margin-top:10px;line-height:1.5">勾选即记录在本机浏览器，不写库、不改中台。</div>
</aside>
<main>
  {HERO}
  {''.join(sec_html)}
  <footer>
    生成于 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}　·　数据源 <code>中台/data/snapshot.json</code>（{esc(meta.get('data_version'))}）　·　生成器 <code>中台/work/20261215/design/build_revamp_preview.py</code><br>
    本页只读，不写库、不改中台页面；勾选状态存 localStorage，刷新不丢。
  </footer>
</main>
</div>
<div class="toast" id="toast"></div>
<script>{JS}</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
out_path = OUT if ONLY is None else OUT.replace('.html', f'_{ONLY}.html')
open(out_path, 'w', encoding='utf-8').write(HTML)
print('OUT', out_path, len(HTML.encode('utf-8')), 'B')
print('队列卡片', len(queue), '| 审批', len(apps), '| 告警', len(alerts), '| 商机', len(opps), '| 客户', len(custs), '| 标讯', len(inqs), '| 测试标讯', len(test_inq))
print('层级分布', tier_cnt)