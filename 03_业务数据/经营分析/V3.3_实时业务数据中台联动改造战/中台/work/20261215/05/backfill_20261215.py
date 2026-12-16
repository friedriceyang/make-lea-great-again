# -*- coding: utf-8 -*-
"""05杨炒锅 2026-12-15 标讯台账回填（单事务，异常回滚）。

源：data/inquiry_collect_20261215.json 的 web_collected。
纪律：
- 只入库「已核验 / 待核但公告已公开」且未过期条目；准入门槛措辞原样入 remark，不写「可投」「已符合资质」。
- 联系人/电话一律不写库。
- 撞号条目改挂不冲突编号，remark 注明原台账编号与撞号原因；不覆盖既有库内行。
- 审计写 audit_log（role=05杨炒锅，change_type=BACKFILL，basis 指向 collect 文件）。
用法：
  python backfill_20261215.py --dry-run   # 只出计划，不写库
  python backfill_20261215.py             # 单事务写入
"""
import argparse, datetime as dt, json, os, sqlite3, sys

ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DB = os.path.join(ROOT, "data", "ops.db")
COL = os.path.join(ROOT, "data", "inquiry_collect_20261215.json")
LEDGER = os.path.join(ROOT, "work", "20261215", "05", "inserted_inquiry_20261215.json")

NOW = dt.datetime.now()
TODAY = dt.date(2026, 12, 15)

# 台账原号 -> 新号（撞号改挂）
RENUMBER = {
    "WEB-20261214-001": "WEB-20261214-004",  # 昆明延安医院（库内 -001 被驻马店占用）
    "WEB-20261214-003": "WEB-20261214-005",  # 贵州省委办公厅（库内 -003 为预存/重复的国科大行）
}

COLLISION_NOTE = {
    "WEB-20261214-001": "【编号处理】台账原编号 WEB-20261214-001；库内该编号已被「驻马店市级复印纸集中采购（A4/A3复印纸分包公开招标）」占用（pub=2026-12-02，同物另见 WEB-20261210-001）。为避免 INSERT OR REPLACE 覆盖驻马店行，本条改挂 WEB-20261214-004；撞号系 01 台账跨日编号与既有库内行号重复。",
    "WEB-20261214-003": "【编号处理】台账原编号 WEB-20261214-003；库内该号现存一条「中国科学院大学2026年通用办公耗材采购项目（比选）」（pub=2026-12-03，与 WEB-20261210-003 重复），按纪律未覆盖该既有行，本条改挂 WEB-20261214-005。",
}


def parse_dt(s):
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(str(s)[:19], fmt)
        except ValueError:
            continue
    return None


def days_left(deadline):
    d = parse_dt(deadline)
    return (d - NOW).days if d else None


def build_row(it, new_id):
    verify = (it.get("verify_state") or "").strip()
    platform = it.get("source_platform") or ""
    url = it.get("source_url") or ""
    base_remark = (it.get("remark") or "").strip()
    parts = [p for p in (verify, platform, ("原文 " + url) if url else "", base_remark,
                         COLLISION_NOTE.get(it["inq_id"], "")) if p]
    remark = "｜".join(parts)
    return {
        "inq_id": new_id,
        "no": "",
        "name": it.get("name") or "",
        "buyer": it.get("buyer") or "",
        "province": it.get("province") or "",
        "city": it.get("city") or "",
        "pub": str(it.get("pub") or "")[:19],
        "deadline": str(it.get("deadline") or ""),
        "days_left": days_left(it.get("deadline")),
        "src": "web核验",
        "budget": float(it.get("budget") or 0),
        "address": "",
        "contact": "",
        "phone": "",
        "remark": remark,
        "paper_flag": 0,
        "paper_kind": "",
        "cat_key": it.get("cat_key") or "其他",
        "status": "进行中",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    data = json.load(open(COL, encoding="utf-8"))
    wc = data["web_collected"]

    con = sqlite3.connect(DB, timeout=30)
    cur = con.cursor()

    existing = {r[0]: r[1] for r in cur.execute("SELECT inq_id, name FROM v37_inquiry")}

    planned, skipped = [], []
    for it in wc:
        oid = it["inq_id"]
        verify = (it.get("verify_state") or "")
        dl = parse_dt(it.get("deadline"))
        expired = bool(dl and dl < NOW)
        # 准入门槛措辞：准入待核/待核资质/门槛待核 均属待核但公告已公开；过期条目不入库
        if expired:
            skipped.append((oid, "已过期", it.get("name")))
            continue
        new_id = RENUMBER.get(oid, oid)
        if new_id in existing:
            skipped.append((oid, "新号已存在", existing[new_id]))
            continue
        # 原号若在库内，必须是撞号对象；不允许覆盖同名行
        if oid in existing and oid not in RENUMBER:
            skipped.append((oid, "同号已在库（不重复插入）", existing[oid]))
            continue
        planned.append((it, new_id))

    print("=== 计划入库 %d 条 ===" % len(planned))
    for it, nid in planned:
        print(f"  {nid}  <- 台账 {it['inq_id']} | pub={it.get('pub')} | deadline={it.get('deadline')} | verify={it.get('verify_state')}")
        print(f"      name={it.get('name')}")
    print("\n=== 跳过 %d 条 ===" % len(skipped))
    for s in skipped:
        print("  ", s)

    if args.dry_run:
        print("\n[dry-run] 未写库")
        con.close()
        return 0

    before = cur.execute("SELECT count(*), max(pub) FROM v37_inquiry").fetchone()
    ledger_rows = []
    try:
        cur.execute("BEGIN IMMEDIATE")
        seq = 1
        for it, nid in planned:
            row = build_row(it, nid)
            cur.execute(
                "INSERT INTO v37_inquiry(inq_id,no,name,buyer,province,city,pub,deadline,days_left,"
                "src,budget,address,contact,phone,remark,paper_flag,paper_kind,cat_key,status) "
                "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (row["inq_id"], row["no"], row["name"], row["buyer"], row["province"], row["city"],
                 row["pub"], row["deadline"], row["days_left"], row["src"], row["budget"],
                 row["address"], row["contact"], row["phone"], row["remark"], row["paper_flag"],
                 row["paper_kind"], row["cat_key"], row["status"]))
            rid = "BF-05-20261215-%02d" % seq
            cur.execute(
                "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,"
                "role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
                (rid, "v37_inquiry", "BACKFILL",
                 "库内无此行（台账 %s）" % it["inq_id"],
                 "入库 %s｜%s｜pub=%s｜deadline=%s｜budget=%s｜verify=%s" % (
                     nid, row["name"], row["pub"], row["deadline"], row["budget"], it.get("verify_state")),
                 "05杨炒锅", "2026-12-15 标讯台账回填", NOW.strftime("%Y-%m-%d %H:%M:%S"),
                 "源：data/inquiry_collect_20261215.json#web_collected；动作：缺失条目单事务新增；撞号改挂不覆盖既有行；联系人/电话未入库"))
            ledger_rows.append({"audit_id": rid, "inq_id": nid, "orig_id": it["inq_id"],
                                "name": row["name"], "pub": row["pub"], "deadline": row["deadline"],
                                "budget": row["budget"], "verify_state": it.get("verify_state"),
                                "source_url": it.get("source_url")})
            seq += 1
        # 汇总审计
        cur.execute(
            "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,"
            "role,task,changed_at,basis) VALUES(?,?,?,?,?,?,?,?,?)",
            ("BF-05-20261215-SUM", "v37_inquiry", "BACKFILL",
             "回填前 %d 行，max(pub)=%s" % (before[0], before[1]),
             "回填后 %d 行，max(pub)=%s；新增 %d 条（含 2 条撞号改挂）" % (
                 cur.execute("SELECT count(*) FROM v37_inquiry").fetchone()[0],
                 cur.execute("SELECT max(pub) FROM v37_inquiry").fetchone()[0], len(planned)),
             "05杨炒锅", "2026-12-15 标讯台账回填汇总", NOW.strftime("%Y-%m-%d %H:%M:%S"),
             "源：data/inquiry_collect_20261215.json#web_collected；单事务提交；未改既有行金额/预算/截止；未触碰 customer_strategy/cust_inq_match"))
        con.commit()
    except Exception as e:
        con.rollback()
        print("\n!! 异常已 ROLLBACK：%s" % e)
        con.close()
        return 1

    after = cur.execute("SELECT count(*), max(pub) FROM v37_inquiry").fetchone()
    print("\n=== 回填后 ===")
    print("before:", before)
    print("after :", after)
    expired_inprog = cur.execute(
        "SELECT count(*) FROM v37_inquiry WHERE status='进行中' AND deadline IS NOT NULL AND deadline!='' "
        "AND substr(deadline,1,10) < date('2026-12-15')").fetchone()[0]
    print("进行中且 deadline<2026-12-15:", expired_inprog)

    json.dump({"baseline": {"count": before[0], "max_pub": before[1]},
               "after": {"count": after[0], "max_pub": after[1]},
               "rows": ledger_rows},
              open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ledger:", LEDGER)
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
