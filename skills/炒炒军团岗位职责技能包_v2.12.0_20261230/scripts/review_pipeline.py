#!/usr/bin/env python3
"""02 → 03 → 06 只读联审。仅使用本地公开口径快照，无网络、无写库。"""
import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[3]
ROOT = REPO / "03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台"
DAY = r"\d{4}-\d{2}-\d{2}"
TITLE = {"02": "画像核查", "03": "准入草稿", "06": "经营复算"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(rows, field):
    out = {}
    for row in rows:
        key = row[field]
        require(key and key not in out, f"{field} 空值或重复，须先核对主体/包组")
        out[key] = row
    return out


def norm(text):
    return "".join(unicodedata.normalize("NFKC", text or "").split()).casefold()


def city(text):
    return norm(text).split("·")[0].removesuffix("市")


def known(text):
    return norm(text) not in ("", "未知", "待核", "不详", "-", "全国")


def window(row, now):
    """只提取获取文件条款。无时分的当天不推定为全天开放。"""
    text = row.get("acquisition") or ""
    origin = "acquisition"
    if not text:
        match = re.search(r"获取(?:招标|采购|征集|磋商|谈判)?文件[^；;。\n]*", row.get("remark") or "")
        text, origin = (match.group() if match else ""), "remark"
    result = dict(field=origin, state="待核", start=None, end=None)
    if "在线报价" in text or "网上报价" in text:
        return dict(result, state="仅报价时段")
    stamp = DAY + r"(?:\s+\d{1,2}:\d{2}(?::\d{2})?)?"
    # 同一日期范围的末端可以省略同年年份，跨年不猜。
    short = re.search(r"(\d{4})-(\d{2}-\d{2})\s*至\s*(\d{2}-\d{2})(?![-\d])", text)
    if short and short[3] >= short[2]:
        text = text[:short.start(3)] + short[1] + "-" + text[short.start(3):]
    match = re.search(r"(?:至|到|截止(?:于)?|~|—)\s*(" + stamp + ")", text)
    if not match:
        return result
    start = re.search(stamp, text[:match.start()])
    try:
        end = datetime.fromisoformat(match[1])
        first = datetime.fromisoformat(start[0]) if start else None
    except ValueError:
        return result
    if first and first.date() > end.date():
        return result
    if end.date() < now.date() or (":" in match[1] and end <= now):
        state = "已过"
    elif first and first > now:
        state = "未开始"
    elif end.date() == now.date():
        state = "今日截止待核"
    elif first or "即日起" in text or "自公告" in text:
        state = "区间内待核"
    else:
        state = "待核"
    return dict(result, start=start[0] if start else None, end=match[1], state=state)


def inspect_pool(collect, now):
    rows = collect["existing_valid"] + collect["web_collected"]
    index = unique(rows, "inq_id")
    urls = [r["source_url"].strip() for r in rows if r.get("source_url")]
    require(len(set(urls)) == len(urls), "公告链接重复，交 01 分清包组后再跑")
    require(set(collect["new_verified_ids"]) <= index.keys(), "新增编号未在采集明细中")
    for row in rows:
        require(isinstance(row["expired"], bool), "在期状态不明确")
        require(re.fullmatch(DAY + r" \d\d:\d\d(:\d\d)?", row["deadline"]), "截止时分缺失")
        row["cut"] = datetime.fromisoformat(row["deadline"])
        row["active"] = not row["expired"] and row["cut"] > now
        row["window"] = window(row, now)
    return index


def research(roster, match, pool, profiles, monthly, previous):
    people = unique(roster, "name")
    unique([p for p in roster if p["cust_id"]], "cust_id")
    require(match.keys() <= people.keys(), "底稿存在未收录主体，先核版本")
    by_name = unique(profiles, "name")
    live = [r for r in pool.values() if r["active"]]
    new, customers, cases, expired = [], [], [], []
    for name, p in people.items():
        base, history = match.get(name), by_name.get(name)
        for src in (base, history):
            if src is not None:
                require(src["cust_id"] == p["cust_id"], "同名不同客户编号，停止合并")
        internal = norm(name).endswith("rdc")
        old_items = base["items"] if base is not None else []
        items = unique(old_items, "inq_id")
        copy_rows = history["copy_rows"] if history else None
        evidence = dict(customer=name, cust_id=p["cust_id"], province=p["province"],
                        city=p["city"], label=p.get("top_l2"), roster_orders=p["orders"],
                        history_orders=p["v37"]["orders"], history_categories=p["v37"]["cats"],
                        history_end=p["v37"]["last_date"], copy_rows=copy_rows,
                        sku_asof=history and history["updated_at"],
                        current_name_rows=monthly.get(name, {}).get("cnt"),
                        internal=internal, investable=False)
        candidates = []
        for key, item in items.items():
            require(key in pool, "原匹配缺公告，交 01 补源")
            row = pool[key]
            if not row["active"]:
                expired.append(dict(inq_id=key, customer=name, next_role="06"))
                continue
            candidates.append(key)
        for r in live:
            key = r["inq_id"]
            same = known(name) and norm(name) == norm(r["buyer"])
            local = (known(p["province"]) and known(p["city"]) and
                     p["province"] == r.get("province") and city(p["city"]) == city(r.get("city")))
            paper = "复印纸" in r["name"]
            signal = paper and local and bool(copy_rows and copy_rows > 0)
            if internal or key in items or not (same or signal):
                continue
            new.append(dict(**evidence, inq_id=key, source_url=r.get("source_url"),
                            reason="采购人同名，核主体编号" if same else "同省同城且画像有复印纸明细",
                            counter="未证实供货关系、供应商角色和本项目资格",
                            level="回查", next_role="02"))
            candidates.append(key)
        if internal and candidates:
            raise ValueError("内部 RDC 不能作为外部客户挂卡")
        for key in candidates:
            r, item = pool[key], items.get(key)
            same = norm(name) == norm(r["buyer"]) and known(name)
            flags = []
            if item:
                if (norm(item["buyer"]) != norm(r["buyer"]) or norm(item["title"]) != norm(r["name"])
                        or item["deadline"] != r["deadline"]
                        or item.get("source_url") not in (None, "", r.get("source_url"))):
                    flags.append("版本冲突")
                if item.get("investable") is not False:
                    flags.append("原可投标识缺失或需复审")
                if not item.get("source_url"):
                    flags.append("按公告编号回查链接")
            if not same:
                flags.append("采购人与底册户名不同，供应或终端关系未证实")
            else:
                flags.append("同名需核采购主体编号")
            if "复印纸" in r["name"] and not copy_rows:
                flags.append("未见复印纸明细，办公标签不足")
            if "耗材" in r["name"]:
                flags.append("须核耗材型号，不能用3C大类替代")
                if copy_rows:
                    flags.append("存在复印纸行，先拆分纸品和设备耗材")
            cases.append(dict(**evidence, inq_id=key, level=item["level"] if item else "回查",
                              prior_pair=None if previous is None else (name, key) in previous,
                              flags=flags, buyer_name_equal=same))
        group = "待核" if candidates else ("无匹配证据" if base is not None else "未检索")
        customers.append(dict(**evidence, group=group, inquiry_ids=candidates,
                              draft_seen=base is not None))
    groups = Counter(x["group"] for x in customers)
    counts = {g: groups[g] for g in ("已匹配", "待核", "无匹配证据", "未检索")}
    require(sum(counts.values()) == len(roster), "客户分组未闭合")
    return dict(customers=customers, counts=counts, comparisons=len(roster)*len(live),
                recall=new, cases=cases, expired=expired, active=len(live),
                source_pairs=sum(len(x["items"]) for x in match.values()),
                by_status=dict(Counter(p["roster_status"] for p in roster)))


def requirements(r):
    text = " ".join(r.get(k) or "" for k in ("qualification", "packages", "remark"))
    proof = ["采购主体、终端与底册客户的关系依据", "当前公告版本、包号、报名或获取凭证"]
    for token, check in [
        ("专门面向小微企业", "核小微声明、制造商及适用行业"),
        ("唯一授权", "逐包核生产厂家身份或唯一授权链、有效期和地域"),
        ("注册供应商", "核公告指定商城的供应商注册状态"),
        ("CA", "核指定平台 CA、账户主体和报名回执"),
        ("不接受联合体", "核独立响应主体"),
        ("10日内到货", "核签约后10日内到货所需库存、交付地与物流时效"),
    ]:
        if token in text and "非"+token not in text and "不"+token not in text:
            proof.append(check)
    if "耗材" in r["name"]:
        proof.append("按耗材清单核品牌、机型、原装或兼容要求及授权适用性")
    if "复印纸" in r["name"]:
        proof.append("按包核纸张规格、克重、品牌和区域配送证据")
    return proof


def screen(r, linked):
    terms = r.get("qualification") or ""
    if not terms:
        clauses = re.split(r"[；。]", r.get("remark") or "")
        terms = "；".join(t.strip() for t in clauses if re.search(
            "面向|特定资格|联合体|唯一授权|生产厂家|信用记录|注册供应商", t)
            and not re.search("联系|电话|邮箱|代理|\\d{7,}", t))
    terms = re.split(r"联系人|联系电话|电子邮箱", terms)[0]
    if re.search(r"@|\d{7,}|\d{3,4}-\d{6,}", terms):
        terms = ""
    state = r["window"]["state"]
    suggestion = {"已过": "暂停并查回执或延期", "未开始": "核开始时间",
                  "今日截止待核": "优先查截止时分", "区间内待核": "核平台报名和包组资格",
                  "仅报价时段": "核获取文件条款及平台准入"}.get(state, "回原文查时间与资格")
    url = r.get("source_url") or None
    return dict(inq_id=r["inq_id"], title=r["name"], buyer=r["buyer"],
                budget=r.get("budget") or None, deadline=r["deadline"], window=r["window"],
                source_url=url, basis="inquiry_collect/"+r["inq_id"], linked_cards=linked,
                qualification_excerpt=terms or "待核", proof_required=requirements(r),
                suggestion=suggestion if url else "01补原文链接后复核", investable=False)


def strategy(cases, pool, now):
    counts = Counter(x["inq_id"] for x in cases)
    cards = []
    for case in cases:
        key = case["inq_id"]
        r = pool[key]
        w = r["window"]
        url = r.get("source_url") or ""
        link = urlsplit(url)
        proof = requirements(r)
        owner, action = "02", "核供应关系，交04按清单查证，交03内部复审"
        stop = "主体、资格或履约任一无证据即暂停，响应截止移交06"
        if not r["active"]:
            decision, owner, action = "截止归档", "06", "复盘截止原因"
        elif ("版本冲突" in case["flags"] or not link.hostname or link.scheme not in ("https", "http")
              or re.search("更正|延期|终止|废标", r["name"])):
            decision, owner, action = "版本待核", "01", "查采购人原文及变更链，核完重新生成"
        elif w["state"] == "已过":
            decision, owner = "暂停", "01/03"
            action = "01查延期或重发，03查本主体本包有效获取回执"
            stop = "两项均无证据则停止本轮投入并交06，任一有证据仅重开内部复审"
        elif counts[key] > 1:
            decision, action = "主体分歧", "按公告和包组去重，逐户核关系，不默认选首户"
        elif w["state"] != "区间内待核":
            decision, owner, action = "窗口待核", "01", "核文件获取起止和报名要求，报价时段单列"
        elif case["level"] == "回查":
            decision = "补查线索"
        else:
            decision = "内部核证"
        cards.append(dict(**case, title=r["name"], buyer=r["buyer"], project_no=r.get("project_no"),
                          basis="02/cases + inquiry_collect/"+key, budget=r.get("budget") or None,
                          source_url=url, source_version=r.get("collected_at"), window=w,
                          deadline=r["deadline"], decision=decision, next_role=owner, action=action,
                          proof_required=proof, stop=stop, candidate_count=counts[key],
                          status="已完成", result="完成（内部准入）", execution_channel="internal_only",
                          card_type="internal_only", external_action="none",
                          review_by=min(r["cut"], now+timedelta(days=1)).isoformat(" ")))
    cards.sort(key=lambda c: (c["decision"] in ("暂停", "截止归档"), c["deadline"], c["inq_id"], c["customer"]))
    for i, card in enumerate(cards, 1):
        card["card_id"] = f"ADM-{now:%Y%m%d}-{i:03d}"
    return cards


def money(n):
    value = Decimal(str(n))
    require(value.is_finite() and value == value.quantize(Decimal(".01")), "金额缺失或非分精度")
    return value


def pct(a, b):
    if not b:
        return None
    return str((Decimal(a)*100/Decimal(b)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def reconcile(row, details):
    cnt, amount = row["cnt"], money(row["amt"])
    require(isinstance(cnt, int) and cnt >= 0, "单量无效")
    for name, rows in [
        ("状态", [(row[s+"_cnt"], row[s+"_amt"]) for s in ("finished", "intransit", "canceled")]),
        ("客户月汇总", [(x["cnt"], x["amt"]) for x in details]),
    ]:
        require(sum(c for c, _ in rows) == cnt, name+"单量不平")
        require(sum(money(a) for _, a in rows) == amount, name+"金额不平")
    unknown = [x for x in details if not known(x["name"]) or x["name"] in ("未署名客户", "其他", "未署名")]
    missing = sum((money(x["amt"]) for x in unknown), Decimal(0))
    return dict(row, intransit_share_pct=pct(money(row["intransit_amt"]), amount),
                unknown_cnt=sum(x["cnt"] for x in unknown), unknown_amt=f"{missing:.2f}",
                unknown_share_pct=pct(missing, amount), mom=None, win_rate=None,
                risk_level_unchanged=True)


def run(root, day=None):
    root = Path(root)
    sources = {}

    def read(rel):
        data = (root/rel).read_bytes()
        sources[str(rel)] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    snap = read("data/snapshot.json")
    board = read("nightcity/data/snapshot.json")
    now = datetime.fromisoformat(snap["meta"]["generated_at"])
    stamp, iso = now.strftime("%Y%m%d"), now.date().isoformat()
    require(day in (None, stamp), "申请日期与快照日期不一致，请切到对应仓库版本")
    require(board["gen"] == snap["meta"]["generated_at"], "两份快照版本不一致")
    collect = read(f"data/inquiry_collect_{stamp}.json")
    draft = read(f"data/cust_inq_match_{stamp}.json")
    ledger = read(f"data/public_bid_ledger_{stamp}.json")
    require(collect["meta"]["date"] == draft["date"] == ledger["date"] == iso, "采集、底稿与快照跨日")
    for t in (collect["meta"]["generated_at"], draft["generated_at"]):
        require(datetime.fromisoformat(t).date() == now.date() and datetime.fromisoformat(t) <= now,
                "底稿生成时间与快照不符")
    require(collect["meta"]["cutoff"][:10] == ledger["data_cutoff"][:10] == iso, "采集截止日错误")
    rosters = sorted(p for p in (root/"data").glob("customer_roster_????????.json")
                     if p.stem[-8:].isdigit() and p.stem[-8:] <= stamp)
    require(rosters, "无可用底册")
    roster = read(rosters[-1].relative_to(root))["customers"]
    require(roster and len(roster) == len(board["cust"]), "客户底册覆盖数异常")
    previous = None
    yesterday = f"data/cust_inq_match_{now-timedelta(days=1):%Y%m%d}.json"
    if (root/yesterday).exists():
        past = read(yesterday)
        if past.get("date") == (now.date()-timedelta(days=1)).isoformat():
            previous = {(name, it["inq_id"]) for name, v in past["matches"].items() for it in v["items"]}
    pool = inspect_pool(collect, now)
    active = [x for x in pool.values() if x["active"]]
    newly = set(collect["new_verified_ids"])
    require(len(newly) == len(collect["new_verified_ids"]) == ledger["counts"]["new_verified"], "新增数不平")
    require(len(active) > 0 or not ledger["counts"]["public_inquiry_count"], "在期池异常为空")
    end = next(x["as_of"] for x in board["freshness"]["modules"] if x["module"] == "orders")
    require(date.fromisoformat(end) <= now.date(), "订单截止晚于快照")
    period = end[:7]
    month = unique(snap["backend"]["monthly"], "period")[period]
    detail = snap["fy_month_customers"][period]
    financial = reconcile(month, detail)
    research_out = research(roster, draft["matches"], pool, snap["v37_profile"], unique(detail, "name"), previous)
    cases = research_out["cases"]
    cards = strategy(cases, pool, now)
    original = [x for x in cases if x["level"] != "回查"]
    weak = [x for x in original if x["level"] == "M2"]
    old = draft.get("funnel", {})
    issues = []
    if (old.get("weak_m2"), old.get("items_m2")) != (len({x["customer"] for x in weak}), len(weak)):
        issues.append("02 历史漏斗与在期明细不符，按明细重建")
    if len(active) != ledger["counts"]["public_inquiry_count"] or len(active) != board["inq_caliber"]["valid_total"]:
        issues.append("01/05 核公告在期数差异")
    if len(roster) != len(draft["matches"]):
        issues.append("02 补齐底稿覆盖")
    if any(not x["active"] for x in pool.values()):
        issues.append("01 清理在期池中的失效项目")
    if end < (now.date()-timedelta(days=2)).isoformat():
        issues.append("05 订单快照滞后超过两天，暂停时效判断")
    if datetime.fromisoformat(ledger["data_cutoff"]) > now:
        issues.append("台账标注截止晚于导出，仅按快照时点复算")
    for role, label in TITLE.items():
        path = f"work/{stamp}/{role}/{label}_{stamp}.json"
        if (root/path).exists() and read(path).get("date") != iso:
            issues.append(role+" 历史文件名与正文跨日，隔离旧结论")
    task = f"REVIEW-{stamp}-" + hashlib.sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest()[:10]
    meta = dict(task_id=task, date=iso, data_cutoff=str(now), order_as_of=end, read_only=True)
    for card in cards:
        card["task_id"] = task
    research_out.update(meta, role="02", status="完成（公开口径）", new_inquiries_checked=len(newly),
                        new_source_pairs=sum(x["inq_id"] in newly for x in original))
    screened = [screen(x, [y["card_id"] for y in cards if y["inq_id"] == x["inq_id"]])
                for x in sorted(active, key=lambda x:x["cut"])]
    strategies = dict(meta, eligibility=screened, role="03", status="完成（内部准入）", action_cards=cards,
                      counts=dict(Counter(x["decision"] for x in cards)),
                      zero_external=dict(contact=0, quote=0, bid=0, promise=0))
    unmatched = [x for x in research_out["customers"] if x["group"]=="无匹配证据" and not x["internal"]]
    due = [x for x in active if x["cut"] <= now+timedelta(hours=48)]
    # 仅用同一客户月表中的同名记录核对覆盖，不跨数据源计算增减。
    names = {x["name"] for x in roster if not norm(x["name"]).endswith("rdc")}
    current = names & {x["name"] for x in detail}
    last = (date.fromisoformat(period+"-01")-timedelta(days=1)).strftime("%Y-%m")
    past_names = {x["name"] for x in snap["fy_month_customers"].get(last, [])}
    overlap = len(current & past_names) if past_names else None
    review = dict(meta, named_roster=len(current), overlap=overlap,
                  due_windows=dict(Counter(x["window"]["state"] for x in due)),
                  tiers=dict(Counter(x["tier"] or "未分层" for x in roster)),
                  due_queue=[dict(inq_id=x["inq_id"], deadline=x["deadline"], window=x["window"],
                                  next_role="01", investable=False) for x in sorted(due, key=lambda y:y["cut"])], role="06", status="只读汇总复算", financial=financial, sources=sources,
                  issues=issues, prior_funnel=[old.get("weak_m2"), old.get("items_m2")],
                  weak_customers=len({x["customer"] for x in weak}), weak_pairs=len(weak),
                  retained=sum(x["prior_pair"] is True for x in original) if previous is not None else None,
                  due48=len(due),
                  windows=dict(Counter(x["window"]["state"] for x in active)),
                  sample={"通过":"无自动通过", "否决":"暂停不等于否决",
                          "待核":cards[0]["card_id"] if cards else "空组",
                          "无匹配":unmatched[0]["customer"] if unmatched else "空组"},
                  sample_action="02 核别名、供货关系和品类漏判，03 核回执，06 次日复查")
    return research_out, strategies, review


def labels(counts):
    return "、".join(f"{k} {v}" for k, v in counts.items()) or "无"


def report(a, b, c):
    f = c["financial"]
    briefs = []
    for card in b["action_cards"]:
        w = card["window"]
        briefs.append(
            f"### {card['decision']} · {card['inq_id']}\n\n"
            f"- {card['title']}，底册候选为 {card['customer']}（{card['level']}）。\n"
            f"- 文件获取截止 {w['end'] or '待核'}，响应截止 {card['deadline']}。\n"
            f"- 画像中的复印纸明细行数为 {card['copy_rows'] if card['copy_rows'] is not None else '未知'}。"
            f"{'。'.join(card['flags'])}。\n"
            f"- 由 {card['next_role']} 在 {card['review_by']} 前复查。{card['action']}。\n"
            f"- 核证材料包括{'、'.join(card['proof_required'])}。\n"
            f"- 停止条件为{card['stop']}。仅限内部研究。"
        )
    sections = [
        ("经营总览", f"{f['period']} 截至 {c['order_as_of']}，后台当月 {f['cnt']} 单，订单额 {money(f['amt']):,.2f} 元（含取消）。"
         f"完成 {f['finished_cnt']} 单，进行中 {f['intransit_cnt']} 单，取消 {f['canceled_cnt']} 单。"
         "未取得同进度基期、目标和回款明细，不报环比、达成率和收入。"),
        ("核心问题", f"进行中 {money(f['intransit_amt']):,.2f} 元，占订单额 {f['intransit_share_pct']}%。"
         f"未署名 {f['unknown_cnt']} 单、{money(f['unknown_amt']):,.2f} 元，占 {f['unknown_share_pct']}%。"
         "两组可重合，禁止相加。缺履约节点，不能认定逾期。"),
        ("客户分析", f"底册分层 {labels(c['tiers'])}。{labels(a['counts'])}。本月有 {c['named_roster']} 个非 RDC 底册名称在客户月表出现，"
         f"与上月重叠 {c['overlap'] if c['overlap'] is not None else '未知'}。仅供查归属，不判复购或流失。"),
        ("商品分析", "copy_rows 为复印纸明细行，不能作为订单数。大类需核原始 SKU。缺当月商品级去重明细，暂停品类金额排名。"),
        ("商机分析", f"在期 {a['active']} 条，48 小时内截止 {c['due48']} 条。按文件获取时段细分即 {labels(c['due_windows'])}。"
         f"原 M2 {c['weak_customers']} 户、{c['weak_pairs']} 对，新增采集关联 {a['new_source_pairs']} 对。"
         "缺授权投标事件、已决标样本和结果，赢单率无法计算。"),
        ("风险预警", f"全池文件获取窗口 {labels(c['windows'])}。03 内部处理 {labels(b['counts'])}。到期、回执和更正必须回原文复查。"),
        ("增长机会", f"独立回查 {len(a['recall'])} 对。02 先查主体和证据，04 再核供货条件。预算不进入预测。"+ "\n\n" + "\n\n".join(briefs)),
        ("行动任务", "04 下个订单批次核进行中订单的约定交期与签收，05 按订单号补未署名映射，06 复算剩余未归属笔数和金额。"
         "01 按 due_queue 核时点，03 次日对照卡号复查。"),
        ("给 00 的经营建议", "先确认文件获取资格，再分配选品工时。证据有更新时按公告及客户重跑。无新单不调整账龄或风险。"),
        ("数据质量报告", "以 backend.monthly 为基准，状态分项与 fy_month_customers 分别核平。"
         "未访问原始订单库，无法独立核订单号去重。未与其他口径叠加。"
         + ("；".join(c["issues"]) or "本轮规则未报差异") + "。输入摘要见 06 JSON。"),
    ]
    return f"# 三岗复盘 · {c['task_id']}\n\n快照 {c['data_cutoff']}（北京时间）\n\n" + "\n\n".join(
        f"## {i}. {title}\n\n{body}" for i, (title, body) in enumerate(sections, 1)) + "\n"


def admission(data):
    rows = ["# 03 内部准入包 · "+data["task_id"], "",
            "按响应截止排序。预算为公告值，零值留待核实。资格摘录需回原文按包复查。全部限内部研究。", "",
            "| 公告编号 | 项目 | 获取状态 | 响应截止 | 资格摘录 | 下一步 |",
            "|---|---|---|---|---|---|"]
    for x in data["eligibility"]:
        cells = [x["inq_id"], x["title"], x["window"]["state"], x["deadline"],
                 x["qualification_excerpt"], x["suggestion"]]
        rows.append("| "+" | ".join(t.replace("|", "／").replace("\n", " ") for t in cells)+" |")
    return "\n".join(rows)+"\n"


def save(result, out, root):
    out = Path(out).resolve()
    for parent in (REPO, Path(root).resolve()):
        require(not out.is_relative_to(parent), "请输出到仓库和数据目录之外")
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    day = result[0]["date"].replace("-", "")
    for data in result:
        role = data["role"]
        (out/role).mkdir()
        (out/role/f"{TITLE[role]}_{day}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    (out/f"03_准入包_{day}.md").write_text(admission(result[1]), encoding="utf-8")
    (out/f"06_复盘_{day}.md").write_text(report(*result), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="中台目录")
    parser.add_argument("--date", help="强校验快照日 YYYYMMDD")
    parser.add_argument("--out", type=Path, required=True, help="仓库外尚不存在的私有目录")
    args = parser.parse_args()
    try:
        results = run(args.root, args.date)
        save(results, args.out, args.root)
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError, StopIteration) as exc:
        parser.error(f"联审停止，检查输入或输出目录 {exc}")
    print(results[0]["task_id"], results[0]["counts"], results[1]["counts"], results[2]["issues"])
