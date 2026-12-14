# -*- coding: utf-8 -*-
"""
炒面日报生成器（01 杨炒面 · 个人版）
=====================================
把「全国盘标讯台账」+「前沿资讯」两块既有数据，合成一份只给杨帆本人看的
HTML 日报：今天有哪些能投的项目、今天有哪些值得看的时事热点。

数据来源（全部只读，不写 ops.db、不改台账、不碰看板）：
  - 中台/data/inquiry_collect_YYYYMMDD.json     01 当日标讯台账（含 web 核验与线索层）
  - 中台/nightcity/data/frontier.json            前沿资讯（六类：m/pp/c/o/g/y）
  - 中台/reports/商机更新_YYYYMMDD.md            当日核验留痕（取"当日新增"段落）

产物：
  - 中台/reports/炒面日报_YYYYMMDD.md
  - 中台/reports/炒面日报_YYYYMMDD.html（调用 render_report_html.py 渲染）

用法：
  python make_shaimian_daily.py                 # 用最新台账 + 今天日期
  python make_shaimian_daily.py --date 20261211 # 指定日期
"""

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent      # .../中台
DATA = BASE / "data"
REPORTS = BASE / "reports"
FRONTIER = BASE / "nightcity" / "data" / "frontier.json"
RENDERER = Path(__file__).resolve().parent / "render_report_html.py"

CAT_NAME = {"m": "军事", "pp": "政策", "c": "科技", "o": "影视", "g": "游戏", "y": "AI"}
CAT_ORDER = ["m", "pp", "c", "y", "o", "g"]
WEEK = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

DATE_FMTS = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M", "%Y/%m/%d"]


def parse_dt(s):
    if not s:
        return None
    s = str(s).strip()
    for f in DATE_FMTS:
        try:
            return datetime.strptime(s, f)
        except ValueError:
            continue
    return None


def money(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "未披露"
    if v <= 0:
        return "未披露"
    if v >= 10000:
        return f"{v/10000:,.2f} 万元"
    return f"{v:,.0f} 元"


def days_left(deadline, base):
    dt = parse_dt(deadline)
    if not dt:
        return None
    return (dt.date() - base).days


def load_ledger(d):
    """按日期取台账，取不到就取最新一份。"""
    p = DATA / f"inquiry_collect_{d}.json"
    if not p.exists():
        cands = sorted(DATA.glob("inquiry_collect_*.json"))
        if not cands:
            raise SystemExit("未找到任何 inquiry_collect_*.json 台账")
        p = cands[-1]
        print(f"[warn] {d} 台账不存在，回退使用 {p.name}")
    return p, json.loads(p.read_text(encoding="utf-8"))


def collect_tenders(ledger, base):
    """有效标讯：web 已核验未过期 + 库内存量有效，按截止日升序。"""
    rows = []
    for it in ledger.get("web_collected", []):
        if it.get("expired"):
            continue
        dl = days_left(it.get("deadline"), base)
        if dl is not None and dl < 0:
            continue
        rows.append({
            "deadline": it.get("deadline", ""),
            "days": dl,
            "name": it.get("name", ""),
            "buyer": it.get("buyer", ""),
            "province": it.get("province", "") or "—",
            "budget": it.get("budget"),
            "cat": it.get("cat_key", "—"),
            "url": it.get("source_url", ""),
            "level": "联网核验",
            "remark": it.get("remark", ""),
        })
    for it in ledger.get("existing_valid", []):
        if it.get("expired"):
            continue
        dl = it.get("days_left")
        if dl is None:
            dl = days_left(it.get("deadline"), base)
        rows.append({
            "deadline": it.get("deadline", ""),
            "days": dl,
            "name": it.get("name", ""),
            "buyer": it.get("buyer", ""),
            "province": it.get("province", "") or "—",
            "budget": it.get("budget"),
            "cat": it.get("cat_key", "—"),
            "url": "",
            "level": "库内存量",
            "remark": it.get("remark", ""),
        })
    rows.sort(key=lambda r: (r["days"] if r["days"] is not None else 9999, r["name"]))
    return rows


def collect_leads(ledger):
    out = []
    for it in ledger.get("web_leads", []):
        out.append({
            "id": it.get("inq_id", ""),
            "name": it.get("name", ""),
            "buyer": it.get("buyer", ""),
            "province": it.get("province", "") or "—",
            "deadline": it.get("deadline", ""),
            "cat": it.get("cat_key", "—"),
            "state": it.get("verify_state", "待核"),
            "url": it.get("source_url", ""),
        })
    return out


def collect_expired(ledger, base, keep=8):
    """过期：只作历史参考，取最近到期的若干条。"""
    rows = []
    for it in ledger.get("web_expired", []):
        rows.append({
            "deadline": it.get("deadline", ""),
            "name": it.get("name", ""),
            "buyer": it.get("buyer", ""),
            "budget": it.get("budget"),
            "cat": it.get("cat_key", "—"),
        })
    for it in ledger.get("existing_expired", []):
        rows.append({
            "deadline": it.get("deadline", ""),
            "name": it.get("name", ""),
            "buyer": it.get("buyer", ""),
            "budget": it.get("budget"),
            "cat": it.get("cat_key", "—"),
        })
    rows.sort(key=lambda r: (parse_dt(r["deadline"]) or datetime.min), reverse=True)
    total = len(rows)
    return rows[:keep], total


def collect_frontier(base, per_cat=3, recent_days=3):
    """资讯按类分组，取近 N 日，每类最多 per_cat 条。"""
    if not FRONTIER.exists():
        return {}, 0, ""
    items = json.loads(FRONTIER.read_text(encoding="utf-8"))
    if isinstance(items, dict):
        items = items.get("items", [])
    today_cnt, latest = 0, ""
    groups = {}
    for it in items:
        dt = parse_dt(it.get("time"))
        if not dt:
            continue
        if not latest or it.get("time", "") > latest:
            latest = it.get("time", "")
        if (base - dt.date()).days == 0:
            today_cnt += 1
        if (base - dt.date()).days > recent_days - 1:
            continue
        cat = it.get("cat", "c")
        groups.setdefault(cat, []).append(it)
    for k in groups:
        groups[k].sort(key=lambda x: x.get("time", ""), reverse=True)
        groups[k] = groups[k][:per_cat]
    return groups, today_cnt, latest


def load_hot(path):
    """当日实时采集的热点（01 现搜后落盘）。不存在返回空列表。"""
    if not path:
        return []
    p = Path(path)
    if not p.exists():
        print(f"[warn] 热点文件不存在：{p}")
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("items", [])
    return [x for x in data if x.get("title")]


def read_new_today_md(d):
    p = REPORTS / f"商机更新_{d}.md"
    if not p.exists():
        return ""
    txt = p.read_text(encoding="utf-8")
    # 商机更新日志的标题可能带“一、”这类中文序号，两者都要能取到正文
    m = re.search(r"##\s*(?:[一二三四五六七八九十]+、)?\s*当日回原文核验新增[^\n]*\n(.*?)(?=\n## |\Z)", txt, re.S)
    return m.group(1).strip() if m else ""


def build_md(d, base, hot_path=None):
    ledger_path, ledger = load_ledger(d)
    tenders = collect_tenders(ledger, base)
    leads = collect_leads(ledger)
    expired, expired_total = collect_expired(ledger, base)
    groups, today_news, latest_news = collect_frontier(base)
    hot = load_hot(hot_path)
    caliber = ledger.get("caliber", {})

    L = []
    L.append(f"# 炒面日报 · {base:%Y-%m-%d}（{WEEK[base.weekday()]}）· 热点与标讯")
    L.append("")
    L.append("> 01 杨炒面 · 商机获客专员｜个人版日报：只发杨帆本人，不进群、不上大屏。")
    L.append(f"> 数据源：`{ledger_path.name}`（标讯台账）+ `frontier.json`（前沿资讯）；生成时间 {datetime.now():%Y-%m-%d %H:%M:%S}。")
    L.append("")

    # 一、结论
    near = tenders[0] if tenders else None
    L.append("## 一、今日一句话")
    L.append("")
    head = f"全国盘有效标讯 **{len(tenders)} 条**"
    if near:
        head += f"，最近一条是「{near['name'][:34]}」，{near['days'] if near['days'] is not None else '?'} 天后截止"
    head += f"；待核线索 {len(leads)} 条；"
    if hot:
        head += f"今日热点 {len(hot)} 条（实时采集）。"
    else:
        head += f"资讯近 3 日 {sum(len(v) for v in groups.values())} 条（今日新增 {today_news} 条）。"
    L.append(head)
    L.append("")
    if len(tenders) >= 2:
        L.append("先看这三条（按截止日）：")
        L.append("")
        for t in tenders[:3]:
            dl = f"{t['days']} 天" if t["days"] is not None else "见公告"
            L.append(f"- **{t['name'][:46]}**｜{t['buyer']}｜{money(t['budget'])}｜截止 {t['deadline']}（剩 {dl}）")
        L.append("")

    # 二、有效标讯
    L.append("## 二、全网投标项目（有效，按截止日排序）")
    L.append("")
    if tenders:
        L.append("| 截止时间 | 剩余 | 项目 | 采购单位 | 省份 | 预算 | 品类 | 来源层级 |")
        L.append("|---|---|---|---|---|---|---|---|")
        for t in tenders:
            dl = f"{t['days']} 天" if t["days"] is not None else "—"
            name = t["name"].replace("|", "／")
            buyer = (t["buyer"] or "—").replace("|", "／")
            link = f"[原文]({t['url']})" if t["url"] else "台账"
            L.append(f"| {t['deadline'] or '—'} | {dl} | {name} | {buyer} | {t['province']} | "
                     f"{money(t['budget'])} | {t['cat']} | {t['level']}·{link} |")
    else:
        L.append("今日无有效在途标讯（全部已过截止或未通过核验）。")
    L.append("")
    L.append(f"> 台账口径：库内 {caliber.get('total', '—')} 条中有效 {caliber.get('existing_valid', '—')} 条；"
             f"联网已核验有效 {caliber.get('web_valid', '—')} 条，今日新增 {caliber.get('web_new_today', 0)} 条。"
             "有效期以公告截止时间为准，购标截止不等于投标截止。")
    L.append("")

    # 三、今日新增核验
    new_md = read_new_today_md(d)
    if new_md:
        L.append("## 三、今日回原文核验新增")
        L.append("")
        body = re.sub(r"^##\s+", "### ", new_md, flags=re.M)
        body = body.replace("### 当日回原文核验新增（1 条）", "")
        L.append(body.strip())
        L.append("")

    # 四、线索层
    L.append("## 四、线索层（不计商机，仅供跟进）")
    L.append("")
    if leads:
        live, dead = [], []
        for x in leads:
            dl = parse_dt(x["deadline"])
            (dead if (dl and dl.date() < base) else live).append(x)
        if live:
            L.append(f"**有效线索 {len(live)} 条**")
            L.append("")
            for x in live:
                L.append(f"- **{x['id']}**｜{x['name']}｜{x['buyer']}｜{x['province']}｜截止 {x['deadline'] or '未披露'}｜"
                         f"{x['cat']}｜{x['state']}" + (f"｜[原文]({x['url']})" if x["url"] else ""))
            L.append("")
        if dead:
            L.append(f"**已过期线索 {len(dead)} 条**（不进有效清单）")
            L.append("")
            for x in dead:
                L.append(f"- {x['id']}｜{x['name']}｜截止 {x['deadline']}")
            L.append("")
    else:
        L.append("今日无线索层新增。")
    L.append("")

    # 五、过期
    L.append("## 五、已过期（只作历史参考，不可投）")
    L.append("")
    L.append(f"库内过期 {caliber.get('existing_expired', '—')} 条、联网过期 {caliber.get('web_expired', '—')} 条，"
             f"合计 {expired_total} 条；下面只列最近到期的 {len(expired)} 条。")
    L.append("")
    if expired:
        L.append("| 截止时间 | 项目 | 采购单位 | 预算 | 品类 |")
        L.append("|---|---|---|---|---|")
        for e in expired:
            L.append(f"| {e['deadline'] or '—'} | {e['name'].replace('|','／')} | {(e['buyer'] or '—').replace('|','／')} | "
                     f"{money(e['budget'])} | {e['cat']} |")
    L.append("")

    # 六、热点
    def emit(items):
        for it in items:
            t = (it.get("title") or "").strip()
            src = it.get("source", "")
            tm = (it.get("time") or "")[:10]
            url = it.get("url", "")
            line = f"- **{t}**　{src} · {tm}"
            if url:
                line += f"　[原文]({url})"
            L.append(line)
            sm = (it.get("summary") or "").strip()
            if sm:
                L.append(f"  - {sm[:90]}")

    if hot:
        L.append(f"## 六、今日热点（实时采集 {len(hot)} 条）")
        L.append("")
        L.append("> 01 当日现搜，逐条保留原文链接；只述公开事实，不做评论。")
        L.append("")
        hg = {}
        for it in hot:
            hg.setdefault(it.get("cat", "c"), []).append(it)
        for cat in CAT_ORDER:
            arr = hg.get(cat)
            if not arr:
                continue
            L.append(f"### {CAT_NAME.get(cat, cat)}")
            L.append("")
            emit(arr)
            L.append("")
        # 延伸阅读：资讯库近 3 日、标题不与热点重复的
        hot_titles = {(x.get("title") or "").strip() for x in hot}
        ext = [i for v in groups.values() for i in v if (i.get("title") or "").strip() not in hot_titles]
        ext.sort(key=lambda x: x.get("time", ""), reverse=True)
        ext = ext[:6]
        if ext:
            L.append(f"### 延伸阅读（资讯库近 3 日 {len(ext)} 条）")
            L.append("")
            for it in ext:
                t = (it.get("title") or "").strip()
                src = it.get("source", "")
                tm = (it.get("time") or "")[:10]
                url = it.get("url", "")
                line = f"- {t}　{src} · {tm}"
                if url:
                    line += f"　[原文]({url})"
                L.append(line)
            L.append("")
    else:
        L.append(f"## 六、时事热点（资讯库近 3 日，共 {sum(len(v) for v in groups.values())} 条）")
        L.append("")
        if latest_news:
            L.append(f"> 资讯库最新发布时间：{latest_news}；今日新增 {today_news} 条。只收公开原文，转载稿需回溯原始来源。")
            L.append("")
        for cat in CAT_ORDER:
            arr = groups.get(cat)
            if not arr:
                continue
            L.append(f"### {CAT_NAME.get(cat, cat)}")
            L.append("")
            emit(arr)
            L.append("")

    # 七、口径
    L.append("## 七、口径与边界")
    L.append("")
    L.append("- 标讯全部来自公开公告；公告未列资质记「待核」，不记「符合」；不报价、不承诺供货与交期、不主动外联。")
    L.append("- 线索层与资讯条数不计入商机数；过期标单列，不进可投清单。")
    L.append("- 本报告只发杨帆本人（个人版），不进群、不上大屏、不进对外材料。")
    L.append(f"- 台账文件：`{ledger_path.name}`；资讯文件：`nightcity/data/frontier.json`"
             + ("；今日热点：`reports/热点_" + d + ".json`" if hot else "") + "。")
    L.append("")

    md = "\n".join(L)
    out = REPORTS / f"炒面日报_{d}.md"
    out.write_text(md, encoding="utf-8")
    return out, len(tenders), len(leads), (len(hot) or sum(len(v) for v in groups.values()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=datetime.now().strftime("%Y%m%d"))
    ap.add_argument("--hot", help="当日热点 json（01 现搜落盘），缺省读 reports/热点_YYYYMMDD.json")
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    base = datetime.strptime(args.date, "%Y%m%d").date()
    hot_path = args.hot or (REPORTS / f"热点_{args.date}.json")
    md_path, n_t, n_l, n_news = build_md(args.date, base, hot_path)
    print(f"OK  {md_path.name}  ({md_path.stat().st_size} B)  标讯 {n_t} 条 / 线索 {n_l} 条 / 资讯 {n_news} 条")

    if not args.no_render:
        r = subprocess.run([sys.executable, str(RENDERER), str(md_path)],
                           capture_output=True, text=True, encoding="utf-8")
        print((r.stdout or "").strip())
        if r.returncode != 0:
            print("!! 渲染失败：", r.stderr[-800:])


if __name__ == "__main__":
    main()
