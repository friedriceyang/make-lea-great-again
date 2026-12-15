# -*- coding: utf-8 -*-
"""原版基础上只加一件东西：可拖拽编辑布局。
   - 九页导航、配色、模块、数据口径全部保持原样
   - 顶栏右上角加铅笔图标 → 进入编辑态，模块可拖动换位，按页存本机
   - 编辑态顶部出现细提示条 + 「恢复默认」（清本页布局）
"""
import io
import os

ZT = os.environ.get("MLGA_ROOT") or r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
SRC = os.path.join(ZT, "nightcity", "src", "template.html")
DST = os.path.join(ZT, "nightcity_edit", "src", "template.html")

t = io.open(SRC, encoding="utf-8").read()

# 资源仍引用官方 nightcity/data（不复制大二进制，仓库不重复）
# 原模板里就是 /nightcity/data/... 保持不动

CSS_ADD = r"""
/* ===== 仅新增：编辑布局（其余样式不动） ===== */
#btnEdit{cursor:pointer;display:flex;align-items:center;justify-content:center;width:32px;height:30px;padding:0;
 border:1px solid var(--c);background:rgba(0,240,255,.07);color:var(--c);margin-left:10px}
#btnEdit svg{width:16px;height:16px;stroke:currentColor;fill:none;stroke-width:1.8;stroke-linecap:square}
#btnEdit:hover{background:rgba(0,240,255,.16);box-shadow:0 0 14px rgba(0,240,255,.35)}
#btnEdit.on{background:var(--g);border-color:var(--g);color:#04120a;box-shadow:3px 3px 0 rgba(255,42,109,.7)}
body.editing #view section.p{outline:1.5px dashed rgba(0,240,255,.55);outline-offset:2px;cursor:grab;position:relative}
body.editing #view section.p:hover{outline-color:var(--y)}
body.editing #view section.p.dragging{opacity:.45;outline:2px solid var(--g);box-shadow:0 0 26px rgba(57,255,136,.45)}
body.editing #view .p:before{content:"⠿";position:absolute;right:6px;top:4px;font:12px var(--mono);color:var(--c);z-index:5}
#editTip{display:none;margin:8px 0 0;padding:6px 11px;border:1px dashed rgba(57,255,136,.55);
 background:rgba(57,255,136,.07);font:11.5px var(--mono);color:#8effc0;align-items:center;gap:12px}
body.editing #editTip{display:flex}
#editTip button{cursor:pointer;font:11px var(--mono);padding:2px 8px;border:1px solid var(--m);background:transparent;color:#ff8fa3}
#editTip button:hover{background:rgba(255,42,109,.14)}
"""

t = t.replace("@media(prefers-reduced-motion:reduce){*{animation:none!important}}",
              CSS_ADD + "\n@media(prefers-reduced-motion:reduce){*{animation:none!important}}")

t = t.replace('<div class="chip m">NET-TIME <b id="clk"></b></div></div>',
              '<div class="chip m">NET-TIME <b id="clk"></b></div>'
              '<button id="btnEdit" title="编辑布局 · 按住模块拖动换位置" aria-label="编辑布局">'
              '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16v4z"/><path d="M13.5 6.5l4 4"/></svg></button></div>')
t = t.replace('<nav class="tabs" id="tabs"></nav></header>',
              '<nav class="tabs" id="tabs"></nav>'
              '<div id="editTip">编辑模式：按住模块拖动换位置，同组内可换　'
              '<button id="btnReset">恢复本页默认</button></div></header>')

EXTRA_JS = r'''
/* ===== 仅新增：编辑布局 ===== */
const LSK='mlga.edit.layout.';
let editing=false,dragEl=null;
const bE=document.getElementById('btnEdit'),bR=document.getElementById('btnReset');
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
function setEdit(v){editing=v;document.body.classList.toggle('editing',v);bE.classList.toggle('on',v);
 bE.title=v?'完成布局 · 保存到本机':'编辑布局 · 按住模块拖动换位置';
 document.querySelectorAll('#view section.p').forEach(p=>p.draggable=!!v);
 if(!v)saveLayout()}
bE.onclick=()=>setEdit(!editing);
bR.onclick=()=>{try{localStorage.removeItem(LSK+(location.hash.slice(1)||'ov'))}catch(e){}location.reload()};
document.addEventListener('dragstart',e=>{const p=e.target.closest&&e.target.closest('section.p');
 if(!editing||!p){e.preventDefault();return}dragEl=p;p.classList.add('dragging');try{e.dataTransfer.setData('text/plain','p')}catch(_){}});
document.addEventListener('dragover',e=>{if(!editing||!dragEl)return;const t=e.target.closest&&e.target.closest('section.p');
 if(!t||t===dragEl||t.parentElement!==dragEl.parentElement)return;e.preventDefault();
 const r=t.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;
 const before=(Math.abs(e.clientY-cy)>r.height*.5)?(e.clientY<cy):(e.clientX<cx);
 dragEl.parentElement.insertBefore(dragEl,before?t:t.nextSibling)});
document.addEventListener('drop',e=>{if(editing)e.preventDefault()});
document.addEventListener('dragend',()=>{if(dragEl){dragEl.classList.remove('dragging');dragEl=null;saveLayout()}});
const _origGo=go;
go=function(k){_origGo(k);assignPanels();restoreLayout(location.hash.slice(1)||'ov');
 if(editing)document.querySelectorAll('#view section.p').forEach(p=>p.draggable=true)};
assignPanels();restoreLayout(location.hash.slice(1)||'ov');
'''

t = t.replace("</script></body></html>", EXTRA_JS + "\n</script></body></html>")

os.makedirs(os.path.dirname(DST), exist_ok=True)
io.open(DST, "w", encoding="utf-8", newline="\n").write(t)
print("patched(edit-only) ->", DST, len(t.encode("utf-8")), "B")