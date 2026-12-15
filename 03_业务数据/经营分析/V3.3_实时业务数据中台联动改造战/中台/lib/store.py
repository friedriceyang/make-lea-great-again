# -*- coding: utf-8 -*-
"""
炒炒军团经营中台 · 统一数据层（V3.4）
单一可信数据源：SQLite（本地持久化，Python 标准库，无额外依赖）。
职责：建表、校验、增量写入/更新、关联校验、变更日志、备份、快照导出。
纪律：原始订单只读；无证据字段留空/标待核验；不虚构成交、反馈、审批与供货。
"""
import os, sqlite3, json, shutil, datetime, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE, "data", "ops.db")
SNAPSHOT_PATH = os.path.join(BASE, "data", "snapshot.json")
BACKUP_DIR = os.path.join(BASE, "backup")

ROLES = ["00杨炒饭", "01杨炒面", "02杨炒粉", "03杨炒饼", "04杨炒蛋", "05杨炒锅", "06杨炒勺"]

# V34R 采集开关：V3.4 起风险告警 / 审批数据停采（默认不写）
# 只有显式设 MLGA_RISK_COLLECT=1 才写（隔离测试、历史回溯导入用）
RISK_COLLECT = os.environ.get("MLGA_RISK_COLLECT", "0") == "1"
DATA_VERSION_PREFIX = "V3.4"

DDL = """
CREATE TABLE IF NOT EXISTS customers(
  cust_id TEXT PRIMARY KEY, name TEXT, tier TEXT, value_priority TEXT, action_priority TEXT,
  risk_level TEXT, risk_tags TEXT, amt_wan REAL, orders INTEGER, months INTEGER, categories INTEGER,
  repurchase INTEGER, last_date TEXT, main_products TEXT, research_status TEXT, demand_hypothesis TEXT,
  action_status TEXT, owner_role TEXT, evidence_level TEXT, source TEXT,
  created_at TEXT, updated_at TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS orders(
  rowid INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT, cust_id TEXT, period TEXT, channel TEXT,
  product_l1 TEXT, product_l2 TEXT, amt REAL, source TEXT, ro INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS opportunities(
  opp_id TEXT PRIMARY KEY, cust_id TEXT, source_date TEXT, demand TEXT, budget TEXT, stage TEXT,
  risk TEXT, verify_status TEXT, owner_role TEXT, next_task TEXT, approval_status TEXT, source TEXT,
  created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS action_cards(
  card_id TEXT PRIMARY KEY, cust_id TEXT, role TEXT, goal TEXT, history TEXT, main_category TEXT,
  demand_hypothesis TEXT, entry TEXT, product_direction TEXT, questions TEXT, next_action TEXT,
  priority TEXT, expect_result TEXT, risk TEXT, exit_condition TEXT, status TEXT, blocker TEXT,
  owner_role TEXT, permission TEXT, product_check TEXT, entity_check TEXT, approval_status TEXT,
  source TEXT, created_at TEXT, updated_at TEXT, feedback TEXT, review TEXT);
CREATE TABLE IF NOT EXISTS sku_checks(
  check_id TEXT PRIMARY KEY, card_id TEXT, category TEXT, sku TEXT, admission TEXT, supply_source TEXT,
  stock TEXT, price TEXT, qualification TEXT, fulfill TEXT, evidence TEXT, auth_status TEXT,
  status TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS agent_tasks(
  task_id TEXT PRIMARY KEY, role TEXT, title TEXT, status TEXT, result TEXT, related_cust TEXT,
  related_card TEXT, source TEXT, created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS alerts(
  alert_id TEXT PRIMARY KEY, type TEXT, description TEXT, source TEXT, scope TEXT, method TEXT,
  owner TEXT, status TEXT, ruling TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS approvals(
  apr_id TEXT PRIMARY KEY, obj TEXT, action TEXT, status TEXT, approver TEXT, period TEXT,
  receipt TEXT, source TEXT);
-- ===== V3.5 商品情报 / 客户主营 / 标讯匹配 扩展表 =====
CREATE TABLE IF NOT EXISTS category_dict(
  cat_key TEXT PRIMARY KEY, l1 TEXT, l2 TEXT, biz_direction TEXT, mapping_basis TEXT,
  confidence TEXT, correctable INTEGER DEFAULT 1, note TEXT);
CREATE TABLE IF NOT EXISTS product_stats(
  stat_key TEXT PRIMARY KEY, l1 TEXT, l2 TEXT, amt REAL, order_cnt INTEGER, cust_cnt INTEGER,
  repeat_cust_cnt INTEGER, amt_share REAL, order_share REAL, cust_coverage REAL,
  completeness TEXT, caliber TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS category_month(
  period TEXT, l1 TEXT, l2 TEXT, amt REAL, order_cnt INTEGER, PRIMARY KEY(period,l1,l2));
CREATE TABLE IF NOT EXISTS customer_structure(
  cust_id TEXT PRIMARY KEY, l1_cat_cnt INTEGER, l2_cat_cnt INTEGER, order_cnt INTEGER, amt REAL,
  top_l1 TEXT, top_l2 TEXT, repeat_l2 TEXT, combo TEXT, struct_type TEXT,
  expand_candidate TEXT, evidence_level TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS customer_profile(
  cust_id TEXT PRIMARY KEY, province TEXT, city TEXT, geo_basis TEXT, industry TEXT,
  main_business TEXT, keywords TEXT, source TEXT, source_date TEXT, research_date TEXT,
  evidence_level TEXT, verify_status TEXT, fact_note TEXT, inference_note TEXT,
  hypothesis_note TEXT, unknown_note TEXT);
CREATE TABLE IF NOT EXISTS tenders(
  tender_id TEXT PRIMARY KEY, title TEXT, buyer TEXT, province TEXT, city TEXT, district TEXT,
  category_l1 TEXT, category_l2 TEXT, budget TEXT, deadline TEXT, conditions TEXT,
  qualification TEXT, method TEXT, source TEXT, source_url TEXT, publish_date TEXT,
  verify_status TEXT, match_status TEXT, is_test INTEGER DEFAULT 0, note TEXT);
CREATE TABLE IF NOT EXISTS tender_matches(
  match_id TEXT PRIMARY KEY, tender_id TEXT, cust_id TEXT, match_level TEXT, reason TEXT,
  dim_geo TEXT, dim_category TEXT, dim_history TEXT, dim_business TEXT, risk TEXT,
  completeness TEXT, supply_status TEXT, entity_status TEXT, next_action TEXT, matched_at TEXT,
  role TEXT, source TEXT, status TEXT, is_test INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS audit_log(
  log_id INTEGER PRIMARY KEY AUTOINCREMENT, record_id TEXT, table_name TEXT, change_type TEXT,
  before_summary TEXT, after_summary TEXT, role TEXT, task TEXT, changed_at TEXT, basis TEXT);
-- ===== V3.6 机会转化 / 规则版本 / 优先行动池 =====
CREATE TABLE IF NOT EXISTS opportunity_products(
  opp_prod_id TEXT PRIMARY KEY, cust_id TEXT, source TEXT, existing_l1 TEXT, existing_l2 TEXT,
  order_cnt INTEGER, amt REAL, repurchase INTEGER, repurchase_ratio REAL,
  candidate_cat TEXT, cat_evidence TEXT, evidence_level TEXT, supply_status TEXT, risk TEXT,
  hypothesis TEXT, next_action TEXT, status TEXT, blocker TEXT, exit_condition TEXT,
  owner_role TEXT, source_ref TEXT, created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS match_rule_versions(
  version TEXT PRIMARY KEY, rule_scope TEXT, m1_rule TEXT, m2_rule TEXT, m3_rule TEXT, m0_rule TEXT,
  weights TEXT, degrade_rule TEXT, status TEXT, change_note TEXT, changed_by TEXT, changed_at TEXT,
  supersedes TEXT);
CREATE TABLE IF NOT EXISTS action_pool(
  pool_id TEXT PRIMARY KEY, cust_id TEXT, opp_source TEXT, opp_type TEXT, evidence TEXT,
  hypothesis TEXT, risk TEXT, next_action TEXT, owner_role TEXT, status TEXT, blocker TEXT,
  exit_condition TEXT, priority TEXT, created_at TEXT, updated_at TEXT);
-- ===== V3.7 财年订单画像 / 询比项目 / 项目-客户匹配 =====
CREATE TABLE IF NOT EXISTS v37_orders(
  rowid INTEGER PRIMARY KEY AUTOINCREMENT,
  order_code TEXT, source TEXT, cust_id TEXT, customer_name TEXT,
  order_date TEXT, period TEXT, amount REAL, proj TEXT, channel_cat TEXT,
  sku TEXT, sku_num REAL, paper_flag INTEGER DEFAULT 0, paper_kind TEXT,
  address TEXT, contact TEXT, phone TEXT, fetched_at TEXT);
CREATE TABLE IF NOT EXISTS v37_cust_profile(
  cust_id TEXT PRIMARY KEY, name TEXT, fy_order_cnt INTEGER, fy_order_amt REAL,
  jd_cnt INTEGER, jd_amt REAL, paper_rows INTEGER, copy_rows INTEGER,
  cats_json TEXT, top_skus_json TEXT, paper_brands_json TEXT, monthly_json TEXT,
  region TEXT, strategy_tag TEXT, strategy_note TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS v37_inquiry(
  inq_id TEXT PRIMARY KEY, no TEXT, name TEXT, buyer TEXT, province TEXT, city TEXT,
  pub TEXT, deadline TEXT, days_left INTEGER, src TEXT, budget REAL,
  address TEXT, contact TEXT, phone TEXT, remark TEXT,
  paper_flag INTEGER DEFAULT 0, paper_kind TEXT, cat_key TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS v37_match(
  match_id TEXT PRIMARY KEY, inq_id TEXT, cust_id TEXT, match_level TEXT,
  reason TEXT, dim_geo TEXT, dim_category TEXT, dim_history TEXT,
  status TEXT, note TEXT, matched_at TEXT, source TEXT);
"""

def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

class Store:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.init_schema()

    def init_schema(self):
        self.conn.executescript(DDL); self.conn.commit()
        # V3.6 兼容迁移：为已有匹配记录补充校准复核列（不存在才加）
        existing = {r[1] for r in self.conn.execute("PRAGMA table_info(tender_matches)")}
        for col, ddl in [("review_level", "TEXT"), ("review_note", "TEXT"),
                          ("rule_version", "TEXT"), ("reviewed_at", "TEXT")]:
            if col not in existing:
                self.conn.execute(f"ALTER TABLE tender_matches ADD COLUMN {col} {ddl}")
        self.conn.commit()

    # ---------- 内部工具 ----------
    def _log(self, record_id, table, change, before, after, role, task, basis):
        if role not in ROLES:
            raise ValueError(f"岗位标识非法: {role}")
        self.conn.execute(
            "INSERT INTO audit_log(record_id,table_name,change_type,before_summary,after_summary,role,task,changed_at,basis) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (record_id, table, change, str(before)[:500], str(after)[:500], role, task, now(), basis))

    def _get(self, table, key, keycol="cust_id"):
        cur = self.conn.execute(f"SELECT * FROM {table} WHERE {keycol}=?", (key,))
        return cur.fetchone()

    def require_customer(self, cust_id):
        if not self._get("customers", cust_id):
            raise ValueError(f"客户ID关联校验失败: {cust_id} 不存在")

    # ---------- 客户 ----------
    def upsert_customer(self, d, role, task, basis):
        self.require_customer(d["cust_id"]) if self._get("customers", d["cust_id"]) else None
        old = self._get("customers", d["cust_id"])
        cols = ["cust_id","name","tier","value_priority","action_priority","risk_level","risk_tags",
                "amt_wan","orders","months","categories","repurchase","last_date","main_products",
                "research_status","demand_hypothesis","action_status","owner_role","evidence_level","source","note"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(
                f"INSERT INTO customers({','.join(cols)},created_at,updated_at) VALUES({','.join('?'*len(cols))},?,?)",
                vals + [now(), now()])
            self._log(d["cust_id"], "customers", "INSERT", None, d, role, task, basis)
        else:
            before = {c: old[c] for c in cols}
            sets = ",".join(f"{c}=?" for c in cols)
            self.conn.execute(f"UPDATE customers SET {sets},updated_at=? WHERE cust_id=?",
                              vals + [now(), d["cust_id"]])
            after = {c: d.get(c) for c in cols}
            self._log(d["cust_id"], "customers", "UPDATE", before, after, role, task, basis)
        self.conn.commit()

    # ---------- 订单（只读快照，不提供更新/删除接口） ----------
    def insert_orders(self, rows, role, task, basis):
        n = 0
        for r in rows:
            self.conn.execute(
                "INSERT INTO orders(order_id,cust_id,period,channel,product_l1,product_l2,amt,source,ro) VALUES(?,?,?,?,?,?,?,?,1)",
                (r["order_id"], r["cust_id"], r["period"], r["channel"], r["product_l1"], r["product_l2"], r["amt"], r["source"]))
            n += 1
        self._log("BULK", "orders", "IMPORT", None, f"{n} 行只读订单快照", role, task, basis)
        self.conn.commit(); return n

    # ---------- 商机 ----------
    def upsert_opp(self, d, role, task, basis):
        self.require_customer(d["cust_id"])
        old = self._get("opportunities", d["opp_id"], "opp_id")
        cols = ["opp_id","cust_id","source_date","demand","budget","stage","risk","verify_status",
                "owner_role","next_task","approval_status","source"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(
                f"INSERT INTO opportunities({','.join(cols)},created_at,updated_at) VALUES({','.join('?'*len(cols))},?,?)",
                vals + [now(), now()])
            self._log(d["opp_id"], "opportunities", "INSERT", None, d, role, task, basis)
        else:
            before = {c: old[c] for c in cols}
            self.conn.execute(f"UPDATE opportunities SET {','.join(f'{c}=?' for c in cols)},updated_at=? WHERE opp_id=?",
                              vals + [now(), d["opp_id"]])
            self._log(d["opp_id"], "opportunities", "UPDATE", before, d, role, task, basis)
        self.conn.commit()

    # ---------- 行动卡 ----------
    def upsert_card(self, d, role, task, basis):
        self.require_customer(d["cust_id"])
        old = self._get("action_cards", d["card_id"], "card_id")
        cols = ["card_id","cust_id","role","goal","history","main_category","demand_hypothesis","entry",
                "product_direction","questions","next_action","priority","expect_result","risk","exit_condition",
                "status","blocker","owner_role","permission","product_check","entity_check","approval_status",
                "source","feedback","review"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(
                f"INSERT INTO action_cards({','.join(cols)},created_at,updated_at) VALUES({','.join('?'*len(cols))},?,?)",
                vals + [now(), now()])
            self._log(d["card_id"], "action_cards", "INSERT", None, d, role, task, basis)
        else:
            before = {c: old[c] for c in cols}
            self.conn.execute(f"UPDATE action_cards SET {','.join(f'{c}=?' for c in cols)},updated_at=? WHERE card_id=?",
                              vals + [now(), d["card_id"]])
            self._log(d["card_id"], "action_cards", "UPDATE", before, d, role, task, basis)
        self.conn.commit()

    def update_card_status(self, card_id, status, result_note, role, task, basis, feedback=None, review=None):
        old = self._get("action_cards", card_id, "card_id")
        if not old: raise ValueError(f"行动卡不存在: {card_id}")
        self.require_customer(old["cust_id"])
        self.conn.execute("UPDATE action_cards SET status=?, feedback=COALESCE(?,feedback), review=COALESCE(?,review), updated_at=? WHERE card_id=?",
                          (status, feedback, review, now(), card_id))
        self._log(card_id, "action_cards", "STATUS_UPDATE", {"status": old["status"]}, {"status": status, "note": result_note}, role, task, basis)
        self.conn.commit()

    # ---------- SKU 核验 ----------
    def add_sku_check(self, d, role, task, basis):
        cols = ["check_id","card_id","category","sku","admission","supply_source","stock","price","qualification",
                "fulfill","evidence","auth_status","status","source"]
        vals = [d.get(c) for c in cols]
        self.conn.execute(f"INSERT OR REPLACE INTO sku_checks({','.join(cols)}) VALUES({','.join('?'*len(cols))})", vals)
        self._log(d["check_id"], "sku_checks", "UPSERT", None, d, role, task, basis)
        self.conn.commit()

    # ---------- Agent 任务 ----------
    def upsert_task(self, d, role, task, basis):
        old = self._get("agent_tasks", d["task_id"], "task_id")
        cols = ["task_id","role","title","status","result","related_cust","related_card","source"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(f"INSERT INTO agent_tasks({','.join(cols)},created_at,updated_at) VALUES({','.join('?'*len(cols))},?,?)",
                              vals + [now(), now()])
            self._log(d["task_id"], "agent_tasks", "INSERT", None, d, role, task, basis)
        else:
            self.conn.execute(f"UPDATE agent_tasks SET {','.join(f'{c}=?' for c in cols)},updated_at=? WHERE task_id=?",
                              vals + [now(), d["task_id"]])
            self._log(d["task_id"], "agent_tasks", "UPDATE", {"status": old["status"]}, {"status": d["status"]}, role, task, basis)
        self.conn.commit()

    # ---------- 异常 / 审批 ----------
    def upsert_alert(self, d, role, task, basis):
        # V34R 停采：默认不落库，仅留一条跳过审计，便于追溯
        if not RISK_COLLECT:
            self._log(d.get("alert_id"), "alerts", "SKIP(risk_collect=off)", None, d, role, task, basis)
            self.conn.commit()
            return {"skipped": True, "alert_id": d.get("alert_id"), "reason": "V3.4 起风险告警停采"}
        old = self._get("alerts", d["alert_id"], "alert_id")
        cols = ["alert_id","type","description","source","scope","method","owner","status","ruling"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(f"INSERT INTO alerts({','.join(cols)},created_at) VALUES({','.join('?'*len(cols))},?)", vals + [now()])
        else:
            self.conn.execute(f"UPDATE alerts SET {','.join(f'{c}=?' for c in cols)} WHERE alert_id=?", vals + [d["alert_id"]])
        self._log(d["alert_id"], "alerts", "UPSERT", None, d, role, task, basis)
        self.conn.commit()

    def upsert_approval(self, d, role, task, basis):
        # V34R 停采：默认不落库
        if not RISK_COLLECT:
            self._log(d.get("apr_id"), "approvals", "SKIP(risk_collect=off)", None, d, role, task, basis)
            self.conn.commit()
            return {"skipped": True, "apr_id": d.get("apr_id"), "reason": "V3.4 起审批队列停采"}
        cols = ["apr_id","obj","action","status","approver","period","receipt","source"]
        vals = [d.get(c) for c in cols]
        self.conn.execute(f"INSERT OR REPLACE INTO approvals({','.join(cols)}) VALUES({','.join('?'*len(cols))})", vals)
        self._log(d["apr_id"], "approvals", "UPSERT", None, d, role, task, basis)
        self.conn.commit()

    # ---------- V3.6 商品机会候选 ----------
    def upsert_opp_product(self, d, role, task, basis):
        self.require_customer(d["cust_id"])
        old = self._get("opportunity_products", d["opp_prod_id"], "opp_prod_id")
        cols = ["opp_prod_id","cust_id","source","existing_l1","existing_l2","order_cnt","amt",
                "repurchase","repurchase_ratio","candidate_cat","cat_evidence","evidence_level",
                "supply_status","risk","hypothesis","next_action","status","blocker","exit_condition",
                "owner_role","source_ref"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(
                f"INSERT INTO opportunity_products({','.join(cols)},created_at,updated_at) VALUES({','.join('?'*len(cols))},?,?)",
                vals + [now(), now()])
            self._log(d["opp_prod_id"], "opportunity_products", "INSERT", None, d, role, task, basis)
        else:
            self.conn.execute(f"UPDATE opportunity_products SET {','.join(f'{c}=?' for c in cols)},updated_at=? WHERE opp_prod_id=?",
                              vals + [now(), d["opp_prod_id"]])
            self._log(d["opp_prod_id"], "opportunity_products", "UPDATE", None, d, role, task, basis)
        self.conn.commit()

    # ---------- V3.6 匹配规则版本 ----------
    def upsert_rule_version(self, d, role, task, basis):
        old = self._get("match_rule_versions", d["version"], "version")
        cols = ["version","rule_scope","m1_rule","m2_rule","m3_rule","m0_rule","weights",
                "degrade_rule","status","change_note","changed_by","supersedes"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(
                f"INSERT INTO match_rule_versions({','.join(cols)},changed_at) VALUES({','.join('?'*len(cols))},?)",
                vals + [now()])
            self._log(d["version"], "match_rule_versions", "INSERT", None, d, role, task, basis)
        else:
            self.conn.execute(f"UPDATE match_rule_versions SET {','.join(f'{c}=?' for c in cols)},changed_at=? WHERE version=?",
                              vals + [now(), d["version"]])
            self._log(d["version"], "match_rule_versions", "UPDATE", None, d, role, task, basis)
        self.conn.commit()

    # ---------- V3.6 优先行动池 ----------
    def upsert_action_pool(self, d, role, task, basis):
        self.require_customer(d["cust_id"])
        old = self._get("action_pool", d["pool_id"], "pool_id")
        cols = ["pool_id","cust_id","opp_source","opp_type","evidence","hypothesis","risk",
                "next_action","owner_role","status","blocker","exit_condition","priority"]
        vals = [d.get(c) for c in cols]
        if old is None:
            self.conn.execute(
                f"INSERT INTO action_pool({','.join(cols)},created_at,updated_at) VALUES({','.join('?'*len(cols))},?,?)",
                vals + [now(), now()])
            self._log(d["pool_id"], "action_pool", "INSERT", None, d, role, task, basis)
        else:
            self.conn.execute(f"UPDATE action_pool SET {','.join(f'{c}=?' for c in cols)},updated_at=? WHERE pool_id=?",
                              vals + [now(), d["pool_id"]])
            self._log(d["pool_id"], "action_pool", "UPDATE", None, d, role, task, basis)
        self.conn.commit()

    # ---------- V3.6 匹配复核（保留初版等级，写入校准等级与依据） ----------
    def review_match(self, match_id, review_level, review_note, rule_version, role, task, basis):
        old = self._get("tender_matches", match_id, "match_id")
        if not old:
            raise ValueError(f"匹配记录不存在: {match_id}")
        self.conn.execute(
            "UPDATE tender_matches SET review_level=?, review_note=?, rule_version=?, reviewed_at=? WHERE match_id=?",
            (review_level, review_note, rule_version, now(), match_id))
        self._log(match_id, "tender_matches", "REVIEW",
                  {"match_level": old["match_level"]}, {"review_level": review_level}, role, task, basis)
        self.conn.commit()

    # ---------- 备份 ----------
    def backup(self, label="manual"):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        dst = os.path.join(BACKUP_DIR, f"ops_{label}_{ts}.db")
        self.conn.commit()
        shutil.copy2(self.db_path, dst)
        return dst

    # ---------- 快照导出（供中台页面读取） ----------
    def export_snapshot(self):
        def rows(table, order=""):
            cur = self.conn.execute(f"SELECT * FROM {table} {order}")
            return [dict(r) for r in cur.fetchall()]
        customers = rows("customers")
        orders = rows("orders")
        opps = rows("opportunities")
        cards = rows("action_cards")
        skus = rows("sku_checks")
        tasks = rows("agent_tasks")
        alerts = rows("alerts") if RISK_COLLECT else []
        approvals = rows("approvals") if RISK_COLLECT else []
        log = rows("audit_log ORDER BY log_id DESC LIMIT 200")
        category_dict = rows("category_dict ORDER BY l1,l2")
        product_stats = rows("product_stats ORDER BY amt DESC")
        category_month = rows("category_month ORDER BY period,l1,l2")
        customer_structure = rows("customer_structure")
        customer_profile = rows("customer_profile")
        tenders = rows("tenders ORDER BY publish_date DESC")
        tender_matches = rows("tender_matches ORDER BY match_level")
        opp_products = rows("opportunity_products ORDER BY amt DESC")
        rule_versions = rows("match_rule_versions ORDER BY version")
        action_pool = rows("action_pool ORDER BY priority")
        v37_profile = rows("v37_cust_profile")
        v37_inquiry = rows("v37_inquiry ORDER BY days_left DESC")
        v37_match = rows("v37_match")
        # V3.7 财年汇总（v37_orders 明细留库；金额按订单号去重，品类/纸品按商品行）
        v37 = {"jd": {"cnt": 0, "amt": 0.0}, "jw": {"cnt": 0, "amt": 0.0},
               "paper_rows": 0, "monthly": {}, "cats": {}}
        # 订单级（去重订单号，整单金额）
        for o in self.conn.execute("SELECT source,period,amount,order_code FROM v37_orders GROUP BY order_code"):
            key = "jd" if o["source"] == "JD京东" else "jw"
            v37[key]["cnt"] += 1; v37[key]["amt"] += max(o["amount"] or 0, 0)
            m = v37["monthly"].setdefault(o["period"] or "未知", {"amt": 0.0, "cnt": 0})
            m["amt"] += max(o["amount"] or 0, 0); m["cnt"] += 1
        # 商品行级（品类计数、纸品行）
        for o in self.conn.execute("SELECT channel_cat,paper_flag FROM v37_orders"):
            if o["paper_flag"]: v37["paper_rows"] += 1
            c = o["channel_cat"] or "未知"
            v37["cats"][c] = v37["cats"].get(c, 0) + 1
        v37["jd"]["amt"] = round(v37["jd"]["amt"], 2); v37["jw"]["amt"] = round(v37["jw"]["amt"], 2)
        v37["monthly"] = [{"period": k, "amt": round(v["amt"], 2), "cnt": v["cnt"]}
                          for k, v in sorted(v37["monthly"].items())]

        # ---------- 后台实取口径（backend_monthly，2026-12-02 重算回填） ----------
        backend = {"total": {"cnt": 0, "amt": 0.0, "finished_cnt": 0, "finished_amt": 0.0,
                             "intransit_cnt": 0, "intransit_amt": 0.0,
                             "canceled_cnt": 0, "canceled_amt": 0.0},
                   "monthly": [], "channels": [], "basis": ""}
        try:
            be_rows = rows("backend_monthly ORDER BY period,source")
        except sqlite3.OperationalError:
            be_rows = []
        be_chan = {}
        for r in be_rows:
            if r["source"] == "合计":
                backend["monthly"].append({
                    "period": r["period"], "cnt": r["order_cnt"] or 0,
                    "amt": round(r["amt"] or 0, 2),
                    "finished_cnt": r["finished_cnt"] or 0, "finished_amt": round(r["finished_amt"] or 0, 2),
                    "intransit_cnt": r["intransit_cnt"] or 0, "intransit_amt": round(r["intransit_amt"] or 0, 2),
                    "canceled_cnt": r["canceled_cnt"] or 0, "canceled_amt": round(r["canceled_amt"] or 0, 2),
                    "src": "batch"})
            else:
                s = r["source"] or ""
                # 合计类行、20261202 补齐行不进渠道拆分：补齐是否并入总额待核实（挂账），
                # 渠道合计须与后台总额对平，不得混入未核实批次。
                if "合计" in s or "补齐" in s:
                    continue
                if s.startswith("JD"):
                    key = "京东慧采"
                elif s.startswith("JW"):
                    key = "军网"
                else:
                    key = s
                ch = be_chan.setdefault(key, {"cnt": 0, "amt": 0.0})
                ch["cnt"] += r["order_cnt"] or 0; ch["amt"] += r["amt"] or 0
        # ---------- 当月行改由 V3.7 台账日更 ----------
        # 根因：backend_monthly 是一次性批次表，当月只有「合计」（12-02 快照）一行，
        # 之后的新批次写成「合计·xxx批次」，永远不等于「合计」→ 当月柱永远停在快照值。
        # 处理：历史月沿用批次值，**当月（monthly 里最大 period）改由 v37_orders 按 order_code
        # 去重聚合**，与晶体月线、V3.7 月度同一来源，保证同页两个 12 月数字一致。
        if backend["monthly"]:
            cur = max(m["period"] for m in backend["monthly"])
            q = self.conn.execute(
                "SELECT COUNT(DISTINCT order_code) c, COALESCE(SUM(amount),0) a "
                "FROM v37_orders WHERE period=?", (cur,)).fetchone()
            if q and q["c"]:
                st = self.conn.execute(
                    "SELECT "
                    " SUM(CASE WHEN status IN ('完成','已完成') THEN 1 ELSE 0 END) fc,"
                    " SUM(CASE WHEN status IN ('完成','已完成') THEN COALESCE(amount,0) ELSE 0 END) fa,"
                    " SUM(CASE WHEN status='已取消' THEN 1 ELSE 0 END) cc,"
                    " SUM(CASE WHEN status='已取消' THEN COALESCE(amount,0) ELSE 0 END) ca "
                    "FROM v37_orders WHERE period=?", (cur,)).fetchone()
                fc, fa = (st["fc"] or 0), (st["fa"] or 0.0)
                cc, ca = (st["cc"] or 0), (st["ca"] or 0.0)
                cnt, amt = q["c"], round(q["a"], 2)
                for m in backend["monthly"]:
                    if m["period"] == cur:
                        m.update({"cnt": cnt, "amt": amt,
                                  "finished_cnt": fc, "finished_amt": round(fa, 2),
                                  "canceled_cnt": cc, "canceled_amt": round(ca, 2),
                                  # 余下未发货/待发货/待收货/进行中/未标注统一计入在途，三项与总额对平
                                  "intransit_cnt": cnt - fc - cc,
                                  "intransit_amt": round(amt - fa - ca, 2),
                                  "src": "v37_live"})
                        break
        bt = backend["total"]
        for m in backend["monthly"]:
            bt["cnt"] += m["cnt"]; bt["amt"] += m["amt"]
            for f in ("finished", "intransit", "canceled"):
                bt[f + "_cnt"] += m[f + "_cnt"]; bt[f + "_amt"] += m[f + "_amt"]
        bt["amt"] = round(bt["amt"], 2)
        for f in ("finished", "intransit", "canceled"):
            bt[f + "_amt"] = round(bt[f + "_amt"], 2)
        backend["channels"] = [{"name": k, "cnt": v["cnt"], "amt": round(v["amt"], 2)}
                               for k, v in sorted(be_chan.items(), key=lambda kv: -kv[1]["amt"])]
        backend["basis"] = "G采通后台实取订单级口径（2026-04-01 至今，历史月为 2026-12-02 重算批次）；当月行按 V3.7 台账 order_code 去重日更，非月末值；与台账全渠道口径并列，不相加不相减"

        # ---------- 财年（4月-次年3月）月度序列 + 月度客户排行，供晶体月线 ----------
        fy_periods = []
        for i in range(12):
            m = 4 + i; yy = 2026
            if m > 12: m -= 12; yy += 1
            fy_periods.append(f"{yy}-{m:02d}")
        be_by_period = {b["period"]: b for b in backend["monthly"]}
        fy_monthly = []
        for p in fy_periods:
            b = be_by_period.get(p)
            if b:
                fy_monthly.append({"period": p, "has_data": True, **b})
            else:
                fy_monthly.append({"period": p, "has_data": False, "cnt": 0, "amt": 0.0,
                                   "finished_cnt": 0, "finished_amt": 0.0, "intransit_cnt": 0,
                                   "intransit_amt": 0.0, "canceled_cnt": 0, "canceled_amt": 0.0})
        cust_by_name = {c["name"]: c for c in customers if c["name"]}
        mc, seen = {}, set()
        for o in self.conn.execute("SELECT order_code,cust_id,customer_name,period,amount FROM v37_orders"):
            oc = o["order_code"]
            if oc in seen: continue
            seen.add(oc)
            p = o["period"] or "未知"
            name = o["customer_name"] or "未署名客户"
            g = mc.setdefault(p, {}).setdefault(name, {"name": name, "amt": 0.0, "cnt": 0,
                "repurchase": None, "main_products": "", "risk_tags": ""})
            g["amt"] += max(o["amount"] or 0, 0); g["cnt"] += 1
        fy_month_customers = {}
        for p, gmap in mc.items():
            rows_c = []
            for g in gmap.values():
                g["amt"] = round(g["amt"], 2)
                prof = cust_by_name.get(g["name"])
                if prof:
                    g["repurchase"] = prof["repurchase"]
                    g["main_products"] = prof["main_products"] or ""
                    g["risk_tags"] = prof["risk_tags"] or ""
                rows_c.append(g)
            rows_c.sort(key=lambda x: -x["amt"])
            fy_month_customers[p] = rows_c

        amt = sum(o["amt"] for o in orders if o["amt"] is not None and o["amt"] >= 0)
        kpi = {
            "cust_cnt": len(customers), "order_cnt": len(orders), "order_amt": round(amt, 2),
            "opp_cnt": len(opps), "card_cnt": len(cards),
            "card_done": sum(1 for c in cards if c["status"] in ("已完成", "已闭环")),
            "card_pending": sum(1 for c in cards if c["status"] not in ("已完成", "已闭环")),
            "blocked": sum(1 for c in cards if "阻断" in (c["status"] or "") or c["blocker"]),
            "approval_pending": sum(1 for a in approvals if a["status"] in ("待审批", "待申请", "未进入流程")),
            "check_pending": sum(1 for s in skus if "待核验" in (s["status"] or "")),
            "alert_open": sum(1 for a in alerts if a["status"] in ("待核", "部分待核", "待复核")),
        }
        series = {}
        for o in orders:
            p = o["period"] or "未知"
            series.setdefault(p, {"amt": 0.0, "cnt": 0})
            series[p]["amt"] += max(o["amt"] or 0, 0); series[p]["cnt"] += 1
        series = [{"period": k, "amt": round(v["amt"], 2), "cnt": v["cnt"]} for k, v in sorted(series.items())]

        chan, cat = {}, {}
        for o in orders:
            c = o["channel"] or "未知"; chan[c] = chan.get(c, 0) + 1
            k = o["product_l1"] or "未知"; cat[k] = cat.get(k, 0.0) + max(o["amt"] or 0, 0)
        channels = [{"name": k, "cnt": v} for k, v in sorted(chan.items(), key=lambda kv: -kv[1])]
        categories = [{"name": k, "amt": round(v, 2)} for k, v in sorted(cat.items(), key=lambda kv: -kv[1])]

        # ---------- 前端 dash 装配（首页/业绩视图读取的结构） ----------
        monthly_map = {}
        for o in orders:
            p = o["period"] or "未知"
            m = monthly_map.setdefault(p, {"amt": 0.0, "cnt": 0, "custs": set()})
            m["amt"] += max(o["amt"] or 0, 0); m["cnt"] += 1
            if o["cust_id"]:
                m["custs"].add(o["cust_id"])
        dash_monthly = [{"period": k, "amt": round(v["amt"], 2), "cnt": v["cnt"],
                         "cust_cnt": len(v["custs"]),
                         "aov": round(v["amt"] / v["cnt"], 2) if v["cnt"] else 0}
                        for k, v in sorted(monthly_map.items())]
        chan_map = {}
        for o in orders:
            c = o["channel"] or "未知"
            m = chan_map.setdefault(c, {"cnt": 0, "amt": 0.0})
            m["cnt"] += 1; m["amt"] += max(o["amt"] or 0, 0)
        dash_channel = [{"name": k, "cnt": v["cnt"], "amt": round(v["amt"], 2)}
                        for k, v in sorted(chan_map.items(), key=lambda kv: -kv[1]["amt"])]
        pos = [o for o in orders if o["amt"] is not None and o["amt"] >= 0]
        valid_amt = round(sum(o["amt"] for o in pos), 2)
        repurchase_cust = sum(1 for c in customers if (c["repurchase"] or 0) > 0)
        dash_kpi = dict(kpi)
        dash_kpi.update({"valid_cnt": len(pos), "valid_amt": valid_amt, "cust_cnt": len(customers),
                         "repurchase_cust": repurchase_cust, "opp_cnt": len(opps),
                         "aov": round(valid_amt / len(pos), 2) if pos else 0})
        dash_top = [{"name": c["name"], "amt_wan": c["amt_wan"], "orders": c["orders"]}
                    for c in customers]
        dash = {"kpi": dash_kpi, "monthly": dash_monthly, "channel": dash_channel,
                "category": categories, "top_customers": dash_top}

        snapshot = {
            "meta": {"generated_at": now(), "data_version": DATA_VERSION_PREFIX + "-" + now()[:10],
                     "risk_collect": RISK_COLLECT,
                     "source": "V3.1/V3.2 真实明细迁入 SQLite；原始订单只读；成本/毛利/库存未授权接入保持空态",
                     "deploy": "本地单用户中台；SQLite 为唯一可信数据源，snapshot.json 为只读展示导出"},
            "kpi": kpi, "series": series, "channels": channels, "categories": categories,
            "customers": sorted(customers, key=lambda c: -(c["amt_wan"] or 0)),
            "opportunities": opps, "cards": cards, "sku_checks": skus,
            "tasks": tasks, "alerts": alerts, "approvals": approvals, "audit_log": log,
            "category_dict": category_dict, "product_stats": product_stats,
            "category_month": category_month, "customer_structure": customer_structure,
            "customer_profile": customer_profile, "tenders": tenders, "tender_matches": tender_matches,
            "opp_products": opp_products, "rule_versions": rule_versions, "action_pool": action_pool,
            "v37_profile": v37_profile, "v37_inquiry": v37_inquiry, "v37_match": v37_match,
            "v37_summary": v37,
            "dash": dash, "backend": backend,
            "fy_monthly": fy_monthly, "fy_month_customers": fy_month_customers,
        }
        os.makedirs(os.path.dirname(SNAPSHOT_PATH), exist_ok=True)
        # 中间快照用紧凑序列化（去缩进空白），减小体积、加快下游解析；展示口径不变
        _sep = (",", ":")
        with open(SNAPSHOT_PATH, "w", encoding="utf-8") as fp:
            json.dump(snapshot, fp, ensure_ascii=False, separators=_sep)
        # file:// 下 script 标签可本地加载，避免 fetch 受限；data.js 为只读展示导出（legacy.html 仍依赖，保留）
        js_path = os.path.join(BASE, "data", "data.js")
        with open(js_path, "w", encoding="utf-8") as fp:
            fp.write("window.SNAPSHOT = " + json.dumps(snapshot, ensure_ascii=False, separators=_sep) + ";\n")
        return snapshot

if __name__ == "__main__":
    s = Store()
    snap = s.export_snapshot()
    print("快照导出完成：客户", len(snap["customers"]), "订单", len(snap["orders"]) if "orders" in snap else "-",
          "商机", len(snap["opportunities"]), "行动卡", len(snap["cards"]))
