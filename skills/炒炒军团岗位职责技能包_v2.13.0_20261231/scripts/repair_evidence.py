"""为联审生成可重放的修订副本，原快照、历史告警、生产库均只读。"""
import hashlib
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from review_pipeline import money, norm, require, unique, window


def load(path):
    return json.loads(path.read_bytes())


def put(path, doc):
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repair_clock(collect, now):
    """自然日、剩余分钟与精确48小时三个量不能相互替代。"""
    changes = []
    for field in ("web_collected", "existing_filtered", "existing_valid", "existing_expired", "web_expired"):
        for row in collect[field]:
            value = row.get("deadline") or ""
            try:
                cut = datetime.fromisoformat(value) if ":" in value else None
            except ValueError:
                cut = None
            left = (cut.date()-now.date()).days if cut else None
            if row.get("days_left") != left:
                changes.append(dict(field=field, inq_id=row["inq_id"], before=row.get("days_left"), after=left))
            row.update(days_left=left, minutes_left=int((cut-now).total_seconds()//60) if cut else None,
                       due48=bool(cut and not row["expired"] and now < cut <= now+timedelta(hours=48)))
    return changes


def rebuild_funnel(draft, pool):
    groups = Counter()
    pairs = Counter()
    for rec in draft["matches"].values():
        grades = []
        for item in rec["items"]:
            key = item["inq_id"]
            require(key in pool, "漏斗底稿缺公告")
            if not pool[key]["active"]:
                continue
            level = item["level"]
            require(level in ("M1","M2"), "未知匹配级别")
            grades.append(level)
            pairs[level] += 1
        groups[min(grades, default="none")] += 1
    return dict(customers_total=sum(groups.values()), matched_m1=groups["M1"], weak_m2=groups["M2"],
                no_evidence=groups["none"], items_m1=pairs["M1"], items_m2=pairs["M2"])


def linked(role, doc, raw, day, iso):
    """正文纠错至少有两种独立的关联依据，错批文件不能仅按文件名改日。"""
    generated = datetime.fromisoformat(doc["generated_at"])
    if generated.date().isoformat() != iso or generated > datetime.fromisoformat(raw["00"]["data_cutoff"]):
        return False
    if not doc["role"].startswith(role):
        return False
    if role in ("02","03"):
        expected = {(x["customer"],x["inq_id"]) for x in raw["02"]["cases"] if x["level"]!="回查"}
        if role=="02":
            pairs = {(x["customer"],key) for x in doc["customers"] for key in x["inq_ids"]}
            return (pairs == expected and {x["customer"] for x in doc["customers"]} ==
                    {x["customer"] for x in raw["02"]["customers"]} and
                    doc["new_inquiries_checked"] == raw["02"]["new_inquiries_checked"])
        return expected == {(x["customer"],x["inq_id"]) for x in doc["action_cards"]} and all(
            day in x["card_id"] and x["card_type"]=="internal_only" and
            all(x.get(k) is False for k in ("external_contacted","quoted","bid_submitted","promised")) for x in doc["action_cards"])
    if role=="05":
        return (raw["05"]["audit_visible"] and not raw["05"]["field_differences"]
                and day in doc["audit_log"]["record_id"] and doc["source"].endswith(day+".json"))
    if role=="04":
        return (raw["04"]["order_as_of"]==doc["checks"]["v37_max_order_date"]
                and len(raw["04"]["channels"])>0 and doc["artifact"].endswith(day+".json"))
    f = raw["06"]["financial"]
    row = unique(doc["rows"],"period")[f["period"]]
    return (row["order_cnt"]==f["cnt"] and money(row["amt"])==money(f["amt"]) and
            all(money(row[k])==money(f[k]) for k in ["finished_amt","intransit_amt","canceled_amt"]))


def notice_review(rows, queue, pool, now):
    indexed = unique(rows, "url")
    verified = []
    for item in queue:
        evidence = indexed.get(item["url"])
        if not evidence or norm(evidence["title_key"]) not in norm(item["title"]):
            continue
        e = dict(evidence, investable=False, original_count_increment=0)
        if e["kind"] != "公示":
            if not all(e.get(k) for k in ("project_no","deadline","qualification","finding","acquisition")):
                continue
            e["window"] = window(e, now)
            if datetime.fromisoformat(e["deadline"]) <= now:
                e["kind"] = "已截止"
            same = [r for r in pool if norm(r.get("project_no"))==norm(e["project_no"])]
            if e["kind"]=="同项目补充来源":
                if not (len(same)==1 and same[0]["deadline"]==e["deadline"]
                        and norm(e["title_key"]) == norm(same[0]["name"])
                        and norm(e["buyer"])==norm(re.sub(r"[（(][^()（）]+[）)]$", "", same[0]["buyer"]))):
                    continue
                e["linked_to"] = same[0]["inq_id"]
            elif same:
                continue
        elif not e.get("finding") or e.get("deadline"):
            continue
        verified.append(e)
    return verified


def acquisition_conflict(root, collect, record):
    for x in collect["web_expired"]:
        if not x.get("project_no") or not x.get("deadline") or not x.get("acquisition"):
            continue
        if x["inq_id"] not in record["early_closed"]:
            continue
        match = re.fullmatch(r"WEB-(\d{8})-\d+",x["inq_id"])
        if not match:
            continue
        for path in sorted((root/"work"/match[1]/"01/pages").glob("*.txt")):
            text = re.sub(r"\s+","",path.read_text(encoding="utf-8"))
            if x["project_no"] not in text or x["deadline"].replace(" ","") not in text:
                continue
            span = re.search(r"三、获取采购文件时间[：:](\d{4}年\d{2}月\d{2}日)至(\d{4}年\d{2}月\d{2}日)", text)
            if not span:
                continue
            dates = [datetime.strptime(t,"%Y年%m月%d日").date().isoformat() for t in span.groups()]
            return dict(inq_id=x["inq_id"], before=x["acquisition"], body=" 至 ".join(dates),
                        source=str(path.relative_to(root).as_posix()), sha256=digest(path),
                        decision="以正文作核查依据，原页概要冲突待复核，保持关闭")
    return None


def orders(root, day, raw, audit):
    prev = (datetime.strptime(day,"%Y%m%d")-timedelta(days=1)).strftime("%Y%m%d")
    a = root/f"work/{prev}/17/analyze_pull_{prev}.json"
    files = list(a.parent.glob(f"backfill_diff_{prev}_*.json"))
    if not a.exists() or len(files)!=1:
        return {}
    p, d = load(a), load(files[0])
    for path in (a,files[0]):
        audit[path.relative_to(root).as_posix()] = digest(path)
    require(p["pulled_at"]==d["pulled_at"], "取数与回填不是同批")
    indexed = unique(p["new_items"],"order_code")
    inserted = {x[0] for x in d["inserted"]}
    deferred = {x["order_code"] for x in d["deferred_blank_sales"]}
    require(indexed.keys()==inserted|deferred and not inserted & deferred
            and len(indexed)==p["new_count"] and len(inserted)==d["inserted_count"], "候选归属集合不平")
    require(all(money(indexed[x[0]]["amount"])==money(x[3]) for x in d["inserted"])
            and sum(money(indexed[k]["amount"]) for k in inserted)==money(d["new_amount_sum"]),
            "回填金额与原始批次不符")
    total = raw["04"]["totals"]
    return dict(range=p["range"], pulled_at=p["pulled_at"], latest_write=d["ts"],
                extracted={k:dict(scanned=p[k+"_scanned"], expected=p[k+"_api_total"],
                             gap=p[k+"_api_total"]-p[k+"_scanned"]) for k in ("jd","jw")},
                candidates=len(indexed), inserted=len(inserted), deferred=len(deferred),
                inserted_amount=d["new_amount_sum"], same_total=d["dec_after"]["cnt"]==total["cnt"]
                and money(d["dec_after"]["amt"])==money(total["amt"]))


def prepare(root, dest, raw, inspect_pool):
    """只修订临时输入。保留源文件摘要和修订前后值，禁止覆盖库与页面。"""
    root = Path(root).resolve()
    trace = raw["00"]["sources"]
    for key, expected in trace.items():
        path = (root/key).resolve()
        require(path.is_relative_to(root) and not Path(key).is_absolute() and ".." not in Path(key).parts,
                "源路径越界")
        data = path.read_bytes()
        require(hashlib.sha256(data).hexdigest()==expected, "输入已变更")
        (dest/key).parent.mkdir(parents=True, exist_ok=True)
        (dest/key).write_bytes(data)
    now = datetime.fromisoformat(raw["00"]["data_cutoff"])
    day, iso = now.strftime("%Y%m%d"), now.date().isoformat()
    work = dest/"work"/day
    fixes = dict(date_changes={}, evidence={}, original_batch=raw["00"]["batch_id"])
    for code, stem in (("02","画像核查"),("03","准入草稿"),("04","order_recheck"),
                       ("05","backfill_summary"),("06","经营复算")):
        path = work/code/f"{stem}_{day}.json"
        if not path.exists():
            continue
        doc = load(path)
        if doc.get("date") == iso:
            continue
        if not linked(code,doc,raw,day,iso):
            continue
        fixes["date_changes"][code] = dict(before=doc["date"], after=iso, generated_at=doc["generated_at"],
                                            source=path.relative_to(dest).as_posix())
        doc["date"] = iso
        put(path,doc)
    a = dest/f"data/inquiry_collect_{day}.json"
    l = dest/f"data/public_bid_ledger_{day}.json"
    m = dest/f"data/cust_inq_match_{day}.json"
    collect, ledger, draft = load(a), load(l), load(m)
    stamps = [datetime.fromisoformat(t) for t in
              (collect["meta"]["generated_at"],draft["generated_at"],load(work/"05"/f"backfill_summary_{day}.json")["generated_at"])]
    cutoff = datetime.fromisoformat(ledger["data_cutoff"])
    if cutoff > now and max(stamps)<=now and collect["meta"]["cutoff"]==ledger["data_cutoff"]:
        fixes["cutoff"] = dict(declared=ledger["data_cutoff"], effective=str(now),
                               last_input=str(max(stamps)))
        ledger["data_cutoff"] = collect["meta"]["cutoff"] = str(now)
        collect["meta"]["window"] = collect["meta"].get("window","").replace(str(fixes["cutoff"]["declared"]),str(now))
        put(l,ledger)
    conflict = acquisition_conflict(root,collect,raw["01"])
    if conflict:
        fixes["acquisition"] = conflict
        fixes["evidence"][conflict["source"]] = conflict["sha256"]
        for x in collect["web_expired"]:
            if x["inq_id"]==conflict["inq_id"]:
                x["acquisition"] = conflict["body"]
    fixes["clock"] = repair_clock(collect,now)
    put(a,collect)
    pool = inspect_pool(collect,now)
    summary = rebuild_funnel(draft,pool)
    fixes["funnel"] = dict(before={k:draft["funnel"].get(k) for k in summary}, after=summary)
    draft["funnel"].update(summary)
    put(m,draft)
    stage = root/f"work/{day}/01/staging_tenders.json"
    if stage.exists():
        staging = load(stage)
        fixes["evidence"][stage.relative_to(root).as_posix()] = digest(stage)
        if (staging["date"]==iso and staging["generated_at"]==collect["meta"]["generated_at"]
                and set(staging["open_ids"])==set(collect["new_verified_ids"])
                and datetime.fromisoformat(staging["generated_at"])<=now):
            fixes["handover"] = dict(generated_at=staging["generated_at"], target=iso+" 08:30:00",
                    conclusion="按可核产物时间登记，不能证明提前交付；保留节点偏差")
    extra = Path(__file__).with_name(f"notice_checks_{day}.json")
    if extra.is_file():
        review = load(extra)
        require(review["reviewed_on"]==iso,"补查证据日期错批")
        fixes["evidence"][extra.name] = digest(extra)
        fixes["verified"] = notice_review(review["rows"],raw["01"]["candidates"],collect["web_collected"],now)
    fixes["order_trace"] = orders(root,day,raw,fixes["evidence"])
    archive = root/"reports/模块补屏_20261215.md"
    if archive.is_file():
        text = archive.read_text(encoding="utf-8")
        fixes["evidence"][archive.relative_to(root).as_posix()] = digest(archive)
        snap = load(dest/"data/snapshot.json")
        for x in raw["05"]["aliases"]:
            if x["reference"] and any(x["extra"] in line and x["reference"] in line for line in text.splitlines()):
                x["collision_history"] = True
                x["refs"] = {name:sum(x["extra"] in str(r) for r in snap[name])
                             for name in ("tasks","audit_log","v37_match","cards","opportunities")}
    render_news(root,dest,fixes,iso)
    fixes["aliases"] = raw["05"]["aliases"]
    return fixes


def enrich(result, changes, b):
    s, d, l = (result[k] for k in ("01","04","05"))
    checked = {x["url"]:x for x in changes.get("verified", [])}
    s["supplement"] = list(checked.values())
    s["candidates"] = [x for x in s["candidates"] if x["url"] not in checked]
    s["groups"] = dict(Counter(x["group"] for x in s["candidates"]))
    s["timing_evidence"] = changes.get("handover")
    s["acquisition_dispute"] = changes.get("acquisition")
    d["previous_pull"] = changes["order_trace"]
    l["aliases"] = changes["aliases"]
    # 不改变源库中的历史编号和审计记录。额外索引仅供本轮查重。
    l["quarantine"] = dict(aliases=[x["extra"] for x in l["aliases"]],
                           unknown_budgets=l["unknown_to_zero"], unknown_times=l["unparsed"])
    originals = {r["inq_id"]:r for r in b.collect["web_expired"]}
    l["parsed_response_deadlines"] = {}
    for x in l["review_view"]:
        if x["state"]=="时间待核":
            text = originals.get(x["inq_id"],{}).get("deadline","")
            found = re.findall(r"投标(?:截止)?[：: ]*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", text)
            if len(found)==1 and datetime.fromisoformat(found[0]) <= b.now:
                x.update(state="关闭",response_deadline=found[0])
                l["parsed_response_deadlines"][x["inq_id"]] = found[0]
        if x["inq_id"] in l["unknown_to_zero"]:
            x["budget"] = None
    l["quarantine"]["unknown_times"] = [k for k in l["unparsed"] if k not in l["parsed_response_deadlines"]]
    l["effective_status"] = {key:"已截止，隔离" for keys in l["overdue_by_source"].values() for key in keys}
    for x in s["supplement"]:
        if x.get("kind")=="补查线索":
            name = norm(x["buyer"])
            matches = [c for c in result["02"]["customers"] if norm(c["customer"])==name and not c["internal"]]
            x["same_name_count"] = len(matches)
            x["next_role"] = "02"
            x["next_step"] = "核采购附件、终端关系和安装授权，不从标题自动建立交易关系"
    # 仅读取参照日的当期榜单。跨日、缺译、重复或不足20条不可通过。
    innov = b.board["innov"]
    records = innov.get("items") or []
    s["innovation_quality"] = dict(total=len(records), unique=len({x.get("repo") for x in records if x.get("repo")}),
        bilingual=sum(bool((x.get("desc") or "").strip() and (x.get("desc_zh") or "").strip()) for x in records))
    quality = s["innovation_quality"]
    s["innovation_accepted"] = (s["innovation_today"] and quality["total"]==quality["unique"]==
                                quality["bilingual"]==20 and not innov.get("missing_zh"))


def finalize(original, revised, changes):
    control = revised["00"]
    before = original["00"]["open_items"]
    key = lambda x: (x["code"],x["owner"],x["reason"])
    old = {key(x):x["ticket"] for x in before}
    require(len(old)==len(before), "重复工单键")
    unresolved = {key(x) for x in control["open_items"]}
    for x in control["open_items"]:
        x["ticket"] = old.get(key(x),"NEW-"+x["ticket"])
    log = []
    for x in before:
        code = x["code"]
        pending = key(x) in unresolved
        status = "待补证" if pending else "已修订"
        if not pending and code in ("TIME","RECALL"):
            status = "已核实"
        if pending and code in ("SOURCE","LEDGER","ORDERS"):
            status = "部分处理"
        log.append(dict(x, state=status, open=pending))
    control.update(original_sources=original["00"]["sources"], changes=changes, resolution=log)
    token = hashlib.sha256(json.dumps([control["sources"],changes],sort_keys=True).encode()).hexdigest()[:12]
    for row in revised.values():
        row["date"] = row["data_cutoff"][:10]
        row["batch_id"] = f"OPS-{row['data_cutoff'][:10].replace('-','')}-{token}"
    return revised


def summary(result):
    a,s,d,l = (result[k] for k in ("00","01","04","05"))
    changes, log = a["changes"], a["resolution"]
    p = d["previous_pull"]
    lines = ["# 七岗联审整改记录", "",
             f"原批次 {changes['original_batch']}，复验批次 {a['batch_id']}。业务快照 {a['data_cutoff']}（北京时间）。",
             "", f"原 {len(log)} 项中，已处理 {sum(not r['open'] for r in log)} 项。"
             f"当前待核 {len(a['open_items'])} 项。原始证据只读，修订在隔离副本复验，未发布到生产看板。", "",
             "| 原编号 | 责任岗 | 复核事项 | 结果 | 依据或下一步 |", "|---|---|---|---|---|"]
    info = {}
    if s.get("timing_evidence"):
        info["TIME"] = "可核交稿底稿生成于 "+s["timing_evidence"]["generated_at"]+"，保留实际偏差，后续提前检查"
    if p:
        info["ORDERS"] = f"前次京东缺 {p['extracted']['jd']['gap']} 行，须补齐分页并与去重订单头对账"
    info.update(
        SOURCE=f"缺链接或须复核版本 {len(s['source_review'])} 项，提前关闭 {len(s['early_closed'])} 项，继续隔离",
        CLOCK=f"按快照与响应时分重算 {s['active']} 条，48 小时内 {s['due48']} 条",
        NEWS=f"上次取数 {s['innovation_at']}，需当日20个双语项目和双页验收",
        RECALL=f"逐条补核 {len(s['supplement'])} 个原文，原晨扫新增不变",
        PREVIOUS="旧告警单列，待补齐订单覆盖后在有库环境复验",
        SKU=f"{d['unverified']} 条缺证，须补型号、交付地、可用库存、授权期限及交付节点",
        LEDGER=f"{len(l['aliases'])} 条别名隔离，未披露预算留空，未获生产库核对结果")
    if "news" in changes:
        z = changes["news"]
        info["NEWS"] = f"独立取数 {z['collected']}，趋势榜 {z['trending']} 条、补充检索 {z['search']} 条，双语双页隔离复验"
    for x in log:
        evidence = info.get(x["code"], x["close"])
        if x["code"]=="EVIDENCE" and not x["open"]:
            if "漏斗" in x["reason"]:
                f = changes["funnel"]["after"]
                evidence = f"原匹配逐户复算 M2 为 {f['weak_m2']} 户 {f['items_m2']} 对，无证据 {f['no_evidence']} 户"
            elif "截止" in x["reason"]:
                evidence = "以快照时点 "+a["data_cutoff"]+" 为上限，保留台账声明"
            else:
                delta = changes["date_changes"][x["owner"]]
                evidence = f"{delta['before']} → {delta['after']}，原生成时间 {delta['generated_at']}"
        lines.append(f"| {x['ticket']} | {x['owner']} | {x['reason']} | {x['state']} | {evidence} |")
    lines.extend(["","## 公告补查", "","补查独立于晨扫。采购人资格、附件和后续更正仍需查证。"])
    for x in s["supplement"]:
        lines += ["",f"### [{x.get('project_no',x['title_key'])}]({x['url']}) · {x['kind']}", "",
                  x["finding"]+(" 原台账编号 "+x["linked_to"]+"。" if x.get("linked_to") else "")]
        if x.get("deadline"):
            lines += ["",f"获取期 {x['acquisition']}，响应截止 {x['deadline']}。{x['qualification']}。"]
    if changes.get("acquisition"):
        conflict = changes["acquisition"]
        lines += ["","## 公告时点冲突","",f"{conflict['inq_id']} 原登记 {conflict['before']}，正文 {conflict['body']}。"
                  +conflict["decision"]+"。"]
    if s["source_review"]:
        lines += ["","原文或版本待核编号为 "+"、".join(s["source_review"])+"。"]
    if p:
        lines += ["","## 订单补证","",f"前次取数 {p['pulled_at']}，回填 {p['latest_write']}。京东扫描 "
                  f"{p['extracted']['jd']['scanned']}/{p['extracted']['jd']['expected']} 行。"
                  f"当批 {p['candidates']} 单候选中仅 {p['inserted']} 单回填，金额 {p['inserted_amount']:,.2f} 元，"
                  f"另 {p['deferred']} 单归属待核。最大订单日不能替代查询范围。"]
    lines += ["","## 台账隔离",""]
    for x in l["aliases"]:
        lines.append(f"- {x['extra']} 和 {x['reference']} · {x['reason']}。"
                     +("历史补屏记录载有改号，保留审计引用。" if x.get("collision_history") else "单列核查。"))
    for key,deadline in l["parsed_response_deadlines"].items():
        lines.append(f"- {key} 从复合时间字段提取投标截止 {deadline}，单列获取时间，维持关闭。")
    lines += ["",f"状态为进行中且已过截止 {sum(map(len,l['overdue_by_source'].values()))} 条。"
              f"时间原有 {len(l['unparsed'])} 条无法直接解析，修订后仍待核 {len(l['quarantine']['unknown_times'])} 条，预算缺失被写成零值 {len(l['unknown_to_zero'])} 条。"
              "按当日来源重建对照视图，未改主库。"]
    lines += ["", "## 商品核查", "",
              "商品核查记录缺对应 SKU 时不以类目代填。库存、区域、授权及交期由 04 核实，03 维持不承诺。",
              "", "| 核查编号 | 缺失证据 |", "|---|---|"]
    labels = dict(stock="库存时点",qualification="授权资质",fulfill="履约能力",admission="准入",supply_source="供货来源")
    for x in d["sku"]:
        if x["gaps"]:
            lines.append(f"| {x['check_id']} | {'、'.join(labels.get(k,k) for k in x['gaps'])} |")
    return "\n".join(lines)+"\n"


def render_news(root, dest, changes, iso):
    """隔离重建两个页面。保留原业务快照时点，资讯来源有独立时点。"""
    source = root/"nightcity/data/innov.json"
    if not source.is_file():
        return
    news = load(source)
    rows = news.get("items", [])
    if (news.get("fetched_at","")[:10] != iso or news.get("missing_zh") != []
            or len(rows)!=20 or len({x.get("repo","").casefold() for x in rows})!=20):
        return
    for x in rows:
        if (not x.get("repo") or x.get("url") != "https://github.com/"+x["repo"]
                or not re.search("[a-zA-Z]",x.get("desc") or "")
                or not re.search("[一-鿿]",x.get("desc_zh") or "")):
            return
    changes["evidence"]["nightcity/data/innov.json"] = digest(source)
    path = dest/"nightcity/data/snapshot.json"
    board = load(path)
    old = board["innov"]["fetched_at"]
    board["innov"] = news
    def encode(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(",",":")).replace("<","\\u003c")
    pages = {}
    for branch, target in [("nightcity_edit","index.html"),("nightcity","nightcity/dist/index.html")]:
        base = root/branch/"src/template.html"
        html = base.read_text(encoding="utf-8")
        changes["evidence"][base.relative_to(root).as_posix()] = digest(base)
        prev = (dest/target).read_text(encoding="utf-8")
        if not all(x in html for x in ("__D__","__MAP__","__FY__","__STALEBAR__","innov-desc-zh","innov-desc-en")):
            return
        stale = re.search(r'<div id="stale-bar"[^>]*>.*?</div>',prev,re.S)
        html = html.replace("__STALEBAR__", stale[0] if stale else "")
        for key in ("MAP","FY"):
            match = re.search(r'<script[^>]*id="nc'+key+r'"[^>]*>(.*?)</script>',prev,re.S)
            require(match,"缺历史地图或财年数据")
            html = html.replace("__"+key+"__",encode(json.loads(match[1])))
        pages[dest/target] = html.replace("__D__",encode(board))
    for page, text in pages.items():
        page.write_text(text,encoding="utf-8")
    put(path,board)
    changes["news"] = dict(previous=old, collected=news["fetched_at"], items=len(rows),
                           trending=sum(x.get("source")=="trending" for x in rows),
                           search=sum(x.get("source")=="search" for x in rows),
                           pages={str(p.relative_to(dest)):digest(p) for p in pages})
