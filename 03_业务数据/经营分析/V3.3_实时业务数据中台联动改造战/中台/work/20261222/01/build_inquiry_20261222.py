# -*- coding: utf-8 -*-
"""2026-12-22 01杨炒面 标讯台账构建（只读 ops.db，不写库）"""
import json, os, sqlite3, shutil
from collections import Counter

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
DATA = os.path.join(BASE, "data")
WORK = os.path.join(BASE, "work", "20261222", "01")
DATE = "20261222"
CUTOFF = "2026-12-22 08:41:00"

def D(s):
    return (s or "").strip()

def item(seq, name, buyer, province, city, pub, deadline, deadline_type, budget, cat_key,
         platform, url, project_no, paper_flag, paper_kind, remark):
    return {
        "inq_id": f"WEB-20261222-{seq:03d}",
        "name": name, "buyer": buyer, "province": province, "city": city,
        "pub": pub, "deadline": deadline, "deadline_type": deadline_type,
        "budget": float(budget), "cat_key": cat_key, "source_platform": platform,
        "source_url": url, "project_no": project_no, "collected_at": CUTOFF,
        "verify_state": "已核验", "paper_flag": paper_flag, "paper_kind": paper_kind,
        "remark": remark, "expired": False,
    }

NEW = [
    item(1, "山东省济南市长清第一中学202611试卷纸采购项目", "济南市长清第一中学", "山东", "济南", "2026-12-21 23:46", "2026-12-28 09:00", "响应文件提交截止/开启", 530000, "办公纸品/耗材", "中国政府采购网山东分网（询价公告）", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27920718.htm", "SDGP370113000202602000045", 1, "试卷纸 1 宗",
         "询价；预算 53 万元；获取采购文件 2026-12-21 至 2026-12-24（公告概览表写至 12-28，与正文冲突，按正文并留证待核）；响应文件提交截止/开启 2026-12-28 09:00；专门面向中小企业（需提供声明函）；特定资格无；不接受联合体；联系人 潘怀胜/张丙凯/赵永武 0531-86986060；代理 山东颐隆招标有限公司。采购准入/中小微声明待核，不记可投。"),
    item(2, "昆明市第一人民医院办公用品采购项目", "昆明市第一人民医院", "云南", "昆明", "2026-12-21 23:36", "2027-01-14 09:30", "投标截止/开标", 170000, "办公纸品/耗材", "中国政府采购网云南分网（公开招标）", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27920518.htm", "KMZC2026-G1-03506-YYZX-0798", 0, "办公用品 1 批",
         "公开招标；预算 17 万元；获取招标文件 2026-12-21 至 2026-12-28 政采云；投标截止/开标 2027-01-14 09:30；非专门面向中小微、无特定资格、不接受联合体、需政采云 CA；联系人 张倩倩等 0871-63338509；代理 云南元大。准入/CA 待核，不记可投。"),
    item(3, "昆明市第一人民医院打印机设备、耗材全包及终端运维外包服务", "昆明市第一人民医院", "云南", "昆明", "2026-12-21 23:32", "2027-01-12 09:00", "投标截止/开标", 2000000, "办公设备/运维服务", "中国政府采购网云南分网（公开招标）", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27920509.htm", "KMZC2026-G3-03497-YNZZ-0269", 0, "打印机设备、耗材全包及终端运维外包（含复印机租赁、自助报告机运维）",
         "公开招标；预算 200 万元；获取招标文件 2026-12-22 至 2026-12-29 政采云；投标截止/开标 2027-01-12 09:00；非专门面向中小微、无特定资格、不接受联合体；联系人 周金辉等 0871-68308282、68308050-638；服务期 2027-02-01 至 2028-01-31。运维服务能力/准入待核，不记可投。"),
    item(4, "沧州市中心医院采购复印纸项目", "沧州市中心医院", "河北", "沧州", "2026-12-21 18:03", "2027-01-13 09:00", "投标截止/开标", 1100000, "办公纸品/耗材", "中国政府采购网河北分网（公开招标）", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27919734.htm", "Z1309002605171001", 1, "复印纸",
         "公开招标；预算/最高限价 110 万元；获取招标文件 2026-12-22 至 2026-12-28 河北省公共资源交易平台（沧州）注册+CA；投标截止/开标 2027-01-13 09:00；专门面向小微企业；无特定资格；需信用记录；不接受联合体；双盲评审、折扣系数报价；联系人 庞皓乾 0317-2075029；代理 沧州市公共资源交易中心。小微声明/CA 待核，不记可投。"),
    item(5, "2027-2028年度福清市公安局打印类耗材及办公日杂用品采购项目", "福清市公安局", "福建", "福清", "2026-12-21 17:53", "2027-01-13 09:00", "投标截止/开标", 2450000, "办公纸品/耗材", "中国政府采购网福建分网（公开招标）", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27919642.htm", "[350181]FJJPZC[GK]2026001", 0, "包1 打印类耗材 125 万元；包2 办公日杂用品 120 万元；服务期 1 年",
         "公开招标；总预算 245 万元（包1 打印类耗材 125 万、包2 办公日杂用品 120 万）；获取招标文件 2026-12-21 至 2026-12-28 福建政府采购网；投标截止 2027-01-13 09:00；资格承诺制、无特定资格、不接受联合体；联系人 李秋英 0591-87922110/17759251668/13609558269；代理 福建精品建设。准入/供货授权待核，不记可投。"),
    item(6, "漳州开发区公立学校2026年度一体机、办公电脑、打印机采购", "漳州招商局经济技术开发区教育卫生局", "福建", "漳州", "2026-12-21 18:31", "2026-12-25 10:00", "响应文件提交截止/开启", 1697260, "3C数码/办公设备", "中国政府采购网福建分网（竞争性谈判）", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27919978.htm", "[350604]ZZKFQCGZX[TP]2026004", 0, "触控一体机 61 台、办公电脑、笔记本、台式机、打印机、扫描仪等",
         "竞争性谈判；预算 169.726 万元（触控一体机 61 台 76.25 万、办公电脑 78 台 31.2 万、笔记本 7 台 4.48 万、台式机 55 台 22 万、A4 黑白打印机 6 台 0.84 万、A3 彩色 1 台 0.43 万、A4 彩色 3 台 0.72 万、A3 彩色 2 台 2.7 万、扫描仪 3 台 14.04 万等）；获取采购文件 2026-12-21 至 2026-12-24 福建政采网；响应截止 2026-12-25 10:00；资格承诺制、无特定资格、不接受联合体；联系人 采购中心方圆 15159697660。准入/品牌授权待核，不记可投。"),
    item(7, "福州铁路运输检察院多功能一体机采购项目", "福州铁路运输检察院", "福建", "福州", "2026-12-21 18:02", "2026-12-25 09:30", "响应文件提交截止/开启", 300000, "办公设备", "中国政府采购网福建分网（竞争性谈判）", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27919719.htm", "[350001]FJGGZY[TP]2026012", 0, "A3 全彩色生产型多功能一体机 1 台",
         "竞争性谈判；预算 30 万元；获取采购文件 2026-12-21 至 2026-12-24 福建政采网；响应截止 2026-12-25 09:30；资格承诺制、无特定资格、不接受联合体；合同签订后 7 日到货；联系人 黄先生/陈女士 0591-88390067、88390029、87807087。设备授权/准入待核，不记可投。"),
    item(8, "黑龙江省高级人民法院院机关信息化耗材采购（三次）", "黑龙江省高级人民法院", "黑龙江", "哈尔滨", "2026-12-21 16:36", "2026-12-25 09:00", "响应文件提交截止/开启", 643200, "办公纸品/耗材", "中国政府采购网黑龙江分网（询价）", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27918129.htm", "[230001]ZJXG[XJ]20260003-2", 0, "硒鼓、粉盒等信息化耗材 1 批",
         "询价（三次）；预算 64.32 万元；获取采购文件 2026-12-21 至 2026-12-24 黑龙江省政府采购管理平台；响应截止/开启 2026-12-25 09:00；无特定资格、不接受联合体；联系人 姜女士/李志超 0451-87003479；代理 中精信。同项目二次公告已于 2026-12-18 13:30 截止（库内 WEB-20261218-007 已过期），本条为三次新轮次；不重复计数。准入/效期待核，不记可投。"),
    item(9, "万源市人民医院硒鼓、墨盒等办公耗材采购项目（二次）", "万源市人民医院", "四川", "达州·万源", "2026-12-21 16:20", "2026-12-25 11:00", "响应文件提交截止/开启", 596760, "办公纸品/耗材", "中国政府采购网四川分网（竞争性谈判）", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27917716.htm", "N5117812026000273", 0, "硒鼓、墨盒等办公耗材 1 批",
         "竞争性谈判（二次）；预算 59.676 万元；获取采购文件 2026-12-21 至 2026-12-24 四川省政府采购一体化平台；响应截止 2026-12-25 11:00；无特定资格、不接受联合体；联系人 万源市人民政府采购中心 0818-8508896。准入/授权待核，不记可投。"),
    item(10, "重庆市大渡口区总医院（重庆市大渡口区人民医院）复印纸采购项目（DDK26A00133）框架协议二次竞价", "重庆市大渡口区总医院（重庆市大渡口区人民医院）", "重庆", "重庆·大渡口", "2026-12-21 10:30", "2026-12-25 11:00", "报价截止（框架协议二次竞价）", 984, "办公纸品/耗材", "重庆市政府采购框架协议电子采购平台", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27914980.htm", "DDK26A00133（竞价号 4154650757693441）", 1, "A5 70g 彩色复印纸 500 张/包 82 包",
         "框架协议二次竞价；单轮竞价；包总限价 984 元（A5 70g 彩色复印纸 500 张/包 82 包，单价限价 12 元；公告概览“预算金额”栏显示 0，正文采购需求明确包总限价 984 元，按正文记并留证）；报价时间 2026-12-25 09:00–11:00；须重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限；2026-12-29 前交付至总务科库房；联系人 胡松 68680732。代理销售权限/CA 待核，不记可投。"),
    item(11, "伊通满族自治县职业教育中心微机室电脑更新项目", "伊通满族自治县职业教育中心", "吉林", "四平·伊通", "2026-12-21 10:21", "2027-01-13 09:45", "响应文件提交截止/开标", 870000, "3C数码", "中国政府采购网吉林分网（询价）", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27914912.htm", "采购计划-[2026]-00212号", 0, "微机室电脑更新（云桌面等）",
         "询价；预算/最高限价 87 万元；获取采购文件 2026-12-21 至 2026-12-24 政采云平台；响应截止/开标 2027-01-13 09:45；部分面向中小企业（预留 11.8 万元、13.56%）；无特定资格；不接受联合体；联系人 张云 13180838887。采购准入/授权待核，不记可投。"),
    item(12, "九江市濂溪区人民法院计算机采购项目", "九江市濂溪区人民法院", "江西", "九江", "2026-12-21 15:17", "2026-12-29 09:30", "响应文件提交截止/开启", 525000, "3C数码", "中国政府采购网江西分网（询价）", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27916735.htm", "JJSZFCGZX(2026)XJ-E020", 0, "便携式计算机 75 台",
         "询价；预算 52.5 万元；获取采购文件 2026-12-23 至 2026-12-28 江西公共资源交易平台（注意起始 12-23）；响应截止/开启 2026-12-29 09:30；需江西公共资源交易 CA、不接受联合体；联系人 王先生 0792-8983481。准入/CA 待核，不记可投。"),
    item(13, "资兴市职业技术学校实训电脑、学生机房电脑采购项目", "资兴市职业技术学校", "湖南", "郴州·资兴", "2026-12-21 17:21", "2027-01-04 09:00", "响应文件提交截止/开启", 1017590, "3C数码", "中国政府采购网湖南分网（竞争性谈判）", "http://www.ccgp.gov.cn/cggg/dfgg/jzxtpgg/202612/t20261221_27919097.htm", "CGXM2026431081000200（计划号 (2026)431081000239-1）", 0, "云桌面平台 2 套、终端 188 台、显示器键鼠 188 套、授权 188 套、机柜 1 台等",
         "竞争性谈判；预算/最高限价 101.759 万元；获取采购文件 2026-12-21 至 2026-12-28 郴州拓信项目管理有限公司线下；响应截止/开启 2027-01-04 09:00；专门面向中小企业；特定资格无；联系人 肖文辉 15273514611。准入/中小微声明/授权待核，不记可投。"),
    item(14, "伊美区第二中学购置教育教学电脑", "伊美区第二中学", "黑龙江", "伊春", "2026-12-21 21:59", "2026-12-25 08:30", "响应文件提交截止/开启", 824000, "3C数码", "中国政府采购网黑龙江分网（询价）", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27920430.htm", "[230717]YMZC[XJ]20260012", 0, "便携式计算机/教育教学电脑 144 台",
         "询价；预算 82.4 万元；获取采购文件 2026-12-21 至 2026-12-24 黑龙江省政府采购网；响应截止/开启 2026-12-25 08:30；专门面向中小企业（需声明函）、不接受联合体；联系人 高晗 04583603288。准入/中小微声明/授权待核，不记可投。"),
    item(15, "云南省信访局信访触控一体机", "云南省信访局", "云南", "昆明", "2026-12-21 15:16", "2026-12-28 15:00", "响应文件提交截止/开标", 48000, "办公设备", "中国政府采购网云南分网（询价）", "http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261221_27916711.htm", "YNZC2026-X1-07923-YNSZ-0484", 0, "触控一体机 1 台",
         "询价；预算 4.8 万元；获取采购文件 2026-12-21 至 2026-12-24 政采云；响应截止/开标 2026-12-28 15:00；需云南政采云兼容 CA；联系人 李思璇 0871-68315606。准入/CA 待核，不记可投。"),
    item(16, "陕西省行政事业单位2026-2027年度办公家具框架协议采购", "西安市市级单位政府采购中心（征集人）", "陕西", "西安", "2026-12-21 19:09", "2027-01-18 09:30", "响应文件提交截止/开启", 0, "办公家具/框架协议", "中国政府采购网陕西分网（封闭式框架协议）", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261221_27920121.htm", "K6101012026000014", 0, "办公家具 9 个采购包（办公桌/椅/沙发/茶几/钢制及木制书柜/更衣柜/茶水柜等，最高限制单价见公告）",
         "封闭式框架协议；框架无总预算，执行最高限制单价；获取征集文件 2026-12-22 至 2027-01-17 陕西省政府采购网框架协议电子化采购系统；响应截止/开启 2027-01-18 09:30；不专门面向中小企业；供应商须为入围产品生产厂家或生产厂家唯一授权供应商；联系人 韩老师/张老师 029-61329585、61329253。生产厂家/唯一授权待核，不记可投。"),
    item(17, "外交部机关及驻外机构服务中心打印设备及配件（询价）采购项目（DZXJ261209410119120）", "外交部机关及驻外机构服务中心（外交部机关及驻外机构服务局）", "北京", "北京", "2026-12-21 18:05", "2026-12-24 17:00", "报价响应截止", 70728, "办公设备/耗材", "中国政府采购网中央公告（询价）", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261221_27919757.htm", "DZXJ261209410119120", 0, "打印设备及配件（粉盒、硒鼓等）",
         "询价；预算 70,728 元；获取文件即日起至响应截止，中央政府采购网在线下载；提交报价响应截止 2026-12-24 17:00；政府采购法第二十二条、不专门面向中小企业、小微货物价格扣除 10%、不接受联合体、需中央政府采购网注册账号+CA 加密响应；联系人 王亚丽 65630107；代理 中央国家机关政府采购中心。与 DZXJ261126110219120 同标题但项目编号与预算不同，分列两条；准入/CA/在售待核，不记可投。"),
    item(18, "外交部机关及驻外机构服务中心打印设备及配件（询价）采购项目（DZXJ261126110219120）", "外交部机关及驻外机构服务中心（外交部机关及驻外机构服务局）", "北京", "北京", "2026-12-21 18:05", "2026-12-24 17:00", "报价响应截止", 22160, "办公设备/耗材", "中国政府采购网中央公告（询价）", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261221_27919755.htm", "DZXJ261126110219120", 0, "打印设备及配件",
         "询价；预算 22,160 元；获取文件即日起至响应截止，中央政府采购网在线下载；提交报价响应截止 2026-12-24 17:00；政府采购法第二十二条、不专门面向中小企业、不接受联合体、需中央政府采购网注册账号+CA；联系人 王亚丽 65630107；代理 中央国家机关政府采购中心。与 DZXJ261209410119120 同标题但项目编号与预算不同，分列两条；准入/CA/在售待核，不记可投。"),
    item(19, "中国医学科学院肿瘤医院IT耗材(硒鼓)采购项目", "中国医学科学院肿瘤医院", "北京", "北京", "2026-12-18 16:53", "2027-01-08 09:30", "投标截止/开标", 2350000, "办公纸品/耗材", "中国政府采购网中央公告（公开招标）", "http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261218_27908801.htm", "CIGN26191", 0, "IT 耗材（硒鼓）1 批，合同三年、一年一签（采购包预算 235 万元/年）",
         "公开招标；预算 235 万元/年（合同三年，一年一签，可续签两次）；获取招标文件 2026-12-18 至 2026-12-25（现场/线上购买，售价 500 元）；投标截止/开标 2027-01-08 09:30；专门面向中小企业（服务由中小企业承接）、不接受联合体、不接受进口产品；联系人 蔡欣悦/白雪/张晶/洪京 010-62695990-803。准入/中小微声明/授权待核，不记可投。"),
    item(20, "中国人民银行福建省分行(国家外汇管理局福建省分局)多功能一体机及配件（询价）采购项目", "中国人民银行福建省分行（国家外汇管理局福建省分局）", "福建", "福州", "2026-12-17 11:15", "2026-12-22 17:00", "报价响应截止", 860000, "办公设备", "中国政府采购网中央公告（询价）", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261217_27896370.htm", "DZXJ261022610228020", 0, "多功能一体机及配件",
         "询价；预算 86 万元；即日起至响应截止 中央政府采购网在线获取；提交报价响应截止 2026-12-22 17:00；不专门面向中小企业，小微货物价格优惠 15%；项目联系人 吴女士 0591-88010950（吴东艳 0591-88010950）；采购人 中国人民银行福建省分行（国家外汇管理局福建省分局）。12-17 发布、前日未入台账，本轮补入；准入/CA/在售待核，不记可投。"),
    item(21, "吉林大学打印设备及配件（询价）采购项目", "吉林大学", "吉林", "长春", "2026-12-17 11:15", "2026-12-22 17:00", "报价响应截止", 17000, "办公设备/耗材", "中国政府采购网中央公告（询价）", "http://www.ccgp.gov.cn/cggg/zygg/xjgg/202612/t20261217_27896346.htm", "DZXJ261208310209620", 0, "打印设备及配件",
         "询价；预算 1.7 万元；即日起至响应截止 中央政府采购网在线获取；提交报价响应截止 2026-12-22 17:00；不专门面向中小企业，小微货物价格优惠 10%；项目联系人 胡敬书 0431-85167776（林劭维 0431-85167310）；采购人 吉林大学。12-17 发布、前日未入台账，本轮补入；准入/CA/在售待核，不记可投。"),
]

# 标讯详细核验（台账层）追加字段
EXTRA = {
1: dict(
    acquisition="2026-12-21 至 2026-12-24（正文）；公告概览表写 2026-12-21 至 2026-12-28，冲突待核",
    qualification="专门面向中小企业（需提供声明函）；无特定资格要求；不接受联合体",
    contact="潘怀胜/张丙凯/赵永武 0531-86986060；代理 山东颐隆招标有限公司",
    packages="试卷纸 1 宗；预算 53 万元",
    remark="询价；预算 53 万元；正文获取招标文件 2026-12-21 至 2026-12-24，公告概览表写至 2026-12-28（冲突，已按正文记录并留证待核）；响应文件提交截止/开启 2026-12-28 09:00；专门面向中小企业（需声明函），无特定资格，不接受联合体；联系人 潘怀胜/张丙凯/赵永武 0531-86986060；代理 山东颐隆招标有限公司。采购准入/中小微声明待核，不记可投。"),
2: dict(
    acquisition="2026-12-21 至 2026-12-28，政采云平台",
    qualification="非专门面向中小微；无特定资格；不接受联合体；需政采云 CA",
    contact="张倩倩等 0871-63338509；代理 云南元大",
    packages="办公用品 1 批；预算 17 万元",
    remark="公开招标；预算 17 万元；获取招标文件 2026-12-21 至 2026-12-28 政采云；投标截止/开标 2027-01-14 09:30；非专门面向中小微、无特定资格、不接受联合体、需政采云 CA；联系人 张倩倩等 0871-63338509；代理 云南元大。准入/CA 待核，不记可投。"),
3: dict(
    acquisition="2026-12-22 至 2026-12-29，政采云平台",
    qualification="非专门面向中小微；无特定资格；不接受联合体",
    contact="周金辉等 0871-68308282、68308050-638",
    packages="打印机设备、耗材全包及终端运维外包（含复印机租赁、自助报告机运维）；预算 200 万元",
    remark="公开招标；预算 200 万元；获取招标文件 2026-12-22 至 2026-12-29 政采云；投标截止/开标 2027-01-12 09:00；非专门面向中小微、无特定资格、不接受联合体；联系人 周金辉等 0871-68308282、68308050-638；服务期 2027-02-01 至 2028-01-31。运维服务能力/准入待核，不记可投。"),
4: dict(
    acquisition="2026-12-22 至 2026-12-28，河北省公共资源交易平台（沧州）注册+CA",
    qualification="专门面向小微企业；无特定资格；需信用记录；不接受联合体；双盲评审、折扣系数报价",
    contact="庞皓乾 0317-2075029；代理 沧州市公共资源交易中心 0317-2178231",
    packages="复印纸；预算/最高限价 110 万元",
    remark="公开招标；预算/最高限价 110 万元；获取招标文件 2026-12-22 至 2026-12-28 河北省公共资源交易平台（沧州）注册+CA；投标截止/开标 2027-01-13 09:00；专门面向小微企业，无特定资格，需信用记录，不接受联合体，双盲评审、折扣系数报价；联系人 庞皓乾 0317-2075029；代理 沧州市公共资源交易中心。小微声明/CA 待核，不记可投。"),
5: dict(
    acquisition="2026-12-21 至 2026-12-28，福建政府采购网",
    qualification="资格承诺制；无特定资格；不接受联合体",
    contact="李秋英 0591-87922110/17759251668/13609558269；代理 福建精品建设",
    packages="包1 打印类耗材 125 万元；包2 办公日杂用品 120 万元；服务期 1 年",
    remark="公开招标；总预算 245 万元（包1 打印类耗材 125 万、包2 办公日杂用品 120 万）；获取招标文件 2026-12-21 至 2026-12-28 福建政府采购网；投标截止 2027-01-13 09:00；资格承诺制、无特定资格、不接受联合体；联系人 李秋英 0591-87922110/17759251668/13609558269；代理 福建精品建设。准入/供货授权待核，不记可投。"),
6: dict(
    acquisition="2026-12-21 至 2026-12-24，福建政府采购网",
    qualification="资格承诺制；无特定资格；不接受联合体",
    contact="采购中心方圆 15159697660",
    packages="触控一体机 61 台、办公电脑、笔记本、台式机、打印机、扫描仪等；预算 169.726 万元",
    remark="竞争性谈判；预算 169.726 万元（触控一体机 61 台 76.25 万、办公电脑 78 台 31.2 万、笔记本 7 台 4.48 万、台式机 55 台 22 万、A4 黑白打印机 6 台 0.84 万、A3 彩色 1 台 0.43 万、A4 彩色 3 台 0.72 万、A3 彩色 2 台 2.7 万、扫描仪 3 台 14.04 万等）；获取采购文件 2026-12-21 至 2026-12-24 福建政采网；响应截止 2026-12-25 10:00；资格承诺制、无特定资格、不接受联合体；联系人 采购中心方圆 15159697660。准入/品牌授权待核，不记可投。"),
7: dict(
    acquisition="2026-12-21 至 2026-12-24，福建政府采购网",
    qualification="资格承诺制；无特定资格；不接受联合体",
    contact="黄先生/陈女士 0591-88390067、88390029、87807087",
    packages="A3 全彩色生产型多功能一体机 1 台；预算 30 万元",
    remark="竞争性谈判；预算 30 万元；获取采购文件 2026-12-21 至 2026-12-24 福建政采网；响应截止 2026-12-25 09:30；资格承诺制、无特定资格、不接受联合体；合同签订后 7 日到货；联系人 黄先生/陈女士 0591-88390067、88390029、87807087。设备授权/准入待核，不记可投。"),
8: dict(
    acquisition="2026-12-21 至 2026-12-24，黑龙江省政府采购管理平台",
    qualification="政府采购法第二十二条；无特定资格；不接受联合体",
    contact="姜女士/李志超 0451-87003479；代理 中精信",
    packages="硒鼓、粉盒等信息化耗材 1 批；预算 64.32 万元",
    remark="询价（三次）；预算 64.32 万元；获取采购文件 2026-12-21 至 2026-12-24 黑龙江省政府采购管理平台；响应截止/开启 2026-12-25 09:00；无特定资格、不接受联合体；联系人 姜女士/李志超 0451-87003479；代理 中精信。同项目二次公告已于 2026-12-18 13:30 截止（库内 WEB-20261218-007 已过期），本条为三次新轮次；不重复计数。准入/效期待核，不记可投。"),
9: dict(
    acquisition="2026-12-21 至 2026-12-24，四川省政府采购一体化平台",
    qualification="无特定资格；不接受联合体",
    contact="万源市人民政府采购中心 0818-8508896",
    packages="硒鼓、墨盒等办公耗材 1 批；预算 59.676 万元",
    remark="竞争性谈判（二次）；预算 59.676 万元；获取采购文件 2026-12-21 至 2026-12-24 四川省政府采购一体化平台；响应截止 2026-12-25 11:00；无特定资格、不接受联合体；联系人 万源市人民政府采购中心 0818-8508896。准入/授权待核，不记可投。"),
10: dict(
    acquisition="公告下载/报价资格以平台为准；报价时间 2026-12-25 09:00–11:00",
    qualification="须重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限",
    contact="胡松 68680732",
    packages="A5 70g 彩色复印纸 500 张/包 82 包；包总限价 984 元（单价限价 12 元）",
    remark="框架协议二次竞价；单轮竞价；包总限价 984 元（A5 70g 彩色复印纸 500 张/包 82 包，单价限价 12 元；公告概览“预算金额”栏显示 0，正文采购需求明确包总限价 984 元，按正文记并留证）；报价时间 2026-12-25 09:00–11:00；须重庆市政府采购网有效注册代理商且具备对应采购包入围产品代理销售权限；2026-12-29 前交付至总务科库房；联系人 胡松 68680732。代理销售权限/CA 待核，不记可投。"),
11: dict(
    acquisition="2026-12-21 至 2026-12-24，政采云平台",
    qualification="部分面向中小企业（预留 11.8 万元、13.56%）；无特定资格；不接受联合体",
    contact="张云 13180838887",
    packages="微机室电脑更新（云桌面等）；预算/最高限价 87 万元",
    remark="询价；预算/最高限价 87 万元；获取采购文件 2026-12-21 至 2026-12-24 政采云平台；响应截止/开标 2027-01-13 09:45；部分面向中小企业（预留 11.8 万元、13.56%）；无特定资格；不接受联合体；联系人 张云 13180838887。采购准入/授权待核，不记可投。"),
12: dict(
    acquisition="2026-12-23 至 2026-12-28，江西公共资源交易平台（注意起始 12-23）",
    qualification="需江西公共资源交易 CA；不接受联合体",
    contact="王先生 0792-8983481",
    packages="便携式计算机 75 台；预算 52.5 万元",
    remark="询价；预算 52.5 万元；获取采购文件 2026-12-23 至 2026-12-28 江西公共资源交易平台（注意起始 12-23）；响应截止/开启 2026-12-29 09:30；需江西公共资源交易 CA、不接受联合体；联系人 王先生 0792-8983481。准入/CA 待核，不记可投。"),
13: dict(
    acquisition="2026-12-21 至 2026-12-28，郴州拓信项目管理有限公司线下获取",
    qualification="专门面向中小企业；特定资格无",
    contact="肖文辉 15273514611",
    packages="云桌面平台 2 套、终端 188 台、显示器键鼠 188 套、授权 188 套、机柜 1 台等；预算/最高限价 101.759 万元",
    remark="竞争性谈判；预算/最高限价 101.759 万元；获取采购文件 2026-12-21 至 2026-12-28 郴州拓信项目管理有限公司线下；响应截止/开启 2027-01-04 09:00；专门面向中小企业；特定资格无；联系人 肖文辉 15273514611。准入/中小微声明/授权待核，不记可投。"),
14: dict(
    acquisition="2026-12-21 至 2026-12-24，黑龙江省政府采购网",
    qualification="专门面向中小企业（需声明函）；不接受联合体",
    contact="高晗 04583603288",
    packages="便携式计算机/教育教学电脑 144 台；预算 82.4 万元",
    remark="询价；预算 82.4 万元；获取采购文件 2026-12-21 至 2026-12-24 黑龙江省政府采购网；响应截止/开启 2026-12-25 08:30；专门面向中小企业（需声明函）、不接受联合体；联系人 高晗 04583603288。准入/中小微声明/授权待核，不记可投。"),
15: dict(
    acquisition="2026-12-21 至 2026-12-24，政采云平台",
    qualification="需云南政采云兼容 CA",
    contact="李思璇 0871-68315606",
    packages="触控一体机 1 台；预算 4.8 万元",
    remark="询价；预算 4.8 万元；获取采购文件 2026-12-21 至 2026-12-24 政采云；响应截止/开标 2026-12-28 15:00；需云南政采云兼容 CA；联系人 李思璇 0871-68315606。准入/CA 待核，不记可投。"),
16: dict(
    acquisition="2026-12-22 至 2027-01-17，陕西省政府采购网框架协议电子化采购系统",
    qualification="政府采购法第二十二条；框架协议供应商须为入围产品生产厂家或生产厂家唯一授权供应商；不专门面向中小企业",
    contact="韩老师/张老师 029-61329585、61329253",
    packages="办公家具 9 个采购包（办公桌/椅/沙发/茶几/钢制及木制书柜/更衣柜/茶水柜等，最高限制单价见公告）；框架无总预算",
    remark="封闭式框架协议；框架无总预算，执行最高限制单价；获取征集文件 2026-12-22 至 2027-01-17 陕西省政府采购网框架协议电子化采购系统；响应截止/开启 2027-01-18 09:30；不专门面向中小企业；供应商须为入围产品生产厂家或生产厂家唯一授权供应商；联系人 韩老师/张老师 029-61329585、61329253。生产厂家/唯一授权待核，不记可投。"),
17: dict(
    acquisition="即日起至响应截止，中央政府采购网在线下载",
    qualification="政府采购法第二十二条；不专门面向中小企业；小微货物价格扣除 10%；不接受联合体；需中央政府采购网注册账号+CA 加密响应",
    contact="王亚丽 65630107；代理 中央国家机关政府采购中心",
    packages="打印设备及配件（粉盒、硒鼓等）；预算 70,728 元",
    remark="询价；预算 70,728 元；获取文件即日起至响应截止，中央政府采购网在线下载；提交报价响应截止 2026-12-24 17:00；政府采购法第二十二条、不专门面向中小企业、小微货物价格扣除 10%、不接受联合体、需中央政府采购网注册账号+CA 加密响应；联系人 王亚丽 65630107；代理 中央国家机关政府采购中心。与 DZXJ261126110219120 同标题但项目编号与预算不同，分列两条；准入/CA/在售待核，不记可投。"),
18: dict(
    acquisition="即日起至响应截止，中央政府采购网在线下载",
    qualification="政府采购法第二十二条；不专门面向中小企业；不接受联合体；需中央政府采购网注册账号+CA",
    contact="王亚丽 65630107；代理 中央国家机关政府采购中心",
    packages="打印设备及配件；预算 22,160 元",
    remark="询价；预算 22,160 元；获取文件即日起至响应截止，中央政府采购网在线下载；提交报价响应截止 2026-12-24 17:00；政府采购法第二十二条、不专门面向中小企业、不接受联合体、需中央政府采购网注册账号+CA；联系人 王亚丽 65630107；代理 中央国家机关政府采购中心。与 DZXJ261209410119120 同标题但项目编号与预算不同，分列两条；准入/CA/在售待核，不记可投。"),
19: dict(
    acquisition="2026-12-18 至 2026-12-25（现场/线上购买，售价 500 元）",
    qualification="专门面向中小企业（服务由中小企业承接）；不接受联合体；不接受进口产品",
    contact="蔡欣悦/白雪/张晶/洪京 010-62695990-803",
    packages="IT 耗材（硒鼓）1 批；采购包预算 235 万元/年，合同三年、一年一签（可续签两次）",
    remark="公开招标；预算 235 万元/年（合同三年，一年一签，可续签两次）；获取招标文件 2026-12-18 至 2026-12-25（现场/线上购买，售价 500 元）；投标截止/开标 2027-01-08 09:30；专门面向中小企业（服务由中小企业承接）、不接受联合体、不接受进口产品；联系人 蔡欣悦/白雪/张晶/洪京 010-62695990-803。准入/中小微声明/授权待核，不记可投。"),
20: dict(
    acquisition="即日起至响应截止，中央政府采购网在线获取",
    qualification="不专门面向中小企业；小微货物价格优惠 15%；其余详见询价通知书",
    contact="吴女士 0591-88010950（吴东艳 0591-88010950）",
    packages="多功能一体机及配件；预算 86 万元",
    remark="询价；预算 86 万元；即日起至响应截止 中央政府采购网在线获取；提交报价响应截止 2026-12-22 17:00；不专门面向中小企业，小微货物价格优惠 15%；项目联系人 吴女士 0591-88010950（吴东艳 0591-88010950）；采购人 中国人民银行福建省分行（国家外汇管理局福建省分局）。12-17 发布、前日未入台账，本轮补入；准入/CA/在售待核，不记可投。"),
21: dict(
    acquisition="即日起至响应截止，中央政府采购网在线获取",
    qualification="不专门面向中小企业；小微货物价格优惠 10%；其余详见询价通知书",
    contact="胡敬书 0431-85167776（林劭维 0431-85167310）",
    packages="打印设备及配件；预算 17,000 元",
    remark="询价；预算 1.7 万元；即日起至响应截止 中央政府采购网在线获取；提交报价响应截止 2026-12-22 17:00；不专门面向中小企业，小微货物价格优惠 10%；项目联系人 胡敬书 0431-85167776（林劭维 0431-85167310）；采购人 吉林大学。12-17 发布、前日未入台账，本轮补入；准入/CA/在售待核，不记可投。"),
}

def build_ledger_item(it):
    seq = int(it["inq_id"].split("-")[-1])
    ex = EXTRA[seq]
    return {
        "key": it["inq_id"],
        "project_name": it["name"],
        "buyer": it["buyer"],
        "province": it["province"],
        "city": it["city"],
        "platform": it["source_platform"],
        "project_no": it["project_no"],
        "published_at": it["pub"],
        "file_acquisition_window": ex["acquisition"],
        "bid_deadline": it["deadline"],
        "packages": ex["packages"],
        "budget_cny": (f"{it['budget']:,.2f} 元" if it["budget"] > 0 else "0 元（框架无总预算，按最高限制单价执行）"),
        "qualification": ex["qualification"],
        "contact": ex["contact"],
        "gates_unverified": ["采购准入/授权/在售资格待核，不记可投", "公告未列资质记待核，不记符合"],
        "classification": "有效公告·准入待核（不记可投）",
        "url": it["source_url"],
        "source_level": "L1官方平台原文（已web_fetch核验）",
        "remark": ex["remark"],
    }


def main():
    old_collect = json.load(open(os.path.join(DATA, "inquiry_collect_20261221.json"), encoding="utf-8"))
    old_ledger = json.load(open(os.path.join(DATA, "public_bid_ledger_20261221.json"), encoding="utf-8"))
    old_match = json.load(open(os.path.join(DATA, "cust_inq_match_20261221.json"), encoding="utf-8"))

    # 1) 滚动过期：旧 web_collected 中 deadline <= CUTOFF 的移入 web_expired
    kept, newly_expired = [], []
    for x in old_collect["web_collected"]:
        if x.get("deadline", "") <= CUTOFF:
            y = dict(x)
            y["expired"] = True
            y["expired_at"] = CUTOFF
            y["expired_note"] = "2026-12-22 08:41 滚动扫描到期，移入过期单列，不再计在期"
            newly_expired.append(y)
        else:
            kept.append(dict(x))

    # 已知旧重复项保持原样，不把新项目误并
    for x in NEW:
        kept.append(x)

    web_expired = list(old_collect["web_expired"]) + newly_expired
    web_leads = list(old_collect["web_leads"])

    existing_filtered = old_collect["existing_filtered"]
    existing_valid = old_collect["existing_valid"]
    existing_expired = old_collect["existing_expired"]

    # 去重校验
    keys = [(x["buyer"], x["name"], x["source_url"]) for x in kept]
    assert len(keys) == len(set(keys)), "URL+采购单位+项目名存在重复"
    names = Counter((x["buyer"], x["name"]) for x in kept)
    dup_names = {k: v for k, v in names.items() if v > 1}
    if dup_names:
        raise SystemExit("发现同单位同项目名多条: " + str(dup_names))

    public_count = len(existing_valid) + len(kept)
    collect = {
        "meta": {
            "generated_at": CUTOFF,
            "source": "01杨炒面全国盘扫描（CCGP 地方分网+中央公告+军队自采平台+中央电子卖场）",
            "date": "2026-12-22",
            "cutoff": CUTOFF,
            "note": "只读公开公告；仅记录原文与公开联系人，不对外联系、不报价、不承诺供货/价格/交期；公告未列资质记待核，不记符合。",
        },
        "caliber": {
            "total": len(existing_filtered),
            "existing_valid": len(existing_valid),
            "existing_expired": len(existing_expired),
            "web_valid": len(kept),
            "web_expired": len(web_expired),
            "web_new_today": len(NEW),
            "new_verified_ids": [x["inq_id"] for x in NEW],
            "new_expired_today": len(newly_expired),
            "new_expired_ids": [x["inq_id"] for x in newly_expired],
            "rolling_expired_today": len(newly_expired),
            "rolling_expired_ids": [x["inq_id"] for x in newly_expired],
            "leads": len(web_leads),
            "public_inquiry_count": public_count,
            "investable": 0,
            "note": f"existing_* 为相关性过滤集 {len(existing_filtered)} 条按 2026-12-22 重算；web_valid 为近 7 日及滚动在期核验条目 {len(kept)} 条（含前日结转未到期 {len(old_collect['web_collected'])-len(newly_expired)} 条 + 本轮新增 {len(NEW)} 条）；滚动到期 {len(newly_expired)} 条；线索层 {len(web_leads)} 条不计入商机数；可投 0。",
        },
        "existing_filtered": existing_filtered,
        "existing_valid": existing_valid,
        "existing_expired": existing_expired,
        "web_collected": kept,
        "web_expired": web_expired,
        "web_leads": web_leads,
    }
    json.dump(collect, open(os.path.join(DATA, f"inquiry_collect_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # staging: 新台账汇总（供 05 回填只读）
    staging = {
        "date": DATE, "cutoff": CUTOFF, "new_verified": [dict(x) for x in NEW],
        "rolling_expired": newly_expired,
        "all_web_valid": kept,
        "all_web_expired": web_expired,
        "counts": {"new_verified": len(NEW), "rolling_expired": len(newly_expired),
                   "web_valid_total": len(kept), "web_expired_total": len(web_expired),
                   "public_inquiry_count": public_count, "investable": 0},
    }
    json.dump(staging, open(os.path.join(WORK, "staging_tenders.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # 2) 公共标讯台账
    old_expired_rows = old_ledger["window_closed_or_expired"]
    newly_expired_rows = []
    for x in newly_expired:
        newly_expired_rows.append({
            "key": x["inq_id"], "project_name": x["name"], "project_no": x.get("project_no", ""),
            "buyer": x["buyer"], "platform": x["source_platform"],
            "published_at": x["pub"], "bid_deadline": x["deadline"],
            "verdict": f"2026-12-22 08:41 滚动到期（截止 {x['deadline']} 已过），移入过期单列，不再计在期",
            "url": x["source_url"],
        })
    # 将旧在期滚动到期的三条从 old window 中避免重复：旧台账不包含在期项，只包含历史过期的 16 条；直接追加
    window_expired = old_expired_rows + newly_expired_rows

    ledger = {
        "ledger": f"public_bid_ledger_{DATE}",
        "date": "2026-12-22",
        "weekday": "Tuesday",
        "owner_role": "01杨炒面（商机获客队员）",
        "scope": "全国盘（不限东北/单省），覆盖军政企、电商电子卖场、物资、框架协议；近 7 日公开采购公告、询比、框架协议/集采通知",
        "authorization": "仅公开公告与内部台账；不主动外联客户、不报价、不承诺供货/价格/交期；公告未列资质记待核不记符合",
        "dedup_keys": "URL + 采购单位 + 项目名；同单位同项目名但不同项目编号/预算的按不同项目分列并留痕；同项目续轮只计新轮次、旧轮次保留过期",
        "data_cutoff": f"{CUTOFF} (Asia/Shanghai)",
        "search_rounds": [
            "第1轮 中国政府采购网地方分网 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）：各抓 16 页，唯一 1,600 条，关键词命中 156 条；日期范围含 12-14 至 12-22，按近 7 日及前日未覆盖筛选",
            "第2轮 中国政府采购网中央公告 5 栏目（gkzb/xjgg/jzxtpgg/jzxcs/dylygg）：各抓 16 页，唯一 1,600 条，日期≥2026-12-15 共 791 条，关键词命中 100 条",
            "第3轮 候选取样回原文：抓取 21 条（p1–p21）并逐条核对项目编号、预算、获取文件窗口、提交截止、资格要求、公开联系人；其中地方 16 条、中央 5 条",
            "第4轮 军队自采平台：在线竞价公告列表最新可见为 12-20 的 7 条（含办公用纸、篷布），未发现 12-21/12-22 新增公告；12-21 已在期军队自采 4 条继续滚动",
            "第5轮 中央电子卖场：检索反拍/协议比价近 7 日公告，12-21/12-22 未见新增可纳入核心主营的公开需求（外交部打印设备为中央公告询价，另列）",
            "第6轮 滚动校验：前日 48 条联网在期中 3 条在 2026-12-22 08:41 前到期（涿鹿、吉林市分行复印纸、中国地质调查局扫描仪），移入过期；其余 45 条保留在期",
        ],
        "new_verified": [build_ledger_item(x) for x in NEW],
        "window_closed_or_expired": window_expired,
        "carried_open_from_db_not_reverified_this_run": old_ledger["carried_open_from_db_not_reverified_this_run"],
        "leads_not_counted": web_leads,
        "dedup_issues": [
            "12-22 00:00–08:41 滚动到期 3 条：WEB-20261216-001（涿鹿 12-21 09:00）、WEB-20261217-004（吉林市分行复印纸 12-21 20:00）、WEB-20261221-009（中国地质调查局扫描仪 12-22 00:00），已移入过期单列。",
            "p1 济南长清一中试卷纸：公告概览表写获取采购文件至 2026-12-28，正文写 2026-12-21 至 2026-12-24（冲突），台账按正文记录并留证待核。",
            "p10 大渡口总医院复印纸：公告概览“预算金额”栏显示 0，正文采购需求明确包总限价 984 元（A5 彩色 82 包×12 元），按正文 984 元记并留证。",
            "p17/p18 外交部打印设备：两条公告同标题同采购人，但项目编号分别为 DZXJ261209410119120（70,728 元）与 DZXJ261126110219120（22,160 元），非同项目，分列两条，不误去重。",
            "p8 黑龙江高院信息化耗材（三次）：与库内已过期 WEB-20261218-007（二次，12-18 13:30 截止）属同项目续轮，三次为新轮次单列；二次保留过期，不重复计数。",
            "中央公告 12-21 16:40–16:48 约 16 条“计算机网络设备（询价）采购需求公告”（水利部、新华社、人民银行宁夏分行等）及 12-17 同类批次属网络设备、非办公纸品/3C/耗材主营，未纳入有效标讯。",
            "中央公告其他家具、物业、车辆、医疗耗材、软件等按非核心主营未纳入；线索层 10 条不计入商机数。",
        ],
        "blocked": [
            "所有新增公告仅完成原文核对与采购准入待核，未对外联系、未报价、未投标承诺；可投 0。",
            "21 条新增中，专门面向中小企业/小微或需声明函、CA、平台注册、在售/授权/厂家唯一授权等门槛均未核验，不记符合、不记可投。",
            "p19 中国医学科学院肿瘤医院硒鼓为 235 万元/年（合同三年、一年一签），预算为采购包年度预算口径；实际最高限价以招标文件为准。",
            "前日 02 权限、03 APR/P-01 未批、P-03 商品/成本/库存权限、JW 空 sales/同单双金额、JD 扫描非全量等旧阻断本轮无新变化，仍按前日口径保留。",
        ],
        "counts": {
            "new_verified": len(NEW),
            "new_expired": 0,
            "expired_total": len(window_expired),
            "leads_not_counted": len(web_leads),
            "carried_open_existing": len(existing_valid),
            "web_valid_total": len(kept),
            "web_expired_total": len(web_expired),
            "public_inquiry_count": public_count,
            "investable": 0,
        },
    }
    json.dump(ledger, open(os.path.join(DATA, f"public_bid_ledger_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # 3) 客户匹配（保留既有 2 条 + 恢复 1 条 + 新增 1 条）
    matches = json.loads(json.dumps(old_match["matches"], ensure_ascii=False))
    # 清理已过期匹配（deadline <= CUTOFF）
    pruned = []
    for cname, rec in matches.items():
        newitems = []
        for mit in rec.get("items", []):
            dl = mit.get("deadline", "")
            if dl and dl <= CUTOFF:
                pruned.append({"cust": cname, "inq_id": mit.get("inq_id"), "deadline": dl})
            else:
                newitems.append(mit)
        rec["items"] = newitems
        rec["match_state"] = "弱匹配" if newitems else "无匹配证据"
        rec["empty_note"] = "" if newitems else "本轮（2026-12-22）96 户底册中，无属地+品类两类以上证据同时命中的在期标讯；缺对应属地或同品类历史成交证据，暂不形成匹配。"
    # 恢复 哈尔滨合智创达 -> 黑高院三次
    hrb = "哈尔滨合智创达科技发展有限公司"
    it8 = next(x for x in NEW if x["inq_id"] == "WEB-20261222-008")
    matches[hrb]["match_state"] = "弱匹配"
    matches[hrb]["empty_note"] = ""
    matches[hrb]["items"] = [{
        "inq_id": it8["inq_id"], "source": "web", "title": it8["name"], "buyer": it8["buyer"],
        "province": "黑龙江", "city": "哈尔滨", "cat_key": "办公纸品/耗材",
        "budget": 643200.0, "deadline": "2026-12-25 09:00", "deadline_type": "响应文件提交截止/开启", "level": "M2",
        "dims": {
            "geo": "命中：台账属地黑龙江/哈尔滨，与标讯哈尔滨同城（事实：roster 登记属地）",
            "category": "推断：top_l2=办公（行业物资），与硒鼓、粉盒等信息化耗材同属办公保障；无硒鼓粉盒历史成交",
            "history": "弱：台账 3 单/复购 2/0.08 万元，v37 去重单 0，样本薄",
        },
        "reason": "推理链：属地哈尔滨一致 → 客户品类标签为办公，与省高院信息化耗材（硒鼓墨盒）大类相邻；但仅 3 单/0.08 万元、v37 无去重成交，且本项目为三次询价、前次已截止；本轮恢复观察型匹配，不构成可投。",
        "evidence": "待核实",
        "strategy": {
            "entry": "验证型切入点：属地黑龙江/哈尔滨同城（roster 事实）；top_l2=办公，与硒鼓墨盒等信息化耗材大类相邻；但无对应历史成交、样本薄。",
            "next": "核对客户 3 单历史 SKU 与是否具备硒鼓粉盒供货授权；在采购文件获取截止 2026-12-24 前核采购文件资格；未核实前不对外联系、不报价。",
            "basis": "草稿 dims：geo 命中（台账哈尔滨）、category 推断（top_l2=办公，与硒鼓粉盒同类相邻）、history 弱（台账 3 单/0.08 万元，v37 去重 0）。",
            "evidence": "待核实",
        },
        "status": "在期", "expired": False,
        "admission": "门槛待核：资质/授权/供货能力未核，不构成可投或成交判断",
        "investable": False,
    }]
    # 新增 沧州博畅 -> 沧州中心医院复印纸
    cz = "沧州博畅商贸有限公司"
    it4 = next(x for x in NEW if x["inq_id"] == "WEB-20261222-004")
    matches[cz]["match_state"] = "弱匹配"
    matches[cz]["empty_note"] = ""
    matches[cz]["items"] = [{
        "inq_id": it4["inq_id"], "source": "web", "title": it4["name"], "buyer": it4["buyer"],
        "province": "河北", "city": "沧州", "cat_key": "办公纸品/耗材",
        "budget": 1100000.0, "deadline": "2027-01-13 09:00", "deadline_type": "投标截止/开标", "level": "M2",
        "dims": {
            "geo": "命中：台账属地河北/沧州，与标讯沧州同城（事实：roster 登记属地）",
            "category": "推断：top_l2=办公（行业物资），与复印纸同属办公保障；无复印纸/纸品历史成交",
            "history": "极弱：台账 1 单/0.01 万元，v37 去重单 0，样本极薄",
        },
        "reason": "推理链：属地沧州一致 → 客户品类标签为办公，与复印纸大类相邻；但仅 1 单/0.01 万元、v37 无去重成交，且项目专门面向小微企业、需河北平台 CA；仅作 M2 极弱观察，不构成可投。",
        "evidence": "待核实",
        "strategy": {
            "entry": "验证型切入点：属地河北/沧州同城（roster 事实）；top_l2=办公，与复印纸大类标签相邻；但无纸品历史成交、规模仅 1 单。",
            "next": "先核客户是否属于小微企业、是否有河北公共资源交易平台 CA 及复印纸供货记录；核实前不对外联系、不报价。",
            "basis": "草稿 dims：geo 命中（台账沧州）、category 推断（top_l2=办公，与复印纸同类相邻）、history 极弱（1 单/0.01 万元，v37 去重 0）。",
            "evidence": "待核实",
        },
        "status": "在期", "expired": False,
        "admission": "门槛待核：须小微企业（专门面向）、CA/供货授权未核，不构成可投",
        "investable": False,
    }]

    # 逐条判定新 21 条
    matched_ids = {}
    for cname, rec in matches.items():
        for mit in rec.get("items", []):
            if mit.get("inq_id", "").startswith("WEB-20261222-"):
                matched_ids[mit["inq_id"]] = (cname, mit["level"])
    reason_map = {
        "WEB-20261222-001": "底册山东 3 户在烟台/青岛/济南，济南久恒光电虽同城但主营 G采通/链路，无办公纸品历史；品类+历史不足 → 无匹配证据。",
        "WEB-20261222-002": "底册云南 4 户中无昆明属地（3 户城市未知、1 户曲靖），云南阿帕柯蓝 top_l2=办公但属地仅省、无纸品历史 → 无匹配证据。",
        "WEB-20261222-003": "底册云南 4 户中无昆明属地，打印运维服务无对应历史 → 无匹配证据。",
        "WEB-20261222-005": "底册福建仅厦门 1 户（G采通/链路），无福清属地且无打印耗材历史 → 无匹配证据。",
        "WEB-20261222-006": "底册福建仅厦门 1 户（G采通/链路），无漳州属地、3C数码无历史 → 无匹配证据。",
        "WEB-20261222-007": "底册福建仅厦门 1 户，无福州属地、办公设备无历史 → 无匹配证据。",
        "WEB-20261222-009": "底册四川 4 户在宜宾/未知，无达州万源属地；办公耗材历史证据缺 → 无匹配证据。",
        "WEB-20261222-010": "底册无重庆属地客户 → 无匹配证据。",
        "WEB-20261222-011": "底册吉林 5 户中长春RDC为内部RDC、非客户主体，其余在吉林市/通化/未知；无伊通属地、3C数码历史缺 → 无匹配证据。",
        "WEB-20261222-012": "底册无江西属地客户 → 无匹配证据。",
        "WEB-20261222-013": "底册湖南 3 户在长沙/未知，无郴州资兴属地；3C数码历史缺 → 无匹配证据。",
        "WEB-20261222-014": "底册黑龙江 6 户在哈尔滨/绥化/大庆/未知，无伊春属地；3C数码历史缺 → 无匹配证据。",
        "WEB-20261222-015": "底册云南 4 户无昆明属地，触控一体机无历史 → 无匹配证据。",
        "WEB-20261222-016": "底册无陕西属地客户；框架要求生产厂家或唯一授权 → 无匹配证据。",
        "WEB-20261222-017": "北京铭邦 top_l2=办公，但无外交部打印设备及配件历史成交；仅标签相邻不足 → 无匹配证据，不硬配。",
        "WEB-20261222-018": "北京铭邦 top_l2=办公，但无外交部打印设备及配件历史成交；仅标签相邻不足 → 无匹配证据，不硬配。",
        "WEB-20261222-019": "北京铭邦 top_l2=办公，但肿瘤医院硒鼓 235 万/年大额项目无历史成交、专门面向中小企业且要求服务由中小企业承接，证据不足 → 无匹配证据。",
        "WEB-20261222-020": "底册福建仅厦门 1 户，无福州属地；北京客户不属地，办公设备无历史 → 无匹配证据。",
        "WEB-20261222-021": "底册吉林 5 户在长春/吉林市/通化/未知；长春RDC为内部RDC、非客户主体，吉林市聚智等无长春同城与打印设备历史 → 无匹配证据。",
    }
    review_new, unmatched_new = [], []
    for it in NEW:
        cname, lvl = matched_ids.get(it["inq_id"], ("", ""))
        if cname:
            rec = {
                "inq_id": it["inq_id"], "title": it["name"], "buyer": it["buyer"],
                "province": it["province"], "city": it["city"], "cat_key": it["cat_key"],
                "deadline": it["deadline"], "deadline_type": it["deadline_type"],
                "match_state": f"弱匹配（{lvl}）",
            }
            basis = (f"弱匹配{cname}（{lvl}）：属地{it['province']}/{it['city']}命中、top_l2=办公与{it['paper_kind']}相邻；"
                     f"但无对应品类历史成交、样本薄，仅观察型匹配，不构成可投。")
            if it["inq_id"] == "WEB-20261222-008":
                basis = "弱匹配哈尔滨合智创达（M2）：属地哈尔滨命中、top_l2=办公与硒鼓墨盒相邻；前次（二次）已截止，本轮三次恢复观察；样本薄、无历史成交，不构成可投。"
            if it["inq_id"] == "WEB-20261222-004":
                basis = "弱匹配沧州博畅（M2）：属地沧州命中、top_l2=办公与复印纸相邻；仅 1 单/0.01 万元且专门面向小微企业、需河北平台 CA，极弱观察，不构成可投。"
            rec["basis"] = basis
            rec["reason"] = basis
            review_new.append(rec)
        else:
            rec = {
                "inq_id": it["inq_id"], "title": it["name"], "buyer": it["buyer"],
                "province": it["province"], "city": it["city"], "cat_key": it["cat_key"],
                "deadline": it["deadline"], "deadline_type": it["deadline_type"],
                "match_state": "无匹配证据", "reason": reason_map[it["inq_id"]],
            }
            review_new.append(rec)
            unmatched_new.append({"inq_id": it["inq_id"], "reason": reason_map[it["inq_id"]]})

    # 重新统计 matches
    matched_customers = sum(1 for r in matches.values() if r.get("items"))
    matched_items = sum(len(r.get("items", [])) for r in matches.values())

    # 用自检规则确保匹配引用均为在期新台账
    valid_ids = {x["inq_id"] for x in kept}
    for cname, rec in matches.items():
        for mit in rec.get("items", []):
            assert mit["inq_id"] in valid_ids, f"匹配引用了非在期标的: {cname} {mit['inq_id']}"

    match_doc = json.loads(json.dumps(old_match, ensure_ascii=False))
    match_doc["matches"] = matches
    match_doc["caliber"].update({
        "inquiry_total": 807 - 0,  # 05 回填后更新为实测
        "inquiry_total_note": "待 05 回填后以 v37_inquiry 实读更新（本轮开始基线 807 条）。",
        "existing_filtered": len(existing_filtered), "existing_valid": len(existing_valid), "existing_expired": len(existing_expired),
        "web_collected_verified": len(kept), "web_expired": len(web_expired), "web_new_today": len(NEW),
        "web_leads": len(web_leads), "public_inquiry_count": public_count,
        "db_read_at": CUTOFF,
        "note": f"公开标讯={public_count}（既有在期 {len(existing_valid)} + 联网在期 {len(kept)}）；过期单列 {len(web_expired)}；线索 {len(web_leads)} 不计入；本轮新增/恢复 M2 弱匹配 2 条/2 户（哈尔滨合智创达-黑高院三次、沧州博畅-沧州中心医院复印纸），保留北京铭邦 2 条；合计 {matched_items} 条/{matched_customers} 户，不构成可投。",
        "match_pruned_expired": len(pruned), "matched_items": matched_items, "matched_customers": matched_customers,
        "reviewed_20261222": len(review_new),
        "matched_items_20261222": sum(1 for m in matched_ids if m.startswith("WEB-20261222-")),
        "matched_customers_20261222": len({v[0] for v in matched_ids.values()}),
        "review_note_20261222": "20261222 新核验 21 条逐条比对 96 户底册：新增/恢复弱匹配 M2 2 条（哈尔滨合智创达-黑龙江高院三次、沧州博畅-沧州中心医院复印纸）；其余 19 条无匹配证据；保留北京铭邦 2 条 M2；可投 0；未外联。",
    })
    match_doc["funnel"] = {
        "customers_total": 96,
        "matched_m1": sum(1 for r in matches.values() if any(i.get("level") == "M1" for i in r.get("items", []))),
        "weak_m2": matched_customers,
        "no_evidence": 96 - matched_customers,
        "items_m1": sum(1 for r in matches.values() for i in r.get("items", []) if i.get("level") == "M1"),
        "items_m2": sum(1 for r in matches.values() for i in r.get("items", []) if i.get("level") == "M2"),
        "existing_items": sum(1 for r in matches.values() for i in r.get("items", []) if not str(i.get("inq_id", "")).startswith("WEB-")),
        "web_items": sum(1 for r in matches.values() for i in r.get("items", []) if str(i.get("inq_id", "")).startswith("WEB-")),
        "web_unmatched": unmatched_new,
    }
    match_doc["caliber"]["v37_match_note"] = "沿用上轮：v37_match 既有 20 条全为 M0，不进 Top5；本轮仅在 JSON 中更新客户匹配，05 回填是否同步由既定流程执行。"
    match_doc["review_20261222"] = review_new
    match_doc["review_note_20261222"] = match_doc["caliber"]["review_note_20261222"]
    json.dump(match_doc, open(os.path.join(DATA, f"cust_inq_match_{DATE}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    # 只读核对 ops.db 现状
    db = os.path.join(DATA, "ops.db")
    ro_uri = "file:" + db.replace("\\", "/") + "?mode=ro"
    con = sqlite3.connect(ro_uri, uri=True)
    try:
        total_before = con.execute("SELECT COUNT(*) FROM v37_inquiry").fetchone()[0]
        web_before = con.execute("SELECT COUNT(*) FROM v37_inquiry WHERE src='web'").fetchone()[0]
    except Exception as e:
        total_before, web_before = None, None
    con.close()

    print("=== 12-22 构建完成 ===")
    print("new:", len(NEW), [x["inq_id"] for x in NEW])
    print("rolling_expired:", len(newly_expired), [x["inq_id"] for x in newly_expired])
    print("web_collected:", len(kept), "web_expired:", len(web_expired), "leads:", len(web_leads), "existing_valid:", len(existing_valid))
    print("public_inquiry_count:", public_count, "expired_total(ledger):", len(window_expired))
    print("matched_customers:", matched_customers, "matched_items:", matched_items, "new/restored matched:", match_doc["caliber"]["matched_items_20261222"])
    print("ops.db before: v37_inquiry", total_before, "src=web", web_before)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())