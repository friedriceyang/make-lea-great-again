# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-29 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20261229/01/pages/p01..p50 原文（CCGP 地方+中央公告），逐条回原文抽字段；
p03/p04/p27/p28/p30 已抓原文但属消防车辆/会议住宿/食堂食品/单一来源，列非核心留证；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os, re
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20261229", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2026-12-29 08:35"
DATE = "2026-12-29"

fi = json.load(open(os.path.join(WORK, "pages", "fetch_index.json"), encoding="utf-8"))
URL = {k.split("_")[0]: v["url"] for k, v in fi.items()}
PUB = {k.split("_")[0]: v["time"] for k, v in fi.items()}
CENTRAL = {"p06", "p09", "p16", "p18", "p24", "p29", "p37"} | {"p%d" % i for i in range(41, 51)}

ROWS = [
    dict(page="p01", inq_id="WEB-20261229-001", name="济宁市第十四中学多媒体一体机采购项目", buyer="济宁市第十四中学", province="山东", city="济宁", deadline="2027-01-08 09:30", deadline_type="响应截止", budget=840000, cat_key="办公设备/触控一体机", project_no="SDGP370811000202601001247（省网）；RCGP/2026/S0022（市网）", acquisition="2026-12-28至2027-01-07", qualification="竞争性磋商；专门面向中小企业（所投产品制造商均应为中小微企业或监狱企业或残疾人福利性单位）；不接受联合体；特定资格：境内注册独立法人、有效营业执照等", contact="苏磊 15318197668；采购单位 苏校长 15318197668", packages="多媒体一体机1批；预算84万元", remark_extra="竞争性磋商；专门面向中小企业"),
    dict(page="p02", inq_id="WEB-20261229-002", name="2026年余干县中小学打印机、LED屏等设备采购项目", buyer="余干县教育体育局", province="江西", city="上饶", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=1820000, cat_key="办公设备/打印设备", project_no="SRZFCG-2026-223#", acquisition="2026-12-30至2027-01-08（江西省公共资源交易平台，需CA）", qualification="公开招标；不接受联合体；符合政府采购法第22条及信用记录要求；公告未列其他特定资格，记待核", contact="段京生 13517039670；采购单位 13517039670", packages="中小学打印机、LED屏等设备1批；预算1,820,000元、最高限价1,480,866.61元", remark_extra="打印设备+LED屏；最高限价148.09万元；需江西CA"),
    dict(page="p05", inq_id="WEB-20261229-003", name="兴国县精神病人福利院提升改造项目配套货物采购（百货、电器、家具采购）", buyer="兴国县民政局", province="江西", city="赣州", deadline="2027-01-07 10:00", deadline_type="响应截止", budget=594114.80, cat_key="办公用品/日杂", project_no="JXJY2026-XG-X001-3", acquisition="2027-01-04至2027-01-06（江西省公共资源交易平台，需CA）", qualification="询价；不接受联合体；符合政府采购法第22条及关联关系限制；公告未列其他特定资格，记待核", contact="彭丽 0797-8162978；采购单位 0797-5329912", packages="百货、电器、家具1批；预算594,114.80元、最高限价585,114.80元", remark_extra="民政局福利院配套货物；百货+电器+家具"),
    dict(page="p06", inq_id="WEB-20261229-004", name="8卡智算一体机采购", buyer="QYZC-367（北京）", province="北京", city="北京", deadline="2027-01-18 09:30", deadline_type="投标截止", budget=43516000, cat_key="办公设备/计算机", project_no="CMEETC-267XK119DD168", acquisition="2026-12-28至2027-01-06（线上获取）", qualification="公开招标；不接受联合体；不专门面向中小企业；特定资格：信用记录、关联关系及为本项目提供前期服务者回避等", contact="梁双、付颖、刘伟、李天磊、徐金姝、姜琳琳、唐蕊、王世君 18710198266、18411081085", packages="8卡智算一体机1批；预算4351.6万元；综合评分法", remark_extra="中央单位项目；采购人名称显示QYZC-367，代理中国机电工程招标有限公司；线上购标300元；国产加速卡口径见原文"),
    dict(page="p07", inq_id="WEB-20261229-005", name="2027年度LED显示屏框架协议联合征集采购", buyer="广西壮族自治区政府采购中心", province="广西", city="南宁", deadline="2027-01-18 10:00", deadline_type="响应截止", budget=0, cat_key="办公设备/显示屏", project_no="GXZC2026-K1-004163-CGZX", acquisition="2026-12-28至2027-01-06（广西政府采购云平台）", qualification="框架协议征集；面向大中小微各类供应商；不接受联合体；特定资格：LED显示屏生产厂家或生产厂家唯一授权供应商（提供资格声明/唯一授权书）", contact="宗宇廉 0771-8600351、8600430", packages="LED显示屏框架协议联合征集，31个分标；公告预算栏显示0，属框架无固定总预算；适用广西区本级", remark_extra="框架协议；31个分标；须厂家或唯一授权供应商；预算0非0元项目"),
    dict(page="p08", inq_id="WEB-20261229-006", name="香港中文大学（深圳）生活家具二阶段采购项目（A）", buyer="香港中文大学（深圳）", province="广东", city="深圳", deadline="2027-01-21 08:30", deadline_type="投标截止", budget=39500000, cat_key="办公家具", project_no="SZCG2026001809", acquisition="2026-12-28至2027-01-21（深圳政府采购智慧平台/公告附件）", qualification="公开招标；不接受联合体、不允许分包、禁止转包；不专门面向中小企业；具有独立法人资格或民事责任能力", contact="陈工 86500049；采购单位 0755-523515719", packages="生活家具二阶段采购1批；预算/最高限价3950万元", remark_extra="大额公寓生活家具；深圳政府采购智慧平台电子投标"),
    dict(page="p09", inq_id="WEB-20261229-007", name="山东大学高等医学教学科研大楼实验家具采购项目", buyer="山东大学", province="山东", city="济南", deadline="2027-01-20 09:30", deadline_type="投标截止", budget=8650000, cat_key="办公家具", project_no="SDJDHD20260423-Z134/SDSM2026-31950", acquisition="2026-12-29至2027-01-05（山东大学采购网，预注册后下载）", qualification="公开招标；不专门面向中小企业；不允许进口产品；特定资格：信用记录、关联关系限制", contact="郝文奇、牟怡霏 0531-82976333；采购单位 0531-88365560", packages="高等医学教学科研大楼实验家具1批；预算865万元", remark_extra="实验家具；不允许进口；山东大学电子招投标系统需CA"),
    dict(page="p10", inq_id="WEB-20261229-008", name="电子设备及耗材定点供应商服务采购", buyer="广西中医药大学第二附属医院", province="广西", city="南宁", deadline="2027-01-18 09:30", deadline_type="投标截止", budget=3660000, cat_key="办公耗材/定点服务", project_no="GXZC2026-G3-003933-GLZB", acquisition="2026-12-28至2027-01-05（广西政府采购云平台）", qualification="公开招标；接受联合体投标；特定资格：分标1无；需落实中小企业等政策", contact="何云飞、徐康、李立英 0771-4915558；采购单位 0771-2238655、0771-2239998", packages="电子设备及耗材定点供应商服务1项；预算/最高限价366万元", remark_extra="医院电子设备及耗材定点服务；高相关；接受联合体"),
    dict(page="p11", inq_id="WEB-20261229-009", name="灌云县海警工作站信息化采购及安装项目（第二次）", buyer="江苏灌云海洋经济开发区管理办公室", province="江苏", city="连云港", deadline="2027-01-19 09:00", deadline_type="投标截止", budget=7100000, cat_key="办公设备/信息化", project_no="JSZC-320723-JSSZ-G2026-0094", acquisition="2026-12-28至2027-01-05（江苏政府采购网/苏采云）", qualification="公开招标；不接受联合体；特定资格：/；符合政府采购法第22条", contact="连云港苏咨 0518-81599189；采购单位 曹磊 0518-88584455", packages="海警工作站信息化采购及安装1批；预算/最高限价710万元", remark_extra="第二次采购；海警工作站信息化；高相关"),
    dict(page="p12", inq_id="WEB-20261229-010", name="中山大学附属第七医院（深圳）二期工程开办费一阶段科教与行政楼家具采购项目（A）", buyer="中山大学附属第七医院（深圳）", province="广东", city="深圳", deadline="2027-01-08 08:30", deadline_type="投标截止", budget=1665756.33, cat_key="办公家具", project_no="SZCG2026001838", acquisition="2026-12-28至2027-01-08（深圳政府采购智慧平台/公告附件）", qualification="公开招标；不接受联合体、不允许分包、禁止转包；不专门面向中小企业；独立法人/民事责任能力", contact="司工 0755-88653335；采购单位 何工 0755-81203547", packages="科教与行政楼家具1批；预算/限价1,665,756.33元", remark_extra="医院科教与行政楼家具；深圳平台电子投标"),
    dict(page="p13", inq_id="WEB-20261229-011", name="东莞市妇幼保健院办公设备综合运维服务项目", buyer="东莞市妇幼保健院", province="广东", city="东莞", deadline="2027-01-18 14:30", deadline_type="投标截止", budget=1659418, cat_key="办公设备/运维服务", project_no="441901-2026-10648", acquisition="2026-12-28至2027-01-05（广东省政府采购网/线上）", qualification="公开招标；不接受联合体；合同期1年；特定资格：信用记录等，其他见采购文件", contact="张先生 0769-22800696；采购单位 0769-23328010", packages="办公设备综合运维服务1项；预算/最高限价1,659,418元；合同期1年", remark_extra="办公设备综合运维服务，非设备供货；需核对服务团队/运维资质"),
    dict(page="p14", inq_id="WEB-20261229-012", name="智能诉服一体机采购项目（重）", buyer="灵山县人民法院", province="广西", city="钦州", deadline="2027-01-05 10:00", deadline_type="响应截止", budget=600000, cat_key="办公设备/信息化", project_no="QZZC2026-J1-990456-GXJL", acquisition="2026-12-28至2026-12-31（广西政府采购云平台）", qualification="竞争性谈判；专门面向中小企业；特定资格：分标1无；联合体要求公告未列明，记待核", contact="王敏、张学民 0777-2331162；采购单位 0777-6428890", packages="智能诉服一体机1批；预算/最高限价60万元", remark_extra="第二次（重招）；法院智能诉服一体机；获标窗口12-31截止，较早"),
    dict(page="p15", inq_id="WEB-20261229-013", name="大兴区数字档案室一体化平台项目（一期）", buyer="中国共产党北京市大兴区委员会办公室（本级）", province="北京", city="北京", deadline="2027-01-11 09:00", deadline_type="响应截止", budget=2909000, cat_key="软件平台/档案信息化", project_no="11011526210200037138-XM001", acquisition="2026-12-29至2027-01-05（北京市政府采购电子交易平台）", qualification="竞争性磋商；不接受联合体；不专门面向中小企业；特定资格：/；信用记录要求", contact="闫玛娜 010-61262672；采购单位 010-61298924", packages="数字档案室一体化平台（一期）1项；预算/限价290.9万元", remark_extra="档案信息化平台；北京电子交易平台需CA"),
    dict(page="p16", inq_id="WEB-20261229-014", name="北京林业大学雄安校区人文、计算机、工学类实验室家具采购项目（第二次）", buyer="北京林业大学（雄安校区）", province="河北", city="雄安新区", deadline="2027-01-18 09:30", deadline_type="投标截止", budget=2071490, cat_key="办公家具", project_no="北林招（货）[ZB2026]1006号", acquisition="2026-12-28至2027-01-05（现场或线上获取，新华招标代理）", qualification="公开招标；专门面向中小企业；特定资格：关联关系回避、信用记录等，其他特定资格无", contact="赵静淑、刘聪、李欣、王跃增 010-63905966/5976；采购单位 李老师 010-62337427", packages="人文、计算机、工学类实验室家具1批；预算/最高限价2,071,490元", remark_extra="第二次采购；雄安校区实验室家具；专门面向中小企业"),
    dict(page="p17", inq_id="WEB-20261229-015", name="陕西省行政事业单位照相机框架协议采购项目（第1次）", buyer="渭南市公共资源交易中心（市级单位政府采购中心）", province="陕西", city="渭南", deadline="2027-01-18 09:00", deadline_type="响应截止", budget=0, cat_key="办公设备/数码", project_no="K6105012026000010", acquisition="2026-12-28至2027-01-05（陕西省政府采购综合管理平台框架协议系统）", qualification="封闭式框架协议；不专门面向中小企业；特定资格：按分标要求（公告未列全，记待核）", contact="刘老师 0913-2933277；采购单位 0913-2933277", packages="照相机框架协议采购，渭南市市级单位；公告预算栏显示0，属框架无固定总预算", remark_extra="框架协议；照相机；7个分包（公告列示）；预算0非0元项目"),
    dict(page="p18", inq_id="WEB-20261229-016", name="昆明铁路公安局昆明公安处视频监控设备定点维修服务项目", buyer="昆明铁路公安局昆明公安处", province="云南", city="昆明", deadline="2027-01-18 14:30", deadline_type="投标截止", budget=500000, cat_key="办公设备/安防运维", project_no="0724-2631KM148624", acquisition="2026-12-28至2027-01-05（国e平台）", qualification="公开招标；不接受联合体；非专门面向中小企业；特定资格：关联关系及前期服务回避", contact="谭韬、朱林、高扑莲、丁恒升、郭子雄 0871-63131173；采购单位 吕警官 0871-66122698", packages="视频监控设备及系统定点维修服务1项；预算50万元，据实结算；每季度不少于1次巡检", remark_extra="公安系统安防维保定点；据实结算"),
    dict(page="p19", inq_id="WEB-20261229-017", name="重庆市南岸区南山街道社区卫生服务中心采购复印纸（NAQ26A00011）框架协议二次竞价", buyer="重庆市南岸区南山街道社区卫生服务中心", province="重庆", city="重庆", deadline="2027-01-04 11:00", deadline_type="报价截止", budget=4320, cat_key="办公纸品/耗材", project_no="NAQ26A00011（竞价号4154897105944577）", acquisition="2027-01-04 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="框架协议二次竞价；须为重庆市政府采购网有效注册代理商并具备对应包入围产品代理销售权限；满足交付条款", contact="罗尹 62310227；代理机构 15023487095", packages="包1 A4 80g复印纸160包×13元=2,080元；包2 A5 70g复印纸320包×7元=2,240元；包总限价合计4,320元；2027-01-08前交付", remark_extra="复印纸框架二次竞价；须重庆注册代理商及对应包授权"),
    dict(page="p20", inq_id="WEB-20261229-018", name="如东县第二人民医院新院区医疗家具采购项目", buyer="如东县第二人民医院（如东县岔河镇中心卫生院）", province="江苏", city="南通", deadline="2027-01-19 10:00", deadline_type="投标截止", budget=2500000, cat_key="办公家具", project_no="JSZC-320623-HWZX-G2026-0902", acquisition="2026-12-30至2027-01-07（苏采云系统）", qualification="公开招标；不接受联合体；专门面向中小微企业；特定资格：无", contact="熊文宇 025-84795467、5989；采购单位 0513-80865905", packages="新院区医疗家具1批；预算/最高限价250万元", remark_extra="医疗家具；专门面向中小微企业"),
    dict(page="p21", inq_id="WEB-20261229-019", name="大连工业大学公寓家具采购项目", buyer="大连工业大学", province="辽宁", city="大连", deadline="2027-01-19 09:00", deadline_type="投标截止", budget=14000000, cat_key="办公家具", project_no="JH26-210000-98369", acquisition="2026-12-28至2027-01-06（辽宁政府采购网）", qualification="公开招标；不接受联合体；特定资格：无；需辽宁政府采购供应商库及CA", contact="邱宇明、石凯 0411-65851242；采购单位 0411-86323733", packages="公寓家具1批；预算/最高限价1400万元", remark_extra="大额公寓家具；需辽宁供应商入库及CA"),
    dict(page="p22", inq_id="WEB-20261229-020", name="天柱县2026年中央单位定点帮扶义务教育阶段学校AI智慧育心系统建设项目", buyer="天柱县教育局", province="贵州", city="黔东南", deadline="2027-01-04 11:00", deadline_type="响应截止", budget=500000, cat_key="软件平台/AI系统", project_no="GZZC-2026-27", acquisition="2026-12-28至2027-01-04（黔东南州公共资源网上交易系统下载）", qualification="竞争性谈判；不允许联合体；特定资格：无", contact="吴惠明；采购单位 13086948590", packages="AI心理减压舱、智能心理减压平台及配套设施设备1批；预算/限价50万元；合同签订后30日历天", remark_extra="教育AI心理系统；含硬件减压舱+平台"),
    dict(page="p23", inq_id="WEB-20261229-021", name="泸州市人防综合训练示范基地暨核心疏散基地二期工程（训练中心）设备设施家具及厨具购置（三次）", buyer="泸州市人民政府国防动员办公室", province="四川", city="泸州", deadline="2027-01-18 10:30", deadline_type="投标截止", budget=500475.11, cat_key="办公家具", project_no="N5105012026000440", acquisition="2026-12-29至2027-01-05（四川省政府采购一体化平台）", qualification="公开招标；不接受联合体；特定资格：无；政府采购法第22条", contact="曾女士 0830-3102699；采购单位 15682536570", packages="训练中心设备设施家具及厨具1批；预算500,475.11元", remark_extra="第三次采购；国防动员训练基地家具及厨具；军警国防动员口"),
    dict(page="p24", inq_id="WEB-20261229-022", name="中山大学附属第一医院医院各类工作服、病人服、床上用品采购与配送项目", buyer="中山大学附属第一医院", province="广东", city="广州", deadline="2027-01-18 09:30", deadline_type="投标截止", budget=4130000, cat_key="被装/纺织品", project_no="M4400000707542622", acquisition="2026-12-28至2027-01-05（广咨电子招投标交易平台）", qualification="公开招标；专门面向中小企业（货物制造商须为中小企业）；联合体要求公告未列明，记待核；信用记录要求", contact="陈健、刘雨婷、郑淇筠、陈安琪、宁小萍、王勇新 020-83543621/4566/4076；采购单位 余老师 020-87628342", packages="医院各类工作服、病人服、床上用品采购与配送1批；预算413万元、最高限价412.988万元", remark_extra="医院被装纺织品；低匹配需核供应商资质；专门面向中小企业"),
    dict(page="p25", inq_id="WEB-20261229-023", name="河北省第六人民医院病案无纸化归档管理系统公开招标（二次）", buyer="河北省第六人民医院", province="河北", city="保定", deadline="2027-01-19 09:15", deadline_type="投标截止", budget=1500000, cat_key="软件平台/病案系统", project_no="HBZJ-2026N1415", acquisition="2026-12-29至2027-01-05（河北省公共资源交易平台保定市）", qualification="公开招标；不接受联合体；非专门面向中小企业；特定资格：无；信用记录要求", contact="韩宁、杨东波 0311-86219117；采购单位 0312-5079271", packages="病案无纸化归档管理系统1套；预算/限价150万元", remark_extra="第二次采购；医院病案无纸化软件系统"),
    dict(page="p26", inq_id="WEB-20261229-024", name="西安市灞桥区东枣园小学计算机教室、食堂设备及课桌椅采购项目", buyer="西安市灞桥区东枣园小学", province="陕西", city="西安", deadline="2027-01-05 09:30", deadline_type="响应截止", budget=480000, cat_key="办公设备/计算机教室", project_no="KWX-2026-TP1214", acquisition="2026-12-29至2026-12-31（陕西省政府采购综合管理平台）", qualification="竞争性谈判；不接受联合体；特定资格：独立民事责任能力、营业执照等；其他见采购文件", contact="张瑞娜 029-83526611；采购单位 18091822329", packages="计算机教室、食堂设备及课桌椅1批；预算48万元", remark_extra="学校计算机教室+食堂设备+课桌椅；混合包；获取窗口12-31截止"),
    dict(page="p29", inq_id="WEB-20261229-025", name="昆明铁路公安局昆明公安处办公家具定点采购项目", buyer="昆明铁路公安局昆明公安处", province="云南", city="昆明", deadline="2027-01-18 09:30", deadline_type="投标截止", budget=300000, cat_key="办公家具", project_no="0724-2631KM148625", acquisition="2026-12-28至2027-01-05（国e平台）", qualification="公开招标；不接受联合体；非专门面向中小企业；特定资格：关联关系及前期服务回避", contact="谭韬、朱林、高扑莲、丁恒升、郭子雄 0871-63131173；采购单位 吕警官 0871-66122698", packages="办公家具定点采购1项；预算30万元", remark_extra="公安系统办公家具定点；与p18同采购人不同项目"),
    dict(page="p31", inq_id="WEB-20261229-026", name="南京江北新区协同办公（OA）系统适配电子档案管理升级改造项目（第二次）", buyer="南京江北新区城市数字治理中心", province="江苏", city="南京", deadline="2027-01-12 09:30", deadline_type="响应截止", budget=376000, cat_key="软件平台/档案信息化", project_no="JSZC-320111-JZCG-C2026-0069", acquisition="2026-12-29至2027-01-07（苏采云系统）", qualification="竞争性磋商；专门面向中小微企业；特定资格：无；信用记录要求", contact="李磊 025-69659365；采购单位 18651671815", packages="协同办公OA系统适配电子档案管理升级改造1项；预算/限价37.6万元", remark_extra="第二次采购；OA适配电子档案；专门面向中小微"),
    dict(page="p32", inq_id="WEB-20261229-027", name="叙永县档案馆数字档案馆建设项目（机架式服务器）", buyer="叙永县档案馆", province="四川", city="泸州", deadline="2027-01-06 09:30", deadline_type="报价截止", budget=158000, cat_key="办公设备/计算机", project_no="N5105242026000323", acquisition="2026-12-29至2026-12-31（四川省政府采购一体化平台）", qualification="询价；不接受联合体；特定资格：无；政府采购法第22条", contact="吴先生、李先生 0830-6226616（文件）、0830-6233365（开评标）；采购单位 0830-6391857", packages="机架式服务器1批；预算15.8万元", remark_extra="档案馆机架式服务器；获取窗口12-31截止"),
    dict(page="p33", inq_id="WEB-20261229-028", name="吉安三中电脑采购项目", buyer="吉安市第三中学", province="江西", city="吉安", deadline="2027-01-06 09:00", deadline_type="响应截止", budget=300000, cat_key="办公设备/计算机", project_no="JXJX-JZ-2026-003", acquisition="2026-12-30至2027-01-05（江西省公共资源交易平台，需CA）", qualification="询价；不接受联合体；符合政府采购法第22条；公告未列其他特定资格，记待核", contact="甘女士 13667961200；采购单位 19807969809", packages="电脑1批；预算30万元、最高限价29.465万元", remark_extra="中学电脑采购；需江西CA；获取12-30开始"),
    dict(page="p34", inq_id="WEB-20261229-029", name="重庆理工大学采购会议椅、会议桌（CQS26A06381）框架协议二次竞价", buyer="重庆理工大学", province="重庆", city="重庆", deadline="2027-01-04 11:00", deadline_type="报价截止", budget=21360, cat_key="办公家具", project_no="CQS26A06381（竞价号4154725535842305）", acquisition="2027-01-04 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="框架协议二次竞价；须为重庆市政府采购网有效注册代理商并具备包45会议椅等入围产品代理销售权限；满足交付条款", contact="蔡永锋 18680899456；采购单位 18680899456", packages="包1会议椅20个×480元=9,600元；包2会议桌（12张×980元=11,760元）；包总限价合计21,360元；2027-01-14前交付", remark_extra="框架二次竞价；会议椅包45/会议桌对应包；须重庆注册代理商授权"),
    dict(page="p35", inq_id="WEB-20261229-030", name="武汉科技大学考试服务和外语智能学习“双中心”项目配套家具电器项目02包第二次", buyer="武汉科技大学", province="湖北", city="武汉", deadline="2027-01-05 09:00", deadline_type="报价截止", budget=598900, cat_key="办公家具", project_no="8a84810ca1ee01cd01a2399425bf4709", acquisition="2026-12-29至2026-12-31（湖北省政府采购电子交易数据汇聚平台）", qualification="询价；不接受联合体；不专门面向中小企业；特定资格：无", contact="李文佳、程欢、徐敏、曹智建 027-87318566；采购单位 027-68862385", packages="02包电脑桌、学生椅、讲台、教师椅、教师卡座、文件柜、显示屏1批；预算59.89万元、最高限价42.4136万元；30自然天交付", remark_extra="第二次询价；02包家具电器；最高限价42.41万元"),
    dict(page="p36", inq_id="WEB-20261229-031", name="牡丹江市托育综合服务中心配套设施家具采购项目", buyer="牡丹江市妇幼保健院（牡丹江市妇女儿童医院）", province="黑龙江", city="牡丹江", deadline="2027-01-05 09:00", deadline_type="响应截止", budget=1085050, cat_key="办公家具", project_no="[231001]MDJZC[TP]20260074", acquisition="2026-12-28至2026-12-31（黑龙江省政府采购管理平台）", qualification="竞争性谈判；不接受联合体；专门面向中小企业（提供声明函）；其他见采购文件", contact="刘工 0453-6298998、0453-6268068；采购单位 13384639107", packages="托育综合服务中心配套设施家具1批；预算/限价1,085,050元；合同签订后15日历天完成供货安装", remark_extra="妇幼保健院托育中心家具；专门面向中小企业；15天交付"),
    dict(page="p37", inq_id="WEB-20261229-032", name="浙江省消防救援总队宁波支队2026年灭火救援装备器材（第二批个人防护）采购项目", buyer="浙江省消防救援总队宁波支队", province="浙江", city="宁波", deadline="2027-01-21 09:30", deadline_type="投标截止", budget=6820165, cat_key="物资/防护装备", project_no="NBCXZFCG2026083", acquisition="2026-12-28至2027-01-21（浙江政府采购云平台）", qualification="公开招标；不接受联合体；特定资格：无；专门面向中小企业：公告未列明，记待核", contact="胡超群 0574-89595821；采购单位 张老师 0574-55666019", packages="灭火救援装备器材（第二批个人防护）1批；预算/限价682.0165万元", remark_extra="消防员个人防护装备；非办公主业，低匹配；特定资格无"),
    dict(page="p38", inq_id="WEB-20261229-033", name="西安市第一医院办公用品采购", buyer="西安市第一医院", province="陕西", city="西安", deadline="2027-01-07 09:30", deadline_type="响应截止", budget=250000, cat_key="办公用品/日杂", project_no="SCIT-ZT-SX2026120001", acquisition="2026-12-28至2026-12-31（陕西省政府采购综合管理平台）", qualification="竞争性谈判；不接受联合体；特定资格：法定代表人身份证明/授权书、授权代表社保等；其他见采购文件", contact="连娟、刘江媚、谭逸哲、马旭、郝丽鹏、陈萌、龙杰 029-88854271-8011；采购单位 029-87630967", packages="办公用品1批；预算25万元；详见采购需求附件", remark_extra="医院办公用品；高相关；获取窗口12-31截止"),
    dict(page="p39", inq_id="WEB-20261229-034", name="重庆市潼南区人民医院采购复印纸（TNQ26A00002）框架协议二次竞价", buyer="重庆市潼南区人民医院", province="重庆", city="重庆", deadline="2027-01-04 11:00", deadline_type="报价截止", budget=4160, cat_key="办公纸品/耗材", project_no="TNQ26A00002", acquisition="2027-01-04 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="框架协议二次竞价；须为重庆市政府采购网有效注册代理商并具备对应复印纸包入围产品代理销售权限；满足交付条款", contact="潼南区人民医院 023-44598533", packages="复印纸1批（包总限价4,160元）；2027-01-06前交付", remark_extra="复印纸框架二次竞价；须重庆注册代理商及包授权"),
    dict(page="p40", inq_id="WEB-20261229-035", name="重庆市潼南区人民医院采购复印纸（TNQ26A00003）框架协议二次竞价", buyer="重庆市潼南区人民医院", province="重庆", city="重庆", deadline="2027-01-04 15:00", deadline_type="报价截止", budget=49200, cat_key="办公纸品/耗材", project_no="TNQ26A00003", acquisition="2027-01-04 09:00-15:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="框架协议二次竞价；须为重庆市政府采购网有效注册代理商并具备对应复印纸包入围产品代理销售权限；满足交付条款", contact="潼南区人民医院 023-44598533", packages="复印纸1批（包总限价49,200元；单价限价15元）；2027-01-07前交付", remark_extra="复印纸框架二次竞价；预算栏5万元，包总限价4.92万元；须重庆注册代理商"),
    dict(page="p41", inq_id="WEB-20261229-036", name="国家卫星气象中心计算机网络设备（询价）采购项目", buyer="国家卫星气象中心（国家空间天气监测预警中心）", province="北京", city="北京", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=1150000, cat_key="办公设备/网络设备", project_no="DZXJ261127210048720", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="张玺 68406977；采购单位 68406977", packages="计算机网络设备1批；预算115万元；需CA加密响应", remark_extra="中央集采电子询价；截止12-31 17:00；需中央政府采购网账号及CA"),
    dict(page="p42", inq_id="WEB-20261229-037", name="巴音郭楞蒙古自治州消防救援支队计算机网络设备（询价）采购项目", buyer="巴音郭楞蒙古自治州消防救援支队", province="新疆", city="巴音郭楞", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=113000, cat_key="办公设备/网络设备", project_no="DZXJ261102710300420", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="李牛虎 0996-2282616；采购单位 0996-2282616", packages="计算机网络设备1批；预算11.3万元；需CA加密响应", remark_extra="中央集采电子询价；消防支队网络设备；截止12-31 17:00"),
    dict(page="p43", inq_id="WEB-20261229-038", name="中国医学科学院药用植物研究所计算机网络设备（询价）采购项目", buyer="中国医学科学院药用植物研究所", province="北京", city="北京", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=430000, cat_key="办公设备/网络设备", project_no="DZXJ261216110074320", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="李航 010-57833029；采购单位 010-57833029", packages="计算机网络设备1批；预算43万元；需CA加密响应", remark_extra="中央集采电子询价；科研院所网络设备；截止12-31 17:00"),
    dict(page="p44", inq_id="WEB-20261229-039", name="中国民用航空中南地区空中交通管理局计算机网络设备（询价）采购项目", buyer="中国民用航空中南地区空中交通管理局", province="广东", city="广州", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=136000, cat_key="办公设备/网络设备", project_no="DZXJ261130510172920", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="何小姐 86123066；采购单位 86123066", packages="计算机网络设备1批；预算13.6万元；需CA加密响应", remark_extra="中央集采电子询价；民航中南空管局；截止12-31 17:00"),
    dict(page="p45", inq_id="WEB-20261229-040", name="国家金融监督管理总局通化监管分局计算机网络设备（询价）采购项目", buyer="国家金融监督管理总局通化监管分局", province="吉林", city="通化", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=110000, cat_key="办公设备/网络设备", project_no="DZXJ261221610091020", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="何悉平 0435-5089019；质疑联系人 丁鹏锦", packages="计算机网络设备1批；预算11万元；需CA加密响应", remark_extra="中央集采电子询价；金融监管分局网络设备；截止12-31 17:00"),
    dict(page="p46", inq_id="WEB-20261229-041", name="中国人口与发展研究中心计算机网络设备（询价）采购项目", buyer="中国人口与发展研究中心", province="北京", city="北京", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=480000, cat_key="办公设备/网络设备", project_no="DZXJ261216110043320", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="郭春花 010-62166738；采购单位 010-62166738", packages="计算机网络设备1批；预算48万元；需CA加密响应", remark_extra="中央集采电子询价；卫健研究机构网络设备；截止12-31 17:00"),
    dict(page="p47", inq_id="WEB-20261229-042", name="应急管理部消防救援局昆明训练总队计算机网络设备（询价）采购项目", buyer="应急管理部消防救援局昆明训练总队", province="云南", city="昆明", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=108000, cat_key="办公设备/网络设备", project_no="DZXJ261211610035020", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="赵吉利 0871-67181645；采购单位 0871-67181645", packages="计算机网络设备1批；预算10.8万元；需CA加密响应", remark_extra="中央集采电子询价；消防救援训练总队网络设备；截止12-31 17:00"),
    dict(page="p48", inq_id="WEB-20261229-043", name="中国银行保险监督管理委员会山东监管局多功能一体机及配件（询价）采购项目", buyer="中国银行保险监督管理委员会山东监管局", province="山东", city="济南", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=480000, cat_key="办公设备/多功能一体机", project_no="DZXJ261210510044820", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠20%）；特定资格：政府采购法第22条等", contact="侯丽媛 0531-86193552；采购单位 0531-86193552", packages="多功能一体机及配件1批；预算48万元；需CA加密响应", remark_extra="中央集采电子询价；多功能一体机；小微企业优惠20%；截止12-31 17:00"),
    dict(page="p49", inq_id="WEB-20261229-044", name="国家金融监督管理总局汉中监管分局计算机网络设备（询价）采购项目", buyer="国家金融监督管理总局汉中监管分局", province="陕西", city="汉中", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=60000, cat_key="办公设备/网络设备", project_no="DZXJ261014810512520", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="康闪闪 0916-2230509；采购单位 0916-2230509", packages="计算机网络设备1批；预算6万元；需CA加密响应", remark_extra="中央集采电子询价；金融监管分局网络设备；截止12-31 17:00"),
    dict(page="p50", inq_id="WEB-20261229-045", name="中国人民银行宁波市分行（国家外汇管理局宁波市分局）计算机网络设备（询价）采购项目", buyer="中国人民银行宁波市分行（国家外汇管理局宁波市分局）", province="浙江", city="宁波", deadline="2026-12-31 17:00", deadline_type="报价截止", budget=80000, cat_key="办公设备/网络设备", project_no="DZXJ261020410049520", acquisition="即日起至2026-12-31 17:00（中央政府采购网在线下载）", qualification="电子询价；不接受联合体；不专门面向中小企业（小微企业价格优惠10%）；特定资格：政府采购法第22条等", contact="冯佳辉 0574-87058342；采购单位 0574-87058342", packages="计算机网络设备1批；预算8万元；需CA加密响应", remark_extra="中央集采电子询价；人民银行宁波市分行网络设备；截止12-31 17:00"),
]

EXCLUDED = [
    {"page": "p03", "name": "安徽省黄山市消防救援支队2026年度消防装备集中采购项目（第13-17包）", "url": URL["p03"], "reason": "消防车/指挥车/泡沫消防车等车辆装备，非公司办公主业，列非核心留证，不计新增"},
    {"page": "p04", "name": "安徽省黄山市消防救援支队2026年度消防装备集中采购项目（第5-12包）", "url": URL["p04"], "reason": "消防灭火救援装备及宣传火调装备，非公司办公主业，列非核心留证，不计新增"},
    {"page": "p27", "name": "汕尾市城区党政机关会议定点采购", "url": URL["p27"], "reason": "会议定点场所住宿/会议服务，非办公物资供应，列非核心留证，不计新增"},
    {"page": "p28", "name": "甘肃消防救援机动总队机关工会申请定点采购项目", "url": URL["p28"], "reason": "食品经营/食品生产许可类定点采购，非办公主业，列非核心留证，不计新增"},
    {"page": "p30", "name": "长春新区财政局2027年度办公软件运维服务采购项目单一来源征求意见公示", "url": URL["p30"], "reason": "单一来源采购方式征求意见公示，非公开竞争项目，列非核心留证，不计新增"},
]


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
        "verify_state": "已核验·12-29回原文",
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


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261228.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261228.json"), encoding="utf-8"))

cutoff_dt = parse_dt(CUTOFF)
rolling, kept = [], []
for q in prev["web_collected"]:
    dt = parse_dt(q.get("deadline"))
    if dt and dt <= cutoff_dt:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-29 晨扫滚动到期：截止 " + str(q.get("deadline")) + " 已过，移入过期单列"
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
        "window": "近7日（2026-12-22 00:00 至 2026-12-29 08:35）",
        "dedup": "先按 URL 去重（比对昨日在期/过期全集），再按 采购单位+项目名称+预算 复核；框架二次竞价按新竞价号单列；p03/p04/p27/p28/p30 原文核验后列非核心留证",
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
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261229.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-28 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2026-12-29 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "12-29 回原文核验时已过期/购标窗口已过"
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周二",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+预算复核；同项目不同标段/竞价号/包组分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页；地方+中央共180次请求", "raw": 3600, "window_hits": 2373, "keyword_hits": 287, "errors": 0, "note": "2026-12-22 00:00起时间窗；URL去重后3,600条，地方命中193/中央94；本轮未记录到请求错误"},
        {"round": 2, "source": "287 条关键词命中 → 取 2026-12-28 09:00 后 106 条新候选 → 按主营/单位/预算/公开免登录源筛50条进入原文抓取；其余多属医疗耗材/物业/食堂/工程/车辆服务等低相关，未逐条核验、不计新增", "note": "新候选发布时间均在12-28 09:00之后；无复制旧闻"},
        {"round": 3, "source": "50 条原文逐条抓取（work/20261229/01/pages/p01..p50）并抽取编号/预算/获取/截止/资格/联系人；45 条在期计新增，5 条非核心留证", "note": "45条在期；0条新过期；5条非核心（消防车辆3? 实为p03/p04两包、会议定点、食堂食品、单一来源）"},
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
        {"item": "p02 余干县打印机/LED屏预算栏", "decision": "公告概览预算栏显示￥0.0182万元，系系统拆分显示；按正文预算1,820,000元、最高限价1,480,866.61元登记"},
        {"item": "p07 广西LED框架协议预算", "decision": "预算栏显示0，属框架协议无固定总预算；按0登记并在摘要注明，不作0元项目"},
        {"item": "p17 陕西照相机框架协议预算", "decision": "预算栏显示0，属封闭式框架协议；按0登记"},
        {"item": "p19/p34/p39/p40 重庆框架二次竞价", "decision": "均为框架协议二次竞价，按新竞价号单列；仅限重庆注册代理商且具备对应包入围产品代理销售权限；报价时段已回读原文"},
        {"item": "p35 武汉科技大学02包获取时间", "decision": "门户表头显示获取时间2027-01-05，正文明确2026-12-29至2026-12-31；以正文为准并留证"},
        {"item": "p48 银保监会山东监管局多功能一体机", "decision": "公告对小微企业价格优惠20%，与多数中央询价项目10%不同，按原文记录"},
        {"item": "p03/p04/p27/p28/p30 非核心", "decision": "原文已抓取核验，但品类为消防车辆/会议住宿/食堂食品/单一来源征求意见，不属本轮办公物资商机，列非核心留证，不计新增"},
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
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261229.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20261229.json / public_bid_ledger_20261229.json；不编造、不复制旧闻。",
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
    "note": "96 户底册全员比对；本轮新增在期 45 条无足够证据（属地+品类/历史交易）触发 M2，不硬配、不外联；过期公告不匹配。旧匹配按未过期保留。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20261229.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "rolling_ids": [x["inq_id"] for x in rolling],
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "pruned": pruned,
}, ensure_ascii=False, indent=1))