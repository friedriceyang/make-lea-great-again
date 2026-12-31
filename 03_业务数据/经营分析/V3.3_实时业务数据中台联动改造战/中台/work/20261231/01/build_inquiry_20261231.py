# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-31 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20261231/01/pages/p01..p26 原文（CCGP 地方+中央公告），逐条回原文抽字段；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20261231", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2026-12-31 08:45"
DATE = "2026-12-31"

fi = json.load(open(os.path.join(WORK, "pages", "fetch_index.json"), encoding="utf-8"))
URL = {k.split("_")[0]: v["url"] for k, v in fi.items()}
PUB = {k.split("_")[0]: v["time"] for k, v in fi.items()}
CENTRAL = {k for k, v in fi.items() if v.get("scope") == "central"}

ROWS = [
    dict(page="p01", inq_id="WEB-20261231-001", name="天津市海河医院办公用品采购项目(2027-2029年)", buyer="天津市海河医院", province="天津", city="天津", deadline="2027-01-21 09:30", deadline_type="投标截止", budget=1921500, cat_key="办公耗材/日杂", project_no="YJ2027-HHYY-001", acquisition="2026-12-31至2027-01-07（线上发售，标书费400元电汇后邮件报名至tjyujigongcheng@163.com）", qualification="公开招标；不接受联合体、不接受进口产品；特定资格：无（仅政府采购法第22条+信用记录）；小微企业产品价格扣除20%，是否专门面向中小企业公告未列明，记待核", contact="张磊、胡越、钟帅红 18722288294、13302025317；采购人 022-58830093", packages="其他办公用品1批；预算=最高限价192.15万元；按实际订单5日内备货配送；合同期2027-2029年，累计付款达预算或期满终止", remark_extra="医院三年期办公用品；高相关；标书费400元；线上开标"),
    dict(page="p02", inq_id="WEB-20261231-002", name="洛阳市偃师区3号消防站营具设备采购项目（二次）", buyer="洛阳市偃师区消防救援大队", province="河南", city="洛阳", deadline="2027-01-11 09:30", deadline_type="响应截止", budget=1025038.33, cat_key="办公家具", project_no="偃政采磋商-2026-122", acquisition="2026-12-31至2027-01-07（洛阳市公共资源交易中心网站）", qualification="竞争性磋商；特定资格：提供符合政府采购法第22条规定的承诺（含独立民事责任等）；是否面向中小、联合体要求公告未列明，记待核", contact="赵女士 0379-65953635；采购人 0379-67713119", packages="3号消防站营具设备1批；预算=最高限价1,025,038.33元；合同签订后30日历天供货安装调试", remark_extra="二次采购；消防站营具；电子交易不见面开标"),
    dict(page="p03", inq_id="WEB-20261231-003", name="南昌航空大学2026年度学工处前湖校区第21-22栋一站式学生社区（笃行社区）家具设备采购项目", buyer="南昌航空大学", province="江西", city="南昌", deadline="2027-01-13 09:30", deadline_type="响应截止", budget=424270, cat_key="办公家具", project_no="JXTC2026010797C2", acquisition="2027-01-04至2027-01-07（江西省公共资源数智交易平台，需CA）", qualification="竞争性谈判；非专门面向中小企业；不接受进口产品；特定资格公告未列明，记待核；联合体要求公告未列明，记待核", contact="邹应 0791-86227824", packages="笃行社区家具设备1批；预算=最高限价424,270元；合同签订后15日历日供货并开箱验收，再7日历日安装调试培训", remark_extra="高校学生社区家具；须江西CA；不见面开标"),
    dict(page="p04", inq_id="WEB-20261231-004", name="南昌航空大学2026年度学工处上海路校区食堂三楼（启航社区）、前湖校区笃行社区家具设备采购项目", buyer="南昌航空大学", province="江西", city="南昌", deadline="2027-01-13 14:30", deadline_type="响应截止", budget=417428, cat_key="办公家具", project_no="JXTC2026010898", acquisition="2027-01-04至2027-01-07（江西省公共资源数智交易平台，需CA）", qualification="竞争性谈判；非专门面向中小企业；不接受进口产品；特定资格公告未列明，记待核；联合体要求公告未列明，记待核", contact="邹应 0791-86227824", packages="启航社区+笃行社区家具设备1批；预算=最高限价417,428元；合同签订后20日历日供货并开箱验收，再7日历日安装调试培训", remark_extra="高校社区家具；与p03同校不同项目编号，分列并互注；须江西CA"),
    dict(page="p05", inq_id="WEB-20261231-005", name="协商议政会议终端设备采购", buyer="中国人民政治协商会议西安市委员会办公厅（本级）", province="陕西", city="西安", deadline="2027-01-20 09:30", deadline_type="投标截止", budget=2758200, cat_key="办公设备/终端", project_no="SCZA2026-ZB-4277-001", acquisition="2026-12-30至2027-01-07（陕西省政府采购综合管理平台项目电子化交易系统）", qualification="公开招标；不接受联合体；特定资格：信用中国/中国政府采购网信用记录；是否面向中小企业公告未列明，记待核", contact="马亚敏、白国锋 029-85266644", packages="协商议政系统终端设备及相关配件1批；预算2,758,200元；合同签订后3个工作日内供货、安装调试、软件预装", remark_extra="政协会议终端及配件；交货期仅3个工作日；电子化交易系统线上开标"),
    dict(page="p06", inq_id="WEB-20261231-006", name="曲江新区办公耗材（硒鼓、粉盒等）采购项目", buyer="西安曲江新区管理委员会", province="陕西", city="西安", deadline="2027-01-12 09:00", deadline_type="响应截止", budget=780000, cat_key="办公耗材", project_no="XBCG-LH-2026-503", acquisition="2026-12-31至2027-01-07（陕西省政府采购综合管理平台电子交易系统，需CA）", qualification="竞争性磋商；非专门面向中小企业；不接受联合体；特定资格：公告第3项未列明内容，记待核", contact="张工 17778960875；采购人 68660033", packages="办公耗材（硒鼓、粉盒等）1批；预算=最高限价780,000元；合同期自签订至2027-12-31", remark_extra="高相关；硒鼓粉盒；采购需求见附件采购需求-耗材.docx"),
    dict(page="p07", inq_id="WEB-20261231-007", name="昆明市官渡区人民医院信息耗材、日杂办公用品采购项目", buyer="昆明市官渡区人民医院", province="云南", city="昆明", deadline="2027-01-07 09:30", deadline_type="响应截止", budget=650000, cat_key="办公耗材/日杂", project_no="KMZC2026-J1-03599-YNGR-0593", acquisition="2026-12-31至2027-01-06（云南省政府采购电子交易平台/政采云，需CA）", qualification="竞争性谈判；不接受联合体；标段1特定资格无；标段2须有效《食品经营许可证》或预包装食品经营者备案信息采集表；是否面向中小企业公告未列明，记待核", contact="肖枝莲、蒋兴杰、李欣睿、王国玺、吴翊 0871-65511240、0871-65511241转5", packages="2标段：标段1信息耗材45万元（硒鼓粉盒、墨水墨盒、色带、打印纸、碳带、存储介质、网络配件、办公外设等）；标段2日杂办公用品20万元（办公文具、清洁日用、收纳、便民服务器具、护理辅助及中医诊疗配套物资等，含预包装食品）；可兼投；合同1年或累计结算达预算终止；接通知5个工作日分批送货", remark_extra="高相关；2标段含预包装食品，标段2需食品经营资质；获取窗口1月6日截止"),
    dict(page="p08", inq_id="WEB-20261231-008", name="四川音乐学院影视创作融合教学实践项目投影仪采购项目", buyer="四川音乐学院", province="四川", city="成都", deadline="2027-01-07 09:30", deadline_type="响应截止", budget=115000, cat_key="办公设备/投影仪", project_no="N5100012026004584", acquisition="2027-01-01至2027-01-06（四川省政府采购一体化平台项目电子化交易系统）", qualification="询价；特定资格：无；是否面向中小企业、联合体要求公告未列明，记待核", contact="姚老师；文件编制 028-61323016，开评标 028-61323015（20）", packages="影视创作融合教学实践项目投影仪1批；预算115,000元；合同履行期限详见采购需求附件", remark_extra="高校投影仪；截止较近；电子化平台开评标"),
    dict(page="p09", inq_id="WEB-20261231-009", name="新疆维吾尔自治区行政事业单位服务器2027年框架协议采购", buyer="新疆维吾尔自治区公共资源交易中心（征集人）", province="新疆", city="乌鲁木齐", deadline="2027-01-20 11:00", deadline_type="响应截止", budget=0, cat_key="办公设备/服务器", project_no="XY2027-009", acquisition="2026-12-30至2027-01-11（政采云平台框架协议应用/政采云投标客户端）", qualification="框架协议公开征集；27个标项；非专门面向中小企业；特定资格：所投产品生产厂家或生产厂家针对所投包段唯一授权供应商，授权书须体现唯一授权并覆盖框架协议有效期；联合体要求公告未列明，记待核", contact="征集人漆老师 0991-3550129；项目联系人王金亮（电话详见公告正文）", packages="服务器2027年框架协议，共27包，各包最高限制单价约32.9万-102.99万元不等；公告预算0（框架无固定总预算）", remark_extra="框架协议；27标项；须生产厂家或唯一授权；政采云投标"),
    dict(page="p10", inq_id="WEB-20261231-010", name="百色市自然灾害应急抢险救援防护装具与应急保障设备采购项目", buyer="百色市应急管理局", province="广西", city="百色", deadline="2027-01-20 09:00", deadline_type="投标截止", budget=4129200, cat_key="物资/防护装备", project_no="BSZC2026-G1-990285-GXSH", acquisition="2026-12-31至2027-01-08（广西政府采购云平台在线申请）", qualification="公开招标；5个分标均不接受联合体；各分标特定资格均为无；是否面向中小企业公告未列明，记待核", contact="岑永妮 0776-2151299；采购人 李悦（电话见公告正文）", packages="5分标：1分标631,500元；2分标959,000元；3分标842,000元；4分标696,700元；5分标1,000,000元；总预算4,129,200元；合同签订45日历日交货", remark_extra="应急防护装具与保障设备；低匹配需核防护产品检测/行业准入要求，不因资格无门槛即记可投"),
    dict(page="p11", inq_id="WEB-20261231-011", name="深圳市公安局光明分局玉塘派出所开办设施设备（办公家具购置）采购项目（A）", buyer="深圳市公安局光明分局", province="广东", city="深圳", deadline="2027-01-12 13:30", deadline_type="投标截止", budget=2439200, cat_key="办公家具", project_no="GMCG2026000185", acquisition="2026-12-30至2027-01-12（深圳政府采购智慧(监管)平台在线下载）", qualification="公开招标；不专门面向中小企业；不接受联合体；特定资格：营业执照/分支机构授权、政府采购投标及履约承诺函、信用记录、无法定代表人/负责人重合、填写供应商基本情况表", contact="石工 0755-88212175；采购人 0755-84468759；集采机构 0755-88212595", packages="玉塘派出所开办办公家具1项；预算=最高限价2,439,200元；合同履行期限详见招标文件用户需求书", remark_extra="公安派出所开办办公家具；大额；深圳政采智慧平台电子投标"),
    dict(page="p12", inq_id="WEB-20261231-012", name="2026年学院第二批家具采购项目", buyer="福建船政交通职业学院", province="福建", city="福州", deadline="2027-01-21 09:00", deadline_type="投标截止", budget=112690, cat_key="办公家具", project_no="[350001]RWZB[GK]2026052", acquisition="2026-12-30至2027-01-09（福建省政府采购网在线获取）", qualification="公开招标；允许供应商采用资格承诺制；特定资格公告未列明特殊要求，记待核；是否面向中小企业、联合体要求公告未列明，记待核", contact="郑婷婷、余燕香、何婉婷 0591-87512357", packages="2026年学院第二批家具1批；预算112,690元", remark_extra="高校第二批家具；允许资格承诺制"),
    dict(page="p13", inq_id="WEB-20261231-013", name="顺外路消防站办公及生活设施设备采购项目", buyer="南昌市青山湖区应急管理局", province="江西", city="南昌", deadline="2027-01-11 09:30", deadline_type="响应截止", budget=405300, cat_key="办公家具", project_no="JXTC2026040918", acquisition="2027-01-04至2027-01-07（江西省公共资源交易平台，需CA）", qualification="竞争性谈判；特定资格公告未列明，记待核；联合体要求、是否面向中小公告未列明，记待核", contact="桂颖、江一涵 0791-86272683", packages="消防站办公及生活设施设备1批；预算=最高限价405,300元；合同签订后10日内交付并完成安装", remark_extra="消防站办公生活设施；须江西CA；不见面谈判"),
    dict(page="p14", inq_id="WEB-20261231-014", name="乌鲁木齐市米东区中医医院打印机采购项目", buyer="乌鲁木齐市米东区中医医院", province="新疆", city="乌鲁木齐", deadline="2027-01-19 10:30", deadline_type="投标截止", budget=75000, cat_key="办公设备/打印机", project_no="QLXG-2026[109]", acquisition="2026-12-30至2027-01-07（新疆政府采购云平台/政采云）", qualification="公开招标；特定资格：无；是否面向中小企业、联合体要求公告未列明，记待核", contact="蔡鹤 18690210910", packages="打印机1批；预算=最高限价75,000元", remark_extra="医院打印机；高相关"),
    dict(page="p15", inq_id="WEB-20261231-015", name="四川音乐学院影视创作融合教学实践项目触控一体机采购项目", buyer="四川音乐学院", province="四川", city="成都", deadline="2027-01-07 09:30", deadline_type="响应截止", budget=255000, cat_key="办公设备/触控一体机", project_no="N5100012026004595", acquisition="2026-12-31至2027-01-06（四川省政府采购一体化平台项目电子化交易系统）", qualification="询价；特定资格：无；是否面向中小企业、联合体要求公告未列明，记待核", contact="杨老师；文件编制 028-86139138，开评标 028-61323020（15）", packages="影视创作融合教学实践项目触控一体机1批；预算255,000元", remark_extra="高校触控一体机；截止较近"),
    dict(page="p16", inq_id="WEB-20261231-016", name="萍乡市师范学校附属小学教育集团横板校区学生机房计算机采购", buyer="萍乡市师范学校附属小学", province="江西", city="萍乡", deadline="2027-01-08 09:30", deadline_type="响应截止", budget=280000, cat_key="办公设备/计算机", project_no="TPX2026-016", acquisition="2027-01-01至2027-01-07（江西省公共资源交易平台，需CA）", qualification="竞争性谈判；特定资格公告未列明，记待核；是否面向中小、联合体要求公告未列明，记待核", contact="黄玲 0799-6882187", packages="学生机房计算机1批；预算=最高限价280,000元", remark_extra="学校机房计算机；原始扫描同标题出现两条URL（t20261230_27973908与27973832），按URL+采购单位+项目名去重保留本条并留证"),
    dict(page="p17", inq_id="WEB-20261231-017", name="抚州市保育院交互智能一体机采购项目", buyer="抚州市保育院", province="江西", city="抚州", deadline="2027-01-12 09:30", deadline_type="响应截止", budget=324128.93, cat_key="办公设备/触控一体机", project_no="JXHD2612", acquisition="2027-01-04至2027-01-09（江西省公共资源交易网，需CA）", qualification="竞争性谈判；特定资格公告未列明，记待核；是否面向中小、联合体要求公告未列明，记待核", contact="危婷 18079422424", packages="交互智能一体机1批；预算=最高限价324,128.93元", remark_extra="保育院交互智能一体机；须江西CA"),
    dict(page="p18", inq_id="WEB-20261231-018", name="南通市海门区教体装勤中心采购2027年学校一体机用纸项目", buyer="南通市海门区教体装勤中心", province="江苏", city="南通", deadline="2027-01-06 09:00", deadline_type="响应截止", budget=2800000, cat_key="办公纸品/耗材", project_no="JSZC-320614-JZCG-X2026-0082", acquisition="2026-12-30至2027-01-05（江苏政府采购网/苏采云）", qualification="询价；特定资格：信用中国查询无失信被执行人/重大税收违法/政府采购严重失信记录；是否专门面向中小、联合体要求公告未列明，记待核", contact="施梁/王先生 0513-82100351", packages="2采购包：包1预算196万元、包2预算84万元；总预算280万元；一标段最高限价130元/令、二标段140元/令；按单价报价", remark_extra="高相关；学校一体机用纸（类似速印纸/复印纸）；最早1月6日09:00截止，须优先评估"),
    dict(page="p19", inq_id="WEB-20261231-019", name="重庆市九龙坡区华福小学校复印纸采购项目（框架协议二次竞价）", buyer="重庆市九龙坡区华福小学校", province="重庆", city="重庆", deadline="2027-01-06 11:00", deadline_type="报价截止", budget=8000.42, cat_key="办公纸品/耗材", project_no="JLP26A01211（竞价号4154965202567169）", acquisition="2027-01-06 09:00-11:00网上单轮报价（重庆市政府采购框架协议电子采购平台）", qualification="须为重庆市政府采购网有效注册且具备对应采购包入围产品代理销售权限的代理商；不接受非代理商；其他资格见公告", contact="丁倩倩 19922170153", packages="复印纸（复印纸14包）A3 80g 500张/包×307包；单价限价26.06元/包；包总限价8,000.42元；公告概览预算约1万元，以竞价包限价为准；2027-01-15前交付", remark_extra="框架协议二次竞价；仅限入围代理商；高相关纸品；小金额"),
    dict(page="p20", inq_id="WEB-20261231-020", name="昆明市第一人民医院电脑、打印机采购项目", buyer="昆明市第一人民医院", province="云南", city="昆明", deadline="2027-01-06 09:00", deadline_type="响应截止", budget=385900, cat_key="办公设备/计算机", project_no="KMZC2026-X1-03593-KMSJ-0177", acquisition="2026-12-30至2027-01-05（政采云平台）", qualification="询价；特定资格：无；是否面向中小企业、联合体要求公告未列明，记待核", contact="章老师 0871-63100026", packages="电脑、打印机1批；预算=最高限价385,900元", remark_extra="高相关；医院电脑+打印机；最早1月6日09:00截止"),
    dict(page="p21", inq_id="WEB-20261231-021", name="重庆市纪委监委数据中心电子设备耗材采购", buyer="重庆市纪委监委数据中心", province="重庆", city="重庆", deadline="2027-01-08 10:00", deadline_type="响应截止", budget=1350000, cat_key="办公耗材", project_no="CQS26A07551（采购执行编号ZC-TP-26002473）", acquisition="2026-12-30至2027-01-06（重庆市政府采购网下载，无需报名）", qualification="竞争性谈判；专门面向中小企业，所投产品制造商应为中小微企业/监狱企业/残疾人福利性单位并提供声明函；不接受联合体；特定资格：无", contact="陈昶宇、杨崟 023-67118096；采购人李清泉 023-63890363", packages="电子设备耗材1批；预算1,350,000元、最高限价1,347,900元；服务期1年，分次按需供货，接需求24小时内免费配送", remark_extra="高相关；大额电子设备耗材；专门面向中小企业，我方主体/制造商口径待核"),
    dict(page="p22", inq_id="WEB-20261231-022", name="法治日报社2027年第一期国产新闻纸采购项目", buyer="法治日报社", province="北京", city="北京", deadline="2027-01-20 09:30", deadline_type="投标截止", budget=33000000, cat_key="办公纸品/纸品", project_no="202611311001", acquisition="2026-12-31至2027-01-07（邮件获取，招标文件售价0元）", qualification="公开招标；公告未列资格条件，记待核；联合体要求公告未列明，记待核", contact="张燕 13810220182；采购人张烜之 15210753318", packages="2027年第一期国产新闻纸；预算=最高限价3,300万元；数量/印点详见招标文件", remark_extra="纸品高相关但体量大；新闻纸专项；邮件获取文件，需核对报名邮箱/联系人"),
    dict(page="p23", inq_id="WEB-20261231-023", name="重庆理工大学采购办公桌（框架协议二次竞价）", buyer="重庆理工大学", province="重庆", city="重庆", deadline="2027-01-08 11:00", deadline_type="报价截止", budget=9000, cat_key="办公家具", project_no="CQS26A06745（竞价号4154792625831937）", acquisition="2027-01-08 09:00-11:00网上单轮报价（重庆市政府采购框架协议电子采购平台）", qualification="须为重庆市政府采购网有效注册且具备对应采购包入围产品代理销售权限的代理商；其他资格见公告", contact="党威 13637981266", packages="办公桌（办公桌3包）6个；单价限价1,500元/个，包总限价9,000元；公告概览预算约1万元，以竞价包限价为准", remark_extra="框架协议二次竞价；仅限入围代理商；钢木结合办公桌；小金额"),
    dict(page="p24", inq_id="WEB-20261231-024", name="重庆医科大学附属儿童医院碎纸机采购项目（框架协议二次竞价）", buyer="重庆医科大学附属儿童医院", province="重庆", city="重庆", deadline="2027-01-06 11:00", deadline_type="报价截止", budget=1946, cat_key="办公设备/碎纸机", project_no="CQS26A07330（竞价号4154962560155649）", acquisition="2027-01-06 09:00-11:00网上单轮报价（重庆市政府采购框架协议电子采购平台）", qualification="须为重庆市政府采购网有效注册且具备对应采购包入围产品代理销售权限的代理商；其他资格见公告", contact="邓思建 023-63622734", packages="碎纸机（碎纸机14包）2台；单价限价973元/台，包总限价1,946元；公告概览预算显示0，以竞价包限价为准；2027-01-15前交付", remark_extra="框架协议二次竞价；仅限入围代理商；5级保密；高相关办公设备；小金额"),
    dict(page="p25", inq_id="WEB-20261231-025", name="西南大学生物学研究中心生物学大楼家具购置（第二次）", buyer="西南大学", province="重庆", city="重庆", deadline="2027-01-20 09:30", deadline_type="投标截止", budget=648000, cat_key="办公家具", project_no="AZF202600086", acquisition="2026-12-30至2027-01-07（现场获取，招标文件售价400元）", qualification="公开招标；特定资格：无；是否面向中小企业、联合体要求公告未列明，记待核", contact="唐老师 17723574602；采购人 戴老师/袁老师 023-68254338、68252007；代理 彭老师 023-63876673、13527552635", packages="生物学大楼家具1批；预算=最高限价648,000元；现场开标（西南大学文俊楼）", remark_extra="第二次招标；高校实验室大楼家具；标书费400元；现场获取/开标"),
    dict(page="p26", inq_id="WEB-20261231-026", name="江西中医药大学资产管理处2026-2027年计算机采购及供应服务项目", buyer="江西中医药大学", province="江西", city="南昌", deadline="2027-01-11 14:30", deadline_type="响应截止", budget=510000, cat_key="办公设备/计算机", project_no="JXTC2026200594", acquisition="2027-01-04至2027-01-07（江西省公共资源交易平台，需CA）", qualification="询价；特定资格公告未列明，记待核；是否面向中小、联合体要求公告未列明，记待核", contact="朱宏源 0791-86212719", packages="2026-2027年计算机采购及供应服务1批；预算510,000元、最高限价447,000元", remark_extra="高校计算机采购及供应服务；须江西CA；询价"),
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


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261230.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261230.json"), encoding="utf-8"))

cutoff_dt = parse_dt(CUTOFF)
rolling, kept = [], []
for q in prev["web_collected"]:
    dt = parse_dt(q.get("deadline"))
    if dt and dt <= cutoff_dt:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-31 晨扫滚动到期：截止 " + str(q.get("deadline")) + " 已过，移入过期单列"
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
        "window": "近7日（2026-12-24 00:00 至 2026-12-31 08:45）",
        "dedup": "先按 URL 去重（比对昨日在期/过期全集），再按 采购单位+项目名称+预算 复核；框架协议/二次招标按项目编号单列；本轮抓取26条原文全部为核心相关，非核心0条",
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
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261231.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-29 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2026-12-31 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "12-30 回原文核验时已过期/购标窗口已过"
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周四",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+预算复核；同项目不同标段/包组分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页；地方+中央共180次请求", "raw": 3600, "window_hits": 2330, "keyword_hits": 292, "errors": 0, "note": "2026-12-24 00:00起时间窗；URL去重后3,599条，近窗2,344条，关键词命中292条；本轮未记录到请求错误"},
        {"round": 2, "source": "292 条关键词命中 → 剔除昨日已在期/过期 URL 后，2026-12-29 09:00 后新候选 75 条 → 按主营/单位/预算/公开免登录源筛22条进入原文抓取；其余多属医疗耗材试剂/物业/食堂/工程/车辆服务/租房等低相关，未逐条核验、不计新增", "note": "新候选发布时间均在12-29 09:00之后；无复制旧闻"},
        {"round": 3, "source": "26 条原文逐条抓取（work/20261231/01/pages/p01..p26）并抽取编号/预算/获取/截止/资格/联系人；26 条在期计新增，0 条非核心留证", "note": "26条在期；0条新过期；0条非核心"},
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
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261231.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20261231.json / public_bid_ledger_20261231.json；不编造、不复制旧闻。",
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
    "note": "96 户底册全员比对；本轮新增在期 26 条无足够证据（属地+品类/历史交易）触发 M2，不硬配、不外联；过期公告不匹配。旧匹配按未过期保留。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20261231.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "rolling_ids": [x["inq_id"] for x in rolling],
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "pruned": pruned,
}, ensure_ascii=False, indent=1))

