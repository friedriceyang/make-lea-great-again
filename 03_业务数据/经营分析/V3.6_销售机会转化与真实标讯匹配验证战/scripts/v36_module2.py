# -*- coding: utf-8 -*-
"""
V3.6 战线二：客户主体与主营补全（02杨炒粉 / 05杨炒锅）
边界：P-02 主体核验待核、资源库2.0未导出、无公开资料检索授权；
- 仅从客户名称中明确出现的地名线索复核省/市，不推断未出现的城市；
- 行业、主营业务、工商主体、注册地址保持“未知/待核”，不虚构；
- 不把经营范围推断为采购需求；历史采购事实可追溯 orders。
"""
import os, sys, sqlite3
LIB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\lib"
sys.path.insert(0, LIB)
from store import Store, now

s = Store(); c = s.conn
T = "V3.6客户主体主营补全"

# 城市级关键词优先（名称明确出现城市/县级地名）
GEO_CITY = [
    ("哈尔滨", "黑龙江", "哈尔滨"), ("哈市", "黑龙江", "哈尔滨"), ("大庆", "黑龙江", "大庆"),
    ("绥化", "黑龙江", "绥化"),
    ("上海", "上海", "上海"), ("北京", "北京", "北京"),
    ("长沙", "湖南", "长沙"), ("武汉", "湖北", "武汉"), ("荆州", "湖北", "荆州"),
    ("荆门", "湖北", "荆门"),
    ("长春", "吉林", "长春"), ("吉林市", "吉林", "吉林"), ("通化", "吉林", "通化"),
    ("沈阳", "辽宁", "沈阳"), ("大连", "辽宁", "大连"),
    ("宿州", "安徽", "宿州"), ("曲靖", "云南", "曲靖"),
    ("南京", "江苏", "南京"), ("厦门", "福建", "厦门"),
    ("宜宾", "四川", "宜宾"),
    ("天津", "天津", "天津"),
    ("宁波", "浙江", "宁波"), ("舟山", "浙江", "舟山"),
    ("定州", "河北", "定州"), ("沧州", "河北", "沧州"), ("石家庄", "河北", "石家庄"),
    ("广州", "广东", "广州"), ("江门", "广东", "江门"), ("深圳", "广东", "深圳"),
    ("珠海", "广东", "珠海"), ("百色", "广西", "百色"),
    ("济南", "山东", "济南"), ("烟台", "山东", "烟台"), ("青岛", "山东", "青岛"),
    ("陵水", "海南", "陵水"), ("山丹", "甘肃", "山丹县"),
]
# 省级关键词（城市未命中再按省名）
GEO_PROV = [
    ("黑龙江", "黑龙江"), ("湖南", "湖南"), ("湖北", "湖北"), ("河南", "河南"),
    ("河北", "河北"), ("山东", "山东"), ("江苏", "江苏"), ("浙江", "浙江"),
    ("吉林", "吉林"), ("辽宁", "辽宁"), ("安徽", "安徽"), ("云南", "云南"),
    ("四川", "四川"), ("宁夏", "宁夏"), ("广西", "广西"), ("山西", "山西"),
    ("海南", "海南"), ("广东", "广东"), ("福建", "福建"), ("甘肃", "甘肃"),
]

def geo_of(name):
    for kw, prov, city in GEO_CITY:
        if kw in (name or ""):
            return prov, city, f"名称含城市/县‘{kw}’地名线索推断，未做主体主数据核验"
    for kw, prov in GEO_PROV:
        if kw in (name or ""):
            return prov, "未知", f"名称含省名‘{kw}’线索推断，城市未知，未做主体主数据核验"
    return "未知", "未知", "名称未识别到明确地名，地区待P-02主体核验"

upd = 0
rows = c.execute("SELECT cust_id,name,tier,amt_wan,orders,main_products,evidence_level FROM customers").fetchall()
for cu in rows:
    cid = cu["cust_id"]
    prov, city, basis = geo_of(cu["name"])
    old = c.execute("SELECT province,city,fact_note,evidence_level FROM customer_profile WHERE cust_id=?", (cid,)).fetchone()
    if not old:
        continue
    # 事实备注：分层 + 历史采购（真实），不写推断为需求
    fact = f"分层 {cu['tier'] or '未分层'}；历史采购 {cu['orders']}笔/{cu['amt_wan']}万；主要品类 {cu['main_products'] or '无记录'}"
    c.execute("""UPDATE customer_profile SET province=?,city=?,geo_basis=?,fact_note=?,
        evidence_level=?,research_date=?,source=?,unknown_note=? WHERE cust_id=?""",
        (prov, city, basis, fact, cu["evidence_level"] or old["evidence_level"] or "待核", now(),
         "V3.1交易明细+名称地名线索（V3.6复核；无外部公开资料）",
         "企业工商主营、所属行业、注册地址、经营范围、联系人、主体资质均未获取；待P-02主体核验与公开资料授权", cid))
    upd += 1

s._log("BULK", "customer_profile", "UPDATE", None,
       f"{upd}户地理字段复核；行业/主营/主体保持待核，未伪造", "02杨炒粉", T,
       "仅名称地名线索；公开资料未授权；主体核验以资源库2.0主数据为准")
s.conn.commit()

prov_n = c.execute("SELECT COUNT(*) FROM customer_profile WHERE province!='未知'").fetchone()[0]
city_n = c.execute("SELECT COUNT(*) FROM customer_profile WHERE city!='未知'").fetchone()[0]
print(f"复核 {upd} 户；省已知 {prov_n}；市已知 {city_n}")
print("=== 本轮新补省市样本 ===")
for r in c.execute("""SELECT p.cust_id,c.name,p.province,p.city FROM customer_profile p
 JOIN customers c ON p.cust_id=c.cust_id WHERE p.province!='未知' ORDER BY p.province,p.city"""):
    print(" ", tuple(r))
s.export_snapshot()
