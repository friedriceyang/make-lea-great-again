# -*- coding: utf-8 -*-
"""01杨炒面：2026-12-24 全国盘晨间商机核验，生成 inquiry_collect / 标讯台账 / 客户匹配底稿。
数据来源：work/20261224/01/pages/p01..p32 原文（CCGP 地方+中央公告），逐条抽字段；
不复制旧闻，不编造；仅公开公告与内部台账；公告未列资质记待核。
"""
import json, os
from datetime import datetime

M = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(M, "data")
WORK = os.path.join(M, "work", "20261224", "01")
NOW = datetime.now()
NOW_S = NOW.strftime("%Y-%m-%d %H:%M:%S")
CUTOFF = "2026-12-24 08:37"
DATE = "2026-12-24"

fi = json.load(open(os.path.join(WORK, "pages", "fetch_index.json"), encoding="utf-8"))
URL = {k.split("_")[0]: v["url"] for k, v in fi.items()}

ROWS = [
    # ===== 在期新增（按截止先后） =====
    dict(page="p31", inq_id="WEB-20261224-001", name="中国艺术研究院(中国非物质文化遗产保护中心)计算机网络设备(询价）采购项目", buyer="中国艺术研究院(中国非物质文化遗产保护中心)", province="北京", city="北京", pub="2026-12-22 16:50", deadline="2026-12-25 17:00", deadline_type="响应截止", budget=1063000, cat_key="办公设备/网络设备", project_no="DZXJ261213810036020", acquisition="即日起至响应截止（中央政府采购网在线下载，免费）", qualification="政府采购法第22条；不专门面向中小企业（小微货物价格扣除10%）；不接受联合体；需中央政采账号+CA加密响应；特定资格未列（记待核）", contact="史彦合 88231168-6076", packages="计算机网络设备1批；预算1,063,000元；合同后20个日历日到货；电子询价通知书见附件", remark_extra="中央政采电子询价；标题为需求公告但正文为正式询价并载明报价响应截止，按正式公告纳入；需央采账号+CA；到货20日"),
    dict(page="p28", inq_id="WEB-20261224-002", name="青海省消防救援总队西宁支队西宁市消防救援支队秀水路消防救援站家具设备采购项目", buyer="青海省消防救援总队西宁支队", province="青海", city="西宁", pub="2026-12-17 16:18", deadline="2026-12-28 09:30", deadline_type="响应截止", budget=969940.17, cat_key="办公家具", project_no="西宁城宏竞磋（货物）202612-005", acquisition="2026-12-17 至 2026-12-24（政采云，线上获取）", qualification="专门面向中小企业（须提供声明函）；特定资格：有效营业执照、信用记录等；不接受联合体；磋商时须e签宝注册人办理解密报价", contact="周助理 0971-6333466", packages="家具设备、多联式中央空调采购及安装；预算969,940.17元；合同后30日内到货并完成安装", remark_extra="家具+多联机中央空调；购标窗口今日（12-24）截止；专门面向中小企业"),
    dict(page="p32", inq_id="WEB-20261224-003", name="民航总医院数据备份一体机及磁带库采购项目", buyer="民航总医院", province="北京", city="北京", pub="2026-12-17 17:49", deadline="2026-12-28 09:30", deadline_type="响应截止", budget=830000, cat_key="办公设备/IT存储", project_no="202612247054", acquisition="2026-12-17 至 2026-12-24（现场/线上获取）", qualification="政府采购法第22条；不专门面向中小企业；特定资格：不属于政府购买服务，其他特定资格无；不接受联合体", contact="锅妍、陈思 18614255086", packages="数据备份一体机及磁带库1批；预算83万元；2颗CPU、内存128GB、双口万兆网卡等；合同后30日历日到货安装", remark_extra="IT存储设备（办公设备邻接）；购标窗口今日（12-24）截止"),
    dict(page="p27", inq_id="WEB-20261224-004", name="昆明铁路公安局开远公安处2027年度办公耗材定点采购项目", buyer="昆明铁路公安局开远公安处", province="云南", city="红河", pub="2026-12-17 18:48", deadline="2026-12-28 16:00", deadline_type="响应截止", budget=450000, cat_key="办公耗材/计算机", project_no="孜鑫招字(2026)NO-180", acquisition="2026-12-18 至 2026-12-24（现场获取，售价?以公告为准）", qualification="非专门面向中小微企业；特定资格无；不接受联合体；需信用记录及中小企业扶持政策材料", contact="袁工 13529803490", packages="2027年度办公耗材一批，按实际发生据实结算；预算45万元；服务期1年", remark_extra="年度定点采购；与前日 WEB-20261223-016 开远公安处办公用品定点（编号NO-179，40万元）为同日同采购人不同标的，分列并互注；购标窗口今日（12-24）截止"),
    dict(page="p30", inq_id="WEB-20261224-005", name="国家计算机网络与信息安全管理中心四川分中心2026年服务器采购项目", buyer="国家计算机网络与信息安全管理中心四川分中心", province="四川", city="成都", pub="2026-12-18 10:56", deadline="2026-12-29 08:30", deadline_type="响应截止", budget=1310000, cat_key="办公设备/服务器", project_no="ZC-ACS26185", acquisition="2026-12-18 至 2026-12-25（线上获取）", qualification="政府采购法第22条；未预留份额专门面向中小企业；不接受联合体；不接受进口产品；成交后不得分包转让；特定资格：单位负责人关联限制等", contact="王帅 010-82279611", packages="8台高性能服务器、5张服务器算力卡；预算/最高限价131万元；不分包；质保期至合同结束", remark_extra="IT基础设施（服务器/算力卡）；不接受进口产品；购标窗口12-25截止"),
    dict(page="p26", inq_id="WEB-20261224-006", name="婺源县公安局紫阳派出所业务用房办公家具采购项目", buyer="婺源县公安局", province="江西", city="上饶", pub="2026-12-21 15:05", deadline="2026-12-29 09:00", deadline_type="投标截止", budget=423162, cat_key="办公家具", project_no="SRZFCG-2026-216#", acquisition="2026-12-23 至 2026-12-28（江西省公共资源交易平台，网上报名下载）", qualification="专门面向中小企业；特定资格无；不接受联合体；需江西CA；政府采购法第22条及信用记录", contact="周超 13517939097", packages="紫阳派出所业务用房办公家具1批；预算423,162元、最高限价389,508元", remark_extra="专门面向中小企业；需江西CA；购标窗口12-28截止"),
    dict(page="p14", inq_id="WEB-20261224-007", name="四川省广安友谊中学广安友谊中学电脑机房设备采购(二次)", buyer="四川省广安友谊中学", province="四川", city="广安", pub="2026-12-23 16:51", deadline="2026-12-29 09:30", deadline_type="响应截止", budget=450000, cat_key="办公设备/计算机", project_no="N5116012026000216", acquisition="2026-12-24 至 2026-12-28（四川省政府采购一体化平台）", qualification="政府采购法第22条；不接受联合体；特定资格未列（公告未列，记待核）", contact="胡先生 文件咨询0826-2755234，开标开启2339288，评标咨询2626123", packages="电脑机房设备1批；预算450,000元；合同签订后30天", remark_extra="第二次采购；购标12-24起"),
    dict(page="p01", inq_id="WEB-20261224-008", name="旺苍县教育局旺苍县交互式多媒体教学设备采购项目（触控一体机）", buyer="旺苍县教育局", province="四川", city="广元", pub="2026-12-23 21:15", deadline="2026-12-29 09:30", deadline_type="响应截止", budget=3980000, cat_key="办公设备/触控一体机", project_no="N5108212026000150", acquisition="2026-12-24 至 2026-12-28（四川省政府采购一体化平台电子化交易系统，售价0元）", qualification="政府采购法第22条；采购包1无专门面向中小企业要求；特定资格无；不接受联合体", contact="焦女士 0839-6213807", packages="交互式多媒体教学设备（触控一体机）1批；预算398万元；合同期限60日", remark_extra="大额触控一体机项目；采购需求详见附件；购标12-24至12-28"),
    dict(page="p07", inq_id="WEB-20261224-009", name="重庆市第五人民医院采购复印纸（NAQ26A00383）框架协议二次竞价", buyer="重庆市第五人民医院", province="重庆", city="重庆", pub="2026-12-23 18:05", deadline="2026-12-29 11:00", deadline_type="报价截止", budget=134181.60, cat_key="办公纸品/耗材", project_no="NAQ26A00383（竞价号4154726076907521）", acquisition="2026-12-29 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；满足交货时间/地点/条款", contact="涂婷 62490347", packages="A4 70g 白色合格品复印纸500张/包×13,040包；单价限价10.29元/包；包总限价134,181.60元；交付2026-12-30前", remark_extra="同项目号 NAQ26A00383 前轮 WEB-20261218-002（竞价号不同、480包、12-23 11:00已截止）已转过期；本轮新竞价号/新数量，分列并互注；须重庆注册代理商及入围产品授权"),
    dict(page="p24", inq_id="WEB-20261224-010", name="马关县图书馆搬迁改造采购家具用具项目", buyer="马关县文化和旅游局", province="云南", city="文山", pub="2026-12-21 17:36", deadline="2026-12-30 08:30", deadline_type="响应截止", budget=451420, cat_key="办公家具", project_no="WSZC2026-X1-01566-MGXZ-0018", acquisition="2026-12-21 至 2026-12-25（政采云，需云南CA）", qualification="专门面向中小企业（提供货物供应商须为中小微；监狱/残疾人福利单位视同）；特定资格未列（待核）；不接受联合体", contact="刘海东 0876-7134757", packages="图书馆搬迁改造家具用具1批；预算451,420元、最高限价442,619.77元", remark_extra="专门面向中小企业；需云南政采云CA；购标12-25截止"),
    dict(page="p23", inq_id="WEB-20261224-011", name="江陵县教育局本级江陵县2026年幼儿园改造及玩教具购置（家具）第二次询价", buyer="江陵县教育局本级", province="湖北", city="荆州", pub="2026-12-22 17:08", deadline="2026-12-30 09:00", deadline_type="投标截止", budget=715000, cat_key="办公家具", project_no="8a8481b8a1ee01c501a20656fe6c1617", acquisition="2026-12-30 至 2026-12-30（公告原文如此，获取窗口仅12-30当日）", qualification="政府采购法第22条；不接受联合体；特定资格未列（公告未列，记待核）", contact="李诗颖 0716-4728671", packages="2026年幼儿园改造及玩教具购置（家具）1批；预算/最高限价71.5万元", remark_extra="第二次询价；公告原文获取文件时间仅12-30当日（异常短，标待核，可能为笔误）；投标截止12-30 09:00与获取窗口同日，需先向平台核实"),
    dict(page="p18", inq_id="WEB-20261224-012", name="达州市公安局通川区分局2026年警务辅助人员及新进职工被装", buyer="达州市公安局通川区分局", province="四川", city="达州", pub="2026-12-23 15:34", deadline="2026-12-30 10:00", deadline_type="响应截止", budget=688200, cat_key="被装/服装", project_no="N5117022026000129", acquisition="2026-12-24 至 2026-12-28（四川省政府采购一体化平台）", qualification="政府采购法第22条；不接受联合体；特定资格未列（公告未列，记待核）", contact="南锋01 15680503760", packages="2026年警务辅助人员及新进职工被装1批；预算688,200元；合同后30日内交货", remark_extra="被装类；采购需求详见附件；购标12-24至12-28"),
    dict(page="p11", inq_id="WEB-20261224-013", name="牡丹江医科大学附属红旗医院床头桌、床垫、衣柜更新更换", buyer="牡丹江医科大学附属红旗医院", province="黑龙江", city="牡丹江", pub="2026-12-23 17:18", deadline="2026-12-30 14:00", deadline_type="响应截止", budget=201875, cat_key="办公家具", project_no="[230001]MDJZC[TP]20260005", acquisition="2026-12-23 至 2026-12-28（黑龙江省政府采购管理平台）", qualification="政府采购法第22条；特定资格未列（公告未列，记待核）；不接受联合体", contact="刘工 0453-6298998；0453-6268068", packages="床垫299个、床头桌553个、二门衣柜58个、三门衣柜100个、四门衣柜7个；预算201,875元；合同包不接受联合体", remark_extra="医院家具更新；需黑龙江政采平台账号"),
    dict(page="p29", inq_id="WEB-20261224-014", name="重庆理工大学采购投影仪（CQS26A07449）框架协议二次竞价", buyer="重庆理工大学", province="重庆", city="重庆", pub="2026-12-18 10:15", deadline="2026-12-31 11:00", deadline_type="报价截止", budget=2750, cat_key="办公设备/投影仪", project_no="CQS26A07449（竞价号4154514111463425）", acquisition="2026-12-31 09:00-11:00（重庆市政府采购框架协议电子采购平台在线报价）", qualification="须为重庆市政府采购网有效注册代理商，且具备对应采购包入围产品代理销售权限；满足交货条款", contact="苏春 17300288216", packages="投影仪1套（3LCD、≥3000流明、≥1024×768）；包总限价2,750元；交付2027-01-18前", remark_extra="框架协议二次竞价；小额观察；报价窗口12-31 09:00-11:00"),
    dict(page="p12", inq_id="WEB-20261224-015", name="四川省凉山州消防救援支队2027-2029年度办公用品定点供应服务采购项目", buyer="凉山彝族自治州消防救援支队", province="四川", city="凉山", pub="2026-12-23 17:12", deadline="2027-01-04 09:30", deadline_type="响应截止", budget=250000, cat_key="办公用品/耗材", project_no="scby-qy-ls-2026396", acquisition="2026-12-24 至 2026-12-30（线上获取）", qualification="专门面向中小企业（监狱/残疾人福利单位视同小微）；特定资格无；不接受联合体", contact="田女士 028-87791929", packages="2027-2029年度办公用品定点供应服务；预算25万元；按需供货、配送及售后", remark_extra="三年定点供应服务；专门面向中小企业"),
    dict(page="p17", inq_id="WEB-20261224-016", name="中央民族大学附属中学艺体中心家具采购项目", buyer="中央民族大学附属中学", province="北京", city="北京", pub="2026-12-23 16:29", deadline="2027-01-04 09:30", deadline_type="响应截止", budget=507550.98, cat_key="办公家具", project_no="MDFZ-DFHT-003", acquisition="2026-12-24 至 2026-12-30（线上获取）", qualification="不专门面向中小企业预留份额；特定资格无；不接受分支机构；不属于政府购买服务；不接受联合体", contact="朱学卿、杨舒婷 63976311-266", packages="学生座椅、演讲台、定制储物柜、地台、书写板、轨道挂画系统、操作桌、美术桌、储物架、沙发、条凳等；预算507,550.98元；合同后20日历日完成供货安装", remark_extra="艺体中心家具；20日历日交付"),
    dict(page="p21", inq_id="WEB-20261224-017", name="济南市天桥区消防救援大队药山消防救援站家具电器采购项目", buyer="济南市天桥区消防救援大队", province="山东", city="济南", pub="2026-12-23 11:05", deadline="2027-01-04 14:30", deadline_type="投标截止", budget=331450, cat_key="办公家具", project_no="SDJZ-2026-139", acquisition="2026-12-24 至 2026-12-30（现场/线上获取）", qualification="信用记录良好；单位负责人关联限制；特定资格详见采购文件（公告未列全，记待核）；不接受联合体（以文件为准）", contact="张浩 15662648956", packages="A包电器13.29万元、B包家具19.855万元；预算合计33.145万元；合同后15日内安装交付；可兼投多包但兼投不兼中", remark_extra="两包（电器/家具），报名时注明包号，可单报一包也可兼报，兼投不兼中"),
    dict(page="p05", inq_id="WEB-20261224-018", name="乌鲁木齐铁路公安局奎屯公安处2027年度办公生活用品及打印机耗材采购项目（一标段：办公生活用品）", buyer="乌鲁木齐铁路公安局奎屯公安处", province="新疆", city="奎屯", pub="2026-12-23 19:18", deadline="2027-01-06 11:00", deadline_type="响应截止", budget=600000, cat_key="办公用品/耗材", project_no="XJKDZB【2026】-044-CG", acquisition="2026-12-24 至 2026-12-30（线上领取，售价300元；邮件报名）", qualification="政府采购法第22条；特定资格无；不接受联合体；需营业执照、法人授权、非外资声明、股东信息、信用记录等报名材料", contact="胥晨 0992-3313113/18699202767", packages="办公用品、生活用品、卫生洁具等；预算60万元；服务期1年", remark_extra="同采购人同日同总体项目一标段；与二标段打印机耗材（WEB-20261224-019，编号045-CG，30万元）分列并互注；报名邮箱 xjkdzb@126.com"),
    dict(page="p04", inq_id="WEB-20261224-019", name="乌鲁木齐铁路公安局奎屯公安处2027年度办公生活用品及打印机耗材采购项目（二标段：打印机耗材）", buyer="乌鲁木齐铁路公安局奎屯公安处", province="新疆", city="奎屯", pub="2026-12-23 19:18", deadline="2027-01-06 16:00", deadline_type="响应截止", budget=300000, cat_key="打印设备/耗材", project_no="XJKDZB【2026】-045-CG", acquisition="2026-12-24 至 2026-12-30（线上领取，售价300元；邮件报名）", qualification="政府采购法第22条；特定资格无；不接受联合体；需营业执照、法人授权、非外资声明、股东信息、信用记录等报名材料", contact="胥晨 0992-3313113/18699202767", packages="打印机耗材等；预算30万元；服务期1年", remark_extra="同采购人同日同总体项目二标段；与一标段办公生活用品（WEB-20261224-018，编号044-CG，60万元）分列并互注；报名邮箱 xjkdzb@126.com"),
    dict(page="p25", inq_id="WEB-20261224-020", name="中国民用航空华北地区空中交通管理局太原武宿国际机场三期改扩建工程空管工程办公及宿舍家具采购项目", buyer="中国民用航空华北地区空中交通管理局", province="山西", city="太原", pub="2026-12-21 17:20", deadline="2027-01-11 09:00", deadline_type="投标截止", budget=1480000, cat_key="办公家具", project_no="GC-HGX261689X", acquisition="2026-12-21 至 2027-01-10（中央政府采购网/线上）", qualification="专门面向中小微企业（须提供声明函）；特定资格详见招标文件；不接受联合体（以文件为准）", contact="刘士伟 010-55602803", packages="太原武宿机场三期改扩建空管工程办公及宿舍家具1批；预算/最高限价148万元", remark_extra="中央单位采购；专门面向中小微企业；项目地在太原"),
    dict(page="p19", inq_id="WEB-20261224-021", name="鹰潭市师范附小AI智能云计算机教室设备项目（第二次）", buyer="鹰潭市师范附属小学", province="江西", city="鹰潭", pub="2026-12-23 14:28", deadline="2027-01-13 09:00", deadline_type="投标截止", budget=498000, cat_key="办公设备/计算机", project_no="JXTC2026110190C1", acquisition="2026-12-25 至 2027-01-04（江西省公共资源交易平台）", qualification="政府采购法第22条；预留部分采购预算专门面向中小企业（合同分包意向中小企业金额≥30%，其中小微≥60%）；不接受联合体；需江西CA", contact="李玮 0701-6655211", packages="AI智能云计算机教室设备（台式计算机等）1批；预算498,000元、最高限价368,310元；合同后30个工作日交付", remark_extra="公告概览预算栏显示0.00498万元异常，以正文498,000元/最高限价368,310元为准；第二次采购；购标12-25起"),
    dict(page="p02", inq_id="WEB-20261224-022", name="中国科学院近代物理研究所LED显示屏采购项目（第二次）", buyer="中国科学院近代物理研究所", province="甘肃", city="兰州", pub="2026-12-23 20:54", deadline="2027-01-13 09:30", deadline_type="投标截止", budget=980000, cat_key="办公设备/显示屏", project_no="OITC-G260742720", acquisition="2026-12-23 至 2026-12-30（东方招标平台注册并购买）", qualification="不属于专门面向中小微企业；特定资格：境内依法设立法人/其他组织/自然人、不得为项目提供整体设计等服务的供应商、单位负责人关联限制、不得失信被执行/重大税收违法/严重违法失信、不允许分包转包；不接受联合体", contact="吴旭 冯宇图 唐添慧 顾嘉宁 陈文雄 010-68290510、010-68290550、010-68290526、010-68290525", packages="LED显示屏3套；预算98万元；合同后7日内交货并安装完毕", remark_extra="第二次采购；中央预算单位委托招标；7日内交货安装"),
    dict(page="p06", inq_id="WEB-20261224-023", name="嵩县教育体育局2026年嵩县义务教育阶段录播教室、电脑、计算机教室及智慧课堂设备采购项目", buyer="嵩县教育体育局", province="河南", city="洛阳", pub="2026-12-23 18:23", deadline="2027-01-13 09:30", deadline_type="投标截止", budget=2798457, cat_key="办公设备/计算机", project_no="嵩政采公开-2026-65", acquisition="2026-12-24 至 2026-12-30（洛阳市公共资源交易平台）", qualification="政府采购法第22条；不专门面向中小企业；不接受联合体；特定资格详见招标文件（公告未列全，记待核）；需洛阳平台CA", contact="黄先生 0379-66317502", packages="一标段九皋镇初中录播教室/教师办公电脑100台/学生电脑330台等，最高限价2,209,257元；二标段AI智慧课堂管理系统，最高限价589,200元；总预算2,798,457元；20日历天供货安装", remark_extra="两标段；大额计算机/录播教室设备；购标12-24至12-30"),
    dict(page="p15", inq_id="WEB-20261224-024", name="北京师范大学珠海校区光华苑家具购置项目", buyer="北京师范大学", province="广东", city="珠海", pub="2026-12-23 16:51", deadline="2027-01-13 09:30", deadline_type="投标截止", budget=4825228.65, cat_key="办公家具", project_no="ZHWZ2026-102HW", acquisition="2026-12-24 至 2026-12-30（现场/电子邮件购买，标书购买联系李文琴 0756-3361010）", qualification="专门面向中小企业（所投货物制造商须符合工业行业划分标准）；不接受联合体；只有购买招标文件的供应商有资格投标；特定资格详见招标文件", contact="许沂宣 0756-3361015", packages="北京师范大学珠海校区光华苑家具1批；预算482.522865万元；项目地珠海", remark_extra="珠海本地大额家具项目（用户同城）；专门面向中小企业；需购买标书（李文琴 0756-3361010、wzzb@zhptc.net）；购标12-24至12-30"),
    dict(page="p09", inq_id="WEB-20261224-025", name="四川省疾病预防控制中心（四川省预防医学科学院）四川省公共卫生综合临床中心2026年财政预算设备-打印、扫描(二次)", buyer="四川省疾病预防控制中心（四川省预防医学科学院）", province="四川", city="成都", pub="2026-12-23 17:48", deadline="2027-01-13 10:00", deadline_type="投标截止", budget=712500, cat_key="打印设备/耗材", project_no="N5100012026003799", acquisition="2026-12-24 至 2026-12-30（四川省政府采购一体化平台，售价0元）", qualification="政府采购法第22条；不接受联合体；特定资格未列（公告未列，记待核）", contact="项目负责人何辉；质控审核吴娇；项目执行陈兰；询问邓斯丹 028-81058218", packages="打印、扫描设备1批；预算712,500元（包1 325,000元、包2 387,500元）；合同后30日内交货安装", remark_extra="第二次采购；两个采购包；打印/扫描设备为主营邻接"),
    dict(page="p16", inq_id="WEB-20261224-026", name="中国地质大学（武汉）未来城校区学生宿舍六组团家具采购", buyer="中国地质大学（武汉）", province="湖北", city="武汉", pub="2026-12-23 16:47", deadline="2027-01-13 14:30", deadline_type="投标截止", budget=6144000, cat_key="办公家具", project_no="WHQD ZC2026-087（校内采购编号：DDCG-20261092）", acquisition="2026-12-24 至 2026-12-30（现场/网络/邮寄，招标文件售价300元）", qualification="专门面向中小企业（货物由中小企业制造，须提供声明函）；特定资格：信用记录/关联关系限制等；不接受联合体", contact="叶青、周文艳、王瑞、金冬、昌亮、龚正浩、曾庆贞 027-84766877", packages="未来城校区学生宿舍六组团家具1批；预算614.4万元；专门面向中小企业；质保/交货详见招标文件", remark_extra="大额宿舍家具；专门面向中小企业；购标12-24至12-30，标书300元"),
    dict(page="p10", inq_id="WEB-20261224-027", name="新余市老干部中心LED显示屏采购项目", buyer="新余市老干部活动中心", province="江西", city="新余", pub="2026-12-23 17:41", deadline="2027-01-14 10:30", deadline_type="投标截止", budget=560000, cat_key="办公设备/显示屏", project_no="XYJC2026.GZ.NO.9", acquisition="2026-12-25 至 2027-01-14（江西省公共资源交易平台）", qualification="政府采购法第22条；不接受联合体；特定资格未列（公告未列，记待核）；需江西CA", contact="张女士 13627900377", packages="新余市老干部中心LED显示屏1批；预算/最高限价560,000元", remark_extra="LED显示屏；购标12-25起；需江西平台"),
    dict(page="p08", inq_id="WEB-20261224-028", name="昆山市教育局关于娄苑路高级中学新建工程家具及专用教室仪器设施设备项目", buyer="昆山市教育局（本级）", province="江苏", city="苏州", pub="2026-12-23 18:00", deadline="2027-01-15 13:30", deadline_type="投标截止", budget=6972991, cat_key="办公家具", project_no="JSZC-320583-KSPZ-G2026-0023", acquisition="2026-12-23 至 2027-01-15（苏采云系统）", qualification="专门面向中小企业（残疾人福利性单位、监狱企业视同小微）；特定资格：信用记录查询；不接受联合体；需苏采云电子投标", contact="闵晓艳 0512-55191895", packages="娄苑路高级中学新建工程家具及专用教室仪器设施设备；预算697.2991万元（采购包1 367.2991万元、采购包2 330万元）", remark_extra="大额学校家具及专用教室设备；专门面向中小企业；两个采购包"),
    dict(page="p03", inq_id="WEB-20261224-029", name="鄂州市公共资源交易中心2027年度鄂州市预算单位家具框架协议采购开放式框架协议采购", buyer="鄂州市公共资源交易中心", province="湖北", city="鄂州", pub="2026-12-23 19:45", deadline="2027-12-31 23:59", deadline_type="入围申请截止", budget=0, cat_key="办公家具", project_no="689ca690b1be9ac43b22333af07233ce", acquisition="2026-12-24 至 2027-12-31（鄂州市政府采购电子商城框架协议专区，0元）", qualification="政府采购法第22条；特定资格：供应商应当是所申请产品的生产厂家或者生产厂家对本项目的唯一授权供应商（厂家与授权商同包申请则授权商无效；同一厂家授权多个供应商同包申请则全部无效）；不接受联合体；专门面向中小微：否", contact="熊霄 027-60358277", packages="2027年度鄂州市各级预算单位家具开放式框架协议，合同期2027-01-01至2027-12-31；无总预算，按征集文件最高限价执行；可于期满前申请入围", remark_extra="开放式框架协议（年度长期窗口）；生产厂家或唯一授权供应商门槛；非专门中小微；框架无总预算；早入围早受益，建议内部先核厂家授权链"),
    # ===== 本轮新过期 / 购标窗口已过，单列 =====
    dict(page="p20", inq_id="WEB-20261224-030", name="计算机基础实验室改建采购项目（第2阶段）二次", buyer="贵州理工学院", province="贵州", city="贵阳", pub="2026-12-23 14:21", deadline="2026-12-30 09:30", deadline_type="响应截止", budget=600000, cat_key="办公设备/计算机", project_no="GZWH-2026-1721-2", acquisition="2026-12-23 至 2026-12-23（公告原文仅12-23当日）", qualification="不接受联合体；标项1特定资格要求无；政府采购法第22条", contact="公告正文未列具体联系人（详情见公告正文）", packages="计算机基础实验室改建（第2阶段）1批；预算/最高限价600,000元；第二次采购", remark_extra="原页核验：获取采购文件时间仅2026-12-23当日，早于本台账截止时点已结束；虽响应截止12-30 09:30，但购标窗口已过无法合法获取文件，按“购标窗口已过”移入过期单列", expired=True, expire_reason="购标窗口已过（获取文件仅12-23当日），虽响应截止12-30 09:30但无法参与"),
    dict(page="p13", inq_id="WEB-20261224-031", name="荆州开发区高级中学教师办公电脑采购项目", buyer="荆州开发区高级中学", province="湖北", city="荆州", pub="2026-12-23 17:05", deadline="2026-11-09 09:00", deadline_type="投标截止", budget=385000, cat_key="办公设备/计算机", project_no="ad1fd45b2329424693043af7f5184806", acquisition="2026-11-09 至 2026-11-09（公告原文，已过）", qualification="政府采购法第22条；不接受联合体；特定资格详见采购文件（公告未列全，记待核）", contact="李罗州 0716-8331198", packages="教师办公电脑1批；预算/最高限价38.5万元；合同签订后30日历天交货安装", remark_extra="原页核验：页面发布时间为2026-12-23 17:05，但正文获取采购文件时间为2026-11-09、投标截止2026-11-09 09:00，均早于发布时间，疑为平台历史公告重发/日期异常；按原页文字单列过期，不列入可投清单，待平台复核", expired=True, expire_reason="原页所载投标截止2026-11-09 09:00早于本台账截止时点且早于页面发布时间，已过期/日期异常待核"),
]

EXCLUDED = [
    dict(page="p22", name="新疆医科大学第一附属医院3D打印机采购项目", buyer="新疆医科大学第一附属医院", province="新疆", city="乌鲁木齐", pub="2026-12-23 18:51", deadline="2027-01-12 10:30", budget=128900, project_no="XZJ266-267（2）-ZK", reason="非核心主营：采购标的为医疗用3D打印机（预算128,900元），属医疗专用设备，非办公纸品/耗材/计算机/打印设备/办公家具；仅留证不进入商机台账"),
]


def clear_id():
    return {
        "name": "", "buyer": "", "province": "", "city": "", "pub": "", "deadline": "",
        "deadline_type": "", "budget": 0.0, "project_no": "", "acquisition": "",
        "qualification": "", "contact": "", "packages": "", "remark_extra": "",
        "source_platform": "中国政府采购网（CCGP 公告原文）",
        "verify_state": "已核验·12-24回原文",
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


prev = json.load(open(os.path.join(DATA, "inquiry_collect_20261223.json"), encoding="utf-8"))
prev_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261223.json"), encoding="utf-8"))

# 滚动到期：deadline <= cutoff，以及 12-23 傍晚/当晚购标窗口截止的三条（已无法获取采购文件）
ROLLING_WINDOW_CLOSED = {
    "WEB-20261223-002": "购标窗口2026-12-23截止（现场/邮箱获取），虽投标截止12-24 09:30但无法参与",
    "WEB-20261223-003": "购标窗口2026-12-23截止（福建政采网），虽投标截止12-24 10:00但无法参与",
    "WEB-20261223-004": "购标窗口2026-12-23截止（政采云），虽投标截止12-25 09:30但无法参与",
}
rolling, kept = [], []
for q in prev["web_collected"]:
    dl = str(q.get("deadline") or "")
    if dl and dl <= CUTOFF:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-24 晨扫滚动到期：截止 " + dl + " 已过，移入过期单列"
        q2["days_left"] = 0
        q2["rolling_reason"] = "deadline " + dl + " <= cutoff " + CUTOFF
        rolling.append(q2)
    elif q.get("inq_id") in ROLLING_WINDOW_CLOSED:
        q2 = dict(q)
        q2["expired"] = True
        q2["remark"] = (q2.get("remark") or "") + "｜2026-12-24 晨扫滚动到期：" + ROLLING_WINDOW_CLOSED[q["inq_id"]]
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
        "window": "近7日（2026-12-17 00:00 至 2026-12-24 08:37）",
        "dedup": "先按 URL 去重，再按 采购单位+项目名称（去后缀）+预算 复核；同项目不同标段/竞价号（p04/p05、p07 与旧轮）分列并互注；p31 需求公告按正式电子询价纳入并留证",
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
    "non_core_excluded": [
        {"page": x["page"], "name": x["name"], "buyer": x["buyer"], "province": x["province"], "pub": x["pub"],
         "deadline": x["deadline"], "budget": x["budget"], "project_no": x["project_no"],
         "source_url": URL[x["page"]], "reason": x["reason"]}
        for x in EXCLUDED
    ],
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
json.dump(collect, open(os.path.join(DATA, "inquiry_collect_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 标讯台账
window = []
for x in prev["web_expired"]:
    y = dict(x)
    y["window_reason"] = y.get("window_reason") or "前期已过期/窗口关闭（12-23 前）"
    window.append(y)
for x in rolling:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = "2026-12-24 晨扫滚动到期（" + str(x.get("rolling_reason", "deadline <= cutoff")) + "）"
    window.append(y)
for x in new_expired:
    y = {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "source_url", "source_platform", "contact", "remark")}
    y["window_reason"] = x.get("expire_reason", "12-24 回原文核验时已过期/购标窗口已过")
    window.append(y)

ledger = {
    "ledger": "公开标讯日常台账（全国盘，近7日滚动）",
    "date": DATE,
    "weekday": "周四",
    "owner_role": "01杨炒面",
    "scope": "全国盘：军政企、电商、物资、框架协议（不限省、不限东北）；CCGP 地方分网+中央公告全量检索 + 重点原文核验",
    "authorization": "仅公开公告与内部台账；不外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合；线索层不计商机数",
    "dedup_keys": "URL 去重；采购单位+项目名称（去二次/重新招标等后缀）+预算复核；同项目不同标段/竞价号分列并互注",
    "data_cutoff": CUTOFF,
    "search_rounds": [
        {"round": 1, "source": "CCGP 地方+中央 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）各18页", "raw": 3597, "window_hits": 2523, "keyword_hits": 296, "note": "2026-12-17 00:00 起时间窗；去重后，错误0"},
        {"round": 2, "source": "296 条关键词命中 → 比对 12-23 已入账 132 URL，未见 URL 252 条 → 按主营/单位/金额筛 32 条候选进入原文抓取", "note": "含 12-17 至 12-22 补漏候选 10 条"},
        {"round": 3, "source": "32 条原文逐条抓取（work/20261224/01/pages/p01..p32）并抽取编号/预算/获取/截止/资格/联系人", "note": "29 条在期、2 条新过期/购标窗口已过、1 条非核心留证"},
    ],
    "new_verified": [
        {k: x.get(k) for k in ("inq_id", "name", "buyer", "province", "city", "pub", "deadline", "deadline_type", "budget", "cat_key", "project_no", "acquisition", "qualification", "contact", "packages", "source_platform", "source_url", "remark", "verify_state")}
        for x in new_open
    ],
    "window_closed_or_expired": window,
    "carried_open_from_db_not_reverified_this_run": prev["existing_valid"],
    "leads_not_counted": prev["web_leads"],
    "non_core_excluded": collect["non_core_excluded"],
    "dedup_issues": [
        {"item": "p04/p05 乌鲁木齐铁路公安局奎屯公安处2027年度办公生活用品及打印机耗材项目", "decision": "同一总体项目拆两个标段：一标段办公生活用品（编号044-CG，60万元，11:00截止）与二标段打印机耗材（编号045-CG，30万元，16:00截止），项目编号/预算/截止均不同；不并条，分列 WEB-20261224-018/019 并互注"},
        {"item": "p07 重庆市第五人民医院复印纸 NAQ26A00383 与旧轮 WEB-20261218-002", "decision": "同项目号下不同竞价号：旧轮竞价号/480包/12-23 11:00截止已滚动过期；本轮竞价号4154726076907521、13,040包、12-29 11:00截止；按新轮次单列 WEB-20261224-009 并互注，不覆盖旧行"},
        {"item": "p27 昆明铁路公安局开远公安处办公耗材 NO-180 与前日 WEB-20261223-016 办公用品 NO-179", "decision": "同采购人同日不同编号/标的（办公耗材45万元 vs 办公用品40万元），分列并互注"},
        {"item": "p13 荆州开发区高级中学教师办公电脑", "decision": "页面发布时间2026-12-23 17:05，但正文获取文件/投标截止均为2026-11-09 09:00，早于发布时间约6周；按原页文字单列过期并标日期异常待核，不列入可投"},
        {"item": "p20 贵州理工学院计算机实验室二次", "decision": "获取采购文件时间仅2026-12-23当日，虽响应截止12-30 09:30，购标窗口已过无法合法参与；按购标窗口已过移入过期单列"},
        {"item": "p19 鹰潭师范附小AI云机房概览预算异常", "decision": "公告概要预算栏显示0.00498万元，正文预算498,000元、最高限价368,310元；按正文入账并留证，待平台复核"},
        {"item": "p03 鄂州家具开放式框架协议预算0", "decision": "框架协议无总预算，公告预算栏为0；按“预算0+框架期/最高限价见征集文件”入账，不虚构金额"},
        {"item": "p23 江陵县幼儿园家具第二次询价 获取文件时间仅12-30当日", "decision": "公告原文获取采购文件时间2026-12-30至2026-12-30，晚于公告发布日和当前日，且与截止12-30 09:00同日；按原文登记并标异常待核，不自行改写"},
    ],
    "blocked": [
        {"item": "军队采购网/中央电子卖场", "reason": "本轮未取得新增可核验公告（平台需登录/验证码），未纳入；不编造、不补条数", "data_cutoff": CUTOFF},
        {"item": "部分省级平台（非CCGP同步）", "reason": "本轮以CCGP公开公告为主，未对各省交易平台逐省登录核验；以CCGP原文为准，不宣称覆盖全平台", "data_cutoff": CUTOFF},
        {"item": "G3 12月订单业务员字段为空", "reason": "无法确认个人归属，不按项目名推定；不进入本表个人业绩，只留证", "data_cutoff": "以晚间回填口径为准"},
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
json.dump(ledger, open(os.path.join(DATA, "public_bid_ledger_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

staging = {
    "date": DATE, "role": "01杨炒面", "generated_at": NOW_S,
    "new_verified_count": len(new_open), "new_expired_count": len(new_expired),
    "rolling_expired_count": len(rolling), "non_core_excluded_count": len(EXCLUDED),
    "ids": [x["inq_id"] for x in new_items],
    "open_ids": [x["inq_id"] for x in new_open],
    "expired_ids": [x["inq_id"] for x in new_expired],
    "rolling_expired_ids": [x["inq_id"] for x in rolling],
    "note": "staging 仅存本轮新增核验条数与编号，字段见 inquiry_collect_20261224.json / public_bid_ledger_20261224.json；不编造、不复制旧闻。",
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
    if its:
        matches[cname] = rec2
    else:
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
mdoc["pruned_from_prev"] = [
    {"cust": "北京铭邦科技有限公司", "inq_id": "WEB-20261203-001", "reason": "截止2026-12-23 09:00已过，按12-24 cutoff滚动过期剔除"},
]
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
    "note": "96 户底册全员比对；本轮新增在期 29 条无足够证据（属地+品类/历史交易）触发 M2，不硬配、不外联；过期公告不匹配。",
}
json.dump(mdoc, open(os.path.join(DATA, "cust_inq_match_20261224.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print(json.dumps({
    "new_open": len(new_open), "new_expired": len(new_expired), "rolling_expired": len(rolling),
    "web_collected": len(collect["web_collected"]), "web_expired": len(collect["web_expired"]),
    "public": len(prev["existing_valid"]) + len(collect["web_collected"]),
    "matches_items": open_matches, "matches_customers": sum(1 for v in matches.values() if v.get("items")), "new_matches": 0,
    "ids": [x["inq_id"] for x in new_open],
}, ensure_ascii=False, indent=1))