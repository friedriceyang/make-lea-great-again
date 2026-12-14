# -*- coding: utf-8 -*-
"""
V3.5 模块二：客户主营业务智能分析
边界：未获公开资料检索授权（P-04 待申请），不伪造企业主营/行业；
- 地区仅从客户名称地名线索推断，主体主数据未核验，标待核；
- 事实=历史订单采购记录（真实）；推断=名称/品类弱线索；假设=潜在采购方向（未经客户确认）；未知=未获取项。
"""
import os, sys, re, sqlite3
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.5客户主营"

# 名称地名线索：城市级关键词优先于省级；仅识别名称中明确出现的地名，不推断未出现的城市
GEO_CITY = [
    ("哈尔滨", "黑龙江", "哈尔滨"), ("哈市", "黑龙江", "哈尔滨"),
    ("上海", "上海", "上海"), ("北京", "北京", "北京"),
    ("长沙", "湖南", "长沙"), ("武汉", "湖北", "武汉"), ("舟山", "浙江", "舟山"),
    ("长春", "吉林", "长春"), ("沈阳", "辽宁", "沈阳"), ("宿州", "安徽", "宿州"),
    ("曲靖", "云南", "曲靖"), ("荆门", "湖北", "荆门"),
]
GEO_PROV = [
    ("黑龙江", "黑龙江", "未知"), ("湖南", "湖南", "未知"), ("湖北", "湖北", "未知"),
    ("河南", "河南", "未知"), ("河北", "河北", "未知"), ("山东", "山东", "未知"),
    ("江苏", "江苏", "未知"), ("浙江", "浙江", "未知"), ("吉林", "吉林", "未知"),
    ("辽宁", "辽宁", "未知"), ("安徽", "安徽", "未知"), ("云南", "云南", "未知"),
]

def geo_of(name):
    for kw, prov, city in GEO_CITY:
        if kw in (name or ""):
            return prov, city, f"名称含城市‘{kw}’地名线索推断，未做主体主数据核验"
    for kw, prov, city in GEO_PROV:
        if kw in (name or ""):
            return prov, city, f"名称含省名‘{kw}’线索推断，城市未知，未做主体主数据核验"
    return "未知", "未知", "名称未识别到明确地名"

custs = [dict(r) for r in c.execute("SELECT cust_id,name,tier,amt_wan,orders,main_products,research_status,evidence_level FROM customers")]
for cu in custs:
    cid = cu["cust_id"]
    prov, city, geo_basis = geo_of(cu["name"])
    st = c.execute("SELECT top_l1,top_l2,combo,struct_type,expand_candidate FROM customer_structure WHERE cust_id=?", (cid,)).fetchone()
    top_l1 = st["top_l1"] if st else ""
    combo = st["combo"] if st else ""
    struct = st["struct_type"] if st else ""
    expand = st["expand_candidate"] if st else ""
    fact = f"历史采购：{cu['orders']}笔/{cu['amt_wan']}万；主要品类 {combo or '无记录'}"
    inference = f"客户类型按名称字号与采购品类弱推断为{top_l1}相关商贸/供应链主体，未做工商主体核验"
    hypothesis = f"潜在扩展方向：{expand}（内部交叉采购假设，未经客户确认，不认定为真实需求）"
    unknown = "企业工商主营、所属行业、注册地址、经营范围、联系人、主体资质均未获取；待P-02主体核验与公开资料授权"
    c.execute("""INSERT OR REPLACE INTO customer_profile
      (cust_id,province,city,geo_basis,industry,main_business,keywords,source,source_date,research_date,
       evidence_level,verify_status,fact_note,inference_note,hypothesis_note,unknown_note)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (cid, prov, city, geo_basis, "未知", "未知（未获公开资料检索授权，待主体核验）",
       combo, "V3.1交易明细+名称地名线索（无外部公开资料）", "2026-11-29", now(),
       cu["evidence_level"] or "待核", "待核（主体未核验）", fact, inference, hypothesis, unknown))

s._log("BULK", "customer_profile", "IMPORT", None, f"{len(custs)}户主营研究记录；事实/推断/假设/未知分标",
       "02杨炒粉", T, "无公开检索授权，主营与行业标未知；地区为名称推断待核；未伪造企业信息")
s.conn.commit()
print("客户主营记录:", c.execute("SELECT count(*) FROM customer_profile").fetchone()[0])
for r in c.execute("SELECT cust_id,province,city,verify_status FROM customer_profile WHERE province!='未知' LIMIT 20"):
    print(" ", tuple(r))
s.export_snapshot()
