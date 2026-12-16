# -*- coding: utf-8 -*-
"""02杨炒粉 组装 customer_evidence_20261215.json。
结论逐条附来源 URL / 本地表与 SQL / 查询时间；红冲段并入只读巡检结果。
"""
import json, datetime, os

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\work\20261215\02"
DB = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\data\ops.db"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

with open(os.path.join(BASE, "_redflush_extract.json"), encoding="utf-8") as f:
    redflush = json.load(f)

SQL_INTERNAL_CHECK = """
SELECT cust_id,name FROM customers WHERE name LIKE '%延安医院%' OR name LIKE '%浙大一院%'
 OR name LIKE '%附属第一医院%' OR name LIKE '%贵州省委%';
SELECT DISTINCT customer_name FROM v37_orders WHERE customer_name LIKE '%延安医院%'
 OR customer_name LIKE '%浙大一院%' OR customer_name LIKE '%附属第一医院%' OR customer_name LIKE '%贵州省委%';
SELECT o.cust_id,c.name FROM orders o LEFT JOIN customers c ON o.cust_id=c.cust_id
 WHERE c.name LIKE '%延安医院%' OR c.name LIKE '%浙大一院%' OR c.name LIKE '%附属第一医院%' OR c.name LIKE '%贵州省委%';
"""

def url(ref, accessed=now):
    return {"type": "url", "ref": ref, "accessed_at": accessed}

def local(table, sql, accessed=now):
    return {"type": "local_table", "ref": f"ops.db::{table}", "sql": sql.strip(), "queried_at": accessed}

prospects = [
    {
        "inq_id": "WEB-20261214-001",
        "buyer": "昆明市延安医院",
        "region": "云南昆明",
        "announcement_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm",
        "facts": [
            {"field": "单位性质", "value": "公立三级甲等综合医院，昆明医科大学附属延安医院、云南省心血管病医院；昆明市卫健委部门预算单位", "tier": "官方公开事实",
             "source": [url("https://www.kmyayy.com/#/south/article/detail/ZnvlkJjwLJmjPXvUc7WvacTlofDtfhMVzg8jlKWR5rLX6t"),
                        url("http://wsjkw.km.gov.cn/c/2026-03-11/5062910.shtml")]},
            {"field": "地址", "value": "昆明市盘龙区人民东路245号", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "项目编号", "value": "KMZC2026-G1-03418-YYZX-0781", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "标的", "value": "全院8类打印机456个规格型号耗材（硒鼓/粉盒/色带/墨水盒等）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "预算/最高限价", "value": "预算2,380,712.00元；最高限价1,967,159.83元（限价=预算82.63%）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "合同期", "value": "1年或累计结算达中标总额为止，分批供货按月据实结算", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "中小企业条款", "value": "非专门面向中小企业；符合工业行业划分的中小微企业享10%价格扣除", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "联合体/进口", "value": "不接受联合体；公告未列进口产品限制", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "采购平台/代理", "value": "云南省政府采购电子交易平台（政采云 zcygov.cn）；代理云南元大工程咨询有限责任公司", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "购标窗口/开标", "value": "购标2026-12-10至2026-12-18；投标截止及开标2026-12-31 08:30；需缴投标保证金（保函/转账等）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm")]},
            {"field": "历史耗材记录", "value": "2025-03-19官网复印机打印机耗材咨询会公告（硒鼓/墨盒/色带/粉盒）", "tier": "官方公开事实",
             "source": [url("https://www.kmyayy.com/#/south/article/detail/BBQnpUMYp5PyFzHeHkGHLScwQAc7e8NhB9wPbzpCa8xlqX")]},
            {"field": "采购意向", "value": "2026-03-07政采意向转载：同耗材项目预算238.0712万元（乙方宝转载，意向原文未回）", "tier": "第三方线索",
             "source": [url("https://www.yfbzb.com/inviteBid/detail/20260307_579846779.html")]},
            {"field": "复印纸专项合同记录", "value": "本轮公开检索未命中该院复印纸专项框架/配送合同公告", "tier": "未知/未公开",
             "source": []},
            {"field": "内部台账命中", "value": "customers/orders/v37_orders 无该单位客户记录或成交订单", "tier": "内部历史数据",
             "source": [local("customers/v37_orders/orders", SQL_INTERNAL_CHECK, redflush["query_time"])]},
        ],
        "admission_gates_unverified": [
            "我方主体工业行业中小企业规模分类与10%扣除资格（P-02主数据/规模权限未开通）",
            "456型号耗材与在售目录/品牌兼容度、进价与毛利（P-03商品权限未开通，待04核价）",
            "政采云云南供应商入库状态与CA有效性",
            "投标保证金/电子保函办理能力与时限",
            "办公打印耗材资质边界（公告未要求医疗器械经营资质，待招标文件复核）"
        ],
        "internal_history": {"found": False, "checked_tables": ["customers", "orders", "v37_orders"], "note": "无内部成交证据；不得推断已合作或有采购意向。"},
        "risks": [
            "限价压预算约17.4%，毛利空间以进价核价为前提（合理推断）",
            "456型号宽目录对备货与交期要求高，存在缺货风险（合理推断）",
            "历史成交对手方与院内决策链公开渠道未取得（未知）"
        ]
    },
    {
        "inq_id": "WEB-20261214-002",
        "buyer": "浙江大学医学院附属第一医院",
        "region": "浙江杭州",
        "announcement_url": "http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm",
        "facts": [
            {"field": "单位性质", "value": "省属公立三级甲等综合医院，行政主管浙江省卫健委，业务隶属浙江大学医学部；又名浙江省第一医院", "tier": "官方公开事实",
             "source": [url("https://www.zy91.com/general/detail"),
                        url("http://zy91.jkzj.cn/news/itemid-981.html")]},
            {"field": "地址", "value": "庆春院区：杭州市上城区庆春路79号", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "项目编号", "value": "330000263210150000772-0625-26217K62", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "标的", "value": "办公用品配送服务（清单详见采购内容及需求）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "预算/最高限价", "value": "300,000.00元（预算=限价）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "合同期", "value": "服务期1年，分批次零星供货，单价结算", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "中小企业条款", "value": "专门面向中小企业：服务全部由中小企业承接（监狱/残福视同小微）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "联合体/进口", "value": "接受联合体；不允许进口产品；无特定资格要求", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "采购平台/代理", "value": "政采云线上获取文件；代理浙江省国际技术设备招标有限公司", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "响应截止/保证金", "value": "响应截止及开启2026-12-22 09:00；不收磋商保证金", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261210_27857833.htm")]},
            {"field": "历史纸品记录1", "value": "2025-10-28官网复印纸框架协议(ZYYY2025-ZW070101)入围杭州联强纸业有限公司", "tier": "官方公开事实",
             "source": [url("https://www.zy91.com/content/default/193/9615")]},
            {"field": "历史纸品记录2", "value": "2025-11-01中国政府采购网：打印纸/中药包装纸配送服务中标杭州联强纸业373,725.00元", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/zbgg/202511/t20251101_25616554.htm")]},
            {"field": "采购意向", "value": "2026-08-12浙江政采网：2026年8-12月复印纸意向预算95万元，预留中小企业，预计2026年12月采购", "tier": "官方公开事实",
             "source": [url("https://zfcg.czt.zj.gov.cn/site/detail?articleId=OIdTMIJRAm+gEMgvShPioA==&parentId=600007")]},
            {"field": "内部台账命中", "value": "customers/orders/v37_orders 无该单位客户记录或成交订单", "tier": "内部历史数据",
             "source": [local("customers/v37_orders/orders", SQL_INTERNAL_CHECK, redflush["query_time"])]},
        ],
        "admission_gates_unverified": [
            "我方中小企业规模分类与《中小企业声明函》（硬门槛，P-02权限未开通）",
            "办公用品配送清单与我方目录/品牌/备货对碰；进口产品排除目录筛查",
            "政采云浙江供应商入库状态与CA有效性",
            "是否引入联合体（策略层，待03授权范围内评估，本轮不外联）",
            "现有在位纸品供应商为杭州联强纸业（公开成交，非我方）；本轮办公用品与复印纸框架边界以采购文件为准"
        ],
        "internal_history": {"found": False, "checked_tables": ["customers", "orders", "v37_orders"], "note": "无内部成交证据；不得推断已合作或有采购意向。"},
        "risks": [
            "30万元小额、1年零星供货，单笔规模有限；在位纸品供应商已形成竞争（合理推断）",
            "办公用品与纸张是否分设渠道，本轮是否含复印纸待采购文件核实（待验证假设）",
            "院内决策链与历史成交单价水平公开渠道未取得（未知）"
        ]
    },
    {
        "inq_id": "WEB-20261214-003",
        "buyer": "中共贵州省委办公厅",
        "region": "贵州贵阳",
        "announcement_url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm",
        "facts": [
            {"field": "单位性质", "value": "中共贵州省委综合办事机构（党委机关），正厅级；财政资金保障；内设26个机构", "tier": "官方公开事实",
             "source": [url("https://czt.guizhou.gov.cn/ztzl/gzsczzjxxgkzl/sygbmhdwczyjsjsgjf_40736/zggzswbgt/202509/P020250908347863337186.pdf")]},
            {"field": "地址", "value": "贵阳市南明区广顺路1号；采购单位电话0851-85895060", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "项目编号", "value": "财政编号GZSR2026-G115；交易编号P5200002026000G0G", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "标的", "value": "数码印刷机耗材及配件；核心产品黑色硒鼓（每套≥80万印/A4单面，5%覆盖率）；含佳能imagePRESS 10010系列配件", "tier": "官方公开事实",
             "source": [url("https://gz-gov-open-doc.oss-cn-gz-ysgzlt-d01-a.ltops.gzdata.com.cn/1171DL/open/77a46bc4-3e53-4d57-b645-af712866be43.pdf")]},
            {"field": "预算/最高限价", "value": "1,705,585.00元（预算=限价，标包1）", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "供货期", "value": "合同签订后5个工作日内完成供货", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "中小企业条款", "value": "专门面向中小企业（工业），须《中小企业声明函》；小微不再享10%价格扣除", "tier": "官方公开事实",
             "source": [url("https://gz-gov-open-doc.oss-cn-gz-ysgzlt-d01-a.ltops.gzdata.com.cn/1171DL/open/77a46bc4-3e53-4d57-b645-af712866be43.pdf")]},
            {"field": "联合体/进口", "value": "不接受联合体；不接受进口产品；本国产品成本占比≥80%享20%价格扣除", "tier": "官方公开事实",
             "source": [url("https://gz-gov-open-doc.oss-cn-gz-ysgzlt-d01-a.ltops.gzdata.com.cn/1171DL/open/77a46bc4-3e53-4d57-b645-af712866be43.pdf")]},
            {"field": "评标/资格审查", "value": "综合评分法；资格后审", "tier": "官方公开事实",
             "source": [url("https://gz-gov-open-doc.oss-cn-gz-ysgzlt-d01-a.ltops.gzdata.com.cn/1171DL/open/77a46bc4-3e53-4d57-b645-af712866be43.pdf")]},
            {"field": "采购平台/代理", "value": "贵州省公共资源交易中心网 ggzy.guizhou.gov.cn；代理贵州盛瑞工程管理有限公司；项目联系人王闻超/黎洁/胡丽娜，18048962254", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "购标窗口", "value": "2026-12-05至2026-12-14线上下载文件；截至2026-12-15已关闭", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "投标截止/开标", "value": "2026-12-25 09:30（贵州省公共资源交易中心）；投标保证金：是", "tier": "官方公开事实",
             "source": [url("http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261204_27815825.htm")]},
            {"field": "历史耗材记录1", "value": "2026-03-16硒鼓/彩色成像组件网上超市合同约42,116元、成交约6.0751万元（标找找转载，电话打码）", "tier": "第三方线索",
             "source": [url("https://www.biaozhaozhao.com/p/17200cb2f7fc1edbcac79a38a5db7294")]},
            {"field": "历史耗材记录2", "value": "2026-07-20硒鼓网上超市成交9.79万元，转载中标人贵州中世科技有限公司（诉责宝转载）", "tier": "第三方线索",
             "source": [url("https://www.suzebao.cn/zhongbiao/C3D1249E54214F388BFE901068F699F2.html")]},
            {"field": "历史耗材记录3", "value": "2026-10-21粉盒成交6,121.50元（奔图CTL-1100XK 14支；采招网转载，供应商打码）", "tier": "第三方线索",
             "source": [url("https://m.bidcenter.com.cn/news-4-448567569.html")]},
            {"field": "历史耗材记录4", "value": "2026-08-24政采云贵州在线询价A4纸/硒鼓等，硒鼓108盒×422元=45,576.00元；片段未标明采购人，是否为本单位待核", "tier": "第三方线索",
             "source": [url("https://zxxj.guizhou.zcygov.cn/bidding/detail?requisitionId=62026082401228986&type=BIDDING_COMPLETED")]},
            {"field": "复印纸专项合同记录", "value": "本轮公开检索未命中该单位复印纸/办公纸品专项框架合同公告", "tier": "未知/未公开", "source": []},
            {"field": "内部台账命中", "value": "customers/orders/v37_orders 无该单位客户记录或成交订单", "tier": "内部历史数据",
             "source": [local("customers/v37_orders/orders", SQL_INTERNAL_CHECK, redflush["query_time"])]},
        ],
        "admission_gates_unverified": [
            "购标窗口2026-12-14已关闭：未在窗口内获取文件者不具备投标资格；本轮是否已购标内部无记录，按不可投处理",
            "我方中小企业规模分类与《中小企业声明函》（工业，硬门槛，P-02权限未开通）",
            "硒鼓≥80万印规格、佳能imagePRESS系列配件供货匹配度、原装/兼容口径与备货（P-03未开通）",
            "本国产品成本占比≥80%证明；不接受进口产品的目录筛查",
            "贵州交易中心CA/供应商入库状态与保证金办理能力",
            "第三方历史成交线索须回贵州省公共资源交易中心/政采云贵州官方成交公告核验后才可作为客户历史依据"
        ],
        "internal_history": {"found": False, "checked_tables": ["customers", "orders", "v37_orders"], "note": "无内部成交证据；不得推断已合作或有采购意向。"},
        "risks": [
            "党委机关采购合规审查要求高；标的为数码印刷机专用耗材配件，非通用办公纸品，品类匹配度待核（合理推断）",
            "购标窗口已关闭，本轮大概率不可参与，不挂虚假活跃（阻断）",
            "归口处室、决策链与既有供应商公开渠道未取得（未知）"
        ]
    }
]

evidence = {
    "meta": {
        "task": "2026-12-15 交互调度 · 02杨炒粉公开客户研究",
        "role": "02杨炒粉·客户研究队员",
        "generated_at": now,
        "db_path": DB,
        "db_open_mode": "sqlite3 file:URI mode=ro; PRAGMA query_only=ON; 全程无写库操作",
        "authorization": "仅公开公告与内部只读台账；未联系客户/供应商/代理，未报价、未投标、未承诺供货/价格/交期",
        "fact_tier_legend": ["官方公开事实", "第三方线索", "内部历史数据", "合理推断", "待验证假设", "未知/未公开"],
        "internal_check_sql": SQL_INTERNAL_CHECK.strip()
    },
    "prospects": prospects,
    "redflush": {
        "identification": "成功",
        "summary": redflush["summary"],
        "customers": redflush["customers"],
        "records": redflush["records"],
        "evidence": {
            "db_path": DB,
            "open_mode": redflush["open_mode"],
            "detail_sql": redflush["records"][0]["sql"],
            "query_time": redflush["query_time"],
            "alert_ref": "alerts.A-05（7家含红冲记录客户，状态待核）；晨间扫描_20261215.md 第三节"
        },
        "blockers": redflush["blockers"],
        "not_identified": "「同号3组」未在本岗识别：视图 v_dedup_ambiguous 为同号多金额歧义记录（22行），属05去重复核范围，本轮未对同号分组定性。"
    }
}

out = os.path.join(BASE, "customer_evidence_20261215.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(evidence, f, ensure_ascii=False, indent=2)

print("written:", out)
print("prospects:", len(prospects), "| redflush customers:", len(redflush["customers"]), "| records:", len(redflush["records"]))
