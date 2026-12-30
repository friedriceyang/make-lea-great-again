#!/usr/bin/env python3
"""七岗只读复验。01、04、05 独立取证，00 关联三岗联审和发布证据。"""
import argparse
import tempfile
import repair_evidence as repair
import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import audit_screen_up
import review_pipeline as prior
from review_pipeline import money, norm, require, unique


class Batch:
    def __init__(self, root, day):
        self.root = Path(root).resolve()
        self.sources = {}
        self.snap = self.read("data/snapshot.json")
        self.board = self.read("nightcity/data/snapshot.json")
        self.now = datetime.fromisoformat(self.snap["meta"]["generated_at"])
        self.day = self.now.strftime("%Y%m%d")
        self.iso = self.now.date().isoformat()
        require(day in (None, self.day) and self.board["gen"] == str(self.now), "日期或快照版本不一致")
        self.work = f"work/{self.day}"
        self.collect = self.read(f"data/inquiry_collect_{self.day}.json")
        self.ledger = self.read(f"data/public_bid_ledger_{self.day}.json")
        self.summary = self.read(f"{self.work}/00/scan_summary_{self.day}.json")
        require(self.summary["date"] == self.ledger["date"] == self.collect["meta"]["date"] == self.iso,
                "扫描、台账或采集日期异常")

    def read(self, rel, raw=False):
        data = (self.root/rel).read_bytes()
        self.sources[str(rel)] = hashlib.sha256(data).hexdigest()
        return data.decode("utf-8-sig") if raw else json.loads(data)

    def artifact(self, role, name):
        return self.read(f"{self.work}/{role}/{name}_{self.day}.json")


def parse_deadline(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2})?", text or ""):
        return None
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def archived_proof(item, page):
    """比对归档文本中的项目编号与时点。是否属于正确包组仍须实读。"""
    cut = parse_deadline(item["deadline"])
    text = re.sub(r"\s+", "", page).replace("：", ":")
    times = re.findall(r"(\d{4})[年/-](\d{1,2})[月/-](\d{1,2})日?(\d{1,2})[:点时](\d{2})(?!\d)", text)
    stamps = {tuple(map(int, x)) for x in times}
    number = norm(item.get("project_no"))
    return bool(number and number in norm(page) and cut and cut.timetuple()[:5] in stamps)


def classify(title):
    # 只用于分配原文复核顺序，永远不将标题命中计为核验成功。
    direct = re.findall("复印纸|硒鼓|打印机|打印耗材|办公用品|一体机|家具|电脑|计算机|显示屏|扫描仪|办公设备", title)
    adjacent = re.findall("档案室|信息化|装备|网络设备|安防", title)
    if direct:
        return "先查清单", direct
    if adjacent:
        return "核货物或服务边界", adjacent
    return "其余待筛", []


def sourcing(b):
    path = b.work + "/01"
    scans = [b.read(f"{path}/{s}_recent_hits_{b.day}.json") for s in ("central", "local")]
    recent = {x["url"] for scan in scans for x in scan["all_recent"]}
    hits = {x["url"] for scan in scans for x in scan["hits"]}
    candidates = unique(b.artifact("01", "candidates"), "url")
    new = unique(b.ledger["new_verified"], "source_url")
    c, notes = b.collect, []
    if not new.keys() <= candidates.keys() <= hits <= recent:
        notes.append("候选和搜索来源无法按链接逐层追溯")
    observed = dict(window_hits=len(recent), keyword_hits=len(hits), new_candidates=len(candidates),
                    new_verified=len(new))
    for key, count in observed.items():
        if b.summary["scan"].get(key) != count:
            notes.append(f"扫描汇总 {key} 与明细不符")
    pages = {}
    for p in sorted((b.root/path/"pages").glob("*.txt")):
        text = b.read(p.relative_to(b.root), raw=True)
        url = text.partition("\n")[0].strip()
        require(url and url not in pages, "归档原文重复或缺链接")
        pages[url] = (p.name, text)
    checks, queue = [], []
    indexed = unique(c["web_collected"]+c["web_expired"], "inq_id")
    for url, x in new.items():
        name, page = pages.get(url, (None, ""))
        row = indexed.get(x["inq_id"], {})
        aligned = all(x.get(k) == row.get(k) for k in
                      ("source_url", "project_no", "buyer", "deadline", "name", "budget"))
        ok = aligned and archived_proof(x, page)
        checks.append(dict(inq_id=x["inq_id"], page=name, fields_equal=aligned, verified=ok))
        if not ok:
            notes.append(x["inq_id"]+" 原文编号、时点或采集字段待复核")
    if set(c["new_verified_ids"]) != {x["inq_id"] for x in new.values()}:
        notes.append("新增集合不符")
    for url, x in candidates.items():
        if url in new:
            continue
        group, words = classify(x["title"])
        queue.append(dict(title=x["title"], url=url, group=group, signals=words, investable=False,
                          next_step="01 核原文、包组、截止、授权和配送范围，再交02"))
    queue.sort(key=lambda x: (not x["signals"], x["group"] != "先查清单", x["title"]))
    pool = prior.inspect_pool(c, b.now)
    # 对新标讯保留每项的证据位置，待核原文不得传递为已核。
    failed = {x["inq_id"] for x in checks if not x["verified"]}
    failed.update(set(c["new_verified_ids"])-{x["inq_id"] for x in checks})
    normalized = []
    for key, row in pool.items():
        reasons = []
        if key in failed:
            reasons.append("归档原文待核")
        if not row.get("source_url"):
            reasons.append("补原文")
        if re.search("废标|取消|终止|更正|延期", row["name"]):
            reasons.append("核版本")
        if not row["active"]:
            reasons.append("已关闭")
        if row["window"]["state"] not in ("区间内待核", "今日截止待核"):
            reasons.append(row["window"]["state"])
        normalized.append(dict(inq_id=key, deadline=row["deadline"], source_url=row.get("source_url"),
                               project_no=row.get("project_no"), window=row["window"], investable=False,
                               minutes_left=int((row["cut"]-b.now).total_seconds()//60),
                               review=reasons, next_role="01" if reasons else "02"))
    live = [x for x in pool.values() if x["active"]]
    attention = []
    for x in live:
        if not x.get("source_url") or re.search("废标|取消|终止|更正|延期", x["name"]):
            attention.append(x["inq_id"])
    stale = [x["inq_id"] for x in live if x.get("days_left") is not None and
             x["days_left"] != (x["cut"].date()-b.now.date()).days]
    archived = [x for x in c["web_expired"] if parse_deadline(x.get("deadline"))
                and parse_deadline(x["deadline"]) > b.now]
    frontier, innov = b.board["frontier"], b.board["innov"]
    return dict(counts=observed, handoff=normalized, evidence=checks, checked=sum(x["verified"] for x in checks),
                candidates=queue, groups=dict(Counter(x["group"] for x in queue)),
                displayed=len(c["existing_filtered"])+len(c["web_collected"]), active=len(live),
                due48=sum(x["cut"] <= b.now+timedelta(hours=48) for x in live),
                leads=len(c["web_leads"]), source_review=attention, legacy_days_differ=stale,
                missing_days=sum(x.get("days_left") is None for x in live),
                early_closed=[x["inq_id"] for x in archived],
                news=len(frontier), news_today=sum(x["time"][:10] == b.iso for x in frontier),
                unique_news=len({x["url"] for x in frontier}), innovation_at=innov["fetched_at"],
                innovation_today=innov["fetched_at"][:10] == b.iso,
                scope_exclusions=[x["item"] for x in b.ledger.get("blocked", [])], issues=notes)


def previous_weekday(day):
    d = day - timedelta(days=1)
    while d.weekday() > 4:
        d -= timedelta(days=1)
    return d


def channels(doc):
    # 老文件用 v37_dec_by_source 命名，月份由订单截止日确认，拒绝猜测其他期间。
    keys = [k for k in doc if k.startswith("v37_") and k.endswith("_by_source")]
    require(len(keys) == 1, "渠道分项不唯一")
    rows = unique(doc[keys[0]], "source")
    require(rows, "缺订单渠道")
    return rows


def check_amounts(rows, total):
    require(sum(x["n"] for x in rows.values()) == total["cnt"], "渠道笔数不平")
    require(sum(money(x["amt"]) for x in rows.values()) == money(total["amt"]), "渠道金额不平")


def sample_orders(rows, end):
    group = {}
    for row in rows:
        code = row.get("order_code")
        require(code and row.get("source"), "缺平台或单号")
        key = (row["source"], code)
        group.setdefault(key, []).append(row)
    out = []
    for (source, code), parts in group.items():
        x = parts[0]
        facts = {(money(p["amount"]), p["status"], p["order_date"]) for p in parts}
        require(date.fromisoformat(x["order_date"]) <= end, "样本晚于订单截止")
        if len(facts) != 1:
            state = "隔离同单异额或状态冲突"
        elif x["status"] == "进行中":
            state = "补约定交期、出库、物流与签收凭证"
        elif x["status"] in ("已完成", "已签收"):
            state = "独立核客户验收与售后"
        elif x["status"] in ("已取消", "取消"):
            state = "核退款或红冲凭证"
        else:
            state = "核平台状态映射"
        out.append(dict(source=source, order_code=code, observed_rows=len(parts), action=state,
                        amount=format(money(x["amount"]), ".2f") if len(facts) == 1 else None,
                        late=None, accepted=None, commitment=False))
    return sorted(out, key=lambda x: (x["amount"] is not None, -money(x["amount"] or 0)))


def delivery(b, finance, end):
    doc = b.artifact("04", "order_recheck")
    issues = []
    if doc["date"] != b.iso:
        issues.append("04 正文日期与业务日不一致")
    require(doc["checks"]["v37_max_order_date"] == end, "04 与快照订单截止日不同")
    require(doc["generated_at"][:10] == b.iso, "04 文件生成日不符")
    rows = channels(doc)
    check_amounts(rows, finance)
    totals = [x for x in doc["rows"] if "intransit_cnt" in x]
    require(len(totals) == 1 and totals[0]["order_cnt"] == finance["cnt"], "04 合计笔数不符")
    for k in ("amt", "finished_cnt", "finished_amt", "intransit_cnt", "intransit_amt",
              "canceled_cnt", "canceled_amt"):
        require(money(totals[0][k]) == money(finance[k]), "04 状态或合计不平 "+k)
    for label, x in rows.items():
        matched = [y for y in doc["rows"] if label in y["scope"]]
        require(len(matched) == 1 and matched[0]["order_cnt"] == x["n"] and
                money(matched[0]["amt"]) == money(x["amt"]), "渠道与月度分项不平")
    cutoff = date.fromisoformat(end)
    target = previous_weekday(b.now.date())
    delta, baseline = [], None
    prev = (b.now.date()-timedelta(days=1)).strftime("%Y%m%d")
    rel = f"work/{prev}/04/order_recheck_{prev}.json"
    if (b.root/rel).exists():
        old = b.read(rel)
        old_end = old.get("checks", {}).get("v37_max_order_date")
        if old_end and old_end[:7] == end[:7] and old_end <= end and old.get("date","").replace("-", "") == prev:
            before = channels(old)
            if before.keys() == rows.keys():
                baseline = dict(batch=prev, cutoff=old_end)
                for key, x in rows.items():
                    delta.append(dict(channel=key, count=x["n"]-before[key]["n"],
                                      amount=f"{money(x['amt'])-money(before[key]['amt']):.2f}"))
    sample = sample_orders(doc["v37_latest_orders"], cutoff)
    if any(x["amount"] is None for x in sample):
        issues.append("04 样本存在同单冲突，禁止用于金额统计")
    sku = []
    for x in b.snap["sku_checks"]:
        fields = ["stock", "qualification", "fulfill", "admission", "supply_source"]
        gaps = [k for k in fields if not x.get(k) or re.search("待核|未知|缺失|未核|过期", x[k])]
        sku.append(dict(check_id=x["check_id"], gaps=gaps, can_promise=False))
    if not sample or not sku:
        issues.append("04 缺少订单样本或商品核查记录")
    if baseline is None:
        issues.append("04 无可比的相邻日同月批次")
    return dict(order_as_of=end, target=target.isoformat(), stale=cutoff < target,
                pulled=doc["checks"].get("g3_pull_today"), channels=rows, baseline=baseline, delta=delta,
                totals=finance, sample=sample, sku=sku, unverified=sum(bool(x["gaps"]) for x in sku),
                issues=issues, scope="汇总与有限样本，缺全量订单头、交期、库存和验收证据")


def identity_conflicts(source, database):
    """链接只是查重入口。包号和版本未经核实一律隔离。"""
    by_url = unique(list(source.values()), "source_url")
    findings = []
    for key in sorted(database.keys()-source.keys()):
        x = database[key]
        urls = re.findall(r"https?://[^｜；\s]+", x.get("remark") or "")
        matches = [by_url[u] for u in urls if u in by_url]
        same = [r for r in matches if all(norm(r[k]) == norm(x[k]) for k in ("name","buyer","deadline"))]
        findings.append(dict(extra=key, reference=same[0]["inq_id"] if len(same)==1 else None,
                             reason="同链接同题同买方同截止" if len(same)==1 else "未能唯一归并",
                             action="01核包组及版本，05查引用后登记别名，保留原件"))
    return findings


def validate_flow(f, c):
    before, after = f["before"], f["after"]
    actions = unique(f["items"], "inq_id")
    source = unique(c["web_collected"]+c["web_expired"], "inq_id")
    require(source.keys() == actions.keys(), "回填与源编号集合不同")
    inserted = {k for k,v in actions.items() if v["action"] == "insert"}
    updated = {k for k,v in actions.items() if v["action"] == "update"}
    require(inserted | updated == source.keys(), "未知回填动作")
    require(len(inserted) == f["inserted_count"] and len(updated) == f["updated_count"], "回填计数不平")
    require(inserted == set(c["new_verified_ids"]) | set(c.get("new_expired_ids", [])), "插入集合不符")
    for field in ("v37_total", "web_total"):
        require(before[field]+len(inserted) == after[field], field+" 增量不平")
    closed = set(c["rolling_expired_ids"])
    require(len(closed) == len(c["rolling_expired_ids"]) == f["rolling_expired_confirmed"]
            and closed <= updated and all(source[k]["expired"] for k in closed), "滚动关闭集合异常")
    return source, actions


def ledger_check(b):
    f = b.artifact("05", "backfill_summary")
    c, db = b.collect, unique(b.snap["v37_inquiry"], "inq_id")
    src, actions = validate_flow(f, c)
    issues, fields, missing_budget = [], [], []
    if f["date"] != b.iso:
        issues.append("05 正文日期与业务日不一致")
    require(f["generated_at"][:10] == b.iso and f["source"].endswith(f"inquiry_collect_{b.day}.json"),
            "回填批次指向错误")
    web = {k:x for k,x in db.items() if x["src"] == "web核验"}
    counts = dict(v37_total=len(db), web_total=len(web),
                  web_in_progress=sum(x["status"]=="进行中" for x in web.values()),
                  expired_total=sum(x["status"]=="已过期" for x in web.values()))
    require(all(f["after"][k] == v for k,v in counts.items()), "05 回填后计数与快照不同")
    require(src.keys() <= web.keys(), "回填后缺采集编号")
    for key, x in src.items():
        row = web[key]
        expected = "已过期" if x["expired"] else "进行中"
        for field in ("buyer", "name", "deadline", "status"):
            val = expected if field == "status" else x[field]
            if row[field] != val or actions[key][field] != val:
                fields.append([key, field])
        if x["source_url"] not in (row.get("remark") or ""):
            fields.append([key, "原文链接"])
        if x.get("budget") is None and row.get("budget") == 0:
            missing_budget.append(key)
        elif row.get("budget") != x.get("budget"):
            fields.append([key, "budget"])
    if fields:
        issues.append("05 逐字段比对存在差异")
    prev = (b.now.date()-timedelta(days=1)).strftime("%Y%m%d")
    rel = f"data/inquiry_collect_{prev}.json"
    if (b.root/rel).is_file():
        old = b.read(rel)
        if old["meta"]["date"].replace("-","") != prev:
            issues.append("昨日采集正文日期异常，结转待查")
        prev_live = {x["inq_id"] for x in old["web_collected"]}
        moves = prev_live & {x["inq_id"] for x in c["web_expired"]}
        if moves != set(c["rolling_expired_ids"]):
            issues.append("05 滚动关闭与昨日在期集合不符")
        old_keys = prev_live | {x["inq_id"] for x in old["web_expired"]}
        if old_keys != {k for k,v in actions.items() if v["action"]=="update"}:
            issues.append("05 昨日集合与更新集合有差异")
    else:
        issues.append("缺昨日版本，无法核结转")
    published = Counter((x["n"], x["b"], x["dl_raw"], x["expired"]) for x in b.board["feed"])
    expected = Counter((x["name"],x["buyer"],x["deadline"],x["expired"])
                       for x in c["existing_filtered"]+c["web_collected"])
    if expected != published:
        issues.append("底稿与看板按题名、买方、截止和过期状态对账失败")
    audit = [x for x in b.snap["audit_log"] if x["record_id"] == f["audit_log"]["record_id"]
             and x["change_type"]=="BACKFILL" and x["changed_at"]==f["audit_log"]["changed_at"]]
    if len(audit) != 1:
        issues.append("05 批次审计凭据不唯一或不可见")
    aliases = identity_conflicts(src, web)
    overdue, unknown = {}, []
    visible = {x["inq_id"] for x in c["existing_filtered"]}
    for key, row in db.items():
        cut = parse_deadline(row["deadline"])
        if cut is None:
            unknown.append(key)
        elif row["status"]=="进行中" and cut <= b.now:
            overdue.setdefault(row["src"], []).append(key)
    # 仅生成按当日采集集合投影的对照视图，源外项继续留在异常清单。
    view = [dict(inq_id=k, budget=x.get("budget") or None,
                 state="时间待核" if parse_deadline(x["deadline"]) is None else
                       "关闭" if x["expired"] or parse_deadline(x["deadline"]) <= b.now else "响应在期")
            for k,x in src.items()]
    return dict(review_view=view, after=counts, inserted=f["inserted_count"], updated=f["updated_count"],
                closed=len(c["rolling_expired_ids"]), inspected=len(src), aliases=aliases,
                field_differences=fields, unknown_to_zero=missing_budget,
                overdue_by_source=overdue, unparsed=unknown,
                filtered_overdue=len(visible & set(overdue.get("crcc", []))),
                replay_keys_present=len(src.keys() & web.keys()), feed_equal=published==expected,
                backup_claim=bool(f.get("backup_bytes") and re.fullmatch("[0-9a-fA-F]{64}",f.get("backup_sha256",""))),
                backup_verified=False, audit_visible=len(audit)==1, issues=issues)


def milestone(role, now, card_time):
    if role=="00":
        return "逐岗验收"
    if role=="04":
        return "16:00 后复查，尚未到点" if now.hour<16 else "核当批订单和履约证据"
    hh, mm = {"01":(8,30),"02":(10,0),"03":(11,0),"05":(17,0),"06":(9,0)}[role]
    limit = now.replace(hour=hh,minute=mm,second=0,microsecond=0)+timedelta(days=int(role=="06"))
    if card_time is None:
        return "待交付" if now < limit else "已到点，查交付凭据"
    return "卡片晚于节点，核实际交付时间" if card_time>limit else "节点内有卡"


def control(b, result):
    screen = audit_screen_up.screen_checks(b.root, b.now.date())
    for rel in ("index.html","nightcity/dist/index.html"):
        page = audit_screen_up.page_data(b.root/rel)
        if page.get("innov") != b.board["innov"]:
            screen["01"].append(rel+" 创新项目内容与快照不符")
            result["01"]["innovation_accepted"] = False
        if page.get("feed") != b.board["feed"]:
            screen["05"].append(rel+" 标讯列表与快照不同")
    cards = {}
    for role, items in b.board["task_board"].items():
        code = role[:2]
        rows = [x for x in items["items"] if x["at"][:10]==b.iso]
        ids = {x["id"] for x in rows}
        raw = {x["task_id"] for x in b.snap["tasks"] if x["role"][:2]==code and x["updated_at"][:10]==b.iso}
        trace = [x for x in b.snap["audit_log"] if x["role"] and x["role"][:2]==code
                 and x["changed_at"][:10]==b.iso and x["change_type"]=="PUBLISH"]
        first = min((datetime.fromisoformat(x["at"]) for x in rows), default=None)
        cards[code] = dict(ids=sorted(ids), display=bool(ids) and not screen.get(code),
                           mapped=bool(ids) and ids==raw and len(ids)==len(rows),
                           publish_events=len(trace), node=milestone(code,b.now,first))
    require(set(cards) == {f"{i:02}" for i in range(7)}, "七岗任务板结构不全")
    flags = []
    def flag(code, owner, reason, close):
        flags.append(dict(code=code, owner=owner, reason=reason, close=close))
    if any(screen.values()) or any(not x["mapped"] or not x["publish_events"] for x in cards.values()):
        flag("SCREEN","00/05","发布卡、审计或页面对账异常","核原任务号和发布记录，重建后双页通过")
    late = [k for k,x in cards.items() if "晚于节点" in x["node"]]
    if late==["01"] and result["01"].get("timing_evidence"):
        cards["01"]["evidence"] = result["01"]["timing_evidence"]
    elif late:
        flag("TIME","00","卡片时间晚于交付节点","核原始交付时间，不能只按发布时间判迟交")
    s,d,l = result["01"],result["04"],result["05"]
    if a_exit := b.summary.get("frontier",{}).get("audit_exit"):
        flag("PREVIOUS","00",f"历史验收返回 {a_exit}","核原报错及后续修复凭据，文件通过不能冲销原告警")
    if s["source_review"] or s["early_closed"]:
        flag("SOURCE","01","源链接缺失、状态变化或领标提前结束","逐项查原文与变更，不自动重开")
    if s["legacy_days_differ"] or s["missing_days"]:
        flag("CLOCK","01/05","剩余天数字段与自然日差不一致或为空","只按响应截止时分计算临期，更新衍生字段口径")
    if not s["innovation_today"]:
        flag("NEWS","01","创新项目取数跨日","按实际采集日期标注，补采后再计今日")
    elif not s.get("innovation_accepted",True):
        flag("NEWS","01","创新项目条数、双语或双页不一致","补齐20项双语并重建双页")
    if s["groups"].get("先查清单"):
        flag("RECALL","01/02","存在标题命中但未核原文的候选","查项目清单和资格后再交接")
    if s["news_today"] == 0 or s["unique_news"] != s["news"]:
        flag("FRONTIER","01","资讯当日缺数或链接重复","回查来源与时间，按链接复核")
    if d["stale"] or d["pulled"] is not True:
        flag("ORDERS","04","订单覆盖或当日取数待核","16:00 后按渠道核批次、覆盖与订单头，交05复验")
    if d["unverified"]:
        flag("SKU","04/03","商品证据不全","按SKU和交付地补库存、授权有效期与履约节点")
    if not l["backup_claim"]:
        flag("BACKUP","05","备份登记缺项","核备份文件、摘要和可恢复性")
    if l["aliases"] or l["unknown_to_zero"] or l["overdue_by_source"] or l["unparsed"]:
        flag("LEDGER","05/01","历史别名、时点或金额字段待核","核原件、引用和日期，区分预算未披露与零值")
    for role in ("01","04","05","06"):
        for issue in result[role]["issues"]:
            owner = issue[:2] if re.match(r"^0[0-6] ", issue) else role
            flag("EVIDENCE",owner,issue,"核源、按同一批次重跑，保留历史版本")
    if result["02"]["active"] != s["active"] or result["06"]["due48"] != s["due48"]:
        flag("POOL","01/06","跨岗在期数或临期数不符","统一截止时点和去重集合")
    for n, item in enumerate(flags, 1):
        item.update(ticket=f"{b.day}-{item['code']}-{n:02d}", reviewer="00",
                    check_at="当日16:00后" if item["code"]=="ORDERS" else "下一次发布前")
    return dict(cards=cards, screen=screen, displayed=sum(x["display"] for x in cards.values()),
                open_items=flags, decision="待复核" if flags else "只读规则通过，生产验收另核",
                historical_audit=b.summary.get("frontier",{}).get("audit_exit"),
                db_verified=False, external_actions=0)


def verify_batch(root=prior.ROOT, day=None, changes=None):
    b = Batch(root, day)
    research, strategy, review = prior.run(b.root, b.day)
    for rel, digest in review["sources"].items():
        require(b.sources.get(rel, digest) == digest, "跨岗读取时文件已变化")
        b.sources[rel] = digest
    result = {"02":research, "03":strategy, "06":review, "01":sourcing(b),
              "04":delivery(b, review["financial"], review["order_as_of"]), "05":ledger_check(b)}
    for rel in ("index.html","nightcity/dist/index.html","nightcity/data/frontier.json"):
        b.read(rel, raw=True)
    if changes is not None:
        repair.enrich(result, changes, b)
    result["00"] = control(b, result)
    routes = {x["inq_id"]:x for x in result["01"]["handoff"]}
    for card in strategy["action_cards"]:
        route = routes[card["inq_id"]]
        if route["next_role"]=="01" and card["decision"] not in ("暂停","版本待核","窗口待核"):
            card.update(decision="退回01", next_role="01", action="、".join(route["review"]))
    strategy["counts"] = dict(Counter(x["decision"] for x in strategy["action_cards"]))
    for rel, digest in b.sources.items():
        require(hashlib.sha256((b.root/rel).read_bytes()).hexdigest() == digest, "输入发生变化，请重跑")
    token = hashlib.sha256(json.dumps(b.sources, sort_keys=True).encode()).hexdigest()[:12]
    for role, data in result.items():
        data.update(role=role, task_id=review["task_id"], batch_id=f"OPS-{b.day}-{token}",
                    data_cutoff=str(b.now), read_only=True)
    result["00"]["sources"] = b.sources
    return result


def run(root=prior.ROOT, day=None, preview=None):
    baseline = verify_batch(root,day)
    with tempfile.TemporaryDirectory(prefix="ops-replay-") as path:
        dest = Path(path)
        changes = repair.prepare(Path(root).resolve(),dest,baseline,prior.inspect_pool)
        revised = verify_batch(dest,day,changes)
        if preview is not None:
            output = Path(preview).resolve()
            require(not output.is_relative_to(prior.REPO) and not output.is_relative_to(Path(root).resolve()),
                    "预览目录应在仓库之外")
            output.mkdir(parents=True,exist_ok=False,mode=0o700)
            for name,rel in (("home.html","index.html"),("night.html","nightcity/dist/index.html")):
                (output/name).write_bytes((dest/rel).read_bytes())
    return repair.finalize(baseline,revised,changes)


def report(result):
    a, s, d, l = (result[k] for k in ("00","01","04","05"))
    f, c = d["totals"], s["counts"]
    lines = [
        "# 七岗联审 · 四岗专项复验", "",
        f"快照 {a['data_cutoff']}（北京时间）　订单截至 {d['order_as_of']}　批次 {a['batch_id']}", "",
        "## 00 总控", "",
        f"文件层有 {a['displayed']}/7 岗卡片上屏，业务结论为 **{a['decision']}**。"
        f"历史晨扫记录的验收退出码为 {a['historical_audit']}。本次只读检查不替代线上验收。",
        "", "| 岗位 | 页面有卡 | 卡号对账 | 发布事件数 | 交付节点 |",
        "|---|---|---|---|---|"]
    yn = lambda ok: "是" if ok else "待核"
    for k,x in sorted(a["cards"].items()):
        lines.append(f"| {k} | {yn(x['display'])} | {yn(x['mapped'])} | {x['publish_events']} | {x['node']} |")
    lines += ["", "## 01 获客", "",
              f"近窗 {c['window_hits']} 条，关键词命中 {c['keyword_hits']} 条，候选 {c['new_candidates']} 条。"
              f"归档原文中项目编号与时点核对通过 {s['checked']}/{c['new_verified']} 条。"
              f"事后补查 {len(s.get('supplement',[]))} 条。剩余候选共 {len(s['candidates'])} 条，按标题分为{prior.labels(s['groups'])}，均不计新增。",
              "", f"展示池 {s['displayed']} 条，响应在期 {s['active']} 条，48 小时内截止 {s['due48']} 条。"
              f"独立线索池 {s['leads']} 条。获取期已过的在期标讯 {result['06']['windows'].get('已过',0)} 条，先查回执或延期。"
              f"历史剩余天数与自然日差不一致 {len(s['legacy_days_differ'])} 条、缺值 {s['missing_days']} 条，按原始时分复算。",
              "", f"资讯 {s['news']} 条，其中当日 {s['news_today']} 条。创新项目抓取于 {s['innovation_at']}。"
              f"覆盖限制包括{'、'.join(s['scope_exclusions'])}。", "", "### 下一轮补查", ""]
    if not any(x["signals"] for x in s["candidates"]):
        lines.append("本轮优先候选已逐条核原文，见整改复验。剩余未命中标题仍待筛。")
    for row in s["candidates"]:
        if row["signals"]:
            title = row["title"].replace("[","［").replace("]","］")
            if re.fullmatch(r"https?://(?:www\.)?ccgp\.gov\.cn/[a-zA-Z0-9_./-]+",row["url"]):
                title = f"[{title}]({row['url']})"
            lines.append(f"- {row['group']} · {title}（标题命中{'、'.join(row['signals'])}）")
    lines += ["", "## 04 交付", "",
              f"订单覆盖检查基准日为 {d['target']}（周一至周五，未调整节假日）。"
              f"本批当月共 {f['cnt']} 单，订单额 {money(f['amt']):,.2f} 元，含取消。"
              f"进行中 {f['intransit_cnt']} 单、{money(f['intransit_amt']):,.2f} 元。"
              f"检查范围为月汇总、{len(d['sample'])} 个最近订单样本及 {len(d['sku'])} 条商品核查记录。", ""]
    for name,x in d["channels"].items():
        lines.append(f"- {name}　{x['n']} 单，{money(x['amt']):,.2f} 元。")
    if d["baseline"]:
        lines += ["", f"对照 {d['baseline']['batch']} 批次（订单截至 {d['baseline']['cutoff']}），"
                  "仅列净变化，未确认发生日及新单性质。", ""]
        for x in d["delta"]:
            lines.append(f"- {x['channel']}　{x['count']:+d} 单，{money(x['amount']):+,.2f} 元。")
    lines += ["", f"商品证据有缺口 {d['unverified']} 条。逐单核承诺交期、出库、物流、签收和验收，缺交期不判迟交。"
              "核 SKU、地区、库存时点和授权后再交策略岗。未执行外联或供货承诺。",
              "", "## 05 数据", "",
              f"逐项对照 {l['inspected']} 条回填记录，插入 {l['inserted']} 条，更新 {l['updated']} 条，"
              f"滚动关闭 {l['closed']} 条包含在更新内。公告字段差异 {len(l['field_differences'])} 项，"
              f"预算缺失变为零值 {len(l['unknown_to_zero'])} 项单列。"
              f"台账快照有 {l['after']['web_total']} 条联网记录，源外编号 {len(l['aliases'])} 条。", ""]
    for x in l["aliases"]:
        lines.append(f"- {x['extra']} 对照 {x['reference'] or '待找原件'}，{x['reason']}。{x['action']}。")
    lines += ["", "按源编号重新生成对照视图，"+prior.labels(dict(Counter(x["state"] for x in l["review_view"])))+"。"
              "状态仍为进行中且已过截止的记录按来源统计，"
              +prior.labels({k:len(v) for k,v in l["overdue_by_source"].items()})
              +f"。其中 {l['filtered_overdue']} 条旧询价进入展示池，按截止时间单列。"
              f"另有 {len(l['unparsed'])} 条时间待核。未核验备份实体，未写库。",
              "", "## 00 待办与验收条件", "", "| 责任岗 | 复核事项 | 关闭条件 | 复查时间 |", "|---|---|---|---|"]
    for x in a["open_items"]:
        lines.append(f"| {x['owner']} | {x['reason']} | {x['close']} | {x['check_at']} |")
    lines += ["", "证据来自仓库归档公告、采集底稿、订单只读复核、回填摘要、两份快照与两份页面。"
              "没有重新采集外部网站、拉取实时订单或运行生产任务。"]
    return "\n".join(lines)+"\n"


def save(result, dest, root):
    out = Path(dest).resolve()
    require(not out.is_relative_to(prior.REPO) and not out.is_relative_to(Path(root).resolve()),
            "输出需在仓库和数据目录之外")
    files = {f"{k}.json":json.dumps(v, ensure_ascii=False, indent=2)+"\n" for k,v in result.items()}
    files["七岗联审.md"] = report(result)
    files["整改复验.md"] = repair.summary(result)
    files["三岗复盘.md"] = prior.report(result["02"],result["03"],result["06"])
    files["准入包.md"] = prior.admission(result["03"])
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name,text in files.items():
        (out/name).write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=prior.ROOT)
    parser.add_argument("--date", help="校验仓库快照日期 YYYYMMDD")
    parser.add_argument("--out", type=Path, required=True, help="仓库外的新目录")
    parser.add_argument("--preview", type=Path, help="私有双页预览输出目录，不得上传")
    parser.add_argument("--strict", action="store_true", help="发现待办时保留产物并返回 3")
    args = parser.parse_args()
    try:
        result = run(args.root, args.date,args.preview)
        save(result, args.out, args.root)
    except (ValueError, OSError, TypeError, KeyError, StopIteration, ArithmeticError) as exc:
        parser.error(f"未通过，检查输入与目录 {exc}")
    a = result["00"]
    print(a["batch_id"], a["decision"], "上屏", a["displayed"], "待办", len(a["open_items"]))
    return 3 if args.strict and a["open_items"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
