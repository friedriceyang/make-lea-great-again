# -*- coding: utf-8 -*-
"""01杨炒面：2027-01-01 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20270101/01/selected_pages 原文（CCGP 地方+中央公告），逐条回原文抽字段；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20270101", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2027-01-01 08:45"
DATE = "2027-01-01"

sel = json.load(open(os.path.join(WORK, "selected_candidates.json"), encoding="utf-8"))
META = {x["cand_no"]: x for x in sel}

ROWS = [
    dict(cand=14, inq_id="WEB-20270101-001", name="天津市海河医院打印耗材采购项目（2027-2029年）", buyer="天津市海河医院", province="天津", city="天津", deadline="2027-01-21 14:00", deadline_type="投标截止", budget=996900, cat_key="办公耗材", project_no="TJJH-HH-2026006", acquisition="2026-12-31至2027-01-08（现场获取：天津市河西区气象台路95号B座五楼，标书费200元）", qualification="公开招标；不接受联合体、不接受进口产品；特定资格：2025年度审计财务报告或银行资信证明、2026年至少1个月依法缴纳税收和社保证明、前3年无重大违法记录（详见公告）；是否专门面向中小企业公告未逐项列明，记待核", contact="王丹丹、杜慧刚、刘文仪、张颖、焦孜鹏 022-23543559；采购人 022-58830093", packages="2027-2029年打印耗材1批；预算=最高限价996,900元；合同期2027-2029年；现场获取/开标", remark_extra="高相关；三年期医院打印耗材；标书费200元"),
    dict(cand=16, inq_id="WEB-20270101-002", name="济南市妇幼保健院家具及智能柜采购项目（二次招标）", buyer="济南市妇幼保健院", province="山东", city="济南", deadline="2027-01-21 09:00", deadline_type="投标截止", budget=1818370, cat_key="办公家具", project_no="SDGP370100000202601004548", acquisition="2026-12-31至2027-01-21（相应公告界面线上获取）", qualification="公开招标；不接受联合体；特定资格公告未列明，记待核；是否专门面向中小企业公告未列明，记待核", contact="李成文、鹿江辉 0531-59596653、0531-59596650；采购人 0531-87623715", packages="家具及智能柜1批（无分包）；预算=最高限价1,818,370元；合同签订并接通知后20日内供货安装", remark_extra="二次招标；医院家具及智能柜"),
    dict(cand=28, inq_id="WEB-20270101-003", name="日照市岚山区人民医院电脑打印耗材采购项目", buyer="日照市岚山区人民医院", province="山东", city="日照", deadline="2027-01-25 09:30", deadline_type="投标截止", budget=350000, cat_key="办公耗材/计算机", project_no="SDGP371103000202602000195", acquisition="2027-01-04至2027-01-08（山东省政府采购电子交易系统）", qualification="公开招标；不接受联合体；特定资格：无；不是专门面向中小企业", contact="侯经理、张经理 0633-8712807；采购人 0633-7706169", packages="电脑打印耗材1批；预算=最高限价350,000元", remark_extra="高相关；电脑打印耗材"),
    dict(cand=31, inq_id="WEB-20270101-004", name="潍坊市公安局峡山生态经济开发区分局档案室改造提升建设项目", buyer="潍坊市公安局峡山生态经济开发区分局", province="山东", city="潍坊", deadline="2027-01-20 09:00", deadline_type="响应截止", budget=349407, cat_key="办公设备/档案室建设", project_no="SDGP370796000202602000054", acquisition="2027-01-01至2027-01-18（山东省政府采购电子交易系统）", qualification="竞争性磋商；不接受联合体；印刷服务包（包2）须有效《印刷经营许可证》并含档案数字化加工经营范围；是否专门面向中小企业公告未列明，记待核", contact="钱洁 18953638390；采购人 0536-7733119", packages="档案室改造提升建设1项，2包：包1档案室提升改造施工 269,407元（最高限价266,070.72元）；包2档案数字化加工印刷服务 80,000元（最高限价79,920元）；总预算349,407元", remark_extra="公安档案室改造+档案数字化加工；包2须印刷经营许可证；须山东CA/电子交易系统"),
    dict(cand=41, inq_id="WEB-20270101-005", name="咸阳市关于2026-2027年视频会议系统设备框架协议采购项目", buyer="咸阳市政府采购中心（征集人）", province="陕西", city="咸阳", deadline="2027-01-26 09:30", deadline_type="响应截止", budget=0, cat_key="办公设备/视频会议", project_no="K6104012026000012", acquisition="2027-01-04至2027-01-08（陕西省政府采购综合管理平台框架协议电子化采购系统）", qualification="封闭式框架协议公开征集；不专门面向中小企业；特定资格：响应产品生产厂家或有生产厂家针对本框架协议全采购包型号的唯一专项授权代理商（须提供原厂有效唯一授权文件）；联合体要求公告未列明，记待核", contact="李先生 029-33370217；代理 18089110808", packages="17个采购包：触控一体机配置1/2、分体式/一体式视频会议终端、高清摄像机、会议系统主机/主席/代表单元、无线话筒、数字调音台、音频处理器、功放、音箱、电源时序器、交换机等；各包最高限制单价2,000-90,000元不等；框架协议无固定总预算（公告预算0）", remark_extra="框架协议；17包；须原厂或全包唯一授权；入围后按框架协议二阶段成交"),
    dict(cand=45, inq_id="WEB-20270101-006", name="喀什市乃则尔巴格镇卫生院办公设备采购项目（三次）", buyer="喀什市卫生健康委员会", province="新疆", city="喀什", deadline="2027-01-20 11:00", deadline_type="投标截止", budget=891280, cat_key="办公设备/计算机", project_no="KSS(GK)2026-096", acquisition="2026-12-31至2027-01-08（政采云平台线上）", qualification="公开招标；不接受联合体；非专门面向中小企业；特定资格：无", contact="喀什市招投标中心 0998-2319965；采购人 0998-2831132", packages="办公设备1批（台式计算机180台、便携式计算机5台，具体以招标文件为准）；预算=最高限价891,280元", remark_extra="三次招标；卫生院办公电脑；政采云投标客户端"),
    dict(cand=47, inq_id="WEB-20270101-007", name="新疆医科大学附属肿瘤医院2026年度台式计算机及便携式计算机采购项目", buyer="新疆医科大学附属肿瘤医院", province="新疆", city="乌鲁木齐", deadline="2027-01-19 11:00", deadline_type="投标截止", budget=1639700, cat_key="办公设备/计算机", project_no="GK2026-322", acquisition="2026-12-30至2027-01-07（政采云平台线上）", qualification="公开招标；不接受联合体；特定资格：无；面向中小企业要求公告未列明，记待核（按招标文件）", contact="王老师 0991-3552082；采购人 0991-7819055", packages="台式计算机、便携式计算机1批；预算=最高限价1,639,700元（最高限价1,639,699.95元，以招标文件为准）", remark_extra="医院计算机批量采购；政采云投标客户端"),
    dict(cand=55, inq_id="WEB-20270101-008", name="北京林业大学雄安校区医务室公共、诊疗及其他区域家具采购项目", buyer="北京林业大学", province="河北", city="雄安新区", deadline="2027-01-21 09:30", deadline_type="投标截止", budget=581300, cat_key="办公家具", project_no="北林招（货）[ZB2026]1017号/CFTC-BJ01-2612058", acquisition="2026-12-31至2027-01-08（北京市朝阳区东三环南路甲52号顺迈金钻国际商务中心9层9C现场获取）", qualification="公开招标；专门面向中小企业（货物由符合政策的中小企业制造）；特定资格：单位负责人/控股关系限制、信用记录等详见公告；联合体要求公告未列明，记待核", contact="孙涛、王涵、杨振豪、王树凡、刘晓红、王佳乐、张含勇 010-52188100、13552541378；采购人刘老师 010-62337427", packages="雄安校区医务室公共、诊疗及其他区域家具1批；预算=最高限价581,300元", remark_extra="高校雄安校区医务室家具；现场获取；专门面向中小企业"),
    dict(cand=68, inq_id="WEB-20270101-009", name="宜宾医药健康职业学院产教融合实训基地一期（三批次）项目-教学、办公、生活等家具采购项目", buyer="宜宾医药健康职业学院", province="四川", city="宜宾", deadline="2027-01-12 09:30", deadline_type="响应截止", budget=3884000, cat_key="办公家具", project_no="N5115012026000600", acquisition="2027-01-01至2027-01-06（四川省政府采购一体化平台项目电子化交易系统）", qualification="竞争性谈判；不接受联合体；特定资格：无；面向中小企业要求公告未列明，记待核", contact="何源 0831-8088817；采购人 0831-3307716", packages="教学、办公、生活等家具1批；预算=最高限价3,884,000元", remark_extra="产教融合实训基地三批次家具；大额；获取窗口1月6日截止"),
    dict(cand=71, inq_id="WEB-20270101-010", name="重庆市璧山区枫香湖小学校采购A4黑白打印机（BSQ26A00697）（框架协议二次竞价）", buyer="重庆市璧山区枫香湖小学校", province="重庆", city="重庆", deadline="2027-01-07 11:00", deadline_type="报价截止", budget=4800, cat_key="办公设备/打印机", project_no="BSQ26A00697（竞价包30）", acquisition="2027-01-07 09:00-11:00网上单轮报价（重庆市政府采购框架协议电子采购平台）", qualification="须为重庆市政府采购网有效注册且具备对应采购包入围产品代理销售权限的代理商；不接受非代理商；其他资格见公告", contact="刘玉平 13452084480", packages="A4黑白激光打印机4台；单价限价1,200元/台，包总限价4,800元；2027-01-18前交付", remark_extra="框架协议二次竞价；仅限入围代理商；小金额；候选127为同编号同项目公告，合并保留本条", related_urls=["http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261231_27977499.htm"]),
    dict(cand=72, inq_id="WEB-20270101-011", name="新疆维吾尔自治区第六人民医院智慧综合档案室建设项目", buyer="新疆维吾尔自治区第六人民医院", province="新疆", city="乌鲁木齐", deadline="2027-01-11 11:00", deadline_type="响应截止", budget=1600000, cat_key="办公设备/档案室建设", project_no="HTXJ-ZCC(2026)-590号", acquisition="2026-12-30至2027-01-07（政采云平台线上）", qualification="竞争性磋商；专门面向中小企业（供应商/单位须为中小企业并提供声明函）；不接受联合体；特定资格：无", contact="张越（项目咨询） 18099420890、0991-3650025；采购人 0991-7511128", packages="智慧综合档案室建设1项；预算=最高限价1,600,000元；合同签订后12个月内完成", remark_extra="医院智慧档案室建设；专门面向中小企业"),
    dict(cand=74, inq_id="WEB-20270101-012", name="遂川县左安中学仪器设备购置（2个计算机教室）项目（第二次）", buyer="遂川县左安中学", province="江西", city="吉安", deadline="2027-01-11 09:00", deadline_type="响应截止", budget=445866, cat_key="办公设备/计算机", project_no="遂投采字2026SCX058-1号", acquisition="2027-01-04至2027-01-10（江西省公共资源交易平台，需CA）", qualification="竞争性谈判；不接受联合体；非专门面向中小企业；采购国内产品；特定资格公告未列明，记待核", contact="刘女士 0796-6321106；采购人 18279914793", packages="2个计算机教室仪器设备1批；预算445,866元", remark_extra="二次采购；学校计算机教室"),
    dict(cand=78, inq_id="WEB-20270101-013", name="广西壮族自治区妇幼保健院电脑采购", buyer="广西壮族自治区妇幼保健院", province="广西", city="南宁", deadline="2027-01-07 10:00", deadline_type="响应截止", budget=1632220, cat_key="办公设备/计算机", project_no="GXZC2026-J1-004300-CGZX", acquisition="公告正文未列明具体起止时间，需在广西政府采购云平台获取（以平台为准）；响应截止2027-01-07 10:00", qualification="竞争性谈判；不接受联合体；特定资格：无；面向中小企业要求公告未列明，记待核", contact="唐梦诗 0771-8600431；采购人邓雨霞 0771-2860979", packages="电脑1批；预算1,632,220元", remark_extra="医院电脑批量采购；获取时间见正文/平台；截止早"),
    dict(cand=80, inq_id="WEB-20270101-014", name="浙江省消防救援总队丽水支队2026年度消防装备（防护、破拆类）采购项目", buyer="丽水市消防救援支队", province="浙江", city="丽水", deadline="2027-01-21 09:00", deadline_type="投标截止", budget=12664700, cat_key="物资/消防装备", project_no="202612241798082689346YHJC2026-29", acquisition="2026-12-31至2027-01-21（中国政府采购网/浙江政府采购网/政采云线上）", qualification="公开招标；特定资格：无；中小企业政策：无；联合体要求公告未列明，记待核", contact="姚先生 0578-2216023；采购人姚凌 0578-2216023；代理江丽云 13967048336", packages="消防装备（防护、破拆类）1批；预算12,664,700元、最高限价11,871,227元", remark_extra="大额消防装备；防护破拆类；政采云/中国政府采购网"),
    dict(cand=84, inq_id="WEB-20270101-015", name="安徽省舒城中学办公家具采购项目", buyer="安徽省舒城中学", province="安徽", city="六安", deadline="2027-01-06 09:00", deadline_type="响应截止", budget=1900000, cat_key="办公家具", project_no="JC34152320260350", acquisition="2026-12-30至2027-01-06（六安市公共资源交易电子服务系统）", qualification="询价；不接受联合体；专门面向中小企业（须提供中小企业声明函）；特定资格：无", contact="张先生 0564-8676539", packages="办公家具1批；预算=最高限价1,900,000元", remark_extra="学校办公家具大额；最早1月6日09:00截止，须优先评估"),
    dict(cand=86, inq_id="WEB-20270101-016", name="河北省消防救援总队承德市消防救援支队2026年装备集中采购项目（1、2、3、4包）", buyer="承德市消防救援支队", province="河北", city="承德", deadline="2027-01-25 09:00", deadline_type="投标截止", budget=2609910, cat_key="物资/消防装备", project_no="K0137662X1798008708965", acquisition="2027-01-04至2027-01-08（承德市公共资源交易平台下载招标文件）", qualification="公开招标；1、2、3包专门面向中小企业，4包资格要求无（不专门面向）；特定资格：各包均无；采用双盲远程异地评审；联合体要求公告未列明，记待核", contact="张鹏 0314-5985833；代理李嘉琦 0314-2097139", packages="共4包合计2,609,910元：1包642,960元（个人防护类：灭火救援头盔、抢险救援服/手套/靴等）；2包630,700元（特种灾害救援类：湿式水域救援服、急流救生衣等）；3包553,050元（灭火救援类：65/80型水带、泡沫管枪、移动消防炮、储水装置等）；4包783,200元（通信类：三网通卫星便携站、天通/星网卫星电话、侦察无人机、无人机中继基站等）", remark_extra="原候选86/87/89/90为同一项目4个包，按项目编号合并为一条并保留4条URL备查；1-3包专门面向中小企业", related_urls=["http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261231_27980256.htm", "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261231_27980261.htm", "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261231_27980159.htm"]),
    dict(cand=91, inq_id="WEB-20270101-017", name="雅安职业技术学院青年路维修改造项目教学家具采购项目", buyer="雅安职业技术学院", province="四川", city="雅安", deadline="2027-01-11 10:00", deadline_type="响应截止", budget=2031996, cat_key="办公家具", project_no="N5118012026000306", acquisition="2027-01-04至2027-01-06（四川省政府采购一体化平台项目电子化交易系统）", qualification="询价；不接受联合体；特定资格：无；面向中小企业要求公告未列明，记待核", contact="吴老师 13330601325；采购人 0835-2236196", packages="教学家具1批；预算=最高限价2,031,996元", remark_extra="高校教学家具；获取窗口仅1月4-6日"),
    dict(cand=92, inq_id="WEB-20270101-018", name="12328国际道路运输投诉即办办公设施及网络提升改造（信息化设备类）采购项目（二次）", buyer="云南省交通运输厅", province="云南", city="昆明", deadline="2027-01-08 09:00", deadline_type="响应截止", budget=648100, cat_key="办公设备/信息化", project_no="YNZC2026-J1-08216-YNSZ-0514", acquisition="2026-12-31至2027-01-06（云南省政府采购电子交易平台/政采云，需CA）", qualification="竞争性谈判；不接受联合体；特定资格：无；面向中小企业要求：无", contact="李思璇 0871-68315606；采购人 0871-65309985", packages="办公设施及网络提升改造（信息化设备类）1批；预算=最高限价648,100元；合同签订后45日历天内完成生产、运输、安装、调试及交付", remark_extra="二次；信息化设备；需云南CA；截止早"),
    dict(cand=94, inq_id="WEB-20270101-019", name="赣州市妇幼保健院托育综合服务中心教学、办公家具采购", buyer="赣州市妇幼保健院", province="江西", city="赣州", deadline="2027-01-14 10:00", deadline_type="响应截止", budget=569558.20, cat_key="办公家具", project_no="GZ2026-C047", acquisition="2027-01-02至2027-01-09（江西省公共资源交易网，需CA）", qualification="竞争性磋商；不接受联合体；专门面向中小企业（提供制造商为中小企业的声明函）；其他资格：信用记录等；特定资格公告未列明，记待核", contact="王女士、湛女士、曾女士 0797-8390871；采购人 0797-5569608", packages="教学、办公家具1批；预算=最高限价569,558.20元", remark_extra="妇幼托育中心家具；须江西CA"),
    dict(cand=95, inq_id="WEB-20270101-020", name="遂川县雩田中学计算机教室设备采购（第二次）", buyer="遂川县雩田中学", province="江西", city="吉安", deadline="2027-01-15 10:30", deadline_type="投标截止", budget=250000, cat_key="办公设备/计算机", project_no="遂投采字2026SCX264-1号", acquisition="2027-01-04至2027-01-14（江西省公共资源交易平台，需CA）", qualification="竞争性谈判；不接受联合体；非专门面向中小企业；采购国内产品；特定资格公告未列明，记待核", contact="刘女士 0796-6321106；采购人 13697069501", packages="计算机教室设备1批；预算250,000元", remark_extra="二次采购；学校计算机教室"),
    dict(cand=96, inq_id="WEB-20270101-021", name="复旦大学附属眼耳鼻喉科医院实验家具一批", buyer="复旦大学附属眼耳鼻喉科医院", province="上海", city="上海", deadline="2027-01-21 09:30", deadline_type="投标截止", budget=5025030, cat_key="办公家具", project_no="0613-267123117993", acquisition="2026-12-31至2027-01-08（上海机电设备招标有限公司 http://www.shbid.com 线上获取）", qualification="公开招标；专门面向中小企业（制造商应为中小微企业/监狱企业/残疾人福利性单位）；国产；不接受联合体；特定资格：信用记录、无行贿犯罪、关联关系回避等", contact="李婷婷 021-32557732；采购人许老师 021-64331573", packages="实验家具1批；预算=最高限价5,025,030元", remark_extra="医院实验家具；大额；专门面向中小企业"),
    dict(cand=99, inq_id="WEB-20270101-022", name="应急总医院超融合平台及灾备一体机内存硬盘扩容采购", buyer="应急总医院", province="北京", city="北京", deadline="2027-01-22 09:30", deadline_type="投标截止", budget=2065500, cat_key="信息化设备/存储扩容", project_no="0686-2611CC207110Z", acquisition="2026-12-31至2027-01-08（线上获取）", qualification="公开招标；不专门面向中小企业；不接受分支机构投标；不属于政府购买服务；其他特定资格要求：无；联合体要求公告未列明，记待核", contact="任丽丽、安荻秋 010-85343453/3388；采购人 010-50866520", packages="超融合平台及灾备一体机内存硬盘扩容1批；预算=最高限价2,065,500元", remark_extra="医院信息化扩容；含超融合/灾备一体机内存硬盘"),
    dict(cand=100, inq_id="WEB-20270101-023", name="邻水县城南镇人民政府城南镇原西天乡还迁大楼办公设备购置", buyer="邻水县城南镇人民政府", province="四川", city="广安", deadline="2027-01-07 09:00", deadline_type="响应截止", budget=358000, cat_key="办公设备", project_no="N5116232026000284", acquisition="2027-01-01至2027-01-06（四川省政府采购一体化平台项目电子化交易系统）", qualification="询价；不接受联合体；特定资格：无；面向中小企业要求公告未列明，记待核", contact="谭老师、方老师 18482606014、0826-3215660；采购人刘老师 0826-3210593", packages="还迁大楼办公设备1批；预算=最高限价358,000元", remark_extra="乡镇还迁大楼办公设备；截止早"),
    dict(cand=103, inq_id="WEB-20270101-024", name="宁都县专业森林消防大队营房家具采购项目", buyer="宁都县应急管理局", province="江西", city="赣州", deadline="2027-01-15 10:00", deadline_type="响应截止", budget=383000, cat_key="办公家具", project_no="JXZY2026-ND-C004", acquisition="2027-01-04至2027-01-08（江西省公共资源交易平台，需CA）", qualification="竞争性磋商；不接受联合体；专门面向中小企业（所投产品制造商须符合中小企业标准并提供声明函）；特定资格：政府采购法第22条及信用记录", contact="曾女士 18170715177；采购人 18270035600", packages="营房家具1批；预算383,000元、最高限价269,246元", remark_extra="首次抓取超时，已重抓原文并核验；消防营房家具；专门面向中小企业"),
    dict(cand=108, inq_id="WEB-20270101-025", name="重庆建设医院采购复印纸（JLP26A01237）（框架协议二次竞价）", buyer="重庆建设医院", province="重庆", city="重庆", deadline="2027-01-07 11:00", deadline_type="报价截止", budget=35440, cat_key="办公纸品/耗材", project_no="JLP26A01237（竞价包23/25）", acquisition="2027-01-07 09:00-11:00网上单轮报价（重庆市政府采购框架协议电子采购平台）", qualification="须为重庆市政府采购网有效注册且具备对应采购包入围产品代理销售权限的代理商；其他资格见公告", contact="肖高川 15178838311", packages="2包：包23 A4 70g 500张/包 1,280包，单价限价23元/包、总限价29,440元；包25 A5 70g 500张/包 480包，单价限价12.5元/包、总限价6,000元；合计限价35,440元（公告概览预算4万元，以竞价包限价为准）；2027-01-08前按需分批送货", remark_extra="高相关纸品；框架协议二次竞价；仅限入围代理商；交付紧（1月8日前）"),
    dict(cand=110, inq_id="WEB-20270101-026", name="安福中专综合高中部电脑设备采购项目", buyer="安福中等专业学校", province="江西", city="吉安", deadline="2027-01-12 09:00", deadline_type="响应截止", budget=741000, cat_key="办公设备/计算机", project_no="赣鑫磊政采字[2026]29号", acquisition="2027-01-02至2027-01-07（江西省公共资源交易平台）", qualification="询价；不接受联合体；非专门面向中小企业；采购国内产品；特定资格公告未列明，记待核", contact="黄女士 0796-8289802；采购人 0796-7667070", packages="高中部电脑设备（台式计算机161台）；预算=最高限价741,000元", remark_extra="高相关；161台台式机；与候选114同项目（不同公告页）合并保留本条"),
    dict(cand=113, inq_id="WEB-20270101-027", name="沈阳铁路公安局丹东公安处电脑耗材采购及维修项目", buyer="沈阳铁路公安局丹东公安处", province="辽宁", city="丹东", deadline="2027-01-12 09:30", deadline_type="响应截止", budget=300000, cat_key="办公耗材/维修", project_no="LNHDDD2026123002", acquisition="2026-12-31至2027-01-08（辽宁华都工程项目管理有限公司现场获取：丹东市振兴区滨江中路62号）", qualification="竞争性磋商；特定资格：无；面向中小企业要求公告未列明，记待核；联合体要求公告未列明，记待核", contact="陈颖 0415-6228989；采购人潘沫霖 0415-2023298", packages="电脑耗材采购及维修1项；预算=最高限价300,000元；折扣率报价", remark_extra="高相关；电脑耗材+维修；折扣率报价"),
    dict(cand=117, inq_id="WEB-20270101-028", name="上海市消防救援总队2026年度特种灾害救援类装备集中采购项目", buyer="上海市消防救援总队", province="上海", city="上海", deadline="2027-01-21 10:30", deadline_type="投标截止", budget=33481550, cat_key="物资/消防装备", project_no="ZHCG20261126060", acquisition="2026-12-31至2027-01-08（上海市公共资源交易中心 https://www.shggzy.com）", qualification="公开招标；包8（救援舟艇及舷外机）面向大中小微企业等，其余所有包件专门面向中小微企业；特定资格：政府采购法第22条、信用记录、前3年无行贿犯罪、关联关系回避等；联合体要求以招标文件为准", contact="侯老师 18801798929；采购人张老师 021-28955395、胡老师 021-28955399；代理张老师 17316338511", packages="特种灾害救援类装备集中采购；预算33,481,550元、最高限价31,656,394元；分包详见招标文件；除包8外专门面向中小微", remark_extra="超大额消防特种灾害救援装备；分包差异大，重点看包8及中小微包"),
    dict(cand=119, inq_id="WEB-20270101-029", name="四川省凉山州消防救援支队2026年下半年装备采购项目（基本防护类）", buyer="凉山彝族自治州消防救援支队", province="四川", city="凉山州", deadline="2027-01-26 10:00", deadline_type="投标截止", budget=2456600, cat_key="物资/消防装备", project_no="26WA0553(ZC-GZ-26002479)", acquisition="2026-12-31至2027-01-08（大家采-数智招采服务平台 https://szzc.gec123.com 线上获取）", qualification="公开招标；特定资格：无；中小企业政策：无；联合体要求公告未列明，记待核", contact="张苹、周建行 15213298127、023-67954029；采购人杨老师 0834-2510619", packages="基本防护类装备1批；预算=最高限价2,456,600元", remark_extra="消防基本防护类；线上开标"),
    dict(cand=120, inq_id="WEB-20270101-030", name="新余市老干部中心家具和用具采购项目", buyer="新余市老干部活动中心", province="江西", city="新余", deadline="2027-01-07 09:30", deadline_type="响应截止", budget=800000, cat_key="办公家具", project_no="XYJC2026.XJ.NO.10", acquisition="2027-01-03至2027-01-07（江西省公共资源交易平台）", qualification="询价；不接受联合体；专门面向中小微企业；特定资格公告未列明，记待核；采购国内产品", contact="张女士 13627900377", packages="家具和用具1批；预算=最高限价800,000元", remark_extra="老干部活动中心家具；须江西CA；截止早"),
    dict(cand=122, inq_id="WEB-20270101-031", name="柳州市人民医院卫生用纸制品采购项目", buyer="柳州市人民医院", province="广西", city="柳州", deadline="2027-01-08 09:20", deadline_type="响应截止", budget=760000, cat_key="办公纸品/卫生用纸", project_no="LZZC2026-J1-990994-GXHG", acquisition="公告正文未列明具体起止时间，需在广西政府采购云平台获取（以平台为准）；响应截止2027-01-08 09:20", qualification="竞争性谈判；不接受联合体；特定资格：无；面向中小企业要求公告未列明，记待核", contact="黄凤青、黄美君 0772-2869586；采购人葛瑛 0772-2662036", packages="卫生用纸制品1批；预算760,000元、最高限价731,780元", remark_extra="医院卫生用纸；获取时间见正文；截止早"),
    dict(cand=123, inq_id="WEB-20270101-032", name="南昌市新建区望城中心小学（贤德学校）台式计算机采购项目", buyer="南昌市新建区望城中心小学（贤德学校）", province="江西", city="南昌", deadline="2027-01-12 09:30", deadline_type="响应截止", budget=250000, cat_key="办公设备/计算机", project_no="JXTC2026200602", acquisition="2027-01-04至2027-01-07（江西省公共资源交易平台，需CA）", qualification="竞争性谈判；不接受联合体；非专门面向中小企业；采购国内产品；特定资格公告未列明，记待核", contact="谢兰诗雨 0791-86271501；采购人 15879023784", packages="台式计算机1批；预算=最高限价250,000元", remark_extra="学校台式机；须江西CA；与同校办公设备项目JXTC2026200601分列"),
    dict(cand=124, inq_id="WEB-20270101-033", name="南昌市新建区望城中心小学（贤德学校）办公设备采购项目", buyer="南昌市新建区望城中心小学（贤德学校）", province="江西", city="南昌", deadline="2027-01-12 09:30", deadline_type="响应截止", budget=695831, cat_key="办公设备", project_no="JXTC2026200601", acquisition="2027-01-04至2027-01-07（江西省公共资源交易平台，需CA）", qualification="竞争性谈判；不接受联合体；非专门面向中小企业；采购国内产品；特定资格公告未列明，记待核", contact="谢兰诗雨 0791-86271501；采购人 15879023784", packages="办公设备1批；预算=最高限价695,831元", remark_extra="学校办公设备；同校不同项目编号，与台式机项目分列"),
    dict(cand=128, inq_id="WEB-20270101-034", name="莆田学院附属医院计算机耗材采购", buyer="莆田学院附属医院", province="福建", city="莆田", deadline="2027-01-11 08:30", deadline_type="响应截止", budget=692000, cat_key="办公耗材/计算机", project_no="[350301]ZC[XJ]2026001", acquisition="2026-12-31至2027-01-06（福建省政府采购网 zfcg.czt.fujian.gov.cn 在线获取）", qualification="询价；不接受联合体；允许资格承诺制；采购包1特定资格要求详见询价文件，公告摘要未列明，记待核；专门面向中小企业要求公告未列明，记待核", contact="阮丽祺、鄢美铃、李兰仙 0591-87579323-805；采购人刘先生 0594-2730428", packages="计算机耗材1批；预算692,000元、最高限价686,169元", remark_extra="高相关；医院计算机耗材；允许资格承诺制"),
    dict(cand=130, inq_id="WEB-20270101-035", name="鞍山市机关事务保障服务中心生活电器及办公设备采购项目（第六次）", buyer="鞍山市机关事务保障服务中心", province="辽宁", city="鞍山", deadline="2027-01-13 09:30", deadline_type="响应截止", budget=367880, cat_key="办公设备/生活电器", project_no="JH26-210300-07182", acquisition="2026-12-31至2027-01-08（辽宁政府采购网）", qualification="竞争性谈判；不接受联合体；不专门面向中小企业；特定资格：无", contact="王婷 0412-5586809、13204128729；采购人 0412-2281159", packages="生活电器及办公设备2包：预算合计367,880元（317,332元+50,548元）", remark_extra="第六次采购；生活电器+办公设备"),
    dict(cand=131, inq_id="WEB-20270101-036", name="禹州市档案馆档案信息化系统及配套设备采购项目（二次）", buyer="禹州市档案馆", province="河南", city="许昌", deadline="2027-01-08 08:30", deadline_type="响应截止", budget=466000, cat_key="办公设备/档案信息化", project_no="采购编号YZCG-T2026021-1；项目编号禹财竞谈-2026-54", acquisition="2026-12-31至响应截止（全国公共资源交易平台（河南省·许昌市）https://ggzy.xuchang.gov.cn/ 免费下载，需CA/移动CA）", qualification="竞争性谈判；不接受联合体；非专门面向中小企业；特定资格要求详见公告（公告摘要未列明具体资质，记待核）；其他政府采购政策见公告", contact="朱先生 0374-2077111；采购人 0374-2076918", packages="档案信息化系统及配套设备1批；预算=最高限价466,000元", remark_extra="二次采购；档案信息化；截止早（1月8日08:30）"),
    dict(cand=134, inq_id="WEB-20270101-037", name="国家卫星海洋应用中心海洋卫星区域数据快速处理系统计算机支撑平台（二次）", buyer="国家卫星海洋应用中心", province="北京", city="北京", deadline="2027-01-20 13:30", deadline_type="投标截止", budget=950000, cat_key="信息化设备/计算机平台", project_no="HZRS-ZB2026020", acquisition="2026-12-31至2027-01-08（北京海泽日升科技有限公司现场获取：北京市海淀区中关村南大街数码大厦B座1905B）", qualification="公开招标；特定资格：无；中小企业政策：无；联合体要求公告未列明，记待核", contact="赵老师 010-62105746；代理王艳蕊、白东然、赵孟涵、曹二秀 010-88552490", packages="海洋卫星区域数据快速处理系统计算机支撑平台1批；预算=最高限价950,000元", remark_extra="二次；科研计算支撑平台；现场获取"),
    dict(cand=135, inq_id="WEB-20270101-038", name="淄博市临淄区消防救援大队零星维修、广告宣传及印刷用品、百货及办公用品定点采购服务项目", buyer="淄博市临淄区消防救援大队", province="山东", city="淄博", deadline="2027-01-12 09:00", deadline_type="响应截止", budget=600000, cat_key="办公用品/印刷百货定点", project_no="YCZBDL202612-120", acquisition="2027-01-01至2027-01-08（山东昱成招标咨询有限公司现场领取：淄博市临淄区安乐店新村9号楼1单元101室，需资料复印件+授权委托书）", qualification="竞争性磋商；专门面向中小企业；不接受联合体、不得转包违法分包；特定资格：营业执照，包1须《印刷许可证》或《印刷业务许可证》，信用记录及关联关系限制", contact="陈霜红 0533-7118988；采购人范队长 0533-2827309", packages="定点采购服务：零星维修、广告宣传及印刷用品、百货及办公用品；预算=最高限价600,000元；分包详见磋商文件", remark_extra="高相关百货/办公用品/印刷；现场领取；包1需印刷许可"),
    dict(cand=136, inq_id="WEB-20270101-039", name="秦皇岛海关煤炭检测技术中心2027年度劳保用品采购", buyer="秦皇岛海关煤炭检测技术中心", province="河北", city="秦皇岛", deadline="2027-01-11 09:30", deadline_type="响应截止", budget=190000, cat_key="劳保用品/办公日杂", project_no="HBCT-262621-001", acquisition="2026-12-31至2027-01-07（惠招标 http://www.hbidding.com 电子招投标交易平台）", qualification="竞争性磋商；非专门面向中小企业；特定资格：无；联合体要求公告未列明，记待核", contact="何晓刚 0311-83086801；采购人朱辉 0335-5997501", packages="2027年度劳保用品1批；预算=最高限价190,000元；固定单价招标，按采购人需求量供货，年度结算不超过预算", remark_extra="劳保用品；固定单价；按需供货"),
    dict(cand=33, inq_id="WEB-20270101-040", name="陆丰市中小学办公设备更新采购项目", buyer="陆丰市教育局", province="广东", city="汕尾", deadline="2027-01-22 09:00", deadline_type="投标截止", budget=8910000, cat_key="办公设备/中小学", project_no="CZ2026-2074", acquisition="2026-12-31至2027-01-08（广东省政府采购网在线获取）", qualification="公开招标；不接受联合体；特定资格：信用记录及政府采购法第22条法定条件（详见公告）；是否专门面向中小企业公告未列明，记待核", contact="黄婕（采购文件咨询）、林欣（质疑受理） 0755-87150285、0755-87150212；采购人 0660-8822556", packages="陆丰市中小学办公设备更新1批（含中小学教学/办公设备，具体分包及清单详见招标文件）；预算=最高限价8,910,000元", remark_extra="大额；中小学办公设备批量更新"),
]

EXCLUDED = [
    {"candidate_no": 24, "name": "青岛市黄岛区人大办公室2027年人代会材料印刷项目", "reason": "会议材料印刷服务，非我司办公纸品、耗材、办公设备、家具主营范围；原文核验后剔除，不计新增。", "url": "http://www.ccgp.gov.cn/cggg/dfgg/jzxcs/202612/t20261231_27983995.htm"},
    {"candidate_no": 27, "name": "烟台市中心血站血细胞分离机、工业级条码打印机及EDTA K2分离胶真空采血管采购", "reason": "以血细胞分离机、真空采血管等医疗设备/专用耗材为主，少量条码打印机不改变主项属性；原文核验后剔除，不计新增。", "url": "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261231_27983747.htm"},
    {"candidate_no": 88, "name": "四川省凉山彝族自治州布拖县消防救援大队2027年度车辆定点维修采购项目", "reason": "车辆定点维修服务，非办公/纸品/装备物资主营；原文核验后剔除，不计新增。", "url": "http://www.ccgp.gov.cn/cggg/zygg/jzxcs/202612/t20261231_27980265.htm"},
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
    m = META[r["cand"]]
    it = {
        "inq_id": r["inq_id"], "name": r["name"], "buyer": r["buyer"],
        "province": r["province"], "city": r["city"], "pub": m["time"],
        "deadline": r["deadline"], "deadline_type": r["deadline_type"],
        "budget": float(r["budget"]), "cat_key": r["cat_key"],
        "source_platform": "中国政府采购网（中央公告）" if m.get("scope") == "central" else "中国政府采购网（%s分网）" % r["province"],
        "source_url": m["url"], "collected_at": NOW_S[:16],
        "verify_state": "已核验·01-01回原文",
        "project_no": r["project_no"], "acquisition": r["acquisition"],
        "qualification": r["qualification"], "contact": r["contact"],
        "packages": r["packages"],
        "remark": "编号%s；获取文件：%s；资格：%s；联系：%s；包组：%s；%s" % (
            r["project_no"], r["acquisition"], r["qualification"], r["contact"], r["packages"], r["remark_extra"]),
        "expired": False,
    }
    if r.get("related_urls"):
        it["related_urls"] = r["related_urls"]
    dl = parse_dt(r["deadline"])
    it["days_left"] = (dl - NOW).days if dl else None
    return it


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261231.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261231.json"), encoding="utf-8"))

cutoff_dt = parse_dt(CUTOFF)
rolling, kept = [], []
for q in prev["web_collected"]:
    dt = parse_dt(q.get("deadline"))
    if dt and dt <= cutoff_dt:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2027-01-01 晨扫滚动到期：截止 " + str(q.get("deadline")) + " 已过，移入过期单列"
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
        "window": "近7日（2026-12-25 00:00 至 2027-01-01 08:45）",
        "dedup": "先按 URL 去重（比对昨日在期/过期全集），再按 采购单位+项目名称+项目编号 复核；同项目多包/同项目不同公告页合并，保留4条URL备查；本轮抓取47条原文（1条首次超时已重抓成功），得40条新增在期，非核心剔除3条，另4条为同项目重复包/重复公告不计新增",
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
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20270101.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-30 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2027-01-01 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "01-01 回原文核验时已过期/购标窗口已过"
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周五",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+项目编号复核；同项目不同标段/包组分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央5栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页，共180次请求；时间窗自2026-12-25起；结果存 local_recent_hits_20270101.json、central_recent_hits_20270101.json", "note": "只读公开免登录源；军队采购网、中央电子卖场长期无账号，不纳入每日采集、不参与新增/0条计数"},
        {"round": 2, "source": "以昨日 inquiry_collect_20261231.json 已有 URL 去重、并截取2026-12-31 08:45以后新发布公告，得136条新候选（candidates_all_new.json）", "candidate_count": 136},
        {"round": 3, "source": "按主营相关性筛47条候选逐条回原文抓取（selected_candidates.json，selected_pages 47份）；46条成功、1条首次超时；对超时的候选103重新抓取成功并核验", "fetched": 47, "unique_new_open": 40, "non_core_excluded": 3, "duplicates_merged": 4},
    ],
    "new_verified": [
        {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "acquisition", "qualification", "contact", "packages", "source_platform", "source_url", "remark", "verify_state", "related_urls")}
        for x in new_open
    ],
    "window_closed_or_expired": window,
    "carried_open_from_db_not_reverified_this_run": prev["existing_valid"],
    "leads_not_counted": prev["web_leads"],
    "non_core_excluded": EXCLUDED,
    "dedup_issues": [
        {"item": "候选86/87/89/90 承德市消防救援支队2026年装备集中采购项目1-4包", "decision": "同一项目编号 K0137662X1798008708965 下4个采购包，按项目合并为1条（总预算2,609,910元），4包明细写入packages，主URL取4包公告，另3包URL存related_urls备查；不计为4条新增。"},
        {"item": "候选71/127 重庆市璧山区枫香湖小学校采购A4黑白打印机", "decision": "同项目编号 BSQ26A00697、同一采购内容，合并保留1条（主URL取候选71），候选127 URL存related_urls；重复公告不计新增。"},
        {"item": "候选110/114 安福中专综合高中部电脑设备采购项目", "decision": "同一项目编号 赣鑫磊政采字[2026]29号 的两个公告页；仅候选110进入原文抓取和新增计数，候选114不另计；不硬配M2。"},
        {"item": "候选71/108 重庆框架协议二次竞价预算", "decision": "公告概览预算与竞价包限价口径不同：71按包总限价4,800元登记（A4打印机4台×1,200元）；108按两包限价合计35,440元登记（公告概览4万元备注入packages），不作0元项目；须重庆政采框架协议入围代理商。"},
        {"item": "候选41 咸阳市视频会议系统设备框架协议", "decision": "封闭式框架协议无固定总预算，预算按0登记并注记为框架协议无固定总预算；17包最高限制单价2,000-90,000元不等。"},
        {"item": "候选103 宁都县专业森林消防大队营房家具", "decision": "首次原文抓取超时（31_103.txt ERROR timeout），本轮用 CCGP 原文URL重抓并保存为 selected_pages/31_103.txt，项目编号 JXZY2026-ND-C004、预算383,000元、最高限价269,246元、响应截止2027-01-15 10:00已核对。"},
        {"item": "候选24/27/88 非核心剔除", "decision": "24为会议材料印刷服务、27为血液成分分离机等医疗设备、88为车辆定点维修，均为非主营；原文核验后剔除，不计新增；非核心3条留证。"},
        {"item": "军队采购网/中央电子卖场", "decision": "长期无账号，按长期不可采源在采集范围声明，不申请、不等待、不列每日阻断，不参与新增/0条计数。"},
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
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20270101.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20270101.json / public_bid_ledger_20270101.json；不编造、不复制旧闻。",
}
json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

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
    "note": "96户底册全员比对；本轮新增在期40条无足够证据（属地+品类/历史交易）触发M2，不硬配、不外联；过期公告不匹配。旧匹配按未过期保留。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20270101.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "rolling_ids": [x["inq_id"] for x in rolling],
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "budget_sum_new": round(sum(x["budget"] for x in new_open), 2),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "pruned": pruned,
}, ensure_ascii=False, indent=1))
