# -*- coding: utf-8 -*-
"""05 · 按 06 复算口径（deadline 日期前缀 + date-only 账龄）重建过期询比滚动清单 json/csv/md。
只读 v37_inquiry；不改库、不伪造接/弃结论。"""
import csv
import datetime as dt
import json
import os
import re
import sqlite3

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
WORK5 = os.path.join(BASE, "work", "20261215", "05")
BASE_DATE = dt.date(2026, 12, 15)
NOW = dt.datetime.now()
FOCUS = ("V37-I70193", "V37-I70484", "V37-I70441")

con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
rows = con.execute(
    "SELECT inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,budget,cat_key,status "
    "FROM v37_inquiry ORDER BY deadline").fetchall()
con.close()

DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})")
expired = []
unparsed = future = 0
for r in rows:
    dl = (r["deadline"] or "").strip()
    mt = DATE_RE.match(dl)
    if not mt:
        unparsed += 1
        continue
    d = dt.date.fromisoformat(mt.group(1))
    if d < BASE_DATE:
        if r["status"] != "进行中":
            continue
        age = (BASE_DATE - d).days
        expired.append({
            "inq_id": r["inq_id"], "no": r["no"], "name": r["name"], "buyer": r["buyer"],
            "province": r["province"], "city": r["city"], "pub": r["pub"],
            "deadline": r["deadline"], "days_left_snapshot": r["days_left"],
            "src": r["src"], "budget": round(r["budget"] or 0, 2),
            "cat_key": r["cat_key"], "status": r["status"], "age_days": age,
        })
    else:
        future += 1

buckets = {"0-3天": 0, "4-7天": 0, "8-15天": 0, "16-30天": 0, ">30天": 0}
bucket_amt = {k: 0.0 for k in buckets}
total_budget = 0.0
for x in expired:
    a = x["age_days"]
    k = "0-3天" if a <= 3 else "4-7天" if a <= 7 else "8-15天" if a <= 15 else "16-30天" if a <= 30 else ">30天"
    buckets[k] += 1
    bucket_amt[k] += x["budget"]
    total_budget += x["budget"]

focus = [x for x in expired if x["inq_id"] in FOCUS]
focus_ids = {x["inq_id"] for x in focus}

rollover = {
    "meta": {
        "role": "05杨炒锅", "generated_at": NOW.strftime("%Y-%m-%d %H:%M:%S"),
        "base_date": "2026-12-15", "runtime_now": NOW.strftime("%Y-%m-%d %H:%M:%S"),
        "source_table": "v37_inquiry",
        "caliber": "deadline 日期前缀 < 2026-12-15 且 status='进行中'；账龄=基准日-deadline 日期（date-only）；过期不等于放弃，未改接/弃结论",
        "note": "days_left 为导入快照，活跃判断以 deadline 为准；清单为只读滚动，不构成外联/报价/供货承诺。",
        "total_expired": len(expired), "total_budget": round(total_budget, 2),
        "future_cnt": future, "unparsed_cnt": unparsed,
    },
    "aging_buckets": buckets,
    "bucket_budget": {k: round(v, 2) for k, v in bucket_amt.items()},
    "focus_inquiries": focus,
    "expired": expired,
}

json_path = os.path.join(WORK5, "expired_inquiry_rollover_20261215.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(rollover, f, ensure_ascii=False, indent=2)

csv_path = os.path.join(WORK5, "expired_inquiry_rollover_20261215.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["inq_id", "buyer", "province", "deadline", "age_days", "budget", "src", "cat_key", "name"])
    for x in expired:
        w.writerow([x["inq_id"], x["buyer"], x["province"], x["deadline"], x["age_days"],
                    x["budget"], x["src"], x["cat_key"], x["name"]])

# MD 摘要
top10 = sorted(expired, key=lambda x: x["budget"], reverse=True)[:10]
lines = [
    "# 过期询比滚动清单摘要 · 2026-12-15（05杨炒锅·只读）",
    "",
    "> 口径：v37_inquiry 中 deadline < 2026-12-15 且 status='进行中'；账龄按基准日 2026-12-15 与 deadline 日期 date-only 相减。",
    "> 纪律：过期 ≠ 放弃/完成，未批量改状态；本清单不构成外联、报价、投标或供货承诺。",
    "",
    "## 一、总量与账龄",
    "",
    "| 指标 | 数值 |",
    "|---|---:|",
    "| 过期仍「进行中」条数 | %d |" % len(expired),
    "| 涉及预算合计（元，快照口径） | %.2f |" % total_budget,
    "| 未到期（future） | %d |" % future,
    "| 不可解析（文本待核） | %d |" % unparsed,
    "",
    "| 账龄 | 条数 | 预算合计（元） |",
    "|---|---:|---:|",
]
for k in buckets:
    lines.append("| %s | %d | %.2f |" % (k, buckets[k], bucket_amt[k]))
lines += ["", "## 二、晨扫点名三条重点过期询比", "",
          "| inq_id | 采购单位 | 截止 | 预算（元） | 过期天数 |",
          "|---|---|---|---:|---:|"]
for x in focus:
    lines.append("| %s | %s | %s | %.2f | %d |" % (
        x["inq_id"], x["buyer"], x["deadline"], x["budget"], x["age_days"]))
lines += ["", "## 三、预算 Top10（快照口径，仅供排查优先级）", "",
          "| inq_id | 采购单位 | 截止 | 预算（元） | 账龄 |",
          "|---|---|---|---:|---:|"]
for x in top10:
    lines.append("| %s | %s | %s | %.2f | %d |" % (
        x["inq_id"], x["buyer"], x["deadline"], x["budget"], x["age_days"]))
lines += [
    "",
    "## 四、留痕文件",
    "",
    "- `expired_inquiry_rollover_20261215.json`（全量明细 + 分桶 + 重点单）",
    "- `expired_inquiry_rollover_20261215.csv`（表格明细）",
    "- 本摘要 `expired_inquiry_rollover_20261215.md`",
    "",
    "> 三条重点单（I70193/I70484/I70441）均无接/弃/延期书面结论，待 01 定性、00 确认、05 留痕；不得计入转化。",
]
md_path = os.path.join(WORK5, "expired_inquiry_rollover_20261215.md")
with open(md_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

print("expired:", len(expired), "future:", future, "unparsed:", unparsed)
print("buckets:", json.dumps(buckets, ensure_ascii=False))
print("bucket_amt:", json.dumps({k: round(v, 2) for k, v in bucket_amt.items()}, ensure_ascii=False))
print("focus:", [(x["inq_id"], x["age_days"]) for x in focus])
print("files:", json_path, csv_path, md_path)
