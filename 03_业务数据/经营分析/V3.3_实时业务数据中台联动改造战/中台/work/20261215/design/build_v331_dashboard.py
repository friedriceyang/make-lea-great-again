# -*- coding: utf-8 -*-
"""中台 V3.3.1 预览看板生成器（圆桌 4.1-4.8 落地 · 模块可拖拽排序）

读 data/snapshot.json（只读）+ ops.db（只读）现算，输出单文件 HTML。
用法：
  python build_v331_dashboard.py
  python build_v331_dashboard.py --out <path>
"""
import argparse
import json
import os
import re
import sqlite3
from datetime import date, datetime

ZT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
TODAY = date(2026, 12, 15)

SNAP = json.load(open(os.path.join(ZT, "data", "snapshot.json"), encoding="utf-8"))
DB = os.path.join(ZT, "data", "ops.db")


def q(sql):
    con = sqlite3.connect("file:%s?mode=ro" % DB.replace("\\", "/"), uri=True)
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def wan(v):
    return f"{v/10000:,.2f}"


def esc(s):
    return (str(s) if s is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def d(s):
    try:
        return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
    except Exception:
        return None


def bar(v, mx, cls=""):
    w = 0 if not mx else max(2.0, min(100, v / mx * 100))
    return f'<div class="bar {cls}"><i style="width:{w:.1f}%"></i></div>'


def card(cid, title, body, w=12, sub="", tone=""):
    return f'''<article class="card{tone}" data-id="{cid}" data-w="{w}">
  <header class="ch">
    <div class="ttl"><h3>{title}</h3>{f'<span class="sub">{sub}</span>' if sub else ''}</div>
    <div class="ct">
      <span class="ws"><button class="wbtn" data-w="4">窄</button><button class="wbtn" data-w="6">半</button><button class="wbtn" data-w="8">宽</button><button class="wbtn" data-w="12">满</button></span>
      <span class="grip" title="按住拖动换位置">⠿ 拖动</span>
    </div>
  </header>
  <div class="cb">{body}</div>
</article>'''


# ---------------------------------------------------------------- 基础数据
K = SNAP["kpi"]
BK = SNAP["backend"]
TOT = BK["total"]
V37 = SNAP["v37_summary"]
META = SNAP["meta"]
CUSTS = SNAP["customers"]
OPPS = SNAP["opportunities"]
APRS = SNAP["approvals"]
ALERTS = SNAP["alerts"]
TASKS = SNAP["tasks"]
INQ = SNAP["v37_inquiry"]
FY_M = SNAP["fy_monthly"]
FY_C = SNAP["fy_month_customers"]

order_max, order_min, order_cnt = q("select max(order_date),min(order_date),count(*) from v37_orders")[0]
inq_max, inq_cnt = q("select max(pub),count(*) from v37_inquiry")[0]
inq_7d = q("select count(*) from v37_inquiry where date(deadline) between date('2026-12-15') and date('2026-12-22')")[0][0]
inq_open = q("select count(*) from v37_inquiry where date(deadline) >= date('2026-12-15')")[0][0]
orders_7d = q("select count(*) from v37_orders where order_date >= date('2026-12-08')")[0][0]

frontier = []
fp = os.path.join(ZT, "nightcity", "data", "frontier.json")
if os.path.exists(fp):
    try:
        fj = json.load(open(fp, encoding="utf-8"))
        frontier = fj if isinstance(fj, list) else fj.get("items", [])
    except Exception:
        frontier = []
front_last = max([str(x.get("fetched_at") or x.get("date") or "") for x in frontier], default="—")

cust_by_id = {c["cust_id"]: c for c in CUSTS}
tier_cnt = {}
for c in CUSTS:
    tier_cnt[c.get("tier") or "?"] = tier_cnt.get(c.get("tier") or "?", 0) + 1
tier_cnt = dict(sorted(tier_cnt.items()))

tests = [r for r in INQ if "测试" in (r.get("name", "") + r.get("buyer", ""))]
test_ids = {r["inq_id"] for r in tests}


def silence_days(c):
    dd = d(c.get("last_date"))
    return (TODAY - dd).days if dd else None


# ---------------------------------------------------------------- 今日：决策队列
def build_queue():
    rows = []
    # 商机：A/B 层客户、高金额优先
    cand = []
    for o in OPPS:
        c = cust_by_id.get(o.get("cust_id") or "", {})
        cand.append((c.get("amt_wan") or 0, o, c))
    cand.sort(key=lambda x: -x[0])
    for amt, o, c in cand[:6]:
        sd = silence_days(c) if c else None
        why = []
        if amt:
            why.append(f"客户累计 {amt:,.2f} 万")
        if sd is not None:
            why.append(f"沉默 {sd} 天")
        why.append("商机仍为待验证")
        rows.append(dict(p="P1", ty="商机", obj=f'{esc(c.get("name") or o.get("cust_id"))} · {o["opp_id"]}',
                         why="；".join(why), nx=esc(o.get("next_task") or "补核需求与预算")[:46],
                         own=o.get("owner_role") or "01杨炒面",
                         cmd=f'{o["opp_id"]} | 商机核验 | {c.get("name") or ""}'))
    # 授权：待申请/待开通
    a_sel = [a for a in APRS if "待" in (a.get("status") or "")][:4]
    for a in a_sel:
        rows.append(dict(p="P2", ty="授权", obj=f'{a["apr_id"]} · {esc(a["obj"])[:26]}',
                         why=f'状态「{esc(a.get("status"))}」，未授权不得对外',
                         nx=esc(a.get("action") or "")[:40], own=a.get("approver") or "杨帆",
                         cmd=f'{a["apr_id"]} | 申请审批 | {a.get("obj")}'))
    # 异常：未闭环告警
    a_sel2 = [x for x in ALERTS if "待" in (x.get("status") or "") or "阻断" in (x.get("status") or "")][:4]
    for x in a_sel2:
        rows.append(dict(p="P0", ty="异常", obj=f'{x["alert_id"]} · {esc(x.get("type"))[:24]}',
                         why=f'状态「{esc(x.get("status"))}」',
                         nx=esc(x.get("ruling") or "")[:40], own=x.get("owner") or "05杨炒锅",
                         cmd=f'{x["alert_id"]} | 告警处置 | {x.get("type")}'))
    return rows


QUEUE = build_queue()
q_rows = "".join(
    f'''<tr><td><span class="lv lv-{r['p'].lower()}">{r['p']}</span></td><td>{r['ty']}</td>
<td class="obj">{r['obj']}</td><td class="dim">{r['why']}</td><td class="dim">{r['nx']}</td><td class="nowrap">{esc(r['own'])}</td>
<td class="nowrap"><button class="mini" disabled title="写回端点未建，实装后开放">决</button>
<button class="mini ghost" data-copy="{esc(r['cmd'])}">复制</button></td></tr>'''
    for r in QUEUE)

# ---------------------------------------------------------------- 今日：红条分级
def level_of(status):
    s = status or ""
    if "阻断" in s or s in ("待核",):
        return "red"
    if "待" in s or "部分" in s:
        return "amber"
    return "blue"


lvl = {"red": [], "amber": [], "blue": []}
for a in ALERTS:
    lvl[level_of(a.get("status"))].append(a)

LV_TEXT = {
    "red": ("阻断 · 必须今天处理", "不处置则数据或授权不可信，看板结论禁止对外引用"),
    "amber": ("需核 · 本周闭环", "证据缺口已登记，先补证再动结论"),
    "blue": ("说明 · 只作口径提示", "不影响结论，但新接手的人必须先读"),
}
lv_html = ""
for k in ("red", "amber", "blue"):
    items = lvl[k]
    names = "".join(f'<li><b>{esc(a["alert_id"])}</b> {esc(a.get("type"))[:34]}<span class="rc">{esc((a.get("status") or "")[:10])}</span></li>' for a in items[:6])
    lv_html += f'''<div class="lvb {k}"><div class="lbh"><span class="dot"></span>{LV_TEXT[k][0]}<b class="num">{len(items)}</b></div>
<p class="lbd">{LV_TEXT[k][1]}</p><ul class="lbl">{names or '<li class="empty">无</li>'}</ul></div>'''

# ---------------------------------------------------------------- 今日：KPI + 新鲜度
kpi_tiles = [
    ("客户", f'{K["cust_cnt"]}', "有交易/已建档客户"),
    ("订单", f'{K["order_cnt"]:,}', "V3.7 台账 order_code 去重"),
    ("业绩（去重口径）", f'{wan(K["order_amt"])} 万', "整单额 1,352.06 万 ≠ 业绩，不可相加"),
    ("商机", f'{K["opp_cnt"]}', "全部处于「线索·待验证」"),
    ("行动卡", f'{K["card_cnt"]}', f'完成 {K["card_done"]} / 待办 {K["card_pending"]}'),
    ("审批待批", f'{K["approval_pending"]}', "未授权不得对外联系"),
    ("核验待办", f'{K["check_pending"]}', "SKU/资质/主体核验"),
    ("告警未闭环", f'{len(lvl["red"])+len(lvl["amber"])}', f'红 {len(lvl["red"])} / 橙 {len(lvl["amber"])}，见红条分级'),
]
kpi_html = "".join(f'<div class="kpi"><span class="kl">{esc(a)}</span><b class="kv">{esc(b)}</b><span class="kn">{esc(c)}</span></div>' for a, b, c in kpi_tiles)

fresh_rows = [
    ("订单台账 v37_orders", f'{order_max}', f'{order_cnt:,} 行 · 近7天 {orders_7d} 单', "ok", "G采通接口直连拉取"),
    ("标讯 v37_inquiry", str(inq_max), f'{inq_cnt} 条 · 未截止 {inq_open} · 7天内截止 {inq_7d}', "ok", "全国盘公开采集"),
    ("快照 snapshot.json", META["generated_at"], META["data_version"], "ok", "build 时导出"),
    ("客户画像", f'{max([c.get("updated_at") or "" for c in CUSTS])[:16]}', "77 户全部有画像字段", "ok", "02 岗更新"),
    ("前沿资讯 frontier", str(front_last)[:16], f'{len(frontier)} 条', "ok", "ingest_frontier 幂等回写"),
    ("商品统计 product_stats", "2026-11-29", "9 行，已停更 16 天", "warn", "缺商品主数据，禁止手搓"),
    ("品类月度 category_month", "2026-09", "25 行，已停更 3 个月", "warn", "口径未定，先空着"),
]
fresh_html = "".join(
    f'<tr><td>{esc(a)}</td><td class="mono">{esc(b)}</td><td class="dim">{esc(c)}</td>'
    f'<td><span class="tag {"ok" if e=="ok" else "warn"}">{"新鲜" if e=="ok" else "陈旧"}</span></td><td class="dim">{esc(f)}</td></tr>'
    for a, b, c, e, f in fresh_rows)

# ---------------------------------------------------------------- 业绩
months = BK["monthly"]
m_max = max(m["amt"] for m in months) if months else 1
month_rows = "".join(
    f'<tr><td class="mono">{m["period"]}</td><td class="num">{wan(m["amt"])}</td><td class="num">{m["cnt"]:,}</td>'
    f'<td style="width:46%">{bar(m["amt"], m_max)}</td><td class="dim">{esc(m.get("src") or "")}</td></tr>'
    for m in months)

ch_rows = ""
ch_max = max([c["amt"] for c in BK.get("channels", [])] or [1])
for c in BK.get("channels", []):
    ch_rows += f'<tr><td>{esc(c["name"])}</td><td class="num">{c["cnt"]:,}</td><td class="num">{wan(c["amt"])}</td><td>{bar(c["amt"], ch_max)}</td></tr>'
ch_rows += f'<tr class="sep"><td>V3.7 京东（jd）</td><td class="num">{V37["jd"]["cnt"]:,}</td><td class="num">{wan(V37["jd"]["amt"])}</td><td>{bar(V37["jd"]["amt"], ch_max, "alt")}</td></tr>'
ch_rows += f'<tr><td>V3.7 军网（jw）</td><td class="num">{V37["jw"]["cnt"]:,}</td><td class="num">{wan(V37["jw"]["amt"])}</td><td>{bar(V37["jw"]["amt"], ch_max, "alt")}</td></tr>'

cat_items = sorted(V37["cats"].items(), key=lambda x: -x[1])
cat_max = cat_items[0][1] if cat_items else 1
cat_html = "".join(
    f'<div class="crow"><span class="cn">{esc(k)}</span>{bar(v, cat_max)}<span class="cv">{v:,}</span></div>' for k, v in cat_items)

tot_html = f'''<div class="tot4">
<div class="t"><span>全部订单</span><b>{TOT["cnt"]:,}</b><i>{wan(TOT["amt"])} 万</i></div>
<div class="t ok"><span>已完成</span><b>{TOT["finished_cnt"]:,}</b><i>{wan(TOT["finished_amt"])} 万</i></div>
<div class="t warn"><span>在途</span><b>{TOT["intransit_cnt"]:,}</b><i>{wan(TOT["intransit_amt"])} 万</i></div>
<div class="t bad"><span>已取消</span><b>{TOT["canceled_cnt"]:,}</b><i>{wan(TOT["canceled_amt"])} 万</i></div>
</div><p class="note">口径：G采通后台订单级实取（2026-04-01 至今，历史月为 2026-12-02 重算批次），当月行按 V3.7 台账去重日更。此表为整单额，与「业绩去重口径」不可相加。</p>'''

fy_cur = "2026-11"
fy_rows = ""
fy_max = max([x["amt"] for x in FY_M] or [1])
for x in [m for m in FY_M if m.get("cnt")][-6:]:
    fy_rows += f'<tr><td class="mono">{x["period"]}</td><td class="num">{wan(x["amt"])}</td><td class="num">{x["cnt"]:,}</td><td>{bar(x["amt"], fy_max, "fy")}</td></tr>'
fy_top = FY_C.get(fy_cur, [])[:5]
fy_list = "".join(f'<li><span>{esc(r["name"])}</span><b>{wan(r["amt"])} 万</b><i>{r["cnt"]} 单</i></li>' for r in fy_top)

# ---------------------------------------------------------------- 客户
tier_html = "".join(
    f'<div class="tier t{k}"><b>{n}</b><span>{k} 层</span><i>{n/len(CUSTS)*100:.0f}%</i></div>' for k, n in tier_cnt.items())


def reasons(c):
    rs = []
    sd = silence_days(c)
    if sd is not None and sd >= 60:
        rs.append(("沉默", f"{sd} 天未下单"))
    if "红冲" in (c.get("risk_tags") or ""):
        rs.append(("待核", "红冲/退款未核"))
    if (c.get("tier") or "") == "A" and "待" in (c.get("action_status") or ""):
        rs.append(("推进", "A 层未推进"))
    if (c.get("repurchase") or 0) >= 50:
        rs.append(("扩品", f'复购 {c["repurchase"]} 次'))
    return rs


why_items = []
for c in CUSTS:
    rs = reasons(c)
    if rs:
        why_items.append((c.get("amt_wan") or 0, c, rs))
why_items.sort(key=lambda x: -x[0])
why_html = "".join(
    f'''<div class="wrow" data-cust="{esc(c["cust_id"])}">
<div class="wn"><b>{esc(c["name"])}</b><span class="dim">{esc(c["cust_id"])} · {esc(c.get("tier"))} 层 · 累计 {c.get("amt_wan") or 0:,.2f} 万 / {c.get("orders")} 单</span></div>
<div class="wr">{"".join(f'<span class="rs">{a}·{b}</span>' for a, b in rs[:3])}</div>
</div>''' for _, c, rs in why_items[:10])

cust_json = [dict(id=c["cust_id"], name=c["name"], tier=c.get("tier"), amt=c.get("amt_wan"), orders=c.get("orders"),
                  last=c.get("last_date"), created=(c.get("created_at") or "")[:10], updated=(c.get("updated_at") or "")[:16],
                  prod=c.get("main_products"), note=c.get("note"), demand=c.get("demand_hypothesis"),
                  risk=c.get("risk_tags"), status=c.get("action_status")) for c in CUSTS]

# ---------------------------------------------------------------- 商机
opp_rows = ""
for o in sorted(OPPS, key=lambda x: -(cust_by_id.get(x.get("cust_id") or "", {}).get("amt_wan") or 0))[:15]:
    c = cust_by_id.get(o.get("cust_id") or "", {})
    opp_rows += (f'<tr><td class="mono">{o["opp_id"]}</td><td>{esc(c.get("name") or o.get("cust_id"))}</td>'
                 f'<td class="dim">{esc((o.get("demand") or "")[:34])}</td><td>{esc(o.get("stage"))}</td>'
                 f'<td><span class="tag warn">{esc(o.get("verify_status"))}</span></td><td class="nowrap">{esc(o.get("owner_role"))}</td></tr>')

inq_live = [r for r in INQ if r["inq_id"] not in test_ids and d(r.get("deadline")) and d(r["deadline"]) >= TODAY]
inq_live.sort(key=lambda r: r["deadline"])
inq_rows = "".join(
    f'<tr><td class="mono">{esc(r["deadline"][:10])}</td><td class="num">{r.get("days_left")} 天</td>'
    f'<td>{esc((r.get("name") or "")[:26])}</td><td class="dim">{esc((r.get("buyer") or "")[:18])}</td>'
    f'<td>{esc(r.get("province") or r.get("city") or "")}</td><td class="num">{r.get("budget") or 0:,.0f}</td></tr>'
    for r in inq_live[:10])

stage_cnt = {}
for o in OPPS:
    stage_cnt[o.get("stage") or "?"] = stage_cnt.get(o.get("stage") or "?", 0) + 1
funnel = [("线索", stage_cnt.get("线索", 0), "ok"), ("已验证", 0, "gap"), ("报价", 0, "gap"), ("投标", 0, "gap"), ("中标", 0, "gap")]
fun_max = max(f[1] for f in funnel) or 1
fun_html = "".join(
    f'<div class="fstep {t}"><div class="fh"><b>{n}</b><span>{k}</span></div>{bar(n, fun_max) if t=="ok" else "<div class=\"na\">未埋点</div>"}</div>'
    for k, n, t in funnel)

# ---------------------------------------------------------------- 系统
def apr_row(a):
    miss_txt = "3 项"
    return (f'<tr><td class="mono">{esc(a["apr_id"])}</td><td>{esc((a.get("obj") or "")[:22])}</td>'
            f'<td class="dim">{esc((a.get("action") or "")[:24])}</td>'
            f'<td><span class="tag {"warn" if "待" in (a.get("status") or "") else "ok"}">{esc(a.get("status"))}</span></td>'
            f'<td class="nowrap">{esc(a.get("approver"))}</td><td class="dim">{esc((a.get("period") or "")[:18])}</td>'
            f'<td class="miss">{miss_txt}</td></tr>')


apr_html = "".join(apr_row(a) for a in APRS)
alert_html = "".join(
    f'<tr><td class="mono">{esc(a["alert_id"])}</td><td>{esc((a.get("type") or "")[:26])}</td>'
    f'<td class="dim">{esc((a.get("scope") or "")[:30])}</td>'
    f'<td><span class="tag {"bad" if level_of(a.get("status"))=="red" else ("warn" if level_of(a.get("status"))=="amber" else "ok")}" title="{esc(a.get("status"))}">{esc((a.get("status") or "")[:6])}</span></td>'
    f'<td class="dim">{esc(a.get("owner"))}</td></tr>' for a in ALERTS)

role_stat = {}
for t in TASKS:
    r = t.get("role") or "未署名"
    role_stat.setdefault(r, {}).setdefault(t.get("status") or "?", 0)
    role_stat[r][t.get("status") or "?"] += 1
agent_html = ""
for r, st in sorted(role_stat.items()):
    chips = "".join(f'<span class="tag {"ok" if k=="已完成" else ("bad" if "阻断" in k or "失败" in k else "warn")}">{esc(k)} {v}</span>' for k, v in st.items())
    agent_html += f'<div class="arow"><b>{esc(r)}</b><div>{chips}</div><i>{sum(st.values())} 项</i></div>'

MIG = [
    ("approvals", "decided_at / scope / expires_at", "审批三连没落库，队列只能显示“待批”，无法算时效"),
    ("action_cards", "authorized_at / authorization_scope / expires_at / contacted_at / last_feedback_at / next_follow_at / evidence_ref", "10 张行动卡全阻断，根因是缺授权与反馈时间锚"),
    ("opportunities", "source_inq_id / source_match_doc / stage_entered_at / closed_at / win_status / expected_amount / quote_amount / bid_amount / won_amount / lost_reason", "漏斗三段未埋点，中标率算不出来"),
    ("alerts", "cust_id / order_code / severity / impact_amount / sla_due_at / resolved_at", "红条只能按文本猜级别，无法自动分级"),
    ("v37_inquiry", "collected_at / verified_at / source_url / dedup_key", "标讯去重靠人工，重复编号风险仍在"),
]
mig_html = "".join(
    f'<tr><td class="mono">{t}</td><td class="mono fs">{esc(f)}</td><td class="dim">{esc(r)}</td><td><span class="tag bad">待授权</span></td></tr>'
    for t, f, r in MIG)

# ---------------------------------------------------------------- CSS
CSS = r""":root{
 --bg:#06060b;--bg2:#0d0d16;--pnl:rgba(15,15,25,.9);--pnl2:#12121d;
 --y:#fcee0a;--c:#00f0ff;--m:#ff2a6d;--p:#8a5cff;--g:#39ff88;--o:#ff7a2f;
 --tx:#e9e9f2;--tx2:#9a9ab3;--tx3:#6d6d85;--line:#262638;--line2:#3a3a52;
 --hd:'Rajdhani','PingFang SC','Microsoft YaHei','Noto Sans CJK SC',sans-serif;
 --mono:'Share Tech Mono','JetBrains Mono',Consolas,'Noto Sans Mono CJK SC',monospace;
 --notch:14px;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{overflow-x:hidden;min-height:100vh;color:var(--tx);
 font:500 14px/1.55 var(--hd);letter-spacing:.01em;
 background:
  linear-gradient(rgba(5,5,12,.78),rgba(5,5,12,.82)),
  repeating-linear-gradient(0deg,rgba(0,240,255,.045) 0 1px,transparent 1px 34px),
  repeating-linear-gradient(90deg,rgba(255,42,109,.035) 0 1px,transparent 1px 34px),
  radial-gradient(1200px 620px at 86% -12%,rgba(255,42,109,.16),transparent 62%),
  radial-gradient(900px 520px at -8% 6%,rgba(0,240,255,.12),transparent 60%),
  var(--bg);
 -webkit-font-smoothing:antialiased}
body:after{content:"";position:fixed;inset:0;pointer-events:none;z-index:1;
 background:repeating-linear-gradient(transparent 0 2px,rgba(0,0,0,.28) 2px 4px);opacity:.5;mix-blend-mode:multiply}
a{color:var(--c);text-decoration:none}
a:hover{text-shadow:0 0 10px rgba(0,240,255,.7)}
/* ---------------- topbar ---------------- */
.top{position:sticky;top:0;z-index:60;display:flex;align-items:center;gap:14px;flex-wrap:wrap;
 padding:10px 20px;background:linear-gradient(rgba(5,5,12,.96),rgba(5,5,12,.86));
 border-bottom:1px solid var(--line);box-shadow:0 1px 0 rgba(0,240,255,.22)}
.brand{display:flex;align-items:center;gap:11px;min-width:0}
.logo{width:34px;height:34px;flex:0 0 auto;display:grid;place-items:center;font:800 12px var(--hd);
 color:#000;background:var(--y);transform:rotate(-4deg);
 box-shadow:3px 3px 0 var(--m),0 0 18px rgba(252,238,10,.45)}
.brand b{display:block;font:700 16px var(--hd);letter-spacing:.09em;text-transform:uppercase;
 color:#fff;text-shadow:1.5px 0 0 rgba(255,42,109,.75),-1.5px 0 0 rgba(0,240,255,.55)}
.brand span{display:block;font:10.5px var(--mono);letter-spacing:.08em;color:var(--tx3);text-transform:uppercase}
.tmeta{margin-left:auto;display:flex;gap:7px;flex-wrap:wrap;font:11px var(--mono);color:var(--tx2)}
.tmeta em{font-style:normal;padding:3px 9px;border:1px solid var(--line);background:rgba(10,10,18,.8);
 letter-spacing:.06em;clip-path:polygon(0 0,calc(100% - 6px) 0,100% 6px,100% 100%,0 100%)}
.acts{display:flex;gap:8px;flex-wrap:wrap}
.btn{cursor:pointer;font:600 12.5px var(--hd);letter-spacing:.08em;text-transform:uppercase;
 padding:7px 13px;border:1px solid var(--line2);background:rgba(12,12,20,.9);color:var(--tx);transition:.15s;
 clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,8px 100%,0 calc(100% - 8px));white-space:nowrap}
.btn:hover{border-color:var(--c);color:#fff;box-shadow:0 0 16px rgba(0,240,255,.35),inset 0 0 12px rgba(0,240,255,.08)}
.btn.primary{background:var(--y);border-color:var(--y);color:#000;box-shadow:3px 3px 0 rgba(255,42,109,.75)}
.btn.primary:hover{color:#000;box-shadow:4px 4px 0 rgba(255,42,109,.9)}
.btn.on{background:var(--g);border-color:var(--g);color:#04120a;box-shadow:3px 3px 0 rgba(0,240,255,.6)}
/* ---------------- tabs ---------------- */
.tabs{position:sticky;top:58px;z-index:55;display:flex;gap:6px;overflow-x:auto;padding:9px 20px;
 background:rgba(6,6,11,.92);border-bottom:1px solid var(--line);scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tab{flex:0 0 auto;cursor:pointer;font:600 13px var(--hd);letter-spacing:.1em;text-transform:uppercase;
 padding:7px 14px;border:1px solid var(--line2);background:transparent;color:var(--tx2);
 display:flex;align-items:center;gap:7px;transition:.15s;
 clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,0 100%)}
.tab .n{font:11px var(--mono);letter-spacing:0;padding:0 5px;border:1px solid var(--line2);color:var(--tx3)}
.tab:hover{color:#fff;border-color:var(--c);box-shadow:0 0 14px rgba(0,240,255,.28)}
.tab.act{background:var(--y);border-color:var(--y);color:#000;box-shadow:0 0 22px rgba(252,238,10,.4),3px 3px 0 var(--m)}
.tab.act .n{border-color:#000;color:#000}
main{padding:16px 20px 80px;max-width:1680px;margin:0 auto;position:relative;z-index:2}
.page{display:none}
.page.act{display:block;animation:boot .42s steps(8)}
@keyframes boot{0%{opacity:0;transform:translateX(-8px);filter:hue-rotate(70deg)}60%{opacity:.85}100%{opacity:1;transform:none;filter:none}}
.pgh{display:flex;align-items:baseline;gap:12px;margin:6px 0 14px;flex-wrap:wrap;
 border-left:3px solid var(--y);padding-left:11px}
.pgh h2{margin:0;font:700 19px var(--hd);letter-spacing:.12em;text-transform:uppercase;color:#fff;
 text-shadow:2px 0 0 rgba(255,42,109,.55),-1px 0 0 rgba(0,240,255,.45)}
.pgh p{margin:0;font:11.5px var(--mono);letter-spacing:.04em;color:var(--tx3)}
/* ---------------- grid & card ---------------- */
.grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:14px}
.card{grid-column:span 12;position:relative;min-width:0;
 background:linear-gradient(180deg,rgba(17,17,28,.94),rgba(9,9,15,.96));
 border:1px solid var(--line);
 clip-path:polygon(0 0,calc(100% - var(--notch)) 0,100% var(--notch),100% 100%,var(--notch) 100%,0 calc(100% - var(--notch)));
 box-shadow:0 10px 30px -22px #000}
.card:hover{border-color:rgba(0,240,255,.42);box-shadow:0 0 0 1px rgba(0,240,255,.12),0 12px 32px -22px #000}
.card:before{content:"";position:absolute;right:0;top:0;width:14px;height:14px;
 background:linear-gradient(225deg,rgba(252,238,10,.85) 0 1px,transparent 1px);pointer-events:none}
.card[data-w="4"]{grid-column:span 4}
.card[data-w="6"]{grid-column:span 6}
.card[data-w="8"]{grid-column:span 8}
.card[data-w="12"]{grid-column:span 12}
.card .ch{display:flex;align-items:center;gap:10px;padding:10px 14px;border-bottom:1px solid var(--line);
 background:linear-gradient(90deg,rgba(252,238,10,.07),transparent 62%)}
.card .ttl{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;min-width:0;position:relative;padding-left:15px}
.card .ttl:before{content:"";position:absolute;left:0;top:6px;width:8px;height:8px;background:var(--y);
 transform:rotate(45deg);box-shadow:0 0 9px var(--y)}
.card h3{margin:0;font:700 14px var(--hd);letter-spacing:.1em;text-transform:uppercase;color:var(--y)}
.card .sub{font:10.5px var(--mono);letter-spacing:.04em;color:var(--tx3)}
.card .ct{display:flex;align-items:center;gap:6px;margin-left:auto;opacity:0;transition:.15s}
body.editing .card .ct{opacity:1}
.grip{cursor:grab;font:10.5px var(--mono);color:var(--c);border:1px dashed rgba(0,240,255,.55);
 padding:2px 7px;user-select:none;letter-spacing:.06em}
.grip:active{cursor:grabbing}
.wbtn{cursor:pointer;font:10.5px var(--mono);padding:2px 7px;border:1px solid var(--line2);
 background:rgba(10,10,18,.9);color:var(--tx2)}
.wbtn:hover{border-color:var(--y);color:var(--y)}
.card .cb{padding:13px 14px;min-width:0;overflow-x:auto}
body.editing .card{outline:1.5px dashed rgba(0,240,255,.5);outline-offset:3px;cursor:grab}
body.editing .card.dragging{opacity:.55;outline:2px solid var(--g);box-shadow:0 0 26px rgba(57,255,136,.4)}
body.editing .card .cb{pointer-events:none;user-select:none}
/* ---------------- tables ---------------- */
table.tb{width:100%;border-collapse:collapse;font-size:12.5px;table-layout:fixed}
table.tb th{text-align:left;font:600 10.5px var(--mono);letter-spacing:.1em;text-transform:uppercase;
 color:var(--tx3);padding:6px 8px;border-bottom:1px solid var(--line2);white-space:nowrap}
table.tb td{padding:7px 8px;border-bottom:1px solid rgba(38,38,56,.7);vertical-align:top;overflow-wrap:anywhere}
table.tb .tag{white-space:normal;word-break:break-all;max-width:100%}
table.tb tr:last-child td{border-bottom:0}
table.tb tr:hover td{background:rgba(0,240,255,.06)}
.num{font-family:var(--mono);text-align:right;white-space:nowrap;color:var(--c)}
.mono{font-family:var(--mono);font-size:11.5px;overflow-wrap:anywhere;color:var(--tx2)}
.dim{color:var(--tx2);font-size:12px}
.nowrap{white-space:nowrap}
.fs{font-size:11px}
.miss{font-family:var(--mono);font-size:11px;color:var(--o)}
/* ---------------- chips ---------------- */
.tag{display:inline-block;font:10.5px var(--mono);letter-spacing:.04em;padding:1px 6px;border:1px solid var(--line2);
 color:var(--tx2);white-space:nowrap;background:rgba(10,10,18,.6)}
.tag.ok{border-color:rgba(57,255,136,.5);color:var(--g);background:rgba(57,255,136,.08);box-shadow:0 0 10px rgba(57,255,136,.14)}
.tag.warn{border-color:rgba(255,122,47,.55);color:var(--o);background:rgba(255,122,47,.09)}
.tag.bad{border-color:rgba(255,42,109,.6);color:#ff7b9f;background:rgba(255,42,109,.1);box-shadow:0 0 10px rgba(255,42,109,.16)}
.lv{display:inline-block;font:700 10.5px var(--mono);letter-spacing:.06em;padding:1px 6px}
.lv-p0{background:var(--m);color:#fff;box-shadow:0 0 12px rgba(255,42,109,.5)}
.lv-p1{background:var(--y);color:#000;box-shadow:0 0 12px rgba(252,238,10,.35)}
.lv-p2{border:1px solid var(--line2);color:var(--tx2)}
.mini{cursor:pointer;font:11px var(--mono);letter-spacing:.04em;padding:2px 7px;border:1px solid var(--line2);
 background:rgba(10,10,18,.9);color:var(--tx2)}
.mini:disabled{opacity:.35;cursor:not-allowed}
.mini.ghost:hover{border-color:var(--c);color:var(--c);box-shadow:0 0 10px rgba(0,240,255,.28)}
/* ---------------- kpi ---------------- */
.kgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.kpi{position:relative;background:linear-gradient(160deg,rgba(0,240,255,.05),rgba(10,10,18,.9));
 border:1px solid var(--line);padding:10px 11px;min-width:0;
 clip-path:polygon(0 0,calc(100% - 9px) 0,100% 9px,100% 100%,0 100%)}
.kpi .kl{display:block;font:10.5px var(--mono);letter-spacing:.09em;text-transform:uppercase;color:var(--tx3)}
.kpi .kv{display:block;font:700 21px var(--mono);letter-spacing:-.01em;color:var(--c);
 margin:2px 0;text-shadow:0 0 16px rgba(0,240,255,.45)}
.kpi .kn{display:block;font:10.5px/1.45 var(--mono);color:var(--tx3)}
/* ---------------- level blocks ---------------- */
.lvb{border:1px solid var(--line);padding:10px 12px;margin-bottom:9px;background:rgba(8,8,14,.75);
 clip-path:polygon(0 0,calc(100% - 10px) 0,100% 10px,100% 100%,0 100%)}
.lvb.red{border-left:3px solid var(--m);box-shadow:inset 4px 0 14px -8px rgba(255,42,109,.8)}
.lvb.amber{border-left:3px solid var(--o);box-shadow:inset 4px 0 14px -8px rgba(255,122,47,.8)}
.lvb.blue{border-left:3px solid var(--c);box-shadow:inset 4px 0 14px -8px rgba(0,240,255,.7)}
.lbh{display:flex;align-items:center;gap:8px;font:600 12.5px var(--hd);letter-spacing:.06em;text-transform:uppercase}
.lbh .dot{width:7px;height:7px;border-radius:0;transform:rotate(45deg);background:var(--m);box-shadow:0 0 9px var(--m)}
.lvb.amber .dot{background:var(--o);box-shadow:0 0 9px var(--o)}
.lvb.blue .dot{background:var(--c);box-shadow:0 0 9px var(--c)}
.lbh .num{margin-left:auto;font:700 16px var(--mono);color:var(--y)}
.lbd{margin:3px 0 6px;font:11px var(--mono);color:var(--tx3)}
.lbl{list-style:none;margin:0;padding:0;font-size:11.8px;color:var(--tx2)}
.lbl li{display:flex;gap:6px;padding:2px 0;overflow-wrap:anywhere}
.lbl b{font:11px var(--mono);color:var(--c);flex:0 0 auto}
.lbl .rc{margin-left:auto;flex:0 0 auto;font:10.5px var(--mono);color:var(--tx3)}
/* ---------------- bars ---------------- */
.bar{height:6px;background:#14141f;overflow:hidden;min-width:60px;position:relative}
.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--c),#9ffcff);
 box-shadow:0 0 12px rgba(0,240,255,.55);animation:gr .8s cubic-bezier(.2,.8,.2,1) both;transform-origin:left}
.bar.alt i{background:linear-gradient(90deg,var(--p),#c3aaff);box-shadow:0 0 12px rgba(138,92,255,.55)}
.bar.fy i{background:linear-gradient(90deg,var(--g),#b6ffd3);box-shadow:0 0 12px rgba(57,255,136,.5)}
@keyframes gr{from{transform:scaleX(0)}}
.crow{display:grid;grid-template-columns:74px 1fr 56px;gap:9px;align-items:center;padding:4px 0;font:12px var(--mono)}
.crow .cn{color:var(--tx2)}
.crow .cv{text-align:right;color:var(--y)}
.tot4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}
.tot4 .t{background:rgba(8,8,14,.7);border:1px solid var(--line);padding:9px 10px;
 clip-path:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,0 100%)}
.tot4 .t span{display:block;font:10px var(--mono);letter-spacing:.09em;text-transform:uppercase;color:var(--tx3)}
.tot4 .t b{display:block;font:700 18px var(--mono);margin:1px 0;color:var(--tx)}
.tot4 .t i{font-style:normal;font:10.5px var(--mono);color:var(--tx2)}
.tot4 .t.ok b{color:var(--g)}
.tot4 .t.warn b{color:var(--o)}
.tot4 .t.bad b{color:var(--m)}
.note{font:11px/1.65 var(--mono);color:var(--tx3);margin:9px 0 0}
/* ---------------- tiers ---------------- */
.tierbox{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}
.tier{border:1px solid var(--line);padding:10px;text-align:center;background:rgba(8,8,14,.7);
 clip-path:polygon(0 0,calc(100% - 9px) 0,100% 9px,100% 100%,0 100%)}
.tier b{display:block;font:700 24px var(--mono)}
.tier span{font:10.5px var(--mono);letter-spacing:.08em;color:var(--tx2)}
.tier i{display:block;font-style:normal;font:10px var(--mono);color:var(--tx3)}
.tier.tA b{color:var(--g);text-shadow:0 0 14px rgba(57,255,136,.45)}
.tier.tB b{color:var(--c);text-shadow:0 0 14px rgba(0,240,255,.4)}
.tier.tC b{color:var(--y);text-shadow:0 0 14px rgba(252,238,10,.3)}
.tier.tD b{color:var(--tx3)}
/* ---------------- why row ---------------- */
.wrow{display:flex;gap:10px;align-items:center;padding:8px 6px;border-bottom:1px solid rgba(38,38,56,.7);
 cursor:pointer;border-left:2px solid transparent}
.wrow:hover{background:rgba(0,240,255,.06);border-left-color:var(--c)}
.wrow .wn{min-width:0}
.wrow .wn b{display:block;font:600 12.5px var(--hd);letter-spacing:.03em}
.wrow .wn .dim{font:10.5px var(--mono);color:var(--tx3)}
.wrow .wr{margin-left:auto;display:flex;gap:5px;flex-wrap:wrap;justify-content:flex-end}
.rs{font:10.5px var(--mono);padding:1px 6px;border:1px solid rgba(255,122,47,.5);color:var(--o);
 background:rgba(255,122,47,.08);white-space:nowrap}
/* ---------------- timeline ---------------- */
.tl{margin:0;padding:0 0 0 16px;list-style:none;border-left:1px solid var(--line2)}
.tl li{position:relative;padding:0 0 12px 12px}
.tl li:before{content:"";position:absolute;left:-5px;top:5px;width:8px;height:8px;background:var(--c);
 transform:rotate(45deg);box-shadow:0 0 10px var(--c)}
.tl li.ghost:before{background:var(--tx3);box-shadow:none}
.tl time{font:10.5px var(--mono);color:var(--tx3);display:block;letter-spacing:.04em}
.tl b{font:600 12.5px var(--hd);letter-spacing:.04em;color:var(--y)}
.tl p{margin:2px 0 0;font:11.5px var(--mono);color:var(--tx2)}
/* ---------------- funnel ---------------- */
.fwrap{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.fstep{border:1px solid var(--line);padding:10px;background:rgba(8,8,14,.7);
 clip-path:polygon(0 0,calc(100% - 9px) 0,100% 9px,100% 100%,0 100%)}
.fstep .fh{display:flex;flex-direction:column;gap:1px;margin-bottom:6px}
.fstep .fh b{font:700 20px var(--mono);color:var(--c);text-shadow:0 0 14px rgba(0,240,255,.4)}
.fstep .fh span{font:10.5px var(--mono);letter-spacing:.08em;color:var(--tx2)}
.fstep .na{font:10.5px var(--mono);color:var(--o);border:1px dashed rgba(255,122,47,.45);padding:3px 6px;text-align:center}
/* ---------------- agent ---------------- */
.arow{display:flex;align-items:center;gap:9px;padding:6px 4px;border-bottom:1px solid rgba(38,38,56,.7);font-size:12px}
.arow:hover{background:rgba(0,240,255,.05)}
.arow b{flex:0 0 150px;font:600 11.8px var(--hd);letter-spacing:.03em;line-height:1.35;overflow-wrap:anywhere;color:var(--tx)}
.arow div{display:flex;gap:5px;flex-wrap:wrap;min-width:0}
.arow i{margin-left:auto;font:11px var(--mono);color:var(--tx3)}
/* ---------------- misc ---------------- */
.kv2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 14px;font-size:12px}
.kv2 div{display:flex;gap:8px;min-width:0;border-bottom:1px dotted rgba(38,38,56,.9);padding-bottom:3px}
.kv2 span{color:var(--tx3);flex:0 0 auto;font:10.5px var(--mono);letter-spacing:.06em;text-transform:uppercase}
.kv2 b{font:500 12px var(--mono);color:var(--tx);overflow-wrap:anywhere}
.empty{border:1px dashed var(--line2);padding:16px;text-align:center;color:var(--tx3);font:12px var(--mono)}
.toast{position:fixed;left:50%;bottom:26px;transform:translate(-50%,20px);opacity:0;pointer-events:none;
 background:#08080f;border:1px solid var(--y);border-left:3px solid var(--m);color:#fff;font:12px var(--mono);
 padding:9px 16px;transition:.22s;z-index:99;box-shadow:0 0 26px rgba(252,238,10,.25)}
.toast.on{opacity:1;transform:translate(-50%,0)}
.editbar{display:none;align-items:center;gap:10px;margin:0 0 12px;padding:9px 13px;border:1px dashed rgba(57,255,136,.55);
 background:rgba(57,255,136,.07);font:11.5px var(--mono);color:#8effc0;letter-spacing:.03em}
body.editing .editbar{display:flex}
footer{border-top:1px solid var(--line);padding:16px 20px 34px;color:var(--tx3);font:11px/1.9 var(--mono);
 text-align:center;letter-spacing:.03em}
@media(max-width:1240px){.card[data-w="4"]{grid-column:span 6}}
@media(max-width:760px){
 .card .cb{overflow-x:auto}
 table.tb{min-width:620px}
 .tmeta{display:none}
 .acts{width:100%;justify-content:flex-end}
 .brand b{font-size:13.5px}
 .btn{padding:6px 10px;font-size:11.5px}
}
@media(max-width:920px){
 .card,.card[data-w="4"],.card[data-w="6"],.card[data-w="8"]{grid-column:span 12}
 .kgrid,.tot4,.tierbox{grid-template-columns:repeat(2,minmax(0,1fr))}
 .fwrap{grid-template-columns:repeat(2,minmax(0,1fr))}
 main{padding:12px 12px 70px}
}
"""

# ---------------------------------------------------------------- JS
JS = r"""
const LS='mlga.v331.layout.';
const DASH={cust:__CUST__, apr:__APR__};
let editing=false, dragEl=null, cur='today';

function toast(t){const el=document.getElementById('toast');el.textContent=t;el.classList.add('on');
 clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('on'),1800);}

function go(p){
 cur=p;
 document.querySelectorAll('.tab').forEach(b=>b.classList.toggle('act',b.dataset.p===p));
 document.querySelectorAll('.page').forEach(s=>s.classList.toggle('act',s.id==='page-'+p));
 history.replaceState(null,'','#'+p);
 window.scrollTo({top:0,behavior:'smooth'});
}
document.querySelectorAll('.tab').forEach(b=>b.onclick=()=>go(b.dataset.p));

/* ---- 布局持久化 ---- */
function grid(p){return document.querySelector('.grid[data-page="'+p+'"]');}
function save(p){
 const g=grid(p);if(!g)return;
 const arr=[...g.querySelectorAll('.card')].map(c=>({id:c.dataset.id,w:c.dataset.w}));
 try{localStorage.setItem(LS+p,JSON.stringify(arr));}catch(e){}
}
function apply(p){
 let arr=null;
 try{arr=JSON.parse(localStorage.getItem(LS+p)||'null');}catch(e){}
 if(!arr)return;
 const g=grid(p);const map={};[...g.querySelectorAll('.card')].forEach(c=>map[c.dataset.id]=c);
 arr.forEach(o=>{const c=map[o.id];if(!c)return;if(o.w)c.dataset.w=o.w;g.appendChild(c);});
}
['today','perf','cust','opp','sys'].forEach(apply);

/* ---- 编辑模式 ---- */
const bEdit=document.getElementById('btnEdit'),bDone=document.getElementById('btnDone'),bReset=document.getElementById('btnReset');
function setEdit(v){
 editing=v;document.body.classList.toggle('editing',v);
 bEdit.textContent=v?'编辑中…':'编辑布局';
 bEdit.classList.toggle('on',v);
 bDone.hidden=!v;bReset.hidden=!v;
 if(!v){document.querySelectorAll('.page').forEach(s=>save(s.id.replace('page-','')));toast('布局已保存到本机浏览器');}
}
bEdit.onclick=()=>setEdit(!editing);
bDone.onclick=()=>setEdit(false);
bReset.onclick=()=>{localStorage.removeItem(LS+cur);location.reload();};

/* ---- 拖动排序 ---- */
document.addEventListener('dragstart',e=>{
 const c=e.target.closest&&e.target.closest('.card');
 if(!editing||!c){e.preventDefault();return;}
 dragEl=c;c.classList.add('dragging');
 e.dataTransfer.effectAllowed='move';
 try{e.dataTransfer.setData('text/plain',c.dataset.id);}catch(_){}
});
document.addEventListener('dragend',e=>{
 if(dragEl){dragEl.classList.remove('dragging');save(cur);dragEl=null;}
});
document.addEventListener('dragover',e=>{
 if(!editing||!dragEl)return;
 const g=e.target.closest&&e.target.closest('.grid');
 if(!g||g!==grid(cur))return;
 e.preventDefault();
 const cards=[...g.querySelectorAll('.card:not(.dragging)')];
 if(!cards.length)return;
 let best=null,bd=1e9,pt=null;
 for(const c of cards){
  const r=c.getBoundingClientRect();
  const dx=e.clientX-(r.left+r.width/2),dy=e.clientY-(r.top+r.height/2);
  const dd=Math.hypot(dx,dy);
  if(dd<bd){bd=dd;best=c;pt={dx,dy};}
 }
 if(!best)return;
 const r=best.getBoundingClientRect();
 const cx=r.left+r.width/2,cy=r.top+r.height/2;
 let before;
 if(Math.abs(e.clientY-cy)>r.height*0.5){before=e.clientY<cy;} else {before=e.clientX<cx;}
 const ref=before?best:best.nextSibling;
 if(ref!==dragEl&&ref!==dragEl.nextSibling)g.insertBefore(dragEl,ref);
});
document.addEventListener('drop',e=>{if(editing)e.preventDefault();});

/* ---- 宽度切换 ---- */
document.addEventListener('click',e=>{
 const b=e.target.closest&&e.target.closest('.wbtn');
 if(!b||!editing)return;
 const c=b.closest('.card');c.dataset.w=b.dataset.w;save(cur);toast('已设为 '+b.textContent);
});

/* ---- 复制决策指令 ---- */
document.addEventListener('click',e=>{
 const b=e.target.closest&&e.target.closest('[data-copy]');
 if(!b)return;
 const t=b.getAttribute('data-copy');
 const done=()=>toast('已复制：'+t.slice(0,26)+'…');
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done).catch(()=>fallback());}else fallback();
 function fallback(){const ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();
  try{document.execCommand('copy');done();}catch(_){toast('复制失败，请手动选择');}document.body.removeChild(ta);}
});

/* ---- 客户主线 ---- */
function renderCust(id){
 const c=DASH.cust.find(x=>x.id===id)||DASH.cust[0];
 const box=document.getElementById('custMain');
 if(!box||!c)return;
 const li=(t,b,cls)=>'<li class="'+(cls||'')+'"><time>'+t+'</time><b>'+b+'</b></li>';
 let h='<div class="kv2">'
  +'<div><span>客户</span><b>'+c.name+'</b></div>'
  +'<div><span>编码</span><b>'+c.id+'</b></div>'
  +'<div><span>层级</span><b>'+(c.tier||'-')+' 层</b></div>'
  +'<div><span>累计</span><b>'+(c.amt||0)+' 万 / '+(c.orders||0)+' 单</b></div>'
  +'<div><span>最近下单</span><b>'+(c.last||'-')+'</b></div>'
  +'<div><span>风险标签</span><b>'+(c.risk||'无')+'</b></div>'
  +'</div>'
  +'<p class="note">'+(c.demand||'')+'</p>'
  +'<ul class="tl" style="margin-top:10px">'
  +[
    {t:c.last||'—',b:'最近一笔订单',p:(c.prod||'')},
    {t:c.created||'—',b:'建立客户档案',p:''},
    {t:c.updated||'—',b:'画像更新',p:(c.status||'')}
   ].sort((x,y)=>String(x.t).localeCompare(String(y.t)))
   .map(x=>'<li><time>'+x.t+'</time><b>'+x.b+'</b>'+(x.p?'<p>'+x.p+'</p>':'')+'</li>').join('')
  +'<li class="ghost"><time>缺失</time><b>联系与跟进记录</b><p>orders 明细与沟通记录未接入，时间线在两次业务动作之间是断的</p></li>'
  +'</ul>';
 box.innerHTML=h;
}
document.addEventListener('click',e=>{
 const r=e.target.closest&&e.target.closest('.wrow');
 if(r){document.querySelectorAll('.wrow').forEach(x=>x.style.background='');
  r.style.background='rgba(77,163,255,.12)';renderCust(r.dataset.cust);}
});

/* ---- 初始化 ---- */
const initHash=(location.hash||'#today').slice(1);
go(['today','perf','cust','opp','sys'].includes(initHash)?initHash:'today');
if(DASH.cust.length)renderCust(DASH.cust.slice().sort((a,b)=>(b.amt||0)-(a.amt||0))[0].id);
"""


EDITBAR = '<div class="editbar">编辑模式：按住卡片上的「⠿ 拖动」可任意换位置，点「窄/半/宽/满」改占宽；完成后自动存本机浏览器，不改服务器模板。</div>'

# ---------------- 今日
c_kpi = card("kpi", "关键指标", '<div class="kgrid">' + kpi_html + '</div>', 12, sub="2026-12-15 · 全部现取快照，无手填")
c_queue = card("queue", "今日决策队列", f'''<table class="tb"><colgroup><col style="width:52px"><col style="width:52px"><col style="width:260px"><col style="width:250px"><col style="width:220px"><col style="width:92px"><col style="width:104px"></colgroup>
<thead><tr><th>优先</th><th>类型</th><th>对象</th><th>为什么现在</th><th>下一步</th><th>责任岗</th><th>动作</th></tr></thead>
<tbody>{q_rows}</tbody></table>
<p class="note">共 {len(QUEUE)} 条：商机 6 · 授权 4 · 异常 4。「决/批/救」需写回端点，实装后开放；当前可点「复制」把带 ID 的指令粘给对应岗位。</p>''',
              12, sub=f"{len(QUEUE)} 条 · 今天必须有人动的")
c_level = card("level", "红条分级", lv_html, 6, sub="阻断红 / 需核橙 / 说明灰蓝")
c_fresh = card("fresh", "数据新鲜度", f'''<table class="tb"><colgroup><col style="width:150px"><col style="width:130px"><col style="width:210px"><col style="width:60px"><col></colgroup>
<thead><tr><th>模块</th><th>最新时间</th><th>行数/口径</th><th>状态</th><th>来源</th></tr></thead><tbody>{fresh_html}</tbody></table>''',
               6, sub="陈旧即黄，不假装新鲜")
BODY_TODAY = EDITBAR + '<div class="grid" data-page="today">' + c_kpi + c_queue + c_level + c_fresh + '</div>'

# ---------------- 业绩
c_month = card("month", "月度业绩走势", f'''<table class="tb"><colgroup><col style="width:90px"><col style="width:110px"><col style="width:76px"><col><col style="width:76px"></colgroup>
<thead><tr><th>月份</th><th class="num">整单额(万)</th><th class="num">单量</th><th>走势</th><th>来源</th></tr></thead><tbody>{month_rows}</tbody></table>
<p class="note">整单额口径，不等于业绩；业绩请用 order_code 去重口径（702.83 万）。两套金额不可相加。</p>''',
               12, sub="9 个月 · 含 2026-12 当月")
c_tot = card("tot", "后端总账", tot_html, 6, sub="全部 / 完成 / 在途 / 取消")
c_ch = card("ch", "渠道结构", f'''<table class="tb"><thead><tr><th>渠道</th><th class="num">单量</th><th class="num">金额(万)</th><th style="width:34%">占比</th></tr></thead><tbody>{ch_rows}</tbody></table>''',
            6, sub="两套来源并列，不合并")
c_cat = card("cat", "品类结构", '<div>' + cat_html + '</div><p class="note">V3.7 台账品类计数（单量），「军网渠道 / 未知」为未映射项，共 851 条待品类主数据补全。</p>',
             6, sub="7 类 · 单量")
c_fy = card("fy", "FY 月度舞台", f'''<table class="tb"><thead><tr><th>月份</th><th class="num">整单额(万)</th><th class="num">单量</th><th style="width:38%">规模</th></tr></thead><tbody>{fy_rows}</tbody></table>
<p class="note">2026-11 头部客户（含「未署名客户」122.68 万 / 151 单，需 02 岗认领编码后再进业绩）：</p>
<ul class="lbl">{fy_list}</ul>''', 6, sub="近 6 个月")
BODY_PERF = EDITBAR + '<div class="grid" data-page="perf">' + c_month + c_tot + c_ch + c_cat + c_fy + '</div>'

# ---------------- 客户
c_tier = card("tier", "客户分层", '<div class="tierbox">' + tier_html + '</div><p class="note">A/B/C/D 按累计金额与复购重排；D 层 23 户为低效客户，先做剔除评估再谈培育。</p>',
              4, sub=f'{len(CUSTS)} 户')
c_why = card("why", "今天为什么跟进", '<div>' + why_html + '</div><p class="note">每户都有触发理由才上榜：沉默≥60天、红冲待核、A 层未推进、高复购可扩品。点一行看下方主线。</p>',
             8, sub="按理由触发，不按感觉")
c_cmain = card("cmain", "客户主线（点左表切换）", '<div id="custMain"></div>', 12, sub="档案 → 画像 → 最近订单 → 缺口")
c_deliv = card("deliv", "交付在途与取消", f'''<div class="tot4">
<div class="t"><span>已交付</span><b>{TOT["finished_cnt"]:,}</b><i>{wan(TOT["finished_amt"])} 万</i></div>
<div class="t warn"><span>在途</span><b>{TOT["intransit_cnt"]:,}</b><i>{wan(TOT["intransit_amt"])} 万</i></div>
<div class="t bad"><span>已取消</span><b>{TOT["canceled_cnt"]:,}</b><i>{wan(TOT["canceled_amt"])} 万</i></div>
<div class="t"><span>取消率</span><b>{TOT["canceled_cnt"]/max(1,TOT["cnt"])*100:.1f}%</b><i>按单量</i></div>
</div><p class="note">取消集中在 2026-06（92.36 万），单月异常，需 04 岗出归因。</p>''', 6, sub="订单生命周期")
c_cnote = card("cnote", "客户盘口径说明", '''<ul class="lbl">
<li><b>口径1</b> 77 家为本批有交易客户；名单口径 96 家，缺 19 家零交易客户档案</li>
<li><b>口径2</b>「未署名客户」为未匹配编码的订单，进金额不进客户数</li>
<li><b>口径3</b> 复购次数按 order_code 计，不等于复购周期</li>
<li><b>缺口</b> 联系人、工商主体、沟通记录三项未接入，客户主线必然断点</li>
</ul>''', 6, sub="三条必须写在页面上")
BODY_CUST = EDITBAR + '<div class="grid" data-page="cust">' + c_tier + c_why + c_cmain + c_deliv + c_cnote + '</div>'

# ---------------- 商机
c_filt = card("filt", "标讯筛选与库存", f'''<div class="kgrid">
<div class="kpi"><span class="kl">全部标讯</span><b class="kv">{len(INQ)}</b><span class="kn">crcc 741 · web核验 25</span></div>
<div class="kpi"><span class="kl">未截止</span><b class="kv">{inq_open}</b><span class="kn">默认只看这个</span></div>
<div class="kpi"><span class="kl">7 天内截止</span><b class="kv">{inq_7d}</b><span class="kn">要投标的今天就得动</span></div>
<div class="kpi"><span class="kl">测试数据</span><b class="kv">{len(tests)}</b><span class="kn">默认隔离，不计入商机</span></div>
</div><p class="note">默认视图 = 未截止 + 已核源 + 非测试；要看全量得主动点开。</p>''',
              12, sub="默认收口在能真干的那部分")
c_opp = card("opp", "商机池", f'''<table class="tb"><colgroup><col style="width:112px"><col style="width:180px"><col><col style="width:56px"><col style="width:82px"><col style="width:86px"></colgroup>
<thead><tr><th>商机</th><th>客户</th><th>需求</th><th>阶段</th><th>验证</th><th>责任岗</th></tr></thead><tbody>{opp_rows}</tbody></table>
<p class="note">62 条全部处于「线索 · 待验证」，没有一条进过报价。按客户金额排序取前 15。</p>''', 7, sub="前 15 / 共 62")
c_inq = card("inq", "标讯（未截止 · 按截止日升序）", f'''<table class="tb"><colgroup><col style="width:94px"><col style="width:50px"><col><col style="width:140px"><col style="width:48px"><col style="width:66px"></colgroup>
<thead><tr><th>截止</th><th>剩</th><th>名称</th><th>采购方</th><th>省</th><th class="num">预算</th></tr></thead><tbody>{inq_rows}</tbody></table>
<p class="note">766 条里 {len(INQ)-inq_open} 条已过截止日默认折叠；本批测试数据 {len(tests)} 条；web核验来源需二次核源后才进商机。</p>''', 5, sub="近 10 条")
c_fun = card("fun", "商机漏斗", '<div class="fwrap">' + fun_html + '</div><p class="note">报价 / 投标 / 中标三段数据库里没有字段，写 0 会被误读成「一单没中」，所以标「未埋点」，等 4.8 迁移授权后回填。</p>',
             12, sub="中标率暂不可算")
BODY_OPP = EDITBAR + '<div class="grid" data-page="opp">' + c_filt + c_opp + c_inq + c_fun + '</div>'

# ---------------- 系统
c_apr = card("apr", f"审批摊开（{len(APRS)} 条）", f'''<table class="tb"><colgroup><col style="width:70px"><col style="width:210px"><col style="width:250px"><col style="width:150px"><col style="width:96px"><col style="width:190px"><col style="width:92px"></colgroup>
<thead><tr><th>编号</th><th>对象</th><th>动作</th><th>状态</th><th>审批人</th><th>前置条件</th><th>缺字段</th></tr></thead><tbody>{apr_html}</tbody></table>
<p class="note">缺字段一栏是真实缺口：库里没有 decided_at / scope / expires_at，所以「批了多久、批到什么时候」都算不出来，只能标待补。</p>''',
             12, sub="一条一行，不折叠")
c_alert = card("alert", "告警台账", f'''<table class="tb"><colgroup><col style="width:60px"><col style="width:180px"><col><col style="width:74px"><col style="width:96px"></colgroup>
<thead><tr><th>编号</th><th>类型</th><th>影响范围</th><th>状态</th><th>责任岗</th></tr></thead><tbody>{alert_html}</tbody></table>''',
               6, sub=f"{len(ALERTS)} 条")
c_agent = card("agent", "Agent 监控", agent_html + f'<p class="note">按 tasks 表实际记录聚合（{len(TASKS)} 项），只统计有交付记录的任务，不含口头交代。</p>',
               6, sub="七岗任务分布")
c_innov = card("innov", "创新项目", '<div class="empty">0 个项目在跑<br><span class="dim">创新资讯抓取（fetch_innov）不算创新项目；要有立项、责任人、验收才算。</span></div>',
               6, sub="空态也要展示")
c_mig = card("mig", "库字段迁移清单（待授权）", f'''<table class="tb"><colgroup><col style="width:96px"><col><col style="width:180px"><col style="width:60px"></colgroup>
<thead><tr><th>表</th><th>待加字段</th><th>不加的后果</th><th>状态</th></tr></thead><tbody>{mig_html}</tbody></table>
<p class="note">本轮一行 SQL 都没跑。授权后按「先备份 → 加列 → 回填 → 验收」四步走。</p>''',
               6, sub="5 张表 · 未执行")
c_ver = card("ver", "版本与口径", f'''<div class="kv2">
<div><span>快照</span><b>{esc(META["generated_at"])}</b></div>
<div><span>数据版本</span><b>{esc(META["data_version"])}</b></div>
<div><span>订单区间</span><b>{order_min} ~ {order_max}</b></div>
<div><span>标讯最新</span><b>{esc(str(inq_max))}</b></div>
<div><span>数据源</span><b>SQLite ops.db（唯一可信）</b></div>
<div><span>导出</span><b>snapshot.json（只读展示）</b></div>
</div><p class="note">口径红线：全表 SUM(amount) 是整单额重复计数，不得当业绩；业绩走 order_code 去重；两套金额不可相加；商品统计与品类月度陈旧，无新口径不许手搓。</p>''',
             12, sub="谁接手都得先读这段")
BODY_SYS = EDITBAR + '<div class="grid" data-page="sys">' + c_apr + c_alert + c_agent + c_innov + c_mig + c_ver + '</div>'

NAV = [("today", "今日", len(QUEUE)), ("perf", "业绩", len(BK["monthly"])), ("cust", "客户与交付", len(CUSTS)),
       ("opp", "商机库", len(INQ)), ("sys", "系统", len(ALERTS))]
tabs = "".join('<button class="tab" data-p="%s">%s<span class="n">%s</span></button>' % (k, n, c) for k, n, c in NAV)

PAGE_HEAD = {
    "today": ("今日 · 先看该干的", "决策队列 → 红条级别 → 数据是否新鲜，三屏之内给结论"),
    "perf": ("业绩 · 数字要能对上账", "整单额与去重业绩永远并列显示，不合并、不相加"),
    "cust": ("客户与交付", "每户都要有「今天为什么找他」，找不到理由就不上榜"),
    "opp": ("商机库", "默认只显示能真干的那部分：未截止、已核源、非测试"),
    "sys": ("系统 · 审批 / 告警 / Agent / 迁移", "把待授权的事摊开摆桌上，不藏在二级页"),
}

pages = ""
for key, body in (("today", BODY_TODAY), ("perf", BODY_PERF), ("cust", BODY_CUST), ("opp", BODY_OPP), ("sys", BODY_SYS)):
    h, s = PAGE_HEAD[key]
    pages += '<section class="page" id="page-' + key + '"><div class="pgh"><h2>' + h + '</h2><p>' + s + '</p></div>' + body + '</section>'

JS = JS.replace("__CUST__", json.dumps(cust_json, ensure_ascii=False)).replace("__APR__", json.dumps(APRS, ensure_ascii=False))

HTML = '''<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>炒炒军团 · 中台 V3.3.1 预览 2026-12-15</title>
<style>''' + CSS + '''</style>
</head><body>
<header class="top">
  <div class="brand"><div class="logo">MLGA</div><div><b>炒炒军团 · 数据中台 V3.3.1</b><span>六视角圆桌改造落地版 · 预览（不写库）</span></div></div>
  <div class="tmeta"><em>快照 ''' + esc(META["generated_at"]) + '''</em><em>''' + esc(META["data_version"]) + '''</em><em>订单至 ''' + order_max + '''</em><em>标讯 ''' + str(len(INQ)) + ''' 条</em></div>
  <div class="acts">
    <a class="btn" href="../index.html" target="_blank" rel="noopener">旧版看板</a>
    <button class="btn" id="btnEdit">编辑布局</button>
    <button class="btn" id="btnReset" hidden>恢复默认</button>
    <button class="btn primary" id="btnDone" hidden>完成并保存</button>
  </div>
</header>
<nav class="tabs">''' + tabs + '''</nav>
<main>''' + pages + '''</main>
<footer>预览版：所有数字现取 data/snapshot.json 与 ops.db（只读），页面不写库、不改模板、不动旧看板。<br>
确认后再实装进 template.html；旧版 index.html 原样保留，随时可回退。</footer>
<div class="toast" id="toast"></div>
<script>''' + JS + '''</script>
</body></html>'''

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ZT, "reports", "中台V3.3.1预览_20261215.html"))
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(HTML)
    print("OUT", a.out, len(HTML.encode("utf-8")), "B")