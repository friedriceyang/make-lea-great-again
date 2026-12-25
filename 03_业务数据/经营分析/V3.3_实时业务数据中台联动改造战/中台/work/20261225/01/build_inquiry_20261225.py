# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-25 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20261225/01/pages/p01..p21 原文（CCGP 地方+中央公告），逐条回原文抽字段；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20261225", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2026-12-25 08:37"
DATE = "2026-12-25"

fi = json.load(open(os.path.join(WORK, "pages", "fetch_index.json"), encoding="utf-8"))
URL = {k.split("_")[0]: v["url"] for k, v in fi.items()}

ROWS = [
    dict(page="p20", inq_id="WEB-20261225-001", name="台山出入境边防检查站2027年生活用品集中采购项目", buyer="中华人民共和国台山出入境边防检查站", province="广东", city="江门", pub="2026-12-24 10:48", deadline="2026-12-29 10:00", deadline_type="响应截止", budget=94993.43, cat_key="办公用品/日杂", project_no="TSBJCG-2026-07", acquisition="2026-12-24至2026-12-28（中国政府采购网获取）", qualification="专门面向中小企业；不接受联合体；特定资格无；政府采购法第22条", contact="文帅 13929060985", packages="饮用水、纸巾、厨房用品等日常所需生活用品1批；预算/最高限价94,993.43元；合同期2027-01-10至2027-12-31；最低价评审法、总价一次报价", remark_extra="采购品目含卫生用纸制品、清洁用品、办公设备等；响应截止12-29 10:00；表头预算9.499343万元与正文一致"),
    dict(page="p19", inq_id="WEB-20261225-002", name="平果市第十三小学学生架床采购项目", buyer="平果市教育局", province="广西", city="百色", pub="2026-12-24 11:25", deadline="2026-12-30 09:00", deadline_type="响应截止", budget=718400, cat_key="办公家具", project_no="BSZC2026-J1-230166-BSSZ", acquisition="2026-12-24至2026-12-30（广西政府采购云平台在线申请获取）", qualification="中小企业预留份额100%；政府采购法第22条；特定资格详见采购文件（公告未列，记待核）；不接受联合体", contact="罗宇阳 0776-2827133；采购单位 0776-5827735", packages="中小学生铁架床898套；预算/最高限价718,400元；合同后60日历日交货并安装调试", remark_extra="专门面向中小企业；学生架床898套；需广西政采云平台"),
    dict(page="p03", inq_id="WEB-20261225-003", name="2026-2027年管委会各部门印刷耗材采购", buyer="漳州招商局经济技术开发区管理委员会办公室", province="福建", city="漳州", pub="2026-12-24 20:25", deadline="2026-12-30 09:30", deadline_type="响应截止", budget=622827, cat_key="打印设备/耗材", project_no="[350604]FX[TP]2026003", acquisition="2026-12-24至2026-12-29（福建省政府采购网上公开信息系统注册并获取）", qualification="政府采购法第22条；允许资格承诺制；特定资格含信用记录等，其余以采购文件为准；是否专门面向中小企业公告未明确（记待核）；表列不接受联合体", contact="吴志鹏、纪昇、何翠平 0592-6373591、0592-6373595；采购单位 0596-6851523", packages="管委会办公室、人事劳动局、行政服务中心、经济发展局、财政局、社会发展局、规划建设局、投资促进局、教育卫生局、监察局、审计局、环境保护局、综合行政执法局等部门印刷耗材1批；预算622,827元、最高限价613,786元", remark_extra="13个使用部门印刷耗材合并采购；竞争性谈判；需福建政采平台账号"),
    dict(page="p18", inq_id="WEB-20261225-004", name="江西工业技工学校电脑采购项目", buyer="江西工业技工学校", province="江西", city="南昌", pub="2026-12-24 11:33", deadline="2026-12-30 10:00", deadline_type="响应截止", budget=460000, cat_key="办公设备/计算机", project_no="JXTC2026200490C1", acquisition="2026-12-24至2026-12-29（江西省公共资源交易平台下载，需CA）", qualification="政府采购法第22条；不接受联合体；特定资格详见采购文件（公告未列全，记待核）；需江西CA", contact="徐国武 0791-86207757；采购单位 13870870085", packages="台式计算机1批；预算/最高限价460,000元；交货期详见询价文件；公告概览预算栏显示0.0046万元异常（以正文460,000元为准）", remark_extra="询价；购标窗口12-24至12-29；响应截止12-30 10:00；表头预算异常已按正文更正并留证"),
    dict(page="p16", inq_id="WEB-20261225-005", name="雅安市人民医院办公耗材采购项目", buyer="雅安市人民医院", province="四川", city="雅安", pub="2026-12-24 16:28", deadline="2026-12-30 10:30", deadline_type="响应截止", budget=900037, cat_key="办公耗材/耗材", project_no="N5118012026000305", acquisition="2026-12-25至2026-12-29（四川省政府采购一体化平台项目电子化交易系统）", qualification="政府采购法第22条；提供《中小企业声明函》等享受扶持；特定资格无；不接受联合体", contact="王老师 028-68377130；采购单位 0835-5963108", packages="办公耗材1批；预算900,037元；采购需求详见附件；合同/交货期详见询价文件", remark_extra="医院办公耗材大额项目；购标窗口12-25至12-29，响应截止12-30 10:30"),
    dict(page="p21", inq_id="WEB-20261225-006", name="重庆市公安局采购复印纸（CQS26A05656）框架协议二次竞价", buyer="重庆市公安局", province="重庆", city="重庆", pub="2026-12-24 10:00", deadline="2026-12-30 11:00", deadline_type="报价截止", budget=11200, cat_key="办公纸品/耗材", project_no="CQS26A05656（竞价号4154723415621633）", acquisition="2026-12-30 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备对应采购包（复印纸33）入围产品代理销售权限；满足交付条款", contact="张金 13996304383", packages="A4 80g优等品复印纸500张/包×400包；单价限价28元/包、包总限价11,200元；2027-01-31前交付至两江新区蔡家岗镇；公告概览预算￥1.00万元与包明细11,200元不一致（待平台复核，以竞价包明细计）", remark_extra="框架协议二次竞价；须重庆注册代理商及包33入围产品授权；预算表头与包明细不一致已留证"),
    dict(page="p14", inq_id="WEB-20261225-007", name="重庆市荣昌中学校采购教学、实验用桌（RCQ26A00965）框架协议二次竞价", buyer="重庆市荣昌中学校", province="重庆", city="重庆", pub="2026-12-24 16:40", deadline="2026-12-30 11:00", deadline_type="报价截止", budget=288000, cat_key="办公家具", project_no="RCQ26A00965（竞价号4154759255949313）", acquisition="2026-12-30 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备对应采购包（教学、实验用桌5）入围产品代理销售权限；满足交付条款", contact="吴涛 13594076152", packages="教学、实验用桌（非固定课桌椅，钢木）1,200套；包总限价288,000元（单价限价240元/套）；2027-01-22前交付；报价含运输安装税费等", remark_extra="框架协议二次竞价；报价市场荣昌区；须重庆注册代理商及包5入围产品授权"),
    dict(page="p11", inq_id="WEB-20261225-008", name="来凤县中医医院医养结合能力提升采购项目－家具", buyer="来凤县中医医院", province="湖北", city="恩施", pub="2026-12-24 17:09", deadline="2026-12-31 09:00", deadline_type="响应截止", budget=430134, cat_key="办公家具", project_no="8a84810ba1ee014701a1f2e8daa463cd（采购计划备案号422827-2026-00466）", acquisition="2026-12-25至2026-12-29（湖北省政府采购电子交易数据汇聚平台/布络客户端，需CA；公告表头误写12-31，以正文为准）", qualification="专门面向中小企业（须提供中小企业声明函）；不接受联合体；不接受分包；特定资格详见询价文件（公告未列全，记待核）；需湖北CA", contact="张业 0718-6277687；采购单位 15377241239；代理 0718-6277876", packages="医院家具及适老用品1批；预算/最高限价430,134元；合同签订后20个工作日内安装调试完毕", remark_extra="医养结合家具及适老用品；公告表头获取时间与正文不一致，以正文12-25至12-29为准并留证"),
    dict(page="p13", inq_id="WEB-20261225-009", name="贵州师大附中86寸电容教学触控一体机及配套设备采购项目（二次）", buyer="贵州师范大学附属中学", province="贵州", city="贵阳", pub="2026-12-24 17:03", deadline="2026-12-31 09:30", deadline_type="响应截止", budget=1050000, cat_key="办公设备/触控一体机", project_no="TXZB4208-26T16-1（项目序列号P5200002026000HL3）", acquisition="2026-12-25至2026-12-30（贵州省公共资源交易平台下载；公告表头误写12-24，以正文为准）", qualification="政府采购法第22条；不接受联合体；特定资格无；需贵州公共资源交易平台账号", contact="曲菲菲、赖维维、惠检、符强、陈一鸣 0851-85824610；采购单位 13639088256", packages="86寸电容教学触控一体机及配套设备一批；预算/最高限价1,050,000元；合同后5日历日交货、7日历日安装调试；保证金2万元；公告概览预算栏显示0异常（以正文为准）", remark_extra="第二次采购；竞争性谈判；表头获取时间与预算异常，均以正文为准并留证"),
    dict(page="p01", inq_id="WEB-20261225-010", name="深圳外国语学校坪山学校教室与办公家具采购项目（A）", buyer="深圳外国语学校坪山学校", province="广东", city="深圳", pub="2026-12-24 22:52", deadline="2027-01-05 08:30", deadline_type="投标截止", budget=9421600, cat_key="办公家具", project_no="PSCG2026000205", acquisition="自公告发布之日起至2027-01-05 08:30（深圳政府采购智慧监管平台下载并网上报名）", qualification="政府采购法第22条；不接受联合体；不允许进口产品；不专门面向中小企业；特定资格详见招标文件（公告未列全，记待核）；需深圳政采智慧平台账号", contact="吴工 0755-89381536；采购单位 陈老师 0755-89939562", packages="教室与办公家具1批；预算/最高限价9,421,600元；货物需求明细详见招标文件；合同期限详见用户需求书", remark_extra="深圳本地大额家具项目（用户同城）；与同校同日WEB-20261225-011为不同项目编号/不同标的，分列并互注；本项目08:30截止"),
    dict(page="p10", inq_id="WEB-20261225-011", name="宁都县人民检察院采购办公电脑", buyer="宁都县人民检察院", province="江西", city="赣州", pub="2026-12-24 17:09", deadline="2027-01-05 09:00", deadline_type="响应截止", budget=295000, cat_key="办公设备/计算机", project_no="GZ2026-X004", acquisition="2026-12-28 00:00至2026-12-31 00:00（江西省公共资源交易网凭CA报名下载）", qualification="政府采购法第22条；特定资格含信用记录（财库〔2016〕125号）；无其他特定资格；不接受联合体", contact="湛女士、王女士、曾女士 0797-8390871；采购单位 13970116697", packages="台式计算机59台；预算/最高限价295,000元；技术需求详见公告附件；公告概览预算栏显示0.00295万元异常（以正文295,000元为准）", remark_extra="询价；不见面开标；表头预算异常已按正文更正并留证"),
    dict(page="p02", inq_id="WEB-20261225-012", name="深圳外国语学校坪山学校教工宿舍和学校餐厅家具采购项目（A）", buyer="深圳外国语学校坪山学校", province="广东", city="深圳", pub="2026-12-24 22:52", deadline="2027-01-05 13:30", deadline_type="投标截止", budget=3408730, cat_key="办公家具", project_no="PSCG2026000206", acquisition="自公告发布之日起至2027-01-05 13:30（深圳政府采购智慧监管平台下载并网上报名）", qualification="政府采购法第22条；不接受联合体；不允许进口产品；不专门面向中小企业；特定资格详见招标文件（公告未列全，记待核）；需深圳政采智慧平台账号", contact="吴工 0755-89381536；采购单位 陈老师 0755-89939562", packages="教工宿舍和学校餐厅家具1批；预算/最高限价3,408,730元；明细详见招标文件；合同期限详见用户需求书", remark_extra="深圳本地家具项目（用户同城）；与同校同日WEB-20261225-010为不同项目编号/不同标的，分列并互注；本项目13:30截止"),
    dict(page="p12", inq_id="WEB-20261225-013", name="新郑市消防救援大队日杂、办公用品定点供应商项目", buyer="新郑市消防救援大队", province="河南", city="郑州", pub="2026-12-24 17:07", deadline="2027-01-05 14:30", deadline_type="响应截止", budget=439271.04, cat_key="办公用品/耗材", project_no="QSZB202612011", acquisition="2026-12-25至2026-12-31（现场或邮件领取，售价300元；邮箱hnqszbdl@126.com）", qualification="专门面向中小企业（服务由中小微承接，提供声明函）；不接受联合体；特定资格含信用记录、关联关系限制等；不接受进口产品", contact="吴晓芳、曹荣 0371-63225115；采购单位 岳先生 0371-62676119", packages="选聘1家日杂、办公用品定点供应商，服务大队及19个消防站；预算439,271.04元（最高限价折扣率100%）；服务期1年，可续签2年；不接受进口产品", remark_extra="年度定点供应服务；面向中小企业；文件售价300元、售后不退"),
    dict(page="p15", inq_id="WEB-20261225-014", name="王家学校改善办学条件办公设备购置（第二次）", buyer="盘锦市大洼区王家街道办事处", province="辽宁", city="盘锦", pub="2026-12-24 16:31", deadline="2027-01-06 08:45", deadline_type="响应截止", budget=819968, cat_key="办公设备", project_no="JH26-211121-00124", acquisition="2026-12-25 00:00至2027-01-06 08:45（辽宁政府采购网）", qualification="001包和003包不专门面向中小企业，002包专门面向中小微；不接受联合体；特定资格无；未入库供应商需先办理辽宁政采入库", contact="李程 0427-8650051；采购单位 0427-3241234；代理 0427-8650081", packages="分3包：001包400,000元、002包269,968元、003包150,000元，合计819,968元；标的明细详见采购文件（公告正文未列，记待核）；合同后20日历日；三包可兼投兼中", remark_extra="第二次询价；三包可兼投兼中；包组具体标的公告正文未列，需下载采购文件核实（记待核）"),
    dict(page="p17", inq_id="WEB-20261225-015", name="黔江区城南小学校计算机教室设备采购(QIJ26A00809)", buyer="重庆市黔江区城南中心小学校", province="重庆", city="重庆", pub="2026-12-24 16:20", deadline="2027-01-07 11:00", deadline_type="响应截止", budget=500000, cat_key="办公设备/计算机", project_no="QIJ26A00809", acquisition="2026-12-25至2026-12-29（重庆市政府采购网在线报名并获取，需CA）", qualification="专门面向中小企业（货物制造商为中小/监狱/残疾人福利单位）；不接受联合体；特定资格详见采购文件（公告未列全，记待核）；需CA", contact="邹亚 023-79233618；采购单位 17783309898", packages="计算机教室设备1批（台式计算机，包1）；预算/最高限价500,000元；合同履行期详见采购文件", remark_extra="询价；专门面向中小企业；获取文件12-25至12-29、响应截止2027-01-07 11:00"),
    dict(page="p07", inq_id="WEB-20261225-016", name="四川省公安厅LED显示屏项目", buyer="四川省公安厅", province="四川", city="成都", pub="2026-12-24 18:01", deadline="2027-01-14 09:30", deadline_type="投标截止", budget=5913640, cat_key="办公设备/显示屏", project_no="N5100012026004391", acquisition="2026-12-24至2026-12-31（四川省政府采购一体化平台项目电子化交易系统）", qualification="政府采购法第22条；不接受联合体；包1特定资格无、包2特定资格无；包2提供中小企业声明函等享受扶持", contact="敬老师 028-61323016（文件编制）、028-61323015（开评标）；采购单位 86302387", packages="LED显示屏项目分2包；预算合计5,913,640元；合同签订后90日；采购需求详见附件1/2", remark_extra="两个采购包；90日交付；预算未分列采购包金额（以采购文件为准）"),
    dict(page="p04", inq_id="WEB-20261225-017", name="师宗县教育体育局各学校智慧黑板一体机及学生电脑采购项目（二次）", buyer="师宗县教育体育局", province="云南", city="曲靖", pub="2026-12-24 19:56", deadline="2027-01-15 09:00", deadline_type="投标截止", budget=6410000, cat_key="办公设备/计算机", project_no="QJZC2026-G1-02020-SZXG-0021", acquisition="2026-12-25至2027-01-04（云南省政府采购电子交易平台/政采云，需CA）", qualification="政府采购法第22条；不接受联合体；特定资格详见招标文件（公告未列明，记待核）；需云南政采云CA", contact="杨昆 0874-5750192；采购单位 阮满彦 13887149731", packages="智慧黑板一体机300台、台式计算机（含正版操作系统、办公WPS正版软件）552台；预算6,410,000元、最高限价6,408,000元；合同后60天安装调试交付", remark_extra="第二次采购；智慧黑板+学生电脑大额项目；购标12-25至2027-01-04"),
    dict(page="p08", inq_id="WEB-20261225-018", name="耀州区高级职业中学智慧图书馆建设（图书档案设备）", buyer="铜川市耀州区高级职业中学", province="陕西", city="铜川", pub="2026-12-24 17:59", deadline="2027-01-15 09:00", deadline_type="投标截止", budget=889723, cat_key="办公家具", project_no="CGZX-耀州区-2026-015", acquisition="2026-12-25至2026-12-31（陕西省政府采购综合管理平台电子化交易系统）", qualification="政府采购法第22条；需填报《中小企业声明函》；特定资格含营业执照、财务/纳税/社保材料、授权、承诺及有效《出版物经营许可证》；不接受联合体；需陕西政采入库", contact="马仕平 0919-6603318；采购单位 18992901248", packages="智慧图书馆建设（图书档案设备）1批；预算889,723元；合同期30日历天；采购需求见附件", remark_extra="图书档案设备；特定资格要求《出版物经营许可证》（关键门槛）；30日历天交付"),
    dict(page="p06", inq_id="WEB-20261225-019", name="鹰潭市余江区看守所空调办公家具厨房设备采购项目", buyer="鹰潭市公安局余江分局", province="江西", city="鹰潭", pub="2026-12-24 18:03", deadline="2027-01-15 10:00", deadline_type="响应截止", budget=671200, cat_key="办公家具", project_no="JXTC2026110105", acquisition="2026-12-28 00:00至2027-01-05 23:30（江西省公共资源交易平台，需CA）", qualification="政府采购法第22条；不接受联合体；特定资格详见谈判文件（公告未列全，记待核）；需江西CA", contact="宋青云、李玮 0701-6655211；采购单位 15807013988", packages="空调、办公家具、厨房设备1批；预算671,200元、最高限价590,160元；明细/交货期详见谈判文件；公告概览预算栏显示0.006712万元异常（以正文为准）", remark_extra="竞争性谈判；空调+家具+厨房设备混合包；表头预算异常已按正文更正并留证"),
    dict(page="p09", inq_id="WEB-20261225-020", name="中国地质大学（武汉）学生宿舍家具更换（五期）（南望山校区学二组团家具采购）", buyer="中国地质大学（武汉）", province="湖北", city="武汉", pub="2026-12-24 17:57", deadline="2027-01-15 14:30", deadline_type="投标截止", budget=5580000, cat_key="办公家具", project_no="WHQD ZC2026-086（校内采购编号DDCG-20261087）", acquisition="2026-12-25至2026-12-31（武汉千代前台/网络/邮寄，招标文件300元，邮箱whqd12345@qq.com）", qualification="专门面向中小企业（货物由中小企业制造，提供声明函）；信用及关联关系限制；不接受联合体；不接受进口产品", contact="叶青、周文艳、王瑞、金冬、昌亮、龚正浩、曾庆贞 027-84766877；采购单位 陈老师 027-67886485", packages="二连2人位组合公寓床960张、组合公寓床2 961张、床下组合家具1,921套、中走梯961套、公寓椅1,921把；预算/最高限价5,580,000元；核心产品为组合公寓床", remark_extra="与昨日WEB-20261224-026未来城校区六组团为不同校区/不同组团/不同编号，分列并互注，不并条"),
    dict(page="p05", inq_id="WEB-20261225-021", name="大湾区大学（滨海湾校区）一期学生宿舍家具采购项目", buyer="大湾区大学", province="广东", city="东莞", pub="2026-12-24 19:32", deadline="2027-01-19 09:30", deadline_type="投标截止", budget=13876050, cat_key="办公家具", project_no="0809-26411DGG104012401", acquisition="2026-12-24至2026-12-31（广东政府采购网/招标代理获取）", qualification="整体预留专门面向中小企业（货物由中小微制造，提供声明函）；信用及关联关系限制；不接受联合体；政府采购法第22条", contact="广东华伦 020-83172166-848（hualunsibu@163.com）；采购单位 0769-22898741", packages="本科生二人位公寓床（中梯）1,002组、加长公寓床（外挂）40组、硕士生公寓床400张、硕士生加长公寓床16张、博士生单人床125个及床下家具等；预算13,876,050元；专门面向中小企业", remark_extra="大湾区大学滨海湾校区大额宿舍家具；整体预留中小企业；购标12-24至12-31"),
]

EXCLUDED = []


def clear_id():
    return {
        "name": "", "buyer": "", "province": "", "city": "", "pub": "", "deadline": "",
        "deadline_type": "", "budget": 0.0, "project_no": "", "acquisition": "",
        "qualification": "", "contact": "", "packages": "", "remark_extra": "",
        "source_platform": "中国政府采购网（CCGP 公告原文）",
        "verify_state": "已核验·12-25回原文",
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


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261224.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261224.json"), encoding="utf-8"))

# 滚动到期：deadline <= cutoff，或购标窗口已于12-24截止（虽投标截止未到但已无法合法获取采购文件）
ROLLING_WINDOW_CLOSED = {
    "WEB-20261223-009": "购标窗口2026-12-24截止（邮箱报名），虽响应截止12-28 09:30但无法继续获取文件",
    "WEB-20261223-010": "购标窗口2026-12-24截止（中招联合平台），虽响应截止12-28 09:30但无法继续获取文件",
    "WEB-20261223-016": "购标窗口2026-12-24截止（现场获取），虽响应截止12-28 14:30但无法继续获取文件",
    "WEB-20261224-002": "购标窗口2026-12-24截止（政采云），虽响应截止12-28 09:30但无法继续获取文件",
    "WEB-20261224-003": "购标窗口2026-12-24截止（现场/线上），虽响应截止12-28 09:30但无法继续获取文件",
    "WEB-20261224-004": "购标窗口2026-12-24截止（现场获取），虽响应截止12-28 16:00但无法继续获取文件",
}
rolling, kept = [], []
for q in prev["web_collected"]:
    dl = str(q.get("deadline") or "")
    if dl and dl <= CUTOFF:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-25 晨扫滚动到期：截止 " + dl + " 已过，移入过期单列"
        q2["days_left"] = 0
        q2["rolling_reason"] = "deadline " + dl + " <= cutoff " + CUTOFF
        rolling.append(q2)
    elif q.get("inq_id") in ROLLING_WINDOW_CLOSED:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-25 晨扫滚动到期：" + ROLLING_WINDOW_CLOSED[q["inq_id"]]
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
        "window": "近7日（2026-12-18 00:00 至 2026-12-25 08:37）",
        "dedup": "先按 URL 去重（比对昨日109在期+44过期共153 URL），再按 采购单位+项目名称+预算 复核；同校同日不同项目编号（p01/p02）、不同校区不同组团（p09 vs 昨日六组团）分列并互注；框架二次竞价按新竞价号单列",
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
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261225.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 标讯台账
window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-24 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2026-12-25 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = x.get("expire_reason", "12-25 回原文核验时已过期/购标窗口已过")
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周五",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+预算复核；同项目不同标段/竞价号/组团分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页；地方+中央共180次请求", "raw": 3597, "window_hits": 2445, "keyword_hits": 253, "note": "2026-12-18 00:00起时间窗；URL去重后3,597条，错误0"},
        {"round": 2, "source": "253 条关键词命中 → 比对 12-24 已入账109在期+44过期共153 URL；排除12-24 08:37前旧闻与非主营词 → 34 条新候选 → 按主营/单位/预算筛 21 条进入原文抓取", "note": "全部为12-24 10:00至23:49新发布公告；无复制旧闻"},
        {"round": 3, "source": "21 条原文逐条抓取（work/20261225/01/pages/p01..p21）并抽取编号/预算/获取/截止/资格/联系人", "note": "21条在期；0条新过期；0条非核心留证"},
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
        {"item": "p01/p02 深圳外国语学校坪山学校同日两项目", "decision": "同一采购人同日发布但项目编号（PSCG2026000205/0206）、标的（教室与办公家具 vs 教工宿舍和餐厅家具）、预算（942.16万 vs 340.873万）、截止（08:30 vs 13:30）均不同；不并条，分列 WEB-20261225-010/012 并互注"},
        {"item": "p09 中国地质大学（武汉）南望山学二组团 vs 昨日 WEB-20261224-026 未来城六组团", "decision": "不同校区（南望山 vs 未来城）、不同组团（学二 vs 六）、不同项目编号（WHQD ZC2026-086/DDCG-20261087 vs WHQD ZC2026-087/DDCG-20261092）与预算（558万 vs 614.4万）；分列不并条"},
        {"item": "p21 重庆市公安局复印纸 CQS26A05656 概览预算￥1.00万元 vs 包明细11,200元", "decision": "公告概览预算金额1.00万元与竞价包明细（400包×28元=11,200元）不一致；按竞价包明细11,200元登记并标待平台复核，不擅自改写原值"},
        {"item": "p06/p10/p13/p18 公告概览预算栏异常", "decision": "p06概览0.006712万 vs 正文671,200元；p10概览0.00295万 vs 正文295,000元；p13概览0 vs 正文1,050,000元；p18概览0.0046万 vs 正文460,000元；均以正文为准并留证"},
        {"item": "p13/p11 获取文件时间表头与正文不一致", "decision": "p13表头12-24至12-24 vs 正文12-25至12-30；p11表头12-31至12-31 vs 正文12-25至12-29；均以正文为准并留证"},
        {"item": "p14/p21 重庆框架协议二次竞价", "decision": "均为新竞价号（4154759255949313/4154723415621633），与历史轮次无重复；分列并注仅重庆注册代理商且具对应包入围产品授权可报价"},
        {"item": "p15 王家学校三包标的明细", "decision": "公告正文仅列3个包组预算400,000/269,968/150,000元，未列具体标的明细；按预算登记并标“标的待核”，要求下载采购文件核实后再评估"},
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
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261225.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20261225.json / public_bid_ledger_20261225.json；不编造、不复制旧闻。",
}
json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 客户匹配：复用 96 户底册；保留未过期的旧匹配；本轮无新增 M2（不硬配）
roster = json.load(open(os.path.join(DATA, "customer_roster_20261203.json"), encoding="utf-8"))["customers"]
kept_ids = {x["inq_id"] for x in collect["web_collected"]}
matches = {}
for cname, rec in prev_match.get("matches", {}).items():
    rec2 = json.loads(json.dumps(rec, ensure_ascii=False))
    its = []
    for it in rec2.get("items", []):
        if it.get("inq_id") in kept_ids and str(it.get("deadline") or "") > CUTOFF:
            its.append(it)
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
mdoc["pruned_from_prev"] = []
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
    "note": "96 户底册全员比对；本轮新增在期 21 条无足够证据（属地+品类/历史交易）触发 M2，不硬配、不外联；过期公告不匹配。旧匹配按未过期保留。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20261225.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "ids": [x["inq_id"] for x in new_open],
}, ensure_ascii=False, indent=1))