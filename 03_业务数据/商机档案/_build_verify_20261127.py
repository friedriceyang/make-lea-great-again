# -*- coding: utf-8 -*-
"""T02 公告真实性与可投性核验表 生成脚本（2026-11-27）"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = r"D:\makeleagreatagain\03_业务数据\商机档案\商机核验表_广东T02_20261127.xlsx"

NAVY = "1F3864"
HDR_FONT = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
HDR_FILL = PatternFill("solid", fgColor=NAVY)
BODY_FONT = Font(name="微软雅黑", size=9)
BOLD = Font(name="微软雅黑", size=9, bold=True)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)

GREEN = PatternFill("solid", fgColor="C6EFCE")
YELLOW = PatternFill("solid", fgColor="FFEB9C")
RED = PatternFill("solid", fgColor="FFC7CE")
GREY = PatternFill("solid", fgColor="E7E6E6")
BLUE = PatternFill("solid", fgColor="DDEBF7")


def style_sheet(ws, widths, header_row=1):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[header_row]:
        c.font = HDR_FONT
        c.fill = HDR_FILL
        c.alignment = CENTER
        c.border = BORDER
    ws.row_dimensions[header_row].height = 34
    for row in ws.iter_rows(min_row=header_row + 1, max_row=ws.max_row):
        for c in row:
            if c.font is None or c.font.name != "微软雅黑":
                c.font = BODY_FONT
            c.alignment = WRAP
            c.border = BORDER
    ws.freeze_panes = ws.cell(row=header_row + 1, column=1)
    ws.auto_filter.ref = ws.dimensions


wb = openpyxl.Workbook()

# ============ Sheet1 核验总表 ============
ws = wb.active
ws.title = "1_核验总表"
head = ["序号", "项目名称", "采购单位", "项目编号", "官方来源／发布平台", "公告时间",
        "投标截止", "文件获取截止", "预算（总／标包）", "资格门槛（官方公告口径）",
        "核验状态", "参与状态", "证据链接①", "证据链接②", "核验说明／未核实项"]
ws.append(head)

rows = [
    [1,
     "广州市公安局交管支队2026-2027年桌面办公设备耗材采购项目",
     "广州市公安局（代理：广州市政府采购中心）",
     "CZ2026-1400",
     "中国政府采购网广东分网（ccgp）；广东省政府采购网获取文件",
     "首次 2026-11-13 11:12；更正一 11-20 19:00；更正二 11-27 10:57",
     "2026-12-15 09:00（原 12-07，二次更正延期）",
     "2026-12-04（原 11-27，二次更正延期）",
     "未披露：首次公告与两次更正均无金额，需查招标文件／采购需求",
     "政府采购法第22条；技术评分要求 CMA 检测报告（清单序号41、52-56、58-61、64-65；依据 GB/T 34988-2017 或 GB/T 29301-2024；判定须“合格”、印量达标；列明三类无效报告情形）；报价含税、含配送",
     "已核实，资格待确认",
     "可参与（须先确认 CMA 报告）",
     "http://www.ccgp.gov.cn/cggg/dfgg/gzgg/202611/t20261127_27767708.htm",
     "http://search.ccgp.gov.cn/bxsearch?searchtype=1&page_index=1&bidSort=0&buyerName=&projectId=CZ2026-1400&pinMu=0&bidType=0&dbselect=bidx&kw=&start_time=2026%3A11%3A01&end_time=2026%3A11%3A28&timeType=6&displayZone=&zoneId=&pppStatus=0&agentName=",
     "真实、编号准确、两次更正、无终止。未核实：预算金额；招标文件（2026112605.zip）正文与清单机型；是否接受联合体。参与前须确认 CMA 报告覆盖清单型号。",
     ],
    [2,
     "广东省广州市中级人民法院2026年度办公设备耗材采购项目",
     "广东省广州市中级人民法院（代理：广州市政府采购中心）",
     "CZ2026-1736（前次 CZ2026-1452 已终止）",
     "中国政府采购网广东分网；广东省政府采购网获取文件",
     "2026-11-24 11:06（前次项目终止公告 11-23 17:06）",
     "2026-12-16 09:00（=开标时间）",
     "2026-11-24 至 2026-12-01 23:59",
     "130.00 万元（1,300,000.00 元），单包1，最高限价未设；合同期一年或结算至130万先到为准",
     "政府采购法第22条；非专门面向中小企业；不接受联合体；信用中国／中国政府采购网无失信记录；分支机构须总公司授权",
     "已核实，当前可参与",
     "可参与（首选）",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261124_27740839.htm",
     "http://www.ccgp.gov.cn/cggg/dfgg/fblbgg/202611/t20261123_27736820.htm",
     "真实、编号准确、官方全文已取。变更链完整：1452 因“采购标的出现重大变动，本次采购任务取消”于11-23终止，11-24以1736重新招标。未核实：采购需求.docx 具体机型、是否要求原厂授权／检测报告（附件未读）。",
     ],
    [3,
     "2026年至2028年勒流医院后勤物资协议供货服务项目（包2 打印机耗材及电脑配件）",
     "广州中医药大学顺德医院附属勒流医院（佛山市顺德区勒流医院）（代理：公诚管理咨询有限公司）",
     "06-04-04A-2026-D-F-E28155",
     "中国政府采购网广东分网；广东省政府采购网获取文件",
     "2026-11-17 09:17（无更正、无终止）",
     "2026-12-09 09:30",
     "2026-11-17 至 2026-11-24 23:59（已截止）",
     "141 万元：包1 办公文具 25 万；包2 打印机耗材及电脑配件 30 万；包3 五金配件 50 万；包4 纺织品 36 万",
     "政府采购法第22条；4个包均专门面向中小企业（所属行业：批发业），须《中小企业声明函》；不接受联合体；信用记录审查；每包合同期24个月或累计至包预算",
     "已核实，文件获取已截止",
     "不可参与（文件获取通道已关闭）",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261117_27694603.htm",
     "—",
     "项目真实、编号与分包含量准确。投标截止尚未到，但招标文件获取已于11-24截止，公告未设补领通道；按纪律不列入可参与清单。若坚持争取，只能书面询问代理（0757-82724379）是否接受逾期报名，成功率低。",
     ],
    [4,
     "深圳证券交易所2026年办公笔记本电脑合并采购",
     "深圳证券交易所",
     "未能核实（原文 PDF 内，链接已失效）",
     "深圳证券交易所电子招投标系统（ebs.szse.cn）",
     "未能核实（T01 记 2026-11-11）",
     "未能核实（T01 记 2026-12-02 10:00）",
     "未能核实",
     "未能核实（T01 记 285.2 万元：包1 89.7 万＋包2 45.5 万＋自采 150 万）",
     "未能核实（T01 记：所投品牌原厂授权函、3年原厂质保、30天交付、不接受联合体）",
     "部分核实",
     "待核实，暂不投入",
     "https://ebs.szse.cn/",
     "https://ebs.szse.cn/app/file/download/3b4c6fb7e8f44f0ba48a4bbbfa2c9d9f?fileName=%E6%B7%B1%E5%9C%B3%E8%AF%81%E5%88%B8%E4%BA%A4%E6%98%93%E6%89%802026%E5%B9%B4%E5%8A%9E%E5%85%AC%E7%AC%94%E8%AE%B0%E6%9C%AC%E7%94%B5%E8%84%91%E5%90%88%E5%B9%B6%E9%87%87%E8%B4%AD%E6%8B%9B%E6%A0%87%E6%96%87%E4%BB%B6.pdf",
     "官方下载域名留有该 PDF 痕迹，但直链现返回 link dead；ebs 首页采购公告（近5条）未见该项目，三次站内/外检索均无第二官方页。无法确认是否仍在征集、是否变更或已结束。建议以供应商账号登录 ebs 查公告，或电 0755-88666066 核实后再定。",
     ],
    [5,
     "打印耗材采购（T01 名：广东食品药品职业学院打印耗材集中采购）",
     "广东食品药品职业学院",
     "JJ26112515382450",
     "广东食品药品职业学院招标与采购管理平台（cggl.gdyzy.edu.cn）；必联网（第三方全文）",
     "2026-11-27 10:10（第三方转载时间；官方发布时间未核实）",
     "2026-11-30 00:00（竞价截止）",
     "不适用（在线竞价，报价即响应，无需获取文件）",
     "未披露：转载页预算打码为 **,***.**，官方页面未见",
     "营业执照（盖章）＋国家企业信用信息公示系统经营范围截图（盖章）＋报价单（品牌/型号/单价/数量/金额，盖章）＋质保1年承诺函（盖章）；耗材须带芯片；合同签订后若干工作日交付；质保≥1年；无需履约保证金",
     "部分核实",
     "有条件可参与（先补官方源，窗口极短）",
     "https://www.ebnew.com/businessShow/710873557.html",
     "https://cggl.gdyzy.edu.cn/",
     "采购单位、编号、截止时间、18项清单与商务条款有第三方全文；但学院官方平台首页“采购公告”栏未见该竞价（栏目仅列公开招标类），官方原文、预算、联系电话、交付天数均未取到。属“部分核实”。",
     ],
]
for r in rows:
    ws.append(r)

style_sheet(ws, [6, 30, 26, 20, 26, 30, 24, 24, 30, 46, 18, 22, 44, 44, 56])
for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
    row[0].alignment = CENTER
    st = row[10].value
    row[10].fill = GREEN if st == "已核实，当前可参与" else (YELLOW if st.startswith("已核实") else BLUE if st == "部分核实" else GREY)
    row[10].font = BOLD
    ps = row[11].value
    if ps.startswith("可参与"):
        row[11].fill = GREEN
    elif "有条件" in ps:
        row[11].fill = YELLOW
    elif ps.startswith("不可参与"):
        row[11].fill = RED
    else:
        row[11].fill = GREY
    row[11].font = BOLD
    for i in (12, 13):
        if row[i].value and str(row[i].value).startswith("http"):
            row[i].font = Font(name="微软雅黑", size=8, color="0563C1", underline="single")
for r in range(2, ws.max_row + 1):
    ws.row_dimensions[r].height = 150

# ============ Sheet2 错误纠正清单 ============
ws2 = wb.create_sheet("2_错误纠正清单")
head2 = ["序号", "项目", "T01行号", "T01 错误信息", "官方原始信息（核验后）", "修正依据（链接）",
         "错误类型", "是否影响评级", "是否影响投标判断", "处置"]
ws2.append(head2)
errs = [
    [1, "广州中院", 2,
     "预算栏标注“130 万元（公告原文）”，来源链接却为第三方 m.dlzb.com",
     "2026-11-24 官方公告：预算金额 1,300,000.00 元，采购包1 同额，最高限价“-”；合同期一年或结算至130万先到为准",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261124_27740839.htm",
     "证据标注错误（金额正确、来源非原文）", "不影响（金额一致）", "不影响", "来源已换成官方全文，金额保留"],
    [2, "广州中院", 2,
     "风险栏“前次终止原因未披露”",
     "CZ2026-1452 终止公告（11-23 17:06）：终止合同包1，原因为“采购标的出现重大变动，本次采购任务取消”；次日以 CZ2026-1736 重新招标",
     "http://www.ccgp.gov.cn/cggg/dfgg/fblbgg/202611/t20261123_27736820.htm",
     "信息缺失（可查未查）", "不影响", "影响：标的已调整，须按新采购需求重读清单，不能沿用旧项目参数",
     "已补终止原因，标注“需求已变动”"],
    [3, "广州中院", 2,
     "下一步动作“12-10 前备齐鼓粉盒授权与报价”，沿用旧项目节点",
     "本项目投标／开标截止 2026-12-16 09:00，获取招标文件截止 2026-12-01",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261124_27740839.htm",
     "内部日期冲突", "不影响", "影响：节点口径混乱，易误判紧急度", "改为 12-01 前取文件、12-14 前上传"],
    [4, "广州市公安局交管支队", 3,
     "需求栏“要求 CMA 检测报告（GB/T 29301-2024）”，只写一个依据",
     "二次更正：检测依据须包含 GB/T 34988-2017 或 GB/T 29301-2024；该项为技术评分6分，按型号每个0.5分；并列明三类“无效报告”情形",
     "http://www.ccgp.gov.cn/cggg/dfgg/gzgg/202611/t20261127_27767708.htm",
     "资格／评分条件不完整", "不影响（原依据仍有效）", "影响：送检标准选择与得分测算，按旧标准送检可能少得分",
     "已补“或 GB/T 34988-2017”，并注明评分与无效报告规则"],
    [5, "广州市公安局交管支队", 3,
     "发布时间“2026-11-13（更正 11-27）”，漏记第一次更正",
     "共两次更正：第一次 2026-11-20 19:00，第二次 2026-11-27 10:57；首次公告 2026-11-13 11:12",
     "http://search.ccgp.gov.cn/bxsearch?searchtype=1&page_index=1&bidSort=0&buyerName=&projectId=CZ2026-1400&pinMu=0&bidType=0&dbselect=bidx&kw=&start_time=2026%3A11%3A01&end_time=2026%3A11%3A28&timeType=6&displayZone=&zoneId=&pppStatus=0&agentName=",
     "变更记录不完整", "不影响", "不影响（已按最新版执行）", "已补两次更正时间线"],
    [6, "勒流医院", 4,
     "项目名称未写项目编号，全表无编号字段值",
     "项目编号：06-04-04A-2026-D-F-E28155；代理：公诚管理咨询有限公司",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261117_27694603.htm",
     "关键字段缺失", "不影响", "影响：广东政采网检索、报名、质疑均需编号", "已补编号与代理机构"],
    [7, "勒流医院", 4,
     "评级 A、响应期“未过期（剩12天）”，下一步写“11-28 电话确认补领标书”",
     "投标截止 12-09 09:30 未到，但获取招标文件时间为 11-17 至 11-24，已截止；公告未设补领通道",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261117_27694603.htm",
     "可投性判断口径错误（只看投标截止，未看文件获取截止）", "影响：A 应降 B（无法合法取得招标文件即无法投标）",
     "影响：原判“可投”，实际不可新参与", "降为 B，参与状态“不可参与”，并移出可参与清单"],
    [8, "深圳证券交易所", 5,
     "预算 285.2 万元、150台、授权函等标注“公告原文”，唯一来源为 PDF 直链",
     "该 PDF 直链本次抓取返回 link dead；ebs 首页采购公告未见该项目；无第二官方页可交叉验证",
     "https://ebs.szse.cn/",
     "证据链单点、来源已失效", "影响：A 降 C（证据不足，不予采信为可投商机）",
     "影响：无法确认是否仍在征集，不能据此安排投标", "降 C，状态“部分核实”，今日内登录 ebs 或电话核实"],
    [9, "广东食品药品职业学院", 6,
     "品类写“打印耗材 1 批（格之格、天威等兼容耗材）”，需求写“明确兼容格之格/天威”",
     "清单共18项：格之格（硒鼓/粉盒等9项）、天威1项、惠普原装硒鼓2项、京呈粉盒/硒鼓2项、柯尼卡原装硒鼓1项；每项“是否限定品牌：是”",
     "https://www.ebnew.com/businessShow/710873557.html",
     "需求描述不完整、定性错误（含原装耗材，非全兼容）", "不影响（品类仍匹配）",
     "影响：备货结构与渠道（原装需正规授权渠道，兼容需自有现货）", "已按18项清单重述品类结构"],
    [10, "广东食品药品职业学院", 6,
     "“要求 24 小时送达、质量问题 7 天退换”",
     "页面仅载：交付时间“合同签订后*个工作日内交付”；质保期及售后“至少1年免费质保”；无24小时送达、无7天退换条款",
     "https://www.ebnew.com/businessShow/710873557.html",
     "无依据信息（误引／编造）", "不影响评级", "影响：履约成本与时效评估失真，可能导致报价偏低",
     "已删除，改按公告商务条款"],
    [11, "广东食品药品职业学院", 6,
     "风险栏“需品牌授权或正规渠道证明”",
     "资格条件仅三项：营业执照＋经营范围查询截图＋报价单＋质保1年承诺函（报价文件须盖章上传）；公告未要求品牌授权",
     "https://www.ebnew.com/businessShow/710873557.html",
     "资格条件错误（凭空增加门槛）", "不影响", "影响：误导备标，浪费授权申请时间", "已按官方三项资格重写"],
    [12, "广东食品药品职业学院", 6,
     "来源仅第三方必联网，评级 A",
     "官方平台 cggl.gdyzy.edu.cn 首页“采购公告”栏未列该竞价项目；官方原文、预算、联系电话均未取得",
     "https://cggl.gdyzy.edu.cn/",
     "来源等级不足（第三方单源）", "影响：A 降 B（部分核实）",
     "影响：须先在官方竞价系统确认项目与预算，才能报价", "降 B，状态“部分核实”，列入有条件参与"],
]
for e in errs:
    ws2.append(e)
style_sheet(ws2, [6, 20, 8, 40, 52, 44, 26, 22, 34, 34])
for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
    row[0].alignment = CENTER
    row[2].alignment = CENTER
    if str(row[7]).startswith("影响"):
        row[7].fill = YELLOW
    if str(row[8]).startswith("影响"):
        row[8].fill = YELLOW
    for i in (5,):
        if row[i].value and str(row[i].value).startswith("http"):
            row[i].font = Font(name="微软雅黑", size=8, color="0563C1", underline="single")
for r in range(2, ws2.max_row + 1):
    ws2.row_dimensions[r].height = 92

# 核对无误块
start = ws2.max_row + 3
ws2.cell(row=start, column=1, value="核对无误项（保留 T01 原判，附核验依据）").font = Font(name="微软雅黑", size=11, bold=True, color=NAVY)
ok_rows = [
    ["1", "广州市公安局交管支队", "预算“未披露”表述正确", "首次公告、两次更正公告概要均无预算金额字段；预算只能从招标文件或采购需求取得，未取得前不得估算", "http://www.ccgp.gov.cn/cggg/dfgg/gzgg/202611/t20261127_27767708.htm"],
    ["2", "广州市公安局交管支队", "投标截止 12-15 09:00、获取文件 12-04", "与二次更正原文完全一致（原 12-07 / 11-27）", "同上"],
    ["3", "广州中院", "预算 130 万、投标 12-16 09:00、文件获取 11-24—12-01、合同期一年或至130万", "与官方公告四项全部一致", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261124_27740839.htm"],
    ["4", "勒流医院", "总预算141万、包1 25万、包2 30万、24个月、面向中小企业", "与官方公告逐项一致；补充：包3 50万、包4 36万，4包均为中小专属", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261117_27694603.htm"],
    ["5", "广东食品药品职业学院", "截止 11-30 00:00、预算未披露", "第三方全文截止时间一致；预算页内打码，属客观未披露，非漏查", "https://www.ebnew.com/businessShow/710873557.html"],
]
hdr2 = ["#", "项目", "核对项", "核验依据（原文口径）", "证据链接"]
for j, h in enumerate(hdr2, start=1):
    c = ws2.cell(row=start + 1, column=j, value=h)
    c.font = HDR_FONT
    c.fill = PatternFill("solid", fgColor="548235")
    c.alignment = CENTER
    c.border = BORDER
for i, r in enumerate(ok_rows):
    for j, v in enumerate(r, start=1):
        c = ws2.cell(row=start + 2 + i, column=j, value=v)
        c.font = BODY_FONT
        c.alignment = WRAP
        c.border = BORDER
        c.fill = PatternFill("solid", fgColor="E2EFDA")

# ============ Sheet3 可参与清单 ============
ws3 = wb.create_sheet("3_可参与清单")
head3 = ["优先级", "项目名称", "项目编号", "采购单位", "预算", "文件获取截止", "投标截止", "剩余时间",
         "参与状态", "关键动作（按日）", "硬门槛／风险", "证据链接"]
ws3.append(head3)
can = [
    [1, "广东省广州市中级人民法院2026年度办公设备耗材采购项目", "CZ2026-1736", "广东省广州市中级人民法院",
     "130 万元", "2026-12-01 23:59（剩4天）", "2026-12-16 09:00（剩19天）", "窗口充足",
     "可参与",
     "11-28 在广东政采网下载招标文件＋采购需求.docx，核对鼓粉盒清单机型；11-30 前完成 CA／电子签章自检；12-01 前完成获取；12-14 前上传投标文件",
     "非中小专属、不接受联合体；采购需求具体机型与是否需原厂授权待读标书；前次因“标的重大变动”终止，须按新清单报价",
     "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261124_27740839.htm"],
    [2, "广州市公安局交管支队2026-2027年桌面办公设备耗材采购项目", "CZ2026-1400", "广州市公安局",
     "未披露", "2026-12-04（剩7天）", "2026-12-15 09:00（剩18天）", "窗口充足，但检测报告是卡点",
     "可参与（资格待确认）",
     "11-28 下载 2026112605 版招标文件，抽取清单序号41、52-56、58-61、64-65；同日联系 CMA 机构确认标准（GB/T 34988-2017 或 GB/T 29301-2024）与出报告周期；12-04 前完成获取文件",
     "CMA 检测报告为评分硬项（6分，逐型号0.5分），报告须“合格”、印量达标、附资质能力范围截图；预算未知，报价缺锚点",
     "http://www.ccgp.gov.cn/cggg/dfgg/gzgg/202611/t20261127_27767708.htm"],
]
for r in can:
    ws3.append(r)
style_sheet(ws3, [7, 34, 16, 24, 14, 22, 24, 20, 20, 60, 44, 44])

# 待补证块
s3 = ws3.max_row + 2
ws3.cell(row=s3, column=1, value="待补证／暂不列入（窗口仍开或可能仍开，但未达“已核实可参与”标准）").font = Font(name="微软雅黑", size=11, bold=True, color="C00000")
h3 = ["优先级", "项目名称", "项目编号", "采购单位", "预算", "文件获取截止", "投标截止", "剩余时间", "参与状态", "关键动作", "缺口", "证据链接"]
for j, h in enumerate(h3, start=1):
    c = ws3.cell(row=s3 + 1, column=j, value=h)
    c.font = HDR_FONT
    c.fill = PatternFill("solid", fgColor="BF8F00")
    c.alignment = CENTER
    c.border = BORDER
pend = [
    ["观察", "打印耗材采购", "JJ26112515382450", "广东食品药品职业学院", "未披露（打码）", "不适用（在线竞价）",
     "2026-11-30 00:00（剩2天）", "极短", "有条件可参与",
     "今日登录学院招标采购平台／原竞价系统，按编号 JJ26112515382450 找到公告并核对预算；确认后当晚完成 18 项分项报价（含惠普、柯尼卡原装渠道）",
     "官方原文未取得、预算不明、18项多品牌现货压力、截止为周日 00:00",
     "https://www.ebnew.com/businessShow/710873557.html"],
    ["暂缓", "深圳证券交易所2026年办公笔记本电脑合并采购", "未能核实", "深圳证券交易所", "未能核实", "未能核实",
     "未能核实（T01 记 12-02 10:00）", "不确定", "待核实，暂不投入",
     "今日以供应商账号登录 ebs.szse.cn 检索公告，或电 0755-88666066 核实项目是否仍在征集；确认后再评估原厂授权",
     "唯一 PDF 直链失效、官方列表无此项目、无第二官方来源",
     "https://ebs.szse.cn/"],
]
for r in pend:
    ws3.append(r)
for row in ws3.iter_rows(min_row=s3 + 2, max_row=ws3.max_row):
    for c in row:
        c.font = BODY_FONT
        c.alignment = WRAP
        c.border = BORDER
        c.fill = PatternFill("solid", fgColor="FFF2CC")
    row[8].font = BOLD
for r in range(2, ws3.max_row + 1):
    ws3.row_dimensions[r].height = 110

# 说明
note_row = ws3.max_row + 2
ws3.cell(row=note_row, column=1, value="说明：勒流医院（06-04-04A-2026-D-F-E28155）虽投标截止 12-09 未到，但招标文件获取已于 11-24 截止且公告无补领通道，按规则不列入本清单。").font = Font(name="微软雅黑", size=9, italic=True, color="C00000")
ws3.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=12)

# ============ Sheet4 评级与参与状态修正 ============
ws4 = wb.create_sheet("4_评级与参与状态修正")
head4 = ["项目", "T01 评级", "T02 评级", "评级变动", "独立参与状态", "优先级排序", "修正理由", "核验状态"]
ws4.append(head4)
rate = [
    ["广东省广州市中级人民法院2026年度办公设备耗材采购项目", "A", "A", "维持（实质升为第一）", "可参与", "1",
     "官方全要素核实：130万预算、单包、非中小专属、文件获取至12-01、投标至12-16，全部在窗口内；门槛为一般资格，无检测报告硬项", "已核实，当前可参与"],
    ["广州市公安局交管支队2026-2027年桌面办公设备耗材采购项目", "A", "A", "维持", "可参与（资格待确认）", "2",
     "官方核实且二次更正后窗口充足（12-04／12-15）；扣分项在 CMA 报告而非资格，若能覆盖清单型号即可投；预算未披露，报价风险高", "已核实，资格待确认"],
    ["打印耗材采购（广东食品药品职业学院）", "A", "B", "下调一级", "有条件可参与", "3",
     "品类仍高匹配、截止未过，但官方源未确认、预算打码、18项多品牌、窗口不足3天；证据等级只到“部分核实”，不足以支撑A", "部分核实"],
    ["深圳证券交易所2026年办公笔记本电脑合并采购", "A", "C", "下调两级", "待核实，暂不投入", "4",
     "唯一来源 PDF 直链失效，官方公告列表无此项目，预算／截止／授权要求全部无法复核；按纪律不得以未核实信息维持A", "部分核实"],
    ["勒流医院后勤物资协议供货（包2 打印机耗材）", "A", "B", "下调一级", "不可参与", "5",
     "项目真实、分包含量准确，但招标文件获取 11-24 已截止，已丧失投标资格，A 级的“当前可投”前提不成立", "已核实，文件获取已截止"],
]
for r in rate:
    ws4.append(r)
style_sheet(ws4, [40, 10, 10, 18, 22, 10, 64, 24])
for row in ws4.iter_rows(min_row=2, max_row=ws4.max_row):
    row[1].alignment = CENTER
    row[2].alignment = CENTER
    row[2].font = BOLD
    row[5].alignment = CENTER
    if row[2].value == "A":
        row[2].fill = GREEN
    elif row[2].value == "B":
        row[2].fill = YELLOW
    else:
        row[2].fill = GREY
    if row[4].value.startswith("可参与"):
        row[4].fill = GREEN
    elif "有条件" in row[4].value:
        row[4].fill = YELLOW
    elif row[4].value.startswith("不可参与"):
        row[4].fill = RED
    else:
        row[4].fill = GREY
    row[4].font = BOLD
for r in range(2, ws4.max_row + 1):
    ws4.row_dimensions[r].height = 80

# 统计块
st = ws4.max_row + 2
ws4.cell(row=st, column=1, value="T02 核验后结构").font = Font(name="微软雅黑", size=11, bold=True, color=NAVY)
stat = [
    ["已核实·当前可参与", "1 条（广州中院）"],
    ["已核实·资格待确认（可参与）", "1 条（广州市公安局交管支队）"],
    ["已核实·文件获取已截止（不可参与）", "1 条（勒流医院）"],
    ["部分核实（有条件可参与）", "1 条（广东食品药品职业学院）"],
    ["部分核实（暂不投入）", "1 条（深圳证券交易所）"],
    ["已核实·项目终止", "0 条（中院旧编号 CZ2026-1452 已终止，由新编号替代，不计入本条）"],
    ["评级结构", "A 2 / B 2 / C 1（T01 为 A 5）"],
]
for i, r in enumerate(stat):
    for j, v in enumerate(r, start=1):
        c = ws4.cell(row=st + 1 + i, column=j, value=v)
        c.font = BODY_FONT
        c.alignment = WRAP
        c.border = BORDER
        c.fill = PatternFill("solid", fgColor="D9E1F2")

# ============ Sheet5 核验留痕 ============
ws5 = wb.create_sheet("5_核验留痕")
head5 = ["时间", "渠道", "动作", "结果", "链接"]
ws5.append(head5)
logs = [
    ["2026-11-27 18:0x", "中国政府采购网", "按项目编号 CZ2026-1400 检索 11-01—11-27", "命中3条：首次招标公告 11-13 11:12、更正一 11-20 19:00、更正二 11-27 10:57", "http://search.ccgp.gov.cn/bxsearch?...projectId=CZ2026-1400..."],
    ["2026-11-27 18:1x", "中国政府采购网广东分网", "抓取 CZ2026-1400 更正公告（第二次）全文", "确认延期、检测标准改为 34988-2017 或 29301-2024、更正文件 2026112605", "http://www.ccgp.gov.cn/cggg/dfgg/gzgg/202611/t20261127_27767708.htm"],
    ["2026-11-27 18:1x", "中国政府采购网", "按关键词“办公设备耗材”检索 11-20—11-27", "7条命中，定位广州中院 CZ2026-1736 招标公告与 CZ2026-1452 终止公告官方页", "http://search.ccgp.gov.cn/bxsearch?...kw=办公设备耗材..."],
    ["2026-11-27 18:1x", "中国政府采购网广东分网", "抓取 CZ2026-1736 招标公告全文", "预算130万、单包、非中小专属、不接受联合体、文件获取11-24—12-01、投标12-16 09:00", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261124_27740839.htm"],
    ["2026-11-27 18:1x", "中国政府采购网广东分网", "抓取 CZ2026-1452 终止公告全文", "终止原因：采购标的出现重大变动，本次采购任务取消（11-23 17:06）", "http://www.ccgp.gov.cn/cggg/dfgg/fblbgg/202611/t20261123_27736820.htm"],
    ["2026-11-27 18:1x", "广州审判网", "查“投标采购”栏目（第1页/共10页）", "11-25、11-23 等条目中未见办公设备耗材项目，佐证其仅在政采平台发布", "http://www.gzcourt.gov.cn/fygg/fygg/zbcg/"],
    ["2026-11-27 18:0x", "中国政府采购网广东分网", "抓取勒流医院招标公告全文", "编号06-04-04A-2026-D-F-E28155、141万、4包、均中小专属、文件获取11-17—11-24、投标12-09 09:30", "http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202611/t20261117_27694603.htm"],
    ["2026-11-27 18:1x", "深交所电子招投标系统", "抓取 ebs.szse.cn 首页及 /aboutus/procurement/、/notice/", "首页可达，采购公告近5条无笔记本项目；其余栏目 link dead", "https://ebs.szse.cn/"],
    ["2026-11-27 18:1x", "深交所电子招投标系统", "重试 T01 所引 PDF 直链", "返回 link dead，原文不可读", "（见核验总表第4行）"],
    ["2026-11-27 18:1x", "搜索引擎", "3组关键词+site:szse.cn", "均被限制或无相关结果，无第二官方页", "—"],
    ["2026-11-27 18:1x", "广东食品药品职业学院招标采购平台", "抓取平台首页采购公告栏", "首页可达；11-23 至 11-17 共9条公开招标，无“打印耗材采购”竞价项目", "https://cggl.gdyzy.edu.cn/"],
    ["2026-11-27 18:1x", "必联网（第三方）", "抓取项目 710873557 全文", "编号JJ26112515382450、截止11-30 00:00、预算打码、18项清单、3项资格、质保1年、带芯片", "https://www.ebnew.com/businessShow/710873557.html"],
]
for l in logs:
    ws5.append(l)
style_sheet(ws5, [18, 28, 46, 70, 56])
for r in range(2, ws5.max_row + 1):
    ws5.row_dimensions[r].height = 54

# ============ Sheet6 核验口径 ============
ws6 = wb.create_sheet("6_核验口径与局限")
ws6.append(["项目", "说明"])
notes = [
    ["核验范围", "仅核验 T01 已识别并列为优先的 5 个项目；未做新增检索（除为定位官方原文所必需的按编号／标题检索）。"],
    ["来源优先级", "中国政府采购网 → 广东省政府采购网 → 广东省政府采购中心 → 深圳公共资源交易平台 → 采购单位官网 → 其他官方平台；第三方转载仅作辅助。"],
    ["状态定义", "严格使用 7 个枚举：已核实当前可参与／已核实资格待确认／已核实文件获取已截止／已核实投标已截止／已核实项目终止／部分核实／无法核实。本表无“无法核实”，因5条均至少取得一条可读证据。"],
    ["“可参与”的口径", "同时满足：公告真实且来源官方、项目未终止、文件获取通道未关闭、投标截止未过、资格可满足或可确认。文件获取截止即视为不可参与，即使投标截止未到。"],
    ["未读附件", "广州中院“采购需求.docx”“实质性响应一览表.docx”、公安“招标文件（2026112605）.zip”、勒流“招标文件（2026111602）.zip”均未逐条读取；具体机型、技术参数、是否要求原厂授权以标书为准。"],
    ["预算口径", "只采信公告正文金额；公告未载且附件未读的，一律写“未披露／未能核实”，不做估算、不引用历史项目推算值作为本期预算。"],
    ["局限", "深交所项目官方原文已失效、食品药品职业学院官方竞价页未开放，二者只能定“部分核实”；建议以供应商账号登录对应系统做最终确认。"],
    ["时间基准", "2026-11-27（周五）18:20，UTC+8；剩余天数按此计算。"],
]
for n in notes:
    ws6.append(n)
style_sheet(ws6, [22, 120])
for r in range(2, ws6.max_row + 1):
    ws6.row_dimensions[r].height = 58

wb.save(OUT)
print("SAVED:", OUT)
print("rows:", {s.title: s.max_row for s in wb.worksheets})
