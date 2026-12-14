# -*- coding: utf-8 -*-
"""
炒炒军团 · 杨帆单人补齐数据入库（2026-12-02）
- 目标库：既有 ops.db（不另建库、不另建系统）
- 数据源：杨帆_订单明细_20261101-20261202.csv（539 行，只读）
- 幂等键：(source, order_code, order_date)；已存在则跳过，重复运行不产生重复行
- 口径纪律：只新增、可回滚、不 UPDATE/DELETE 历史行；backend_monthly 用独立来源标记新增批次行
- 12-02 行标注「进行中·非终值」
- 不改动本地台账原始文件；不触碰 legacy orders 表（V3.1 交易明细口径）
"""
import csv, os, sqlite3, json, shutil, datetime, sys, io
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(BASE, "data", "ops.db")
BACKUP_DIR = os.path.join(BASE, "backup")
BACKUP = os.path.join(BACKUP_DIR, "ops_pre_中台补数20261202.db")
CSV = r"D:\makeleagreatagain\03_业务数据\数据台账\20261202_数据补齐_至12月2日\杨帆_订单明细_20261101-20261202.csv"
RESULT_JSON = r"D:\makeleagreatagain\03_业务数据\经营分析\20261202_杨炒饭_数据中台入库\入库结果_20261202.json"

BATCH_TAG = "杨帆补齐20261202"
BASIS_BATCH = ("杨帆单人G采通后台补齐批次（salespersonId=110，2026-12-02 拉取）；"
               "12-02 进行中·非终值；与既有旧快照/团队口径行并列，不相加不相减；"
               "本次只新增、未覆盖任何旧行")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def channel_cat(source, proj):
    if source == "JW军网":
        return "军网渠道"
    parts = (proj or "").split("-")
    # LEA-腾果-JD-居家-军采 / LEA-JD-居家-军采
    seg = ""
    if "JD" in parts:
        i = parts.index("JD")
        if i + 1 < len(parts):
            seg = parts[i + 1]
    seg_map = {"3C": "3C数码", "3C数码": "3C数码", "居家": "居家", "工业品": "工业品",
                "户外": "户外", "消费品": "消费品"}
    return seg_map.get(seg, seg or "未知")

def status_bucket(status, code):
    if code == "50":
        return "finished"
    if status == "已取消" or code == "-10":
        return "canceled"
    return "intransit"

# ---------- 读取 CSV ----------
rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
print(f"CSV 读取 {len(rows)} 行")

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

def count(table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

before = {t: count(t) for t in ["v37_orders", "orders", "backend_monthly", "audit_log"]}
print("写入前:", before)

# ---------- 1) 备份 ----------
os.makedirs(BACKUP_DIR, exist_ok=True)
conn.commit()
shutil.copy2(DB, BACKUP)
print("备份完成:", BACKUP, "大小", os.path.getsize(BACKUP))

# ---------- 2) 兼容迁移：v37_orders 增加状态/批次备注列（仅加列，不改历史值） ----------
cols = {r[1] for r in conn.execute("PRAGMA table_info(v37_orders)")}
for col, ddl in [("status", "TEXT"), ("status_code", "TEXT"), ("batch_note", "TEXT")]:
    if col not in cols:
        conn.execute(f"ALTER TABLE v37_orders ADD COLUMN {col} {ddl}")
        print(f"v37_orders 新增列 {col}")

# ---------- 3) v37_orders 幂等插入 ----------
existing = {(r["source"], r["order_code"], r["order_date"]) for r in
            conn.execute("SELECT source,order_code,order_date FROM v37_orders")}

inserted, skipped = [], []
for r in rows:
    source = r["来源"].strip()
    code = r["订单编号"].strip()
    order_date = r["下单时间"].strip()[:10]
    period = r["下单时间"].strip()[:7]
    key = (source, code, order_date)
    if key in existing:
        skipped.append(key)
        continue
    amt = float(r["订单金额"])
    provider = r["服务商账号"].strip()
    customer = None if provider in ("", "-") else provider
    note = "杨帆单人补齐批次20261202；12-02 进行中·非终值" if order_date == "2026-12-02" else "杨帆单人补齐批次20261202"
    conn.execute(
        "INSERT INTO v37_orders(order_code,source,cust_id,customer_name,order_date,period,amount,"
        "proj,channel_cat,sku,sku_num,paper_flag,paper_kind,address,contact,phone,fetched_at,"
        "status,status_code,batch_note) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (code, source, None, customer, order_date, period, amt, r["项目名称"].strip(),
         channel_cat(source, r["项目名称"].strip()), "", None, 0, "", None, None, None,
         NOW, r["状态"].strip(), r["状态码"].strip(), note))
    existing.add(key)
    inserted.append({"order_code": code, "source": source, "order_date": order_date,
                     "period": period, "amount": amt, "status": r["状态"].strip()})

print(f"v37_orders 新增 {len(inserted)} 行，跳过已存在 {len(skipped)} 行")

# ---------- 4) backend_monthly：独立标记新增批次行（不覆盖旧行） ----------
# 聚合 CSV：period × source，状态分桶
agg = defaultdict(lambda: {"cnt": 0, "amt": 0.0,
                           "finished_cnt": 0, "finished_amt": 0.0,
                           "intransit_cnt": 0, "intransit_amt": 0.0,
                           "canceled_cnt": 0, "canceled_amt": 0.0})
for r in rows:
    period = r["下单时间"].strip()[:7]
    source = r["来源"].strip()
    amt = float(r["订单金额"])
    bucket = status_bucket(r["状态"].strip(), r["状态码"].strip())
    for dim in (source, "合计"):
        a = agg[(period, dim)]
        a["cnt"] += 1; a["amt"] += amt
        a[bucket + "_cnt"] += 1; a[bucket + "_amt"] += amt

# 既有批次标签幂等：同 period + 标签 source 已存在则跳过
existing_be = {(r["period"], r["source"]) for r in
               conn.execute("SELECT period,source FROM backend_monthly")}
be_inserted, be_skipped = [], []
for (period, dim), a in sorted(agg.items()):
    label = dim if dim == "合计" else dim
    source_label = f"{label}·{BATCH_TAG}" if dim != "合计" else f"合计·{BATCH_TAG}"
    if (period, source_label) in existing_be:
        be_skipped.append((period, source_label)); continue
    conn.execute(
        "INSERT INTO backend_monthly(period,source,order_cnt,amt,finished_cnt,finished_amt,"
        "intransit_cnt,intransit_amt,canceled_cnt,canceled_amt,basis,updated_at) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        (period, source_label, a["cnt"], round(a["amt"], 2),
         a["finished_cnt"], round(a["finished_amt"], 2),
         a["intransit_cnt"], round(a["intransit_amt"], 2),
         a["canceled_cnt"], round(a["canceled_amt"], 2), BASIS_BATCH, NOW))
    existing_be.add((period, source_label))
    be_inserted.append({"period": period, "source": source_label, **{k: round(v, 2) if isinstance(v, float) else v for k, v in a.items()}})

print(f"backend_monthly 新增批次行 {len(be_inserted)} 行，跳过 {len(be_skipped)} 行")

# ---------- 5) audit_log ----------
conn.execute(
    "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
    "VALUES(?,?,?,?,?,?,?,?,?)",
    ("BULK", "v37_orders", "IMPORT", json.dumps(before, ensure_ascii=False),
     f"新增 {len(inserted)} 行杨帆单人补齐明细；跳过已存在 {len(skipped)} 行",
     "00杨炒饭", "中台补数20261202", NOW, BASIS_BATCH))
conn.execute(
    "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
    "VALUES(?,?,?,?,?,?,?,?,?)",
    ("BULK", "backend_monthly", "IMPORT", json.dumps(before, ensure_ascii=False),
     f"新增独立标记批次行 {len(be_inserted)}；未覆盖任何旧快照行",
     "00杨炒饭", "中台补数20261202", NOW, BASIS_BATCH))

conn.commit()

after = {t: count(t) for t in ["v37_orders", "orders", "backend_monthly", "audit_log"]}
print("写入后:", after)

# ---------- 6) 结果落盘 ----------
result = {
    "run_at": NOW,
    "db_path": DB,
    "backup_path": BACKUP,
    "csv_source": CSV,
    "before": before,
    "after": after,
    "v37_inserted": len(inserted),
    "v37_skipped_existing": len(skipped),
    "backend_inserted": len(be_inserted),
    "backend_skipped": len(be_skipped),
    "backend_batch_rows": be_inserted,
    "inserted_period_source": [dict(x) for x in inserted],
    "orders_table_touched": False,
    "note": "legacy orders 表（V3.1 交易明细口径）未改动；本地台账原始文件只读未改",
}
os.makedirs(os.path.dirname(RESULT_JSON), exist_ok=True)
json.dump(result, open(RESULT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("结果 JSON:", RESULT_JSON)
conn.close()
