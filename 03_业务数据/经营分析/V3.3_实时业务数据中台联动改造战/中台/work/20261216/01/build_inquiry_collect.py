# -*- coding: utf-8 -*-
"""2026-12-16 01杨炒面 个人版标讯台账生成（只读 ops.db，不回写业务表）"""
import json, sqlite3, os
from datetime import datetime

Z = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = Z + r"\data"
DB = DATA + r"\ops.db"
DATE = "20261216"
BASE = datetime(2026, 12, 16)
NOW = datetime(2026, 12, 16, 9, 45)
TODAY_ISO = "2026-12-16"

def parse_dt(s):
    if not s:
        return None
    s = str(s).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:len(datetime(2026,1,1).strftime(fmt))], fmt)
        except ValueError:
            continue
    return None

prev = json.load(open(DATA + r"\inquiry_collect_20261215.json", encoding="utf-8"))

# 1) 存量询比：只读库内最新字段，按 12-16 重算 days_left / expired
con = sqlite3.connect("file:" + DB + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
db_rows = {r["inq_id"]: dict(r) for r in con.execute("SELECT * FROM v37_inquiry")}
meta_db = dict(con.execute("select count(*) c, max(pub) m from v37_inquiry").fetchone())
con.close()

existing_valid, existing_expired = [], []
for q in prev.get("existing_filtered", []):
    src = db_rows.get(q["inq_id"], q)
    dl = src.get("deadline") or q.get("deadline")
    dt = parse_dt(dl)
    days_left = (dt.date() - BASE.date()).days if dt else None
    expired = bool(dt and dt < NOW)
    row = dict(q)
    row.update({
        "province": src.get("province") or q.get("province") or "未知",
        "buyer": src.get("buyer") or q.get("buyer") or "未知采购单位",
        "pub": src.get("pub") or q.get("pub") or "",
        "deadline": dl or "",
        "days_left": days_left if days_left is not None else q.get("days_left"),
        "budget": src.get("budget") or q.get("budget") or 0,
        "cat_key": src.get("cat_key") or q.get("cat_key") or "其他",
        "status": src.get("status") or q.get("status") or "进行中",
        "expired": expired,
        "contact": "", "phone": "",
    })
    (existing_expired if expired else existing_valid).append(row)

# 2) web 条目：继承 12-15，按今日重分有效/过期；应用汕头更正
web_valid, web_expired = [], []
for q in prev.get("web_collected", []):
    row = dict(q)
    if row["inq_id"] == "WEB-20261212-003":
        # 12-14 更正公告：投标截止 12-24 09:00 → 12-30 09:00
        row["deadline_prev"] = row.get("deadline")
        row["deadline"] = "2026-12-30 09:00"
        row["remark"] = (str(row.get("remark", "")) +
                         " 【12-16 更正】12-14 18:26 更正公告（第一次）：投标文件提交截止及开标由 2026-12-24 09:00 顺延至 2026-12-30 09:00；删除“原装”表述、放宽来源标识与移动硬盘参数要求；原公告 12-03，编号HS26ZC129（A）。已按新截止更新台账。")
    dt = parse_dt(row.get("deadline"))
    expired = bool(dt and dt < NOW)
    row["expired"] = expired
    row["days_left"] = (dt.date() - BASE.date()).days if dt else row.get("days_left")
    (web_expired if expired else web_valid).append(row)

for q in prev.get("web_expired", []):
    row = dict(q)
    row["expired"] = True
    web_expired.append(row)

# 3) 当日回原文核验新增（5 条）
web_new = [
 {
  "inq_id": "WEB-20261216-001",
  "name": "涿鹿县人民政府办公室办公用品零星定点供货公开征集",
  "buyer": "涿鹿县人民政府办公室", "province": "河北", "city": "张家口",
  "pub": "2026-12-14", "deadline": "2026-12-21 09:00", "deadline_type": "响应文件提交截止",
  "budget": 0, "cat_key": "办公用品/耗材",
  "source_platform": "涿鹿县人民政府官网",
  "source_url": "http://www.zjkzl.gov.cn/single/14/50648.html",
  "collected_at": TODAY_ISO + " 09:45",
  "verify_state": "已核验·准入待核",
  "remark": "编号ZFBZJ2026-N01；限额以下小额采购公开比价定点（依冀财采〔2024〕17号及单位内控，不适用财政部令第110号框架规则）；采购范围日常低值办公耗材（不含省级统一框架协议品目），设各品类单价上限、不承诺采购数量、按实际订单结算，合同期1年；获取征集文件 12-14 至 12-18 工作日 9:00-12:00/14:00-17:00（涿鹿县人民政府办公室行政科）；响应文件截止 2026-12-21 09:00，盖章报价单+营业执照复印件+信用记录截图+配送售后承诺发至 zlxzfb@126.com；资格：独立承担民事责任能力及相应供货经营范围、非失信名单、鼓励中小企业自愿声明；不接受联合体、不收保证金；联系人 韦科长 0313-6521102。公告未列专项资质，LEA经营范围与单价上限匹配待核，不记可投。",
  "expired": False,
 },
 {
  "inq_id": "WEB-20261216-002",
  "name": "咸阳市关于2026-2027年复印纸框架协议采购项目（第1次）征集",
  "buyer": "咸阳市政府采购中心", "province": "陕西", "city": "咸阳",
  "pub": "2026-12-14", "deadline": "2027-01-06 09:30", "deadline_type": "响应文件提交截止",
  "budget": 0, "cat_key": "办公纸品/耗材",
  "source_platform": "中国政府采购网陕西分网",
  "source_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261214_27873264.htm",
  "collected_at": TODAY_ISO + " 09:45",
  "verify_state": "已核验·准入待核",
  "remark": "征集编号K6104012026000004；封闭式框架协议（第1次），适用陕西省所属采购单位，框架期1年；采购内容：A3复印纸70g白色限价58元/包、A4复印纸70g白色限价30元/包、A4复印纸75g白色限价32元/包（公告采购内容表包号列为1/3/4）；获取征集文件 2026-12-15 至 2026-12-29（陕西省政府采购综合管理平台框架协议电子化采购系统）；响应文件提交截止及开启 2027-01-06 09:30；资格：政府采购法第二十二条 + 货物框架入围供应商须为入围产品生产厂家或生产厂家唯一授权供应商，不接受联合体；需陕西平台注册及CA签章，技术支持029-96702；联系人 钟女士/李先生 029-33370217。公告未列其他资质，唯一授权与CA待核，不记可投。",
  "expired": False,
 },
 {
  "inq_id": "WEB-20261216-003",
  "name": "云浮市人力资源和社会保障局办公用品、电脑耗材2027年度协议供应询价采购",
  "buyer": "云浮市人力资源和社会保障局", "province": "广东", "city": "云浮",
  "pub": "2026-12-11", "deadline": "2026-12-22 17:30", "deadline_type": "报价截止",
  "budget": 150000, "cat_key": "办公用品/耗材",
  "source_platform": "云浮市人民政府（云浮市人力资源和社会保障局）",
  "source_url": "https://www.yunfu.gov.cn/yfrsj/gkmlpt/content/2/2062/post_2062267.html",
  "collected_at": TODAY_ISO + " 09:45",
  "verify_state": "已核验·准入待核",
  "remark": "公告未列项目编号；公开询价，办公用品预算约5万元、电脑耗材预算约10万元（合计约15万元，预算按实际发生量结算）；合同期 2027-01-01 至 2027-12-31；报价截止 2026-12-22 17:30，按附件报价表逐项报价并盖公章，递交或邮寄至云浮市区星岩三路30号云浮市人社局五楼502室；资格：合法经营范围且能开正规发票、政府采购法第二十二条、非失信被执行人/重大税收违法/政府采购严重违法失信名单、不接受联合体或转包分包；评审按报价合计平均值由低到高、最低者为中标供应商；联系人 冯小姐 0766-8811901。公告未列专项资质，不记可投。",
  "expired": False,
 },
 {
  "inq_id": "WEB-20261216-004",
  "name": "北京市通州区打印耗材采购项目（公开招标）",
  "buyer": "北京市通州区人民政府（本级）", "province": "北京", "city": "通州",
  "pub": "2026-12-10", "deadline": "2026-12-31 09:00", "deadline_type": "投标截止",
  "budget": 400000, "cat_key": "办公纸品/耗材",
  "source_platform": "北京市政府采购网",
  "source_url": "http://www.ccgp-beijing.gov.cn/xxgg/qjxxgg/qjzbgg/2026/12/e7cb69d6617d4e3f9ac9fbac3aa5fdab.htm",
  "collected_at": TODAY_ISO + " 09:45",
  "verify_state": "已核验·准入待核",
  "remark": "项目编号11011226210200023770-XM001；公开招标，预算及最高限价40万元，01包打印耗材（匹配型号日常办公打印耗材），合同期至2027-12-31、框架供货按实结算、不承诺固定总量；获取招标文件 2026-12-11 至 2026-12-17（北京市政府采购电子交易平台，需CA数字证书或电子营业执照，CA热线010-58511086，技术支持010-86483801）；投标截止及开标 2026-12-31 09:00；资格：政府采购法第二十二条、不专门面向中小企业预留、其他特定资格要求无、不接受联合体；综合评分法；采购人 胡老师 010-69533146；代理 中咨华源（北京）咨询有限公司 010-61351371。北京平台CA与耗材品目授权待核，不记可投。",
  "expired": False,
 },
 {
  "inq_id": "WEB-20261216-005",
  "name": "重庆川仪自动化股份有限公司项目部季度劳保询比采购",
  "buyer": "重庆川仪自动化股份有限公司", "province": "重庆", "city": "重庆",
  "pub": "2026-12-11", "deadline": "2026-12-16 10:00", "deadline_type": "响应文件递交截止",
  "budget": 0, "cat_key": "劳保防护",
  "source_platform": "国机集团电子采购平台",
  "source_url": "https://epp.sinomach.com.cn/cgzq/002001/20261211/0c8f0963-ef0c-488c-9a32-93c373aa8157.html",
  "collected_at": TODAY_ISO + " 09:45",
  "verify_state": "已核验·准入待核",
  "remark": "采购编号GJZB20261210083；询比采购，项目部季度劳保，报价总价按 合计总价/季度/人×200人×4季度，每季度据实结算，资金来源自筹；采购文件获取 12-11 16:00 至 12-16 10:00，响应文件递交截止及开标 2026-12-16 10:00（国机集团电子采购平台加密上传，需平台注册并提前登录开标大厅）；联系人 陈晓容 13364015344。今日10:00截止且平台注册未办，来不及参与，仅留证，不记可投。",
  "expired": False,
 },
]
web_valid.extend(web_new)

# 4) 线索层（不计商机数）
leads = []
for q in prev.get("web_leads", []):
    row = dict(q)
    if row["inq_id"] == "LEAD-20261212-001":
        row["deadline"] = "2026-12-15 18:00"
        row["verify_state"] = "线索·征求意见已结束"
        row["name"] = "广西2027年度复印纸框架协议联合征集（33包）征求意见（12-10至12-15 18:00已结束，正式公告未发）"
    leads.append(row)
leads += [
 {
  "inq_id": "LEAD-20261216-001",
  "name": "孝感市直行政事业单位通用办公设备及办公耗材集中采购项目（电脑、打印机）征求意见",
  "buyer": "孝感市机关事务服务中心本级（代理：孝感市政府采购中心）",
  "province": "湖北", "city": "孝感",
  "deadline": "2026-12-16",
  "cat_key": "框架/政策",
  "verify_state": "线索·征求意见今日截止",
  "source_url": "https://www.ccgp-hubei.gov.cn/notice/202612/notice_92ed81b5b3cf417198950dd079a9245f.html",
 },
 {
  "inq_id": "LEAD-20261216-002",
  "name": "重庆川仪速达仪器仪表分公司2026年三、四季度劳保采购询比（转载源，原文截止待核）",
  "buyer": "重庆川仪自动化股份有限公司速达仪器仪表分公司",
  "province": "重庆", "city": "重庆",
  "deadline": "2026-12-16 14:00",
  "cat_key": "劳保防护",
  "verify_state": "线索·转载待复核",
  "source_url": "https://www.yfbzb.com/inviteBid/detail/20261209_655793629.html",
 },
]

caliber = {
 "total": len(existing_valid) + len(existing_expired),
 "existing_valid": len(existing_valid),
 "existing_expired": len(existing_expired),
 "web_valid": len(web_valid),
 "web_expired": len(web_expired),
 "web_new_today": len(web_new),
 "leads": len(leads),
 "db_all_total": meta_db["c"],
 "db_v37_inquiry_max_pub": meta_db["m"],
 "note": "existing_*为相关性过滤集170条按2026-12-16重算；WEB旧条目为近日核验滚动沿用并应用汕头更正；本轮新回原文5条均准入待核、可投0；另接续12-15台账中1条已过期自动移入过期。",
}
doc = {
 "meta": {
  "generated_at": "2026-12-16 09:45",
  "owner": "01杨炒面（个人版炒面日报定时任务）",
  "baseline_date": "2026-12-16",
  "scope": "全国盘；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件、框架协议",
  "inherited_from": "inquiry_collect_20261215.json",
  "db_write": {"mode": "read_only", "inserted": 0, "reason": "个人版日报任务明确要求只读 ops.db，不回写业务表、不跑 export/build/verify、不改 index 与夜城成品"},
  "personal_edition": True,
  "git_commit": False,
  "corrections_applied": [
    {"inq_id": "WEB-20261212-003", "field": "deadline", "from": "2026-12-24 09:00", "to": "2026-12-30 09:00", "basis": "12-14 更正公告（第一次）"}
  ],
  "dedup_note": "本轮新核验条目按 URL＋采购单位＋项目名比对，与12-15台账无重复；咸阳框采与湖南框采为不同征集人/项目，分别保留。",
 },
 "caliber": caliber,
 "existing_filtered": existing_valid + existing_expired,
 "existing_valid": existing_valid,
 "existing_expired": existing_expired,
 "web_collected": web_valid,
 "web_expired": web_expired,
 "web_leads": leads,
}
out = DATA + r"\inquiry_collect_" + DATE + ".json"
json.dump(doc, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", out)
print("caliber:", json.dumps(caliber, ensure_ascii=False))
print("expired web:", [(x["inq_id"], x["deadline"]) for x in web_expired])
print("valid web:", [(x["inq_id"], x["deadline"], x.get("days_left")) for x in web_valid])