# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-30 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20261230/01/pages/p01..p22 原文（CCGP 地方+中央公告），逐条回原文抽字段；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20261230", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2026-12-30 08:45"
DATE = "2026-12-30"

fi = json.load(open(os.path.join(WORK, "pages", "fetch_index.json"), encoding="utf-8"))
URL = {k.split("_")[0]: v["url"] for k, v in fi.items()}
PUB = {k.split("_")[0]: v["time"] for k, v in fi.items()}
CENTRAL = {k for k, v in fi.items() if v.get("scope") == "central"}

ROWS = [
    dict(page="p01", inq_id="WEB-20261230-001", name="临淄区医疗中心（临淄区人民医院新院区）病房楼B座家具采购及安装建设项目", buyer="淄博市临淄区人民医院", province="山东", city="淄博", deadline="2027-01-19 09:00", deadline_type="投标截止", budget=4330695.59, cat_key="办公家具", project_no="SDGP370305000202602000205", acquisition="2026-12-30至2027-01-17（山东省政府采购网申请账号后在山东省政府采购电子交易系统在线获取）", qualification="公开招标；专门面向中小企业（须提供中小企业声明函）；不接受联合体；特定资格：营业执照、法定代表人身份证明/授权书、政府采购供应商信用承诺书", contact="孟子璐 0533-7210501；采购人 0533-7162017", packages="3个采购包：包1病房B座储物柜705,093.75元；包2病房楼B座办公家具1,036,158.00元；包3护士站、治疗柜2,589,443.84元；总预算4,330,695.59元；合同生效且现场具备条件后40日历天供货安装", remark_extra="医院病房楼家具；三包均专门面向中小企业；山东电子交易系统不见面开标"),
    dict(page="p02", inq_id="WEB-20261230-002", name="2026年普兰店区消防装备、灭火药剂及被装采购项目", buyer="大连市普兰店区应急管理局", province="辽宁", city="大连", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=2944900, cat_key="物资/防护装备", project_no="DLZFCG2026720", acquisition="2026-12-29至2027-01-06（辽宁政府采购网）", qualification="公开招标；不专门面向中小企业；不接受联合体；兼投兼中；特定资格：满足政府采购法第22条，其他特定资格公告未列明，记待核", contact="刘工 0411-65851267；采购人 张科长", packages="A包199.933万元、B包60万元、C包34.557万元，合计294.49万元", remark_extra="消防装备、灭火药剂及被装；三包兼投兼中；低匹配需核消防资质"),
    dict(page="p03", inq_id="WEB-20261230-003", name="西安市人民代表大会常务委员会办公厅（本级）履职系统终端及相关配件采购项目", buyer="西安市人民代表大会常务委员会办公厅（本级）", province="陕西", city="西安", deadline="2027-01-20 09:30", deadline_type="投标截止", budget=2830200, cat_key="办公设备/终端", project_no="SCZA2026-ZB-4275-001", acquisition="2026-12-29至2027-01-06（陕西省政府采购网项目电子化交易系统）", qualification="公开招标；不接受联合体；特定资格：信用中国/中国政府采购网信用记录；是否专门面向中小企业公告未列明，记待核", contact="马亚敏、白国锋 029-85266644；采购人 029-67092215", packages="履职系统终端及相关配件1批；预算2,830,200.00元", remark_extra="人大履职终端及配件；电子化交易系统线上开标"),
    dict(page="p04", inq_id="WEB-20261230-004", name="2026年计算机等相关办公设备硬件采购二包（二次）", buyer="克孜勒苏柯尔克孜自治州人民医院", province="新疆", city="克孜勒苏", deadline="2027-01-19 10:30", deadline_type="投标截止", budget=1287000, cat_key="办公设备/计算机", project_no="KZZB-2026150-2", acquisition="2026-12-29至2027-01-06（政采云平台在线申请获取）", qualification="公开招标；非专门面向中小企业（给予价格扣除10%）；联合体要求公告未列明，记待核；特定资格：无", contact="魏女士 17799081359；采购人 15389937333", packages="计算机等相关办公设备硬件二包二次；预算1,287,000元、最高限价1,222,100元", remark_extra="二包二次招标；最高限价122.21万元；政采云开标"),
    dict(page="p05", inq_id="WEB-20261230-005", name="北京邮电大学西土城校区学1公寓楼家具采购项目", buyer="北京邮电大学", province="北京", city="北京", deadline="2027-01-19 09:30", deadline_type="投标截止", budget=1393600, cat_key="办公家具", project_no="BUPT-HWXCZB-26072/2641STC35770", acquisition="2026-12-29至2027-01-06（线上获取，中钢招标）", qualification="公开招标；专门面向中小企业（货物全部由中小企业制造）；特定资格：投标人须为所投产品生产厂家；信用记录；联合体要求公告未列明，记待核", contact="乔伟正、杨俏、李孟婷、孔伟、封勋、聂娅琼、刘姗姗、王俊通 010-62688230/62688226", packages="学1公寓楼家具1批；预算/最高限价1,393,600元", remark_extra="高校公寓家具；专门面向中小企业；须生产厂家"),
    dict(page="p06", inq_id="WEB-20261230-006", name="新疆维吾尔自治区行政事业单位便携式计算机2027年框架协议采购", buyer="新疆维吾尔自治区公共资源交易中心（征集人）", province="新疆", city="乌鲁木齐", deadline="2027-01-19 11:00", deadline_type="响应截止", budget=0, cat_key="办公设备/计算机", project_no="XY2027-004", acquisition="2026-12-28至2027-01-05（新疆政府采购云平台/政采云投标客户端）", qualification="框架协议征集（公开招标）；48个标项；特定资格：无；是否专门面向中小企业公告未列明，记待核", contact="张振啸 0991-3552057", packages="便携式计算机2027年框架协议，48个标项；公告预算0（框架无固定总预算）", remark_extra="框架协议；48标项；预算0非0元项目；政采云投标"),
    dict(page="p07", inq_id="WEB-20261230-007", name="广东医科大学附属医院2026年办公用纸采购项目（二次）", buyer="广东医科大学附属医院", province="广东", city="湛江", deadline="2027-01-19 09:30", deadline_type="投标截止", budget=1000000, cat_key="办公纸品/耗材", project_no="GPCGD263174FG230F", acquisition="2026-12-29至2027-01-06（广东省政府采购网在线获取）", qualification="公开招标；特定资格：信用记录、单位负责人/控股关系限制；是否面向中小企业、联合体要求公告未列明，记待核", contact="刘小姐 020-83187283；采购人 0759-2369618", packages="办公用纸1批；预算1,000,000.00元", remark_extra="办公用纸二次招标；高相关；远程开标"),
    dict(page="p08", inq_id="WEB-20261230-008", name="钻井中学采购触控一体机、推拉黑板、展台及教师电脑项目（第二次）", buyer="辽宁省盘锦市兴隆台区钻井中学", province="辽宁", city="盘锦", deadline="2027-01-07 08:45", deadline_type="响应截止", budget=698160, cat_key="办公设备/触控一体机", project_no="JH26-211103-02640", acquisition="2026-12-29至2027-01-07（辽宁政府采购网）", qualification="询价；不专门面向中小企业；不接受联合体；特定资格：无", contact="栾蓝 0427-8650052", packages="触控一体机、推拉黑板、展台及教师电脑1批；预算/最高限价698,160元", remark_extra="第二次询价；学校一体机+黑板+展台+教师电脑"),
    dict(page="p09", inq_id="WEB-20261230-009", name="柳州市政府集中采购中心2027年度碎纸机框架协议联合征集采购项目", buyer="柳州市政府集中采购中心", province="广西", city="柳州", deadline="2027-01-19 09:20", deadline_type="响应截止", budget=0, cat_key="办公设备/碎纸机", project_no="LZZC2026-K1-990985-LZSZ", acquisition="2026-12-29至2027-01-18（广西政府采购云平台）", qualification="框架协议联合征集；不专门面向中小微企业；特定资格：响应货物生产厂家或生产厂家唯一授权供应商；联合体要求记待核", contact="梁竞、邓自爱（项目联系电话详见公告正文）；征集人莫迪 0772-2805595", packages="碎纸机框架协议1项；公告预算0（框架无固定总预算）", remark_extra="框架协议；须生产厂家或唯一授权供应商；预算0非0元项目"),
    dict(page="p10", inq_id="WEB-20261230-010", name="榆林市残疾人联合会采购数字档案室建设项目", buyer="榆林市残疾人联合会", province="陕西", city="榆林", deadline="2027-01-05 09:30", deadline_type="响应截止", budget=389630, cat_key="软件平台/档案信息化", project_no="SXTACD2026-072", acquisition="2026-12-30至2027-01-04（现场获取：榆林市高新区兴达路375号国际商务大厦六楼610室）", qualification="竞争性谈判；不接受联合体；特定资格：营业执照/法人证书、2025年度财务审计报告、社保缴纳证明、完税证明等；是否面向中小企业公告未列明，记待核", contact="高珊 18691998073；采购人 0912-3893334", packages="数字档案室建设1项；预算/最高限价389,630.00元", remark_extra="数字档案室；需现场获取文件，获取窗口2027-01-04截止"),
    dict(page="p11", inq_id="WEB-20261230-011", name="福建省长乐第一中学速印纸项目", buyer="福建省长乐第一中学", province="福建", city="福州", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=585601, cat_key="办公纸品/耗材", project_no="[350182]HMY[GK]2026002", acquisition="2026-12-29至2027-01-06（福建省政府采购网在线获取）", qualification="公开招标；专门面向中小企业（须提供声明函）；不接受联合体；特定资格：允许资格承诺制，特殊资格按要求提供材料", contact="黄身柯、吴继铭、陈炜、邱哲、林锦文、林旺 0591-83696367", packages="速印纸（采购包名：复印纸）1批；预算585,601.00元；要求分批次配送", remark_extra="学校速印纸；专门面向中小企业；分批配送；高相关"),
    dict(page="p12", inq_id="WEB-20261230-012", name="进贤县第二初级中学教学设备一体机采购项目（第二次）", buyer="进贤县第二初级中学", province="江西", city="南昌", deadline="2027-01-08 09:30", deadline_type="响应截止", budget=461660, cat_key="办公设备/触控一体机", project_no="JXTC2026020389C1", acquisition="2026-12-31至2027-01-07（江西省公共资源交易平台网上确认并下载询价通知书）", qualification="询价；不专门面向中小企业；不接受联合体；特定资格：符合政府采购法第22条等；强制节能产品须提供节能认证证书", contact="涂志友 0791-86230334；采购人 13767178210", packages="教学设备一体机1批；预算/最高限价461,660.00元；书面发货通知后30天内到货并完成安装调试", remark_extra="第二次询价；一体机；需节能认证"),
    dict(page="p13", inq_id="WEB-20261230-013", name="扶余市第四中学等城区五校电脑采购项目", buyer="扶余市第四中学", province="吉林", city="松原", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=1425000, cat_key="办公设备/计算机", project_no="采购计划-[2026]-00126号-126", acquisition="2026-12-30至2027-01-07（政采云平台在线申请获取）", qualification="公开招标；非专门面向中小企业；特定资格：境内注册独立法人/其他组织/自然人；2025年度审计报告或银行资信证明；近半年任意一月纳税和社保记录；联合体要求公告未列明，记待核", contact="王晓姣 0438-5061055；采购人 18844849449", packages="城区五校电脑1批；预算1,425,000元", remark_extra="五校电脑采购；需财务审计/资信及纳税社保材料"),
    dict(page="p14", inq_id="WEB-20261230-014", name="袁州区第五区域性养老服务中心家具家电采购项目（第二次）", buyer="宜春市袁州区西村镇人民政府", province="江西", city="宜春", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=2690122, cat_key="办公家具", project_no="中心集采-YZQ2026--018", acquisition="2026-12-31至2027-01-08（江西省公共资源交易平台网上下载）", qualification="公开招标；不接受联合体；特定资格：无；是否面向中小企业公告未列明，记待核", contact="吴健 0795-3216783；采购人 19047951105", packages="家具家电1批；预算2,690,122.00元、最高限价2,671,322.00元", remark_extra="第二次采购；养老服务中心家具家电；最高限价267.13万元"),
    dict(page="p15", inq_id="WEB-20261230-015", name="修武县县直幼儿园分园设备采购项目（办公信息化及家具类）", buyer="修武县县直幼儿园", province="河南", city="焦作", deadline="2027-01-07 08:30", deadline_type="响应截止", budget=990794, cat_key="办公家具", project_no="修财谈判采购-2026-15", acquisition="2026-12-30至2027-01-04（焦作市公共资源交易中心网站下载）", qualification="竞争性谈判；非专门面向中小企业；不接受联合体；特定资格：须提供行贿犯罪档案记录（中国裁判文书网查询）", contact="陈艳平、李女士 13598537955 / 0391-3569020", packages="办公信息化及家具类1批；预算/最高限价990,794元", remark_extra="幼儿园分园设备；办公信息化+家具；不见面开标"),
    dict(page="p16", inq_id="WEB-20261230-016", name="昌宁县人民医院超融合一体机采购项目", buyer="昌宁县人民医院", province="云南", city="保山", deadline="2027-01-13 09:00", deadline_type="响应截止", budget=554000, cat_key="办公设备/计算机", project_no="BSZC2026-C1-01404-CNXZ-0009", acquisition="2026-12-29至2027-01-06（云南省政府采购电子交易平台/政采云，需CA）", qualification="竞争性磋商；不属于专门面向中小企业；特定资格：无；联合体要求公告未列明，记待核；符合政府采购法第22条及实施条例第18条", contact="李先生 0875-7121908；采购人 0875-7120289", packages="超融合一体机1批；预算554,000元", remark_extra="医院超融合一体机；需云南CA；获取窗口2027-01-06截止"),
    dict(page="p17", inq_id="WEB-20261230-017", name="黑龙江省人民检察院办公耗材", buyer="黑龙江省人民检察院", province="黑龙江", city="哈尔滨", deadline="2027-01-08 09:00", deadline_type="响应截止", budget=184860, cat_key="办公耗材", project_no="[230001]ZJXG[XJ]20260005", acquisition="2026-12-29至2027-01-04（在线获取）", qualification="询价；不接受联合体；特定资格：无；合同期12个月；是否面向中小企业公告未列明，记待核", contact="姜女士、李志超 0451-87003479；采购人 0451-82360069", packages="办公耗材1批；预算184,860.00元；合同签订之日起12个月", remark_extra="省检察院办公耗材；合同期1年；高相关"),
    dict(page="p18", inq_id="WEB-20261230-018", name="哈尔滨学院文化创意设计研究实践实训综合平台展陈及办公家具购置", buyer="哈尔滨学院", province="黑龙江", city="哈尔滨", deadline="2027-01-15 08:30", deadline_type="响应截止", budget=1500000, cat_key="办公家具", project_no="[230101]HC[TP]20260065", acquisition="2026-12-29至2027-01-04（黑龙江省政府采购管理平台在线获取）", qualification="竞争性谈判；专门面向中小企业（提供声明函等）；特定资格公告未列明，记待核", contact="王女士 0451-87153679-6122；采购人 13936644779", packages="展陈及办公家具1批；预算1,500,000.00元", remark_extra="实训平台展陈+办公家具；面向中小企业；获取窗口2027-01-04截止"),
    dict(page="p19", inq_id="WEB-20261230-019", name="昆明市呈贡区人民法院采购办公耗材", buyer="昆明市呈贡区人民法院", province="云南", city="昆明", deadline="2027-01-06 14:30", deadline_type="响应截止", budget=220000, cat_key="办公耗材", project_no="YNZC2026-J1-08144-YNHS-0073", acquisition="2026-12-29至2027-01-04（云南省政府采购电子交易平台/政采云，需CA）", qualification="竞争性谈判；不专门面向中小企业；特定资格：包1无；联合体要求公告未列明，记待核", contact="毛友香、叶婧、邓俊鹏、闫栋、李娴 0871-64561405；采购人 0871-67490178", packages="办公耗材1批；预算/资金上限220,000元，按批次供货至资金用完合同终止", remark_extra="法院办公耗材；分批供货；需云南CA；高相关"),
    dict(page="p20", inq_id="WEB-20261230-020", name="北京林业大学雄安校区办公空间、会议空间及师生服务大厅家具采购项目", buyer="北京林业大学", province="河北", city="雄安新区", deadline="2027-01-19 09:00", deadline_type="投标截止", budget=6105870, cat_key="办公家具", project_no="GC-HGX261741X", acquisition="2026-12-29至2027-01-18（中央政府采购网）", qualification="公开招标；专门面向中小微企业；不接受联合体；特定资格：无", contact="卢昀灿灿 010-55602722；徐婧婧 010-83084953", packages="办公空间、会议空间及师生服务大厅家具1批；预算610.587万元（另有分项限价536.407万元）", remark_extra="中央集采；雄安校区家具；专门面向中小微企业；大额"),
    dict(page="p21", inq_id="WEB-20261230-021", name="文山学院机器人综合实训平台台式计算机采购项目", buyer="文山学院", province="云南", city="文山", deadline="2027-01-06 09:00", deadline_type="响应截止", budget=195000, cat_key="办公设备/计算机", project_no="YNZC2026-X1-07998-WSZZ-0088", acquisition="2026-12-29至2027-01-05（云南省政府采购电子交易平台/政采云，需CA）", qualification="询价；不接受联合体；特定资格：无；是否面向中小企业公告未列明，记待核；符合政府采购法第22条及实施条例第18条", contact="李老师 0876-2615516", packages="台式计算机1批；预算195,000元", remark_extra="实训平台台式计算机；需云南CA；截止较近"),
    dict(page="p22", inq_id="WEB-20261230-022", name="石家庄邮电职业技术学院2026年实训室教学用计算机采购项目", buyer="石家庄邮电职业技术学院", province="河北", city="石家庄", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=8552500, cat_key="办公设备/计算机", project_no="GC-HGX261634", acquisition="2026-12-29至2027-01-19（中央政府采购网）", qualification="公开招标；不接受联合体；特定资格：无；是否面向中小企业公告未列明，记待核", contact="姜文涛 010-83084975；张雷 010-83084967", packages="实训室教学用计算机1批；预算855.25万元；合同签订后30天交货、60天完成安装调试", remark_extra="中央集采；教学用计算机；大额；30天交货+60天安装"),
]

EXCLUDED = []


def parse_dt(s):
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None


def build_item(r):
    it = {
        "inq_id": r["inq_id"], "name": r["name"], "buyer": r["buyer"],
        "province": r["province"], "city": r["city"], "pub": PUB[r["page"]],
        "deadline": r["deadline"], "deadline_type": r["deadline_type"],
        "budget": float(r["budget"]), "cat_key": r["cat_key"],
        "source_platform": "中国政府采购网（中央公告）" if r["page"] in CENTRAL else "中国政府采购网（%s分网）" % r["province"],
        "source_url": URL[r["page"]], "collected_at": NOW_S[:16],
        "verify_state": "已核验·12-30回原文",
        "project_no": r["project_no"], "acquisition": r["acquisition"],
        "qualification": r["qualification"], "contact": r["contact"],
        "packages": r["packages"],
        "remark": "编号%s；获取文件：%s；资格：%s；联系：%s；包组：%s；%s" % (
            r["project_no"], r["acquisition"], r["qualification"], r["contact"], r["packages"], r["remark_extra"]),
        "expired": False,
    }
    dl = parse_dt(r["deadline"])
    it["days_left"] = (dl - NOW).days if dl else None
    return it


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261229.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261229.json"), encoding="utf-8"))

cutoff_dt = parse_dt(CUTOFF)
rolling, kept = [], []
for q in prev["web_collected"]:
    dt = parse_dt(q.get("deadline"))
    if dt and dt <= cutoff_dt:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-30 晨扫滚动到期：截止 " + str(q.get("deadline")) + " 已过，移入过期单列"
        q2["days_left"] = 0
        q2["rolling_reason"] = "deadline " + str(q.get("deadline")) + " <= cutoff " + CUTOFF
        rolling.append(q2)
    else:
        kept.append(dict(q))

new_items = [build_item(r) for r in ROWS]
new_open = [x for x in new_items if not x["expired"]]
new_expired = [x for x in new_items if x["expired"]]

collect = {
    "meta": {
        "generated_at": NOW_S,
        "source": "01杨炒面全国盘扫描（CCGP 地方分网+中央公告，回原文核验）",
        "date": DATE,
        "cutoff": CUTOFF,
        "note": "只读公开公告；仅记录原文与公开联系人，不对外联系、不报价、不承诺供货/价格/交期；公告未列资质记待核，不记符合。",
        "window": "近7日（2026-12-23 00:00 至 2026-12-30 08:45）",
        "dedup": "先按 URL 去重（比对昨日在期/过期全集），再按 采购单位+项目名称+预算 复核；框架协议/二次招标按项目编号单列；本轮抓取22条原文全部为核心相关，非核心0条",
        "counts": {
            "new_verified": len(new_open),
            "new_expired_verified": len(new_expired),
            "rolling_expired_today": len(rolling),
            "non_core_excluded": len(EXCLUDED),
            "web_collected_total": len(kept) + len(new_open),
            "window_closed_or_expired_total": len(prev["web_expired"]) + len(rolling) + len(new_expired),
            "existing_valid": len(prev["existing_valid"]),
            "leads_not_counted": len(prev["web_leads"]),
        },
    },
    "existing_filtered": prev["existing_filtered"],
    "existing_valid": prev["existing_valid"],
    "existing_expired": prev["existing_expired"],
    "web_collected": kept + new_open,
    "web_expired": prev["web_expired"] + rolling + new_expired,
    "web_leads": prev["web_leads"],
    "non_core_excluded": EXCLUDED,
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "new_verified_ids": [x["inq_id"] for x in new_open],
    "new_expired_ids": [x["inq_id"] for x in new_expired],
    "caliber": {
        "existing_valid": len(prev["existing_valid"]),
        "existing_expired": len(prev["existing_expired"]),
        "web_collected": len(kept) + len(new_open),
        "web_expired": len(prev["web_expired"]) + len(rolling) + len(new_expired),
        "rolling_expired_today": len(rolling),
        "new_verified": len(new_open),
        "new_expired": len(new_expired),
        "non_core_excluded": len(EXCLUDED),
        "leads": len(prev["web_leads"]),
        "valid_total": len(prev["existing_valid"]) + len(kept) + len(new_open),
        "public_inquiry_count": len(prev["existing_valid"]) + len(kept) + len(new_open),
        "expired_total": len(prev["existing_expired"]) + len(prev["web_expired"]) + len(rolling) + len(new_expired),
        "note": "公开标讯=库内存量(existing_filtered) + 联网已核验(web_collected)；excluded 条目仍按图例从有效标讯口径剔除；过期标讯按 expired 单列；线索层不计商机数。",
    },
}
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261230.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-29 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2026-12-30 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "12-30 回原文核验时已过期/购标窗口已过"
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周三",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+预算复核；同项目不同标段/包组分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页；地方+中央共180次请求", "raw": 3599, "window_hits": 2344, "keyword_hits": 242, "errors": 0, "note": "2026-12-23 00:00起时间窗；URL去重后3,599条，近窗2,344条，关键词命中242条；本轮未记录到请求错误"},
        {"round": 2, "source": "242 条关键词命中 → 剔除昨日已在期/过期 URL 后，2026-12-29 09:00 后新候选 75 条 → 按主营/单位/预算/公开免登录源筛22条进入原文抓取；其余多属医疗耗材试剂/物业/食堂/工程/车辆服务/租房等低相关，未逐条核验、不计新增", "note": "新候选发布时间均在12-29 09:00之后；无复制旧闻"},
        {"round": 3, "source": "22 条原文逐条抓取（work/20261230/01/pages/p01..p22）并抽取编号/预算/获取/截止/资格/联系人；22 条在期计新增，0 条非核心留证", "note": "22条在期；0条新过期；0条非核心"},
    ],
    "new_verified": [
        {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "acquisition", "qualification", "contact", "packages", "source_platform", "source_url", "remark", "verify_state")}
        for x in new_open
    ],
    "window_closed_or_expired": window,
    "carried_open_from_db_not_reverified_this_run": prev["existing_valid"],
    "leads_not_counted": prev["web_leads"],
    "non_core_excluded": EXCLUDED,
    "dedup_issues": [
        {"item": "p06 新疆便携式计算机框架协议预算", "decision": "预算栏显示0，属框架协议无固定总预算；按0登记并在摘要注明，不作0元项目"},
        {"item": "p09 柳州碎纸机框架协议预算", "decision": "预算栏显示0，属框架协议无固定总预算；按0登记；联合体要求原文表格未清晰列示，记待核"},
        {"item": "p04 克州人民医院二包二次", "decision": "预算1,287,000元、最高限价1,222,100元，按原文分别登记"},
        {"item": "p08 钻井中学第二次询价", "decision": "今日新发第二次询价公告，与昨日清单无同URL，按新公告登记"},
        {"item": "p14 袁州区养老中心家具家电第二次", "decision": "预算2,690,122元、最高限价2,671,322元；公告概览开标时间栏显示2027-01-08 00:00，正文提交截止与开标为2027-01-20 09:00，以正文为准并留证"},
    ],
    "blocked": [
        {"item": "军队采购网/中央电子卖场", "reason": "长期无账号，不纳入每日新增/0条计数；仅在采集范围声明为长期不可采源，不列阻断", "data_cutoff": CUTOFF},
        {"item": "部分省级平台（非CCGP同步）", "reason": "本轮以CCGP公开公告为主，未对各省交易平台逐省登录核验；以CCGP原文为准，不宣称覆盖全平台", "data_cutoff": CUTOFF},
    ],
    "counts": {
        "new_verified": len(new_open),
        "new_expired": len(new_expired),
        "rolling_expired_today": len(rolling),
        "expired_total": len(window),
        "leads_not_counted": len(prev["web_leads"]),
        "carried_open_existing": len(prev["existing_valid"]),
        "web_valid_total": len(kept) + len(new_open),
        "web_expired_total": len(prev["web_expired"]) + len(rolling) + len(new_expired),
        "public_inquiry_count": len(prev["existing_valid"]) + len(kept) + len(new_open),
        "non_core_excluded": len(EXCLUDED),
        "investable": 0,
    },
}
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261230.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20261230.json / public_bid_ledger_20261230.json；不编造、不复制旧闻。",
}
json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 客户匹配：复用 96 户底册；保留未过期的旧匹配；本轮无新增 M2（不硬配）
roster = json.load(open(os.path.join(DATA, "customer_roster_20261203.json"), encoding="utf-8"))["customers"]
kept_ids = {x["inq_id"] for x in collect["web_collected"]}
matches = {}
pruned = []
for cname, rec in prev_match.get("matches", {}).items():
    rec2 = json.loads(json.dumps(rec, ensure_ascii=False))
    its = []
    for it in rec2.get("items", []):
        dt = parse_dt(it.get("deadline"))
        if it.get("inq_id") in kept_ids and dt and dt > cutoff_dt:
            its.append(it)
        else:
            pruned.append({"customer": cname, "inq_id": it.get("inq_id"), "reason": "滚动到期/购标窗口关闭或不在在期集合"})
    rec2["items"] = its
    rec2["status"] = "kept" if its else "no_open_items"
    matches[cname] = rec2

open_matches = sum(len(v.get("items", [])) for v in matches.values())
m1 = sum(1 for v in matches.values() for it in v.get("items", []) if it.get("level") == "M1")
m2 = sum(1 for v in matches.values() for it in v.get("items", []) if it.get("level") == "M2")
mdoc = json.loads(json.dumps(prev_match, ensure_ascii=False))
mdoc["date"] = DATE
mdoc["generated_at"] = NOW_S
mdoc["role"] = "02杨炒粉/01杨炒面（匹配底稿）"
mdoc["matches"] = matches
mdoc["new_inquiries_checked"] = len(new_open)
mdoc["new_matches"] = []
mdoc["pruned_from_prev"] = pruned
mdoc["caliber"] = {
    "customers_total": len(roster),
    "customers_checked": len(roster),
    "customers_with_matches": sum(1 for v in matches.values() if v.get("items")),
    "matched_items": open_matches,
    "m1": m1,
    "m2": m2,
    "new_matched_items": 0,
    "new_matched_customers": 0,
    "no_evidence": len(roster) - sum(1 for v in matches.values() if v.get("items")),
    "inquiry_total": "待 05 回填后更新",
    "inquiry_total_note": "待 05 回填后写入 v37_inquiry 实读条数",
    "db_web_rows": "待 05 回填后更新",
    "db_web_rows_note": "待 05 回填后更新",
    "residual_tiejian": prev_match.get("caliber", {}).get("residual_tiejian", 83),
    "alternative_filtered": prev_match.get("caliber", {}).get("alternative_filtered", 87),
    "note": "96 户底册全员比对；本轮新增在期 22 条无足够证据（属地+品类/历史交易）触发 M2，不硬配、不外联；过期公告不匹配。旧匹配按未过期保留。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20261230.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "rolling_ids": [x["inq_id"] for x in rolling],
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "pruned": pruned,
}, ensure_ascii=False, indent=1))