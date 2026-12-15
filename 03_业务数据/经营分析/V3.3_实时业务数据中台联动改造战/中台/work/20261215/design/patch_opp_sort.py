# -*- coding: utf-8 -*-
"""商机视图两处排序口径调整（可重复执行，靠 OPPSORT-V1 标记防重）：
   ① 最新匹配池：按剩余天数降序（未过期在前，剩余多的在上；已过期沉底，越接近今天越前）
   ② 按客户分组 Top5：按匹配关联性排序（强匹配/已匹配组置顶，组内 M1 > M2 > M3 > M0，同强度按截止日近的在前）
"""
import io
import os

ZT = os.environ.get("MLGA_ROOT") or r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
P = os.path.join(ZT, "nightcity_edit", "src", "template.html")

t = io.open(P, encoding="utf-8").read()
if "OPPSORT-V1" in t:
    print("already patched:", P)
    raise SystemExit(0)

def rep(old, new, tag):
    global t
    if old not in t:
        raise SystemExit("MISS[%s]: %s" % (tag, old[:70]))
    t = t.replace(old, new, 1)

# ① 来源标注同步改名
rep("  '最新匹配池 · 预算 TOP12':{r:'01杨炒面',s:'采集清单 · 预算降序'},",
    "  '最新匹配池 · 剩余天数 TOP12':{r:'01杨炒面',s:'采集清单 · 剩余天数降序（未过期优先，已过期沉底）'},",
    "mod-budget")
rep("  '按客户分组 Top5 匹配标讯':{r:'01杨炒面',s:'cust_inq_match 按户分组匹配台账'},",
    "  '按客户分组 Top5 匹配标讯':{r:'01杨炒面',s:'cust_inq_match 按户分组匹配台账 · 强匹配置顶'},",
    "mod-group")

# ② 排序实现
rep(" const CG=D.inq_match_groups||[];",
""" /* OPPSORT-V1 匹配强度：M1 强 > M2 > M3 > M0 不匹配 */
 const lvRank=l=>{const m=/M(\\d)/.exec(String(l||''));return m?(+m[1]===0?0:4-(+m[1])):0};
 const dlOf=x=>typeof x.dl==='number'?x.dl:-9999;
 const dTs=s=>{const v=Date.parse(String(s||'').replace(' ','T'));return isNaN(v)?9e15:v};
 const CG=(D.inq_match_groups||[]).slice().map(g=>Object.assign({},g,{items:(g.items||[]).slice().sort((a,b)=>lvRank(b.level)-lvRank(a.level)||dTs(a.deadline)-dTs(b.deadline))})).sort((a,b)=>{
   const sa=a.state==='强匹配'?2:(a.state==='已匹配'?1:0), sb=b.state==='强匹配'?2:(b.state==='已匹配'?1:0);
   if(sa!==sb)return sb-sa;
   const ga=({A:4,B:3,C:2,D:1})[a.grade]||0, gb=({A:4,B:3,C:2,D:1})[b.grade]||0;
   if(ga!==gb)return gb-ga;
   const ma=Math.max(0,...a.items.map(i=>lvRank(i.level))), mb=Math.max(0,...b.items.map(i=>lvRank(i.level)));
   if(ma!==mb)return mb-ma;
   return b.items.length-a.items.length;
 });""",
    "cg-sort")

rep(" const feedTop=D.feed.slice().sort((a,b)=>b.bg-a.bg).slice(0,12);",
""" /* 剩余天数优先：未过期按剩余天数降序，已过期沉底 */
 const feedTop=D.feed.slice().sort((a,b)=>{const ea=dlOf(a)<0,eb=dlOf(b)<0;if(ea!==eb)return ea?1:-1;return dlOf(b)-dlOf(a)}).slice(0,12);""",
    "feed-sort")

# ③ 面板标题与口径说明
rep("${panel('最新匹配池 · 预算 TOP12','过滤后公开标讯 · 预算降序'",
    "${panel('最新匹配池 · 剩余天数 TOP12','过滤后公开标讯 · 剩余天数降序 · 已过期沉底'",
    "panel-title")

rep("${panel('按客户分组 Top5 匹配标讯',CG.length+' 户 · '+cal.matched_items+' 条 · M1 '+cal.m1+' / M2 '+cal.m2,grpBody,'pp')}",
    "${panel('按客户分组 Top5 匹配标讯',CG.length+' 户 · '+cal.matched_items+' 条 · M1 '+cal.m1+' / M2 '+cal.m2+' · 强匹配置顶',grpBody,'pp')}",
    "panel-group-title")

# ④ 分组表头状态：强匹配也用绿标
rep("${g.state==='已匹配'?'tg-g':'tg-o'}",
    "${(g.state==='已匹配'||g.state==='强匹配')?'tg-g':'tg-o'}",
    "group-state-tag")

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("patched opp sort ->", P, len(t.encode("utf-8")), "B")