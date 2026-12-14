# -*- coding: utf-8 -*-
"""V3.7 阶段三：询比项目筛选（截止>5天）、纸品识别、客户-项目匹配。
口径：基准日 2026-11-29；days_left=截止日期-基准日；>5 天即 deadline >= 2026-12-05。
合规：未获 P-04 公开检索授权，仅用平台内询比单；匹配等级不代表真实需求/授权/可投标。"""
import json, os, sqlite3, datetime, re, sys, collections

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7_财年订单画像与投标匹配战"
DATA = os.path.join(BASE, "data")
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB); import store as _store; _store.Store()

TODAY = datetime.date(2026, 11, 29)
THRESHOLD = TODAY + datetime.timedelta(days=6)  # 严格 >5 天：deadline >= 2026-12-05

inq = json.load(open(os.path.join(DATA, "v37_inquiry_open.json"), encoding="utf-8"))["list"]

PAPER_KW = ["复印纸", "打印纸", "白纸", "办公用纸", "办公耗材", "复印耗材"]
PAPER_EX = ["图纸", "绘图", "CAD", "工程图纸", "标段", "高速"]
ENG_KW = ["钢板", "钢材", "镀锌", "五金", "卫浴", "灯具", "壁灯", "灭火器", "夹轨器", "液压",
          "电缆", "管材", "水泥", "砂石", "螺栓", "锚栓", "毛巾架", "钢筋", "钢管", "扣件",
          "桥架", "阀门", "水泵", "砂石料", "混凝土", "石材", "木材", "脚手架"]
OFFICE_KW = ["电脑", "打印机", "办公设备", "文具", "办公耗材", "桌椅"]

PROV = ["广东", "广西", "云南", "浙江", "江苏", "黑龙江", "吉林", "辽宁", "湖北", "湖南",
        "四川", "海南", "北京", "上海", "山东", "山西", "安徽", "福建", "陕西", "甘肃",
        "青海", "新疆", "内蒙古", "河北", "河南", "江西", "天津", "重庆", "贵州", "宁夏", "西藏"]

def parse_date(s):
    try: return datetime.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S").date()
    except Exception: return None

def classify(text):
    if any(k in text for k in PAPER_KW) and not any(k in text for k in PAPER_EX): return "纸品办公"
    if any(k in text for k in ENG_KW): return "工程物资"
    if any(k in text for k in OFFICE_KW): return "办公设备"
    return "其他"

def prov_of(addr):
    for p in PROV:
        if p in (addr or ""): return p
    return ""

con = sqlite3.connect(DB); con.row_factory = sqlite3.Row
con.execute("DELETE FROM v37_inquiry")
con.execute("DELETE FROM v37_match")

profiles = {r["cust_id"]: dict(r) for r in
            con.execute("SELECT cust_id,name,region,cats_json,strategy_tag,fy_order_amt FROM v37_cust_profile")}

in_rows, long_rows, paper_rows = [], [], []
for it in inq:
    dl = parse_date(it["deadline"])
    days = (dl - TODAY).days if dl else None
    text = f"{it['name']} {it['remark']} {it['detail']}"
    cat = classify(text)
    paper = 1 if cat == "纸品办公" else 0
    prov = prov_of(it["addr"])
    con.execute(
        "INSERT INTO v37_inquiry(inq_id,no,name,buyer,province,city,pub,deadline,days_left,src,"
        "budget,address,contact,phone,remark,paper_flag,paper_kind,cat_key,status) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (f"V37-I{it['id']}", it["no"], it["name"], it["unit"], prov, "",
         it["pub"], it["deadline"], days, it["src"],
         float(it["budget"]) if it["budget"] else None, it["addr"], it["contact"],
         it["phone"], it["remark"], paper, "复印纸/打印纸" if paper else "",
         cat, "进行中"))
    row = dict(inq_id=f"V37-I{it['id']}", no=it["no"], name=it["name"], buyer=it["unit"],
               days=days, cat=cat, paper=paper, prov=prov, addr=it["addr"],
               budget=it["budget"], deadline=it["deadline"])
    in_rows.append(row)
    if days is not None and dl >= THRESHOLD: long_rows.append(row)
    if paper: paper_rows.append(row)

# ---- 匹配 ----
# 规则：纸品办公项目 → 按地域 + 历史纸品/品类找客户；工程物资 → M0 不匹配（电商分销非工程大宗）。
match_cnt = 0
for row in long_rows:
    if row["cat"] == "纸品办公":
        # 优先已有纸品采购客户，地域其次
        cands = [(cid, p) for cid, p in profiles.items()
                 if p["strategy_tag"] == "已有纸品采购·复购主推"]
        for cid, c in cands[:3]:
            match_level = "M2" if (row["prov"] and row["prov"] in (c["region"] or "")) else "M3"
            con.execute(
                "INSERT INTO v37_match(match_id,inq_id,cust_id,match_level,reason,dim_geo,dim_category,"
                "dim_history,status,note,matched_at,source) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (f"V37-M{match_cnt:04d}", row["inq_id"], cid,
                 match_level, "纸品办公项目，历史有纸品采购记录", row["prov"], "纸品", "历史纸品采购",
                 "待核验", "内部匹配假设，未联系客户、未报价；主体/供货/资质待核验",
                 datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "平台询比单"))
            match_cnt += 1
    else:
        # 工程物资/其他：与现有电商分销客户主营不匹配，记 M0 留痕
        con.execute(
            "INSERT INTO v37_match(match_id,inq_id,cust_id,match_level,reason,dim_geo,dim_category,"
            "dim_history,status,note,matched_at,source) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"V37-M{match_cnt:04d}", row["inq_id"], None, "M0",
             f"截止>5天项目属「{row['cat']}」，现有客户主营居家/3C/户外/工业品小件分销，无工程大宗供货证据",
             row["prov"], row["cat"], "无对应历史采购", "不匹配",
             "不纳入投标候选；外部公开标讯检索受 P-04 授权阻断，待授权后补充",
             datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "平台询比单"))
        match_cnt += 1

# 阻断说明留痕（无具体项目）
con.execute(
    "INSERT INTO v37_match(match_id,inq_id,cust_id,match_level,reason,dim_geo,dim_category,"
    "dim_history,status,note,matched_at,source) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
    ("V37-MBLOCK", "P-04", None, "M0", "外部公开招标/政采公告检索未授权（P-04 待申请）",
     "—", "—", "—", "阻断", "本轮仅覆盖平台内 741 条进行中询比单；公开标讯待授权后检索补充",
     datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "授权状态留痕"))
con.commit()

# ---- 汇总核对 ----
by_cat = collections.Counter(r["cat"] for r in long_rows)
print("基准日", TODAY, "截止阈值(>=)", THRESHOLD)
print("进行中询比单", len(in_rows), " 截止>5天", len(long_rows), " 纸品关键词命中", len(paper_rows))
print(">5天项目品类分布:", dict(by_cat))
print("\n=== 截止>5天项目清单 ===")
for r in sorted(long_rows, key=lambda x: -(x["days"] or 0)):
    print(f"剩余{r['days']:>3}天 [{r['cat']}] {r['name'][:28]} | {r['buyer'][:20]} | {r['prov']}")
print("\n=== 纸品关键词命中（全量进行中）===")
for r in paper_rows:
    print(f"剩余{r['days']}天 [{r['cat']}] {r['name'][:30]} | {r['buyer'][:18]}")
print("\n匹配记录", match_cnt + 1)
con.close()
