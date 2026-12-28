# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-28 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20261228/01/pages/p01..p33 原文（CCGP 地方+中央公告），逐条回原文抽字段；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20261228", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2026-12-28 09:05"
DATE = "2026-12-28"

fi = json.load(open(os.path.join(WORK, "pages", "fetch_index.json"), encoding="utf-8"))
URL = {k.split("_")[0]: v["url"] for k, v in fi.items()}

ROWS = [
    dict(page="p01", inq_id="WEB-20261228-001", name="学校触控一体机采购", buyer="福建省长乐华侨中学", province="福建", city="福州", pub="2026-12-27 19:42", deadline="2026-12-31 09:30", deadline_type="响应截止", budget=900000, cat_key="办公设备/触控一体机", project_no="[350182]ZCXZB[TP]2026002", acquisition="2026-12-27至2026-12-30（福建省政府采购网上公开信息系统）", qualification="专门面向中小企业；资格承诺制；不接受联合体；特定资格详见采购文件（公告未列全，记待核）", contact="王海琳、许秀娟、黄小娟、王珊珊 0591-87910387；采购单位 0591-28200876", packages="教室多媒体触控一体机1批（2014年旧设备报废更新）；预算/限价900,000元；签合同后7天进场安装", remark_extra="竞争性谈判；旧设备2014年已报废；7天进场安装；专门面向中小企业"),
    dict(page="p02", inq_id="WEB-20261228-002", name="重庆市荣昌区人民医院采购LED显示屏（RCQ26A00991）框架协议二次竞价", buyer="重庆市荣昌区人民医院", province="重庆", city="重庆", pub="2026-12-27 11:25", deadline="2026-12-31 11:00", deadline_type="报价截止", budget=147810.90, cat_key="办公设备/显示屏", project_no="RCQ26A00991（竞价号4154857752887297）", acquisition="2026-12-31 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备LED全彩6（包6）入围产品代理销售权限；满足交付条款", contact="段瑞麟 13983261539", packages="LED全彩室内屏52.23平方米；包总限价147,810.90元（单价限价2,830元/平方米）；交付至荣昌区人民医院指定会议室", remark_extra="公告交付时间原文“2016-01-10之前”疑似年份笔误，待平台/采购单位复核；框架二次竞价须重庆注册代理商及包6授权"),
    dict(page="p03", inq_id="WEB-20261228-003", name="XY2027-003 新疆维吾尔自治区行政事业单位台式计算机2027年框架协议采购征集", buyer="新疆维吾尔自治区行政事业单位（详见公告正文）", province="新疆", city="乌鲁木齐", pub="2026-12-26 19:27", deadline="2027-01-15 11:00", deadline_type="响应截止", budget=0, cat_key="办公设备/计算机", project_no="XY2027-003", acquisition="2026-12-25至2027-01-04（政采云框架协议采购平台）", qualification="政府采购法第22条；特定资格要求详见征集文件（公告未列明，记待核）；联合体要求见文件", contact="张振啸（原文姓名后带脚注1）；联系电话/采购单位详见公告正文", packages="新疆维吾尔自治区行政事业单位台式计算机2027年框架协议采购，共52个采购包，预估采购数量详见征集文件；公告预算金额栏显示0，无固定总预算", remark_extra="框架协议征集而非单次项目；52个包；预算0为公告栏显示，不作为0元项目；具体包组、资格与报价要求需下载征集文件"),
    dict(page="p04", inq_id="WEB-20261228-004", name="新疆西昆仑有色金属实验室建设项目-生活设备、实验办公和生活家居采购", buyer="和田市科学技术局", province="新疆", city="和田", pub="2026-12-26 19:22", deadline="2027-01-19 11:00", deadline_type="投标截止", budget=2495700, cat_key="办公家具", project_no="HTSZFCG(2026GK)09号", acquisition="2026-12-28至2027-01-05（政采云平台线上获取）", qualification="标项1不专门面向中小企业，符合政策企业给10%价格优惠；联合体/特定资格详见招标文件（记待核）", contact="卜先生 0903-2943079；采购单位 0903-2526077", packages="标项1生活设备、实验办公和生活家居采购；预算2,495,700元、最高限价2,402,717元", remark_extra="公开招标；预算与最高限价均披露；联合体及特定资格待核"),
    dict(page="p05", inq_id="WEB-20261228-005", name="阿克苏市医疗援疆“高峰工程”项目-办公设施购置项目（五次）", buyer="阿克苏市卫生健康委员会", province="新疆", city="阿克苏", pub="2026-12-26 18:50", deadline="2027-01-18 10:30", deadline_type="投标截止", budget=100000, cat_key="办公家具", project_no="2026-97-04", acquisition="2026-12-28至2027-01-05（政采云平台线上获取）", qualification="不专门面向中小企业；联合体/特定资格详见招标文件（记待核）", contact="金永锋、马依拜尔·吾布力 15770015669、13579129812；采购单位 19909977525", packages="办公设施购置1批；预算/最高限价100,000元", remark_extra="第五次采购；公开招标；办公设施小额项目"),
    dict(page="p06", inq_id="WEB-20261228-006", name="绍兴市越城区沥海街道办事处小镇客厅办公家具采购项目", buyer="绍兴市越城区沥海街道办事处", province="浙江", city="绍兴", pub="2026-12-26 11:49", deadline="2027-01-15 10:00", deadline_type="投标截止", budget=569712, cat_key="办公家具", project_no="330602266650010000026-YC2026-11-0041", acquisition="2026-12-25至2027-01-15（政采云平台线上获取）", qualification="专门面向中小企业（货物由中小企业制造，提供声明函）；联合体/特定资格详见招标文件（记待核）", contact="车丹 0575-89116921；采购单位 0575-82771011", packages="小镇客厅办公家具1批；预算/限价569,712元", remark_extra="公开招标；专门面向中小企业；办公家具"),
    dict(page="p07", inq_id="WEB-20261228-007", name="重庆工商大学采购屏风工位、电脑桌、会议桌（CQS26A07541）框架协议二次竞价", buyer="重庆工商大学", province="重庆", city="重庆", pub="2026-12-25 18:40", deadline="2026-12-31 11:00", deadline_type="报价截止", budget=12700, cat_key="办公家具", project_no="CQS26A07541（竞价号4154793810722817）", acquisition="2026-12-31 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备屏风工位17包/电脑桌15包/会议桌24包入围产品代理销售权限；满足交付条款", contact="徐连 023-62768357", packages="屏风工位10个×880元=8,800元；电脑桌3个×900元=2,700元；会议桌1个×1,200元；包总限价合计12,700元", remark_extra="框架二次竞价；三个品目对应三个包，须分别具备包17/15/24入围授权；报价时段已回读原文确认12-31 09:00-11:00"),
    dict(page="p08", inq_id="WEB-20261228-008", name="重庆工商大学采购复印纸（CQS26A07035）框架协议二次竞价", buyer="重庆工商大学", province="重庆", city="重庆", pub="2026-12-25 18:40", deadline="2026-12-31 11:00", deadline_type="报价截止", budget=180000, cat_key="办公纸品/耗材", project_no="CQS26A07035（竞价号4154795314380801）", acquisition="2026-12-31 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备复印纸15包入围产品代理销售权限；满足交付条款", contact="昌春利 62769774", packages="A4 80g 500张/包×7,200包；单价限价25元/包、包总限价180,000元；配送2年按需分批；交付要求2027-01-01前", remark_extra="框架二次竞价；复印纸15包；须重庆注册代理商及包15入围授权；2年按需分批配送"),
    dict(page="p09", inq_id="WEB-20261228-009", name="2027年全区中小学试卷印制纸张采购(JLP26A00947)", buyer="重庆市九龙坡区教师进修学院", province="重庆", city="重庆", pub="2026-12-25 18:10", deadline="2026-12-31 13:30", deadline_type="响应截止", budget=600000, cat_key="办公纸品/耗材", project_no="JLP26A00947", acquisition="网上获取（具体时间见采购文件，公告未列明，记待核）", qualification="联合体/特定资格详见采购文件（公告未列全，记待核）", contact="黄老师 68788639；采购单位 15923225645", packages="70克本白双胶纸80吨、100克双胶纸12吨、100克牛皮纸4吨；预算/最高限价600,000元，按实结算；纸张须正规厂家合格品、不掉粉不透印", remark_extra="询价；试卷印制纸张；响应文件递交开始12-28 13:30；获取时间公告未列明，待核"),
    dict(page="p10", inq_id="WEB-20261228-010", name="云南省农业科学院台式电脑采购", buyer="云南省农业科学院", province="云南", city="昆明", pub="2026-12-25 17:22", deadline="2026-12-31 09:30", deadline_type="响应截止", budget=1040000, cat_key="办公设备/计算机", project_no="YNZC2026-X1-07885-YNSZ-0481", acquisition="2026-12-25至2026-12-30（云南省政府采购电子交易平台/政采云，需CA）", qualification="联合体/特定资格详见询价文件（公告未列全，记待核）；需云南CA", contact="刘青 65360873；采购单位 0871-65106881", packages="台式电脑1批；预算/限价1,040,000元；合同签订后20日历天交付", remark_extra="询价；台式电脑大额；20日历天交付"),
    dict(page="p11", inq_id="WEB-20261228-011", name="重庆市大渡口区司法局采购LED显示屏（DDK26A00386）框架协议二次竞价", buyer="重庆市大渡口区司法局", province="重庆", city="重庆", pub="2026-12-25 17:20", deadline="2026-12-31 11:00", deadline_type="报价截止", budget=106200, cat_key="办公设备/显示屏", project_no="DDK26A00386（竞价号4154793441624065）", acquisition="2026-12-31 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备LED全彩3（包3）入围产品代理销售权限；满足交付条款", contact="庞静逸 13508350991", packages="室内全彩LED屏14.75平方米；包总限价106,200元（单价限价7,200元/平方米）；2027-01-07前交付至大渡口区荣盛城观云郡5号地块3号楼", remark_extra="框架二次竞价；LED全彩3（包3）；采用URL 27949214；同标题27949213/27949241为重复公告已按URL去重"),
    dict(page="p12", inq_id="WEB-20261228-012", name="会理市人民医院办公用品类采购项目", buyer="会理市人民医院", province="四川", city="凉山", pub="2026-12-25 17:07", deadline="2027-01-04 09:30", deadline_type="响应截止", budget=1744000, cat_key="办公用品/日杂", project_no="N5134022026000124", acquisition="2026-12-28至2026-12-30（四川省政府采购一体化平台电子化交易系统）", qualification="不接受联合体；特定资格详见采购文件（公告未列全，记待核）", contact="李老师 0834-5699102；采购单位 0834-5644725", packages="办公用品类1批（2个采购包）；预算1,744,000元", remark_extra="竞争性谈判；2个包；办公用品大额；获取文件12-28至12-30"),
    dict(page="p13", inq_id="WEB-20261228-013", name="彭泽县二中宿舍改造家具（床、柜子、桌椅等）采购项目", buyer="彭泽县第二高级中学", province="江西", city="九江", pub="2026-12-25 16:51", deadline="2027-01-07 09:30", deadline_type="响应截止", budget=441680, cat_key="办公家具", project_no="JXTC2026130222", acquisition="2026-12-28 00:00至2026-12-31 23:30（江西省公共资源交易平台，需CA）", qualification="不接受联合体；特定资格详见采购文件（公告未列全，记待核）；需江西CA", contact="殷兆星 0792-8158155；采购单位 18079212729", packages="宿舍改造家具（床、柜子、桌椅等）1批；预算441,680元、最高限价419,595元", remark_extra="竞争性谈判；宿舍家具；获取窗口12-28至12-31"),
    dict(page="p14", inq_id="WEB-20261228-014", name="安福县人民医院急诊创伤大楼项目家具采购项目", buyer="安福县人民医院", province="江西", city="吉安", pub="2026-12-25 16:51", deadline="2027-01-08 09:30", deadline_type="响应截止", budget=774950, cat_key="办公家具", project_no="ABXZBZC202608065", acquisition="2026-12-29 00:00至2027-01-01 00:00（江西省公共资源交易平台，需CA）", qualification="不接受联合体；特定资格详见采购文件（公告未列全，记待核）；需江西CA", contact="周女士 13113974397；采购单位 13517969836", packages="急诊创伤大楼家具1批；预算/限价774,950元", remark_extra="竞争性谈判；医院大楼家具；获取文件12-29至2027-01-01"),
    dict(page="p15", inq_id="WEB-20261228-015", name="信丰县妇幼保健院打印机等办公设备（JXXL2026-XF-X002-2）电子化询价", buyer="信丰县妇幼保健院", province="江西", city="赣州", pub="2026-12-25 16:27", deadline="2027-01-12 10:00", deadline_type="响应截止", budget=154846, cat_key="办公设备", project_no="JXXL2026-XF-X002-2", acquisition="2026-12-28 00:00至2026-12-31 00:00（江西省公共资源交易平台，需CA）", qualification="不接受联合体；特定资格详见询价文件（公告未列全，记待核）；需江西CA", contact="江女士 0797-3338178；采购单位 0797-3322536", packages="打印机等办公设备1批；预算/限价154,846元", remark_extra="电子化询价；打印机等办公设备；获取窗口12-28至12-31"),
    dict(page="p16", inq_id="WEB-20261228-016", name="南昌大学第二附属医院台式计算机采购项目", buyer="南昌大学第二附属医院", province="江西", city="南昌", pub="2026-12-25 16:27", deadline="2027-01-05 09:30", deadline_type="响应截止", budget=650000, cat_key="办公设备/计算机", project_no="JXTC2026040896", acquisition="2026-12-28 00:00至2026-12-31 23:30（江西省公共资源交易平台，需CA）", qualification="不接受联合体；特定资格详见采购文件（公告未列全，记待核）；需江西CA", contact="桂颖、张鸿 0791-86272683；采购单位 0791-86206395", packages="台式计算机1批；预算650,000元、最高限价600,000元", remark_extra="竞争性谈判；台式计算机；最高限价60万"),
    dict(page="p17", inq_id="WEB-20261228-017", name="歙县新安小学办公电脑采购项目", buyer="歙县新安小学", province="安徽", city="黄山", pub="2026-12-25 15:36", deadline="2027-01-11 08:30", deadline_type="响应截止", budget=1008000, cat_key="办公设备/计算机", project_no="HJSCG2026X028", acquisition="2026-12-24 09:00至2027-01-11 08:30（黄山市公共资源交易平台/交易系统，需CA）", qualification="非专门面向中小企业且不预留份额；不接受联合体；信用记录要求；提供资格声明书和诚信履约承诺函；特定资格详见采购文件（记待核）", contact="张健 0559-6518816；采购单位 13359095878", packages="歙县新安小学幼儿园采购台式电脑23台、歙县新安小学采购台式电脑145台，共168台；预算/最高限价1,008,000元（公告预算栏数字拆分排版为1 00.8万元）；合同签订后30日历天供货安装调试", remark_extra="询价；预算正文100.8万元；概览栏拆行显示1/00.8万元，已按正文1,008,000元登记；截止时间回读原文为2027-01-11 08:30；168台电脑"),
    dict(page="p18", inq_id="WEB-20261228-018", name="恩施市中心医院台式计算机采购项目", buyer="恩施市中心医院", province="湖北", city="恩施", pub="2026-12-25 15:17", deadline="2026-12-31 09:00", deadline_type="响应截止", budget=400000, cat_key="办公设备/计算机", project_no="8a848077a2741b3601a27883255e71e6", acquisition="2026-12-28至2026-12-30（湖北省政府采购电子交易数据汇聚平台，以正文为准）", qualification="联合体/特定资格详见采购文件（公告未列全，记待核）", contact="马骏 0718-8238532", packages="台式计算机1批；预算/限价400,000元", remark_extra="获取文件表头显示12-31至12-31，正文出现12-28/12-30，以正文为准并留证；截止12-31 09:00"),
    dict(page="p19", inq_id="WEB-20261228-019", name="西安市中医医院信息类消耗材料采购项目", buyer="西安市中医医院", province="陕西", city="西安", pub="2026-12-25 14:46", deadline="2026-12-31 10:30", deadline_type="响应截止", budget=1050000, cat_key="办公耗材/耗材", project_no="XCZX2026-0136", acquisition="2026-12-26至2026-12-30（陕西省公共资源交易平台/现场，详见采购文件）", qualification="特定资格见合同包1；中小企业/联合体详见采购文件（公告未列全，记待核）", contact="宿老师 029-61329729；采购单位 89626383", packages="信息类消耗材料1批；预算/限价1,050,000元", remark_extra="竞争性谈判；医院信息类耗材；预算105万"),
    dict(page="p20", inq_id="WEB-20261228-020", name="青县人民医院打印耗材采购项目", buyer="青县人民医院", province="河北", city="沧州", pub="2026-12-25 11:42", deadline="2027-01-08 09:00", deadline_type="响应截止", budget=411177.60, cat_key="办公耗材/耗材", project_no="QXRMYY-2026-018", acquisition="2026-12-28至2026-12-30，每天09:00-12:00、12:00-17:30（河北省公共资源交易服务平台）", qualification="专门面向中小企业且预留≥60%给小微；不接受联合体；特定资格无；信用记录要求", contact="袁士强 0317-8585998；采购单位 0317-4313071", packages="打印硒鼓、墨盒及纸张等相关耗材1批；预算41.11776万元、最高限价411,177.60元；响应截止2027-01-08 09:00", remark_extra="竞争性谈判；专门面向中小企业并预留≥60%给小微；打印耗材+纸张；截止时间回读原文确认"),
    dict(page="p21", inq_id="WEB-20261228-021", name="冕宁县城厢小学校办公设备购置", buyer="冕宁县城厢小学校", province="四川", city="凉山", pub="2026-12-25 11:29", deadline="2027-01-05 09:00", deadline_type="响应截止", budget=300000, cat_key="办公设备/计算机", project_no="N5134332026000109", acquisition="2026-12-25至2026-12-30（四川省政府采购一体化平台电子化交易系统）", qualification="不接受联合体；特定资格详见询价文件（公告未列全，记待核）", contact="李老师 0834-6727779；采购单位 18380416432", packages="办公设备1批；预算300,000元", remark_extra="询价；学校办公设备；获取文件12-25至12-30"),
    dict(page="p22", inq_id="WEB-20261228-022", name="重庆电子科技职业大学采购LED显示屏（CQS26A06421）框架协议二次竞价", buyer="重庆电子科技职业大学", province="重庆", city="重庆", pub="2026-12-25 10:25", deadline="2026-12-31 12:00", deadline_type="报价截止", budget=20000, cat_key="办公设备/显示屏", project_no="CQS26A06421（竞价号4154787483615233）", acquisition="2026-12-31 10:00-12:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备LED全彩5（包5）入围产品代理销售权限；满足交付条款", contact="牛欣玥 18267132801", packages="LED全彩室内屏6.2平方米，包5；预算金额￥2.000000万元（20,000元），包总限价以竞价页面为准", remark_extra="框架二次竞价；LED全彩5（包5）；预算栏2万元；报价时间10:00-12:00；包总限价待平台复核"),
    dict(page="p23", inq_id="WEB-20261228-023", name="江西农业大学教学研讨设备家具采购项目", buyer="江西农业大学", province="江西", city="南昌", pub="2026-12-25 09:01", deadline="2027-01-04 14:30", deadline_type="响应截止", budget=730000, cat_key="办公家具", project_no="JXTC2026200593", acquisition="2026-12-28 00:00至2026-12-31 23:30（江西省公共资源交易平台，需CA）", qualification="不接受联合体；特定资格详见采购文件（公告未列全，记待核）；需江西CA", contact="副锁96号（政府采购部）0791-86212719；采购单位 0791-83813203", packages="教学研讨设备家具1批；预算/限价730,000元", remark_extra="竞争性谈判；教学研讨家具；获取窗口12-28至12-31"),
    dict(page="p24", inq_id="WEB-20261228-024", name="北京林业大学雄安校区学生处家具采购项目", buyer="北京林业大学（雄安校区）", province="河北", city="雄安新区", pub="2026-12-25 22:47", deadline="2027-01-15 09:30", deadline_type="投标截止", budget=812620, cat_key="办公家具", project_no="北林招（货）[ZB2026]1013号", acquisition="2026-12-25至2027-01-04（北京林业大学采购与招标管理中心/线上获取，详见公告）", qualification="专门面向中小企业；联合体/特定资格详见招标文件（记待核）", contact="李晓冰、刘晶晶、李倩、金俐成、张书玲、卢雪、丁峥敏 010-60624505转807；采购单位 刘老师、张老师 010-62337427", packages="学生工作用房、心理中心、就创中心家具1批；预算/限价812,620元", remark_extra="公开招标；雄安校区；专门面向中小企业；家具"),
    dict(page="p25", inq_id="WEB-20261228-025", name="山西省朔州市消防救援支队2026年办公用品供应商采购项目", buyer="朔州市消防救援支队", province="山西", city="朔州", pub="2026-12-25 19:50", deadline="2027-01-04 15:30", deadline_type="响应截止", budget=400000, cat_key="办公用品/耗材", project_no="SXXY-2026-12-008", acquisition="2026-12-25至2026-12-29（山西政府采购平台/代理机构，详见公告）", qualification="专门面向中小企业；特定资格无；联合体待核", contact="张先生 18234941119", packages="日常办公用品供应商，含桌面耗材、硒鼓、墨盒、色带、碳粉、复印纸等，据实订单结算；预算/限价400,000元", remark_extra="竞争性谈判；办公用品年度供应商；专门面向中小企业"),
    dict(page="p26", inq_id="WEB-20261228-026", name="兰州大学榆中校区研究生2#公寓家具购置项目", buyer="兰州大学", province="甘肃", city="兰州", pub="2026-12-25 17:55", deadline="2027-01-20 10:00", deadline_type="投标截止", budget=6204900, cat_key="办公家具", project_no="LZU-2026-267-HW-GK", acquisition="2026-12-28至2027-01-04（兰州大学采购与招标管理办公室/线上获取）", qualification="专门面向中小企业；特定资格无；联合体待核", contact="张玉花 0931-8912677；采购单位 曹老师、刘老师 0931-8912932，zbk@lzu.edu.cn", packages="研究生2#公寓家具1批；预算/限价6,204,900元", remark_extra="公开招标；大额公寓家具；专门面向中小企业；邮箱原文如此"),
    dict(page="p27", inq_id="WEB-20261228-027", name="山东省聊城市消防救援支队2026年消防员之家家具家电采购项目（三次）", buyer="聊城市消防救援支队", province="山东", city="聊城", pub="2026-12-25 16:50", deadline="2027-01-15 09:00", deadline_type="投标截止", budget=217700, cat_key="办公家具", project_no="XLCQTCG-2026-276", acquisition="2026-12-26至2027-01-04（聊城市公共资源交易平台/线上获取）", qualification="须合法营业执照及供货安装售后能力；专门面向中小/联合体详见招标文件（记待核）", contact="郭红盈 13475731877；采购单位 刘主任 0635-8626627", packages="消防员之家家具家电1批；预算/限价217,700元", remark_extra="第三次采购；公开招标；家具家电混合包"),
    dict(page="p28", inq_id="WEB-20261228-028", name="济南市历下区消防救援大队办公生活家具采购项目（二次）", buyer="济南市历下区消防救援大队", province="山东", city="济南", pub="2026-12-25 16:47", deadline="2027-01-15 09:30", deadline_type="投标截止", budget=493350.50, cat_key="办公家具", project_no="SDZZ-2026-060", acquisition="2026-12-26至2027-01-04（山东省政府采购平台/线上获取）", qualification="非专门面向中小企业；联合体/特定资格详见招标文件（记待核）", contact="沈仕强 13345100828；采购单位 0531-81778297", packages="办公生活家具1批；预算/限价493,350.50元", remark_extra="第二次采购；公开招标；非专门面向中小企业"),
    dict(page="p29", inq_id="WEB-20261228-029", name="深圳市光明区消防救援大队2026年办公和生活物资配送服务采购项目", buyer="深圳市光明区消防救援大队", province="广东", city="深圳", pub="2026-12-25 16:38", deadline="2027-01-15 09:30", deadline_type="投标截止", budget=1416306.80, cat_key="办公用品/日杂", project_no="0724-2631SZ968440", acquisition="2026-12-25至2027-01-04（深圳政府采购智慧监管平台/国义招标，详见公告）", qualification="采购需求为办公和生活物资配送服务；中小企业/联合体/特定资格详见招标文件（记待核）", contact="谢宁多、黄颖 0755-82331226；采购单位 吴工 0755-27166323", packages="办公和生活物资配送服务1项；预算/限价1,416,306.80元", remark_extra="公开招标；深圳本地项目；配送服务而非一次性供货；需核对是否接受联合体及中小企业声明要求"),
    dict(page="p30", inq_id="WEB-20261228-030", name="昆明铁路公安局昆明公安处昆明片区办公耗材定点采购项目（二次）", buyer="昆明铁路公安局昆明公安处", province="云南", city="昆明", pub="2026-12-25 15:30", deadline="2027-01-15 09:30", deadline_type="投标截止", budget=400000, cat_key="办公耗材/耗材", project_no="0724-2631KM147969", acquisition="2026-12-25至2027-01-04（国义招标/云南省公共资源交易平台，详见公告）", qualification="非专门面向中小企业；单位负责人/控股关系限制；特定资格详见招标文件（记待核）", contact="谭韬、朱林、高扑莲、丁恒升、郭子雄 0871-63131173；采购单位 孙警官 0871-66122698", packages="昆明片区通用耗材定点采购，按实际发生结算；预算400,000元", remark_extra="第二次采购；公开招标；办公耗材定点供应"),
    dict(page="p31", inq_id="WEB-20261228-031", name="深圳海关2027年数据分中心跨境车辆电子识别卡及配套耗材采购项目", buyer="深圳海关（数据分中心）", province="广东", city="深圳", pub="2026-12-25 14:28", deadline="2027-01-15 09:00", deadline_type="投标截止", budget=902190, cat_key="办公耗材/其他", project_no="SZZXDL-2026-03818", acquisition="2026-12-25至2027-01-14（深圳政府采购自行采购系统）", qualification="联合体/中小企业/特定资格详见招标文件（公告未列全，记待核）；信用记录要求", contact="陈康、王捷、康娇艳、范舜矩、王丽 0755-82997987；采购单位 王蕾", packages="跨境车辆电子识别卡及配套耗材1批；预算/限价902,190元", remark_extra="公开招标；深圳海关项目；电子识别卡及配套耗材；非普通办公耗材，需核对产品资质"),
    dict(page="p32", inq_id="WEB-20261228-032", name="中国国际电子商务中心2027年办公设备零配件供应服务项目", buyer="中国国际电子商务中心", province="北京", city="北京", pub="2026-12-25 13:13", deadline="2026-12-31 09:30", deadline_type="响应截止", budget=1700000, cat_key="办公设备", project_no="4000168881793762619952-2026122418", acquisition="2026-12-26至2026-12-30（北京海淀现场获取）", qualification="特定资格无（/）；信用记录要求；联合体详见采购文件（记待核）", contact="赵艺芬 15600615939；采购单位 万海振 010-65198192", packages="台式机、笔记本、打印机、复印机等办公设备零配件供应服务1项；预算/限价1,700,000元", remark_extra="竞争性谈判；办公设备零配件供应服务；现场获取采购文件；中央单位项目"),
    dict(page="p33", inq_id="WEB-20261228-033", name="中国国际电子商务中心2027年原厂耗材供应服务项目", buyer="中国国际电子商务中心", province="北京", city="北京", pub="2026-12-25 13:12", deadline="2026-12-31 13:30", deadline_type="响应截止", budget=1900000, cat_key="打印设备/耗材", project_no="4000168881793763021507-2026122419", acquisition="2026-12-26至2026-12-30（北京海淀现场获取）", qualification="特定资格无（/）；信用记录要求；联合体详见采购文件（记待核）", contact="赵艺芬 15600615939；采购单位 万海振 010-65198192", packages="2027年原厂耗材供应服务1项；预算/限价1,900,000元", remark_extra="竞争性谈判；原厂耗材供应服务；现场获取采购文件；中央单位项目"),
]

EXCLUDED = []


def clear_id():
    return {
        "name": "", "buyer": "", "province": "", "city": "", "pub": "", "deadline": "",
        "deadline_type": "", "budget": 0.0, "project_no": "", "acquisition": "",
        "qualification": "", "contact": "", "packages": "", "remark_extra": "",
        "source_platform": "中国政府采购网（CCGP 公告原文）",
        "verify_state": "已核验·12-28回原文",
        "expired": False,
    }


def build_item(r):
    it = clear_id()
    it["page"] = r["page"]
    for k, v in r.items():
        if k in ("page", "expire_reason"):
            continue
        it[k] = v
    it["source_url"] = URL[r["page"]]
    it["collected_at"] = NOW_S[:16]
    it["cat_key"] = r["cat_key"]
    it["expired"] = bool(r.get("expired"))
    it["remark"] = "编号%s；获取文件：%s；资格：%s；联系：%s；包组：%s；%s" % (
        r["project_no"], r["acquisition"], r["qualification"], r["contact"], r["packages"], r["remark_extra"])
    if r.get("expire_reason"):
        it["remark"] += "；" + r["expire_reason"]
    dl = datetime.strptime(r["deadline"], "%Y-%m-%d %H:%M")
    it["days_left"] = (dl - NOW).days
    return it


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261225.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261225.json"), encoding="utf-8"))

# 滚动到期：deadline <= cutoff，或购标窗口已于12-27前关闭（虽投标截止未到但已无法合法获取采购文件）
ROLLING_WINDOW_CLOSED = {
    "WEB-20261224-005": "购标窗口2026-12-25截止（线上获取），虽响应截止12-29 08:30但无法继续获取文件",
    "WEB-20261223-018": "购标窗口2026-12-25截止（政采云），虽响应截止12-29 09:00但无法继续获取文件",
    "WEB-20261223-020": "购标窗口2026-12-25截止（网上获取），虽响应截止12-29 14:00但无法继续获取文件",
    "WEB-20261224-010": "购标窗口2026-12-25截止（政采云，需云南CA），虽响应截止12-30 08:30但无法继续获取文件",
}
rolling, kept = [], []
for q in prev["web_collected"]:
    dl = str(q.get("deadline") or "")
    if dl and dl <= CUTOFF:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-28 晨扫滚动到期：截止 " + dl + " 已过，移入过期单列"
        q2["days_left"] = 0
        q2["rolling_reason"] = "deadline " + dl + " <= cutoff " + CUTOFF
        rolling.append(q2)
    elif q.get("inq_id") in ROLLING_WINDOW_CLOSED:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-28 晨扫滚动到期：" + ROLLING_WINDOW_CLOSED[q["inq_id"]]
        q2["days_left"] = 0
        q2["rolling_reason"] = ROLLING_WINDOW_CLOSED[q["inq_id"]]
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
        "window": "近7日（2026-12-22 00:00 至 2026-12-28 09:05）",
        "dedup": "先按 URL 去重（比对昨日113在期+61过期共174 URL），再按 采购单位+项目名称+预算 复核；同批重复公告（p11三URL）保留主URL并留证；框架二次竞价按新竞价号单列",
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
    "non_core_excluded": [],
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
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261228.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 标讯台账
window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-25 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2026-12-28 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = x.get("expire_reason", "12-28 回原文核验时已过期/购标窗口已过")
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周一",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+预算复核；同项目不同标段/竞价号/包组分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页；地方+中央共180次请求", "raw": 3540, "window_hits": 2367, "keyword_hits": 283, "errors": 3, "note": "2026-12-21 00:00起时间窗；URL去重后3,540条，请求错误3条未纳入（已如实记录）"},
        {"round": 2, "source": "283 条关键词命中 → 比对 12-25 已入账113在期+61过期共174 URL；排除12-25 08:37前旧闻与非主营词 → 131 条新候选 → 按主营/单位/预算筛33条进入原文抓取；其余98条多属医疗耗材/物业/食堂/工程/图书等低相关，未逐条核验、不计新增", "note": "新候选发布时间均在12-25 08:37之后；无复制旧闻"},
        {"round": 3, "source": "33 条原文逐条抓取（work/20261228/01/pages/p01..p33）并抽取编号/预算/获取/截止/资格/联系人", "note": "33条在期；0条新过期；0条非核心留证"},
    ],
    "new_verified": [
        {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "acquisition", "qualification", "contact", "packages", "source_platform", "source_url", "remark", "verify_state")}
        for x in new_open
    ],
    "window_closed_or_expired": window,
    "carried_open_from_db_not_reverified_this_run": prev["existing_valid"],
    "leads_not_counted": prev["web_leads"],
    "non_core_excluded": [],
    "dedup_issues": [
        {"item": "p02 重庆荣昌区人民医院 LED 交付日期", "decision": "公告原文交付时间写“2016-01-10之前”，明显早于公告发布年份2026，疑似笔误；按原文留证并标待核，不擅自改写，需平台/采购单位复核"},
        {"item": "p03 新疆台式计算机框架征集预算", "decision": "公告预算金额栏显示￥0，属框架征集无固定总预算；按原值0登记并在摘要注明“非0元项目”，52个包、预估数量与特定资格需下载征集文件核实"},
        {"item": "p07 重庆工商大学屏风工位/电脑桌/会议桌", "decision": "三个品目分属包17/15/24，公告包总限价合计12,700元；报价时段回读原文为12-31 09:00-11:00；须分别具备对应包入围授权"},
        {"item": "p11 大渡口区司法局 LED 三个同标题URL", "decision": "CCGP 同标题出现27949213/27949214/27949241，采用27949214为台账主URL，其余按URL去重并留证"},
        {"item": "p17 歙县新安小学预算栏拆分显示", "decision": "公告正文预算金额数字拆行显示为1/00.8万元、最高限价100.8万元；按正文100.8万元即1,008,000元登记；截止时间经回读原文为2027-01-11 08:30；共168台电脑"},
        {"item": "p18 恩施市中心医院获取文件时间", "decision": "公告表头获取时间显示12-31至12-31，正文出现12-28/12-30；以正文12-28至12-30登记并留证；投标截止12-31 09:00"},
        {"item": "p22 重庆电子科技职业大学 LED", "decision": "公告概览预算￥2.000000万元（20,000元），LED全彩5（包5）6.2㎡；包总限价未在抽取正文直接读到，待平台复核，预算按20,000元登记"},
        {"item": "p29/p31 深圳项目资格门槛", "decision": "公告抽取正文未完整列明中小企业/联合体/特定资格；统一记待核，不记符合；p29为配送服务、p31为电子识别卡及配套耗材，均需进一步核对产品/服务资质"},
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
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261228.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20261228.json / public_bid_ledger_20261228.json；不编造、不复制旧闻。",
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
        if it.get("inq_id") in kept_ids and str(it.get("deadline") or "") > CUTOFF:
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
    "note": "96 户底册全员比对；本轮新增在期 33 条无足够证据（属地+品类/历史交易）触发 M2，不硬配、不外联；过期公告不匹配。旧匹配按未过期保留，WEB-20261223-020 因购标窗口12-25关闭已剔除。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20261228.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "rolling_ids": [x["inq_id"] for x in rolling],
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "pruned": pruned,
}, ensure_ascii=False, indent=1))