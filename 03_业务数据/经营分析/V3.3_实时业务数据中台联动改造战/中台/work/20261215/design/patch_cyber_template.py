# -*- coding: utf-8 -*-
"""把官方中台源码（nightcity/src/template.html）复制一份，在原基础上做 V3.3.1 改造：
  1) 九页导航 → 五区导航（组内二级页签）
  2) 今日页顶部新增「今日决策队列」「红条分级」两个面板（数据取 D.opp_list/approvals/alerts）
  3) 顶栏加「编辑布局」：所有模块可拖拽换位，按页存 localStorage
  4) 其余页面、配色、动效、数据口径一律不动
"""
import io
import os
import re

ZT = os.environ.get("MLGA_ROOT") or r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SRC = os.path.join(ZT, "nightcity", "src", "template.html")
DST = os.path.join(ZT, "nightcity_v331", "src", "template.html")

t = io.open(SRC, encoding="utf-8").read()

# ---------------------------------------------------------------- 1. CSS
CSS_ADD = r"""
/* ===== V3.3.1 改造增量（原样式不动，只追加） ===== */
#btnEdit{cursor:pointer;display:flex;align-items:center;justify-content:center;
 width:32px;height:30px;padding:0;border:1px solid var(--c);background:rgba(0,240,255,.07);color:var(--c);margin-left:10px}
#btnEdit svg{width:16px;height:16px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:square}
#btnEdit:hover{background:rgba(0,240,255,.16);box-shadow:0 0 14px rgba(0,240,255,.35)}
#btnEdit.on{background:var(--g);border-color:var(--g);color:#04120a;box-shadow:3px 3px 0 rgba(255,42,109,.7)}
.subtabs{display:none;gap:6px;flex-wrap:wrap;padding:7px 0 0}
.subtabs .stb{cursor:pointer;font:600 12px var(--hd);letter-spacing:.1em;padding:5px 12px;
 border:1px solid var(--line);background:transparent;color:var(--dim)}
.subtabs .stb:hover{color:#fff;border-color:var(--c)}
.subtabs .stb.on{background:rgba(0,240,255,.14);border-color:var(--c);color:var(--c)}
body.editing #view section.p{outline:1.5px dashed rgba(0,240,255,.55);outline-offset:2px;cursor:grab;position:relative}
body.editing #view section.p:hover{outline-color:var(--y)}
body.editing #view section.p.dragging{opacity:.45;outline:2px solid var(--g);box-shadow:0 0 26px rgba(57,255,136,.45)}
body.editing #view .p:before{content:"⠿";position:absolute;right:6px;top:4px;font:12px var(--mono);color:var(--c);z-index:5}
.edit-tip{display:none;margin:8px 0 0;padding:7px 11px;border:1px dashed rgba(57,255,136,.55);
 background:rgba(57,255,136,.07);font:11.5px var(--mono);color:#8effc0}
body.editing .edit-tip{display:block}
.qtag{display:inline-block;font:10.5px var(--mono);padding:0 5px;border:1px solid var(--line2);color:var(--dim)}
.qtag.p0{background:var(--m);border-color:var(--m);color:#fff}
.qtag.p1{background:var(--y);border-color:var(--y);color:#000}
.qtag.p2{border-color:var(--c);color:var(--c)}
.lvblk{border:1px solid var(--line);padding:10px 12px;margin-bottom:8px;background:rgba(10,10,18,.55)}
.lvblk.red{border-left:3px solid var(--m);box-shadow:inset 4px 0 14px -8px rgba(255,42,109,.8)}
.lvblk.amber{border-left:3px solid var(--o);box-shadow:inset 4px 0 14px -8px rgba(255,122,47,.8)}
.lvblk.blue{border-left:3px solid var(--c);box-shadow:inset 4px 0 14px -8px rgba(0,240,255,.7)}
.lvblk h6{font:700 12.5px var(--hd);letter-spacing:.1em;margin:0 0 4px;color:#fff}
.lvblk h6 b{float:right;font:700 15px var(--mono);color:var(--y)}
.lvblk p{font:11px var(--mono);color:var(--dim);margin:0 0 6px}
.lvblk li{font:11.5px/1.7 var(--mono);color:#b9c2d0;list-style:none}
.lvblk li b{color:var(--c);font-weight:400}
.lvblk ul{margin:0;padding:0}
"""

t = t.replace("/nightcity/data/bg-cyber.jpg", "/nightcity_v331/data/bg-cyber.jpg")

t = t.replace("@media(prefers-reduced-motion:reduce){*{animation:none!important}}",
              CSS_ADD + "\n@media(prefers-reduced-motion:reduce){*{animation:none!important}}")

# ---------------------------------------------------------------- 2. 顶栏按钮 + 二级页签容器
t = t.replace('<div class="chip m">NET-TIME <b id="clk"></b></div></div>',
              '<div class="chip m">NET-TIME <b id="clk"></b></div>'
              '<button id="btnEdit" title="编辑布局 · 按住模块拖动换位置" aria-label="编辑布局">'
              '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="M13.5 6.5l4 4"/></svg></button></div>')
t = t.replace('<nav class="tabs" id="tabs"></nav></header>',
              '<nav class="tabs" id="tabs"></nav><div class="subtabs" id="subtabs"></div>'
              '<div class="edit-tip">编辑模式：按住任一模块拖动即可换位置（同组内可换）；再次点「完成布局」保存到本机浏览器。</div></header>')

# ---------------------------------------------------------------- 3. 路由 + 改造面板 + 拖拽
OLD_START = "/* ---- router ---- */"
OLD_END = "go(location.hash.slice(1)||'ov');"
i = t.index(OLD_START)
j = t.index(OLD_END) + len(OLD_END)

NEW = r'''/* ---- router：九页 → 五区（组内二级页签） ---- */
const GROUPS=[
  ['today','今日',[['ov','今日总览']]],
  ['perf','业绩',[['perf','业绩视图'],['main','主营分析'],['goods','商品情报']]],
  ['cust','客户与交付',[['cust','客户视图']]],
  ['opp','商机库',[['opp','商机视图']]],
  ['sys','系统',[['risk','风险与审批'],['agent','Agent监控'],['innov','创新项目']]]
];
const ALLK=GROUPS.reduce((a,g)=>a.concat(g[2].map(x=>x[0])),[]);
const groupOf=k=>GROUPS.find(g=>g[2].some(x=>x[0]===k))||GROUPS[0];
$('#tabs').innerHTML=GROUPS.map((g,i)=>`<button class="tab" data-g="${g[0]}"><span><i>${String(i+1).padStart(2,'0')}</i>${g[1]}</span></button>`).join('');
function renderSub(k){const g=groupOf(k),box=$('#subtabs');if(g[2].length<2){box.innerHTML='';box.style.display='none';return}
 box.style.display='flex';box.innerHTML=g[2].map(([kk,l])=>`<button class="stb${kk===k?' on':''}" data-k="${kk}">${l}</button>`).join('')}
let newsTimer=null,newsManual=0;
function autoNews(){clearInterval(newsTimer);const box=document.querySelector('.news');if(!box)return;box.onwheel=()=>{newsManual=Date.now()};newsTimer=setInterval(()=>{if(!document.body.contains(box)){clearInterval(newsTimer);return}if(Date.now()-newsManual<2500)return;if(box.scrollTop+box.clientHeight>=box.scrollHeight-2){box.scrollTop=0}else{box.scrollTop+=1}},120)};
function go(k){const g0=GROUPS.find(g=>g[0]===k);if(g0)k=g0[2][0][0];if(!P[k])k='ov';const r=P[k]();$('#view').innerHTML=`<div class="view">${r.h}</div>`;
 document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('on',b.dataset.g===groupOf(k)[0]));
 renderSub(k);if(r.i)r.i();autoNews();assignPanels();restoreLayout(k);
 if(typeof editing!=='undefined'&&editing)document.querySelectorAll('#view section.p').forEach(p=>p.draggable=true);
 try{history.replaceState(null,'','#'+k)}catch(e){}scrollTo(0,0)}
$('#tabs').onclick=e=>{const b=e.target.closest('.tab');if(!b)return;const g=GROUPS.find(x=>x[0]===b.dataset.g);go(g[2][0][0])};
$('#subtabs').onclick=e=>{const b=e.target.closest('.stb');if(b)go(b.dataset.k)};
$('#view').addEventListener('click',e=>{const k=e.target.closest('.kpi-go');if(k){go(k.dataset.go);return}const n=e.target.closest('.ni');if(n)openNews(+n.dataset.ni)});
addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;const i=ALLK.indexOf(location.hash.slice(1)||'ov');if(e.key==='ArrowRight')go(ALLK[(i+1)%ALLK.length]);if(e.key==='ArrowLeft')go(ALLK[(i+ALLK.length-1)%ALLK.length])});

/* ---- 今日页改造：决策队列 + 红条分级（数据全部取 D，不手填） ---- */
function queuePanel(){
  const cA=D.approvals.filter(a=>/待|申请/.test(a.s)).slice(0,4);
  const cB=D.alerts.filter(a=>/待|阻断/.test(a.s)).slice(0,4);
  const cC=(D.opp_list||[]).slice(0,6);
  const rows=[];
  cC.forEach(o=>rows.push(['P1','商机',esc(o.id)+' · '+esc((o.demand||'').slice(0,18)),
    '预算：'+esc((o.budget||'未获取').slice(0,12))+'；风险：'+esc((o.risk||'').slice(0,10)),esc((o.next||'').slice(0,20)),esc(o.owner||'01杨炒面')]));
  cA.forEach(a=>rows.push(['P2','授权',esc(a.id)+' · '+esc((a.obj||'').slice(0,18)),
    '状态「'+esc(a.s)+'」，未授权不得对外',esc((a.act||'').slice(0,20)),esc(a.apr||'杨帆')]));
  cB.forEach(a=>rows.push(['P0','异常',esc(a.id)+' · '+esc((a.t||'').slice(0,16)),
    '状态「'+esc((a.s||'').slice(0,8))+'」',esc((a.ruling||a.scope||'').slice(0,20)),esc(a.o||'05杨炒锅')]));
  const tb=table([['优先'],['类型'],['对象'],['为什么现在'],['下一步'],['责任岗']],
    rows.map(r=>`<tr><td><span class="qtag ${r[0].toLowerCase()}">${r[0]}</span></td><td>${r[1]}</td>
<td>${r[2]}</td><td class="dim">${r[3]}</td><td class="dim">${r[4]}</td><td>${r[5]}</td></tr>`));
  return panel('今日决策队列','商机 6 · 授权 4 · 异常 4 · 今天必须有人动的',
    tb+`<div class="note">「决/批/救」要有写回端点才能按，当前只给带 ID 的指令文本：${rows.length} 条里每条都能直接派给责任岗。授权项一律不做，除非杨帆点头。</div>`);
}
function levelPanel(){
  const lv=s=>/阻断/.test(s)?'red':/待/.test(s)?'amber':'blue';
  const g={red:[],amber:[],blue:[]};D.alerts.forEach(a=>g[lv(a.s||'')].push(a));
  const T={red:['阻断 · 必须今天处理','不处置则数据或授权不可信，结论禁止对外引用'],
           amber:['需核 · 本周闭环','证据缺口已登记，先补证再动结论'],
           blue:['说明 · 只作口径提示','不影响结论，但新接手的人必须先读']};
  const html=['red','amber','blue'].map(k=>`<div class="lvblk ${k}"><h6>${T[k][0]}<b>${g[k].length}</b></h6><p>${T[k][1]}</p><ul>`
    +g[k].slice(0,6).map(a=>`<li><b>${esc(a.id)}</b> ${esc((a.t||'').slice(0,26))}</li>`).join('')+(g[k].length?'':'<li>无</li>')+`</ul></div>`).join('');
  return panel('红条分级','阻断红 / 需核橙 / 说明蓝 · 数据取 alerts 台账',html);
}
const _ov3=P.ov;
P.ov=()=>{const r=_ov3();const h=`<div class="grid">${queuePanel()}</div><div class="grid">${levelPanel()}</div><div style="height:12px"></div>`;
  return {h:h+r.h,i:r.i}};

/* ---- 编辑布局：模块拖拽 + 本机持久化 ---- */
const LSK='mlga.cyber.layout.';
let editing=false,dragEl=null;
const bE=$('#btnEdit');
function containers(){return [...document.querySelectorAll('#view > .view, #view .grid')]}
function assignPanels(){document.querySelectorAll('#view section.p').forEach((p,i)=>p.dataset.oi=i)}
function saveLayout(){const cur=location.hash.slice(1)||'ov',map={};
 containers().forEach((c,ci)=>{const kids=[...c.children].filter(x=>x.classList&&x.classList.contains('p')&&x.dataset.oi!=null);
  if(kids.length)map[ci]=kids.map(x=>+x.dataset.oi)});
 try{localStorage.setItem(LSK+cur,JSON.stringify(map))}catch(e){}}
function restoreLayout(k){let m=null;try{m=JSON.parse(localStorage.getItem(LSK+k)||'null')}catch(e){}if(!m)return;
 containers().forEach((c,ci)=>{const ord=m[ci];if(!ord)return;
  const kids=[...c.children].filter(x=>x.classList&&x.classList.contains('p')&&x.dataset.oi!=null);if(kids.length<2)return;
  kids.sort((a,b)=>{const ia=ord.indexOf(+a.dataset.oi),ib=ord.indexOf(+b.dataset.oi);return (ia<0?999:ia)-(ib<0?999:ib)});
  kids.forEach(x=>c.appendChild(x))})}
function setEdit(v){editing=v;document.body.classList.toggle('editing',v);
 bE.classList.toggle('on',v);bE.setAttribute('aria-label',v?'完成布局':'编辑布局');
 bE.title=v?'完成布局 · 保存到本机':'编辑布局 · 按住模块拖动换位置';
 document.querySelectorAll('#view section.p').forEach(p=>p.draggable=!!v);
 if(!v)saveLayout()}
bE.onclick=()=>setEdit(!editing);
document.addEventListener('dragstart',e=>{const p=e.target.closest&&e.target.closest('section.p');
 if(!editing||!p){e.preventDefault();return}dragEl=p;p.classList.add('dragging');try{e.dataTransfer.setData('text/plain','p')}catch(_){}});
document.addEventListener('dragover',e=>{if(!editing||!dragEl)return;const t=e.target.closest&&e.target.closest('section.p');
 if(!t||t===dragEl||t.parentElement!==dragEl.parentElement)return;e.preventDefault();
 const r=t.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;
 const before=(Math.abs(e.clientY-cy)>r.height*.5)?(e.clientY<cy):(e.clientX<cx);
 dragEl.parentElement.insertBefore(dragEl,before?t:t.nextSibling)});
document.addEventListener('drop',e=>{if(editing)e.preventDefault()});
document.addEventListener('dragend',()=>{if(dragEl){dragEl.classList.remove('dragging');dragEl=null;saveLayout()}});

/* 模块数据来源悬停提示（全局委托，跟随鼠标） */
const srctip=document.createElement('div');srctip.className='srctip';document.body.appendChild(srctip);
document.addEventListener('mouseover',e=>{
  const el=e.target.closest('[data-src-r]');
  if(!el||!el.dataset.srcR){srctip.style.display='none';return}
  srctip.innerHTML=`<div class="sr-lab">数据来源 · 子 Agent</div><div class="sr-r">${esc(el.dataset.srcR)}</div><div class="sr-s">${esc(el.dataset.srcS||'')}</div>`;
  srctip.style.display='block';
});
document.addEventListener('mouseout',e=>{if(e.target.closest&&e.target.closest('[data-src-r]'))srctip.style.display='none'});
$('#ver').textContent=D.meta.data_version;$('#gen').textContent=D.gen.slice(0,16);
const tk=()=>{$('#clk').textContent=new Date().toLocaleTimeString('zh-CN',{hour12:false})};tk();setInterval(tk,1000);
go(location.hash.slice(1)||'ov');'''

t = t[:i] + NEW + t[j:]

os.makedirs(os.path.dirname(DST), exist_ok=True)
io.open(DST, "w", encoding="utf-8", newline="\n").write(t)
print("patched ->", DST, len(t.encode("utf-8")), "B")