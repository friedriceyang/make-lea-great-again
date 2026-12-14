# -*- coding: utf-8 -*-
"""
D 体系 CSV 生成脚本（中间稿，可复跑）。
输出：
  D_漏斗阶段定义与字段映射_20261127.csv
  D_商机阶段初始化映射_20261127.csv
  D_漏斗存量表_模板_20261127.csv
口径来源：00_口径规范\\00_口径基线_作业规范_20261127.md（第八节 KPI-FUNNEL-01~11、第九节 fact_opportunity 字段）
"""
import csv, os

OUT = r"D:\makeleagreatagain\03_业务数据\经营分析\20261127_杨炒勺经营分析中枢建设\D_销售漏斗分析体系"
os.makedirs(OUT, exist_ok=True)

# ---------- 1. 八阶段定义与字段映射 ----------
stage_hdr = ["stage_code", "阶段中文名", "顺序", "准入条件", "退出条件",
             "必备字段（fact_opportunity 字段名）", "责任岗位", "停滞阈值天数"]
stage_rows = [
    ["S1", "线索", "1",
     "从既有渠道采集到可识别项目记录并生成 opp_id；尚未完成 A/B/C 有效评级（KPI-FUNNEL-01 线索数：线索≠商机，未评级前不计入商机）",
     "评级进入 A/B/C 且未过期 → 转入 S2 有效商机；判 D 排除或 E 过期 → 移出漏斗存档，不计入有效商机",
     "opp_id, opp_name, source_channel, source_url, notice_date, opp_grade, stage, stage_enter_date, owner_role, evidence_level",
     "01杨炒面", "14"],
    ["S2", "有效商机", "2",
     "opp_grade ∈ A/B/C 且未过期（KPI-FUNNEL-02 有效商机数）；客户主体 cust_name_raw 非空；cat_id 可归并",
     "完成首次客户接触并留痕 → S3 客户接触；核实不匹配/超范围 → 排除存档；公告过期 → 过期存档",
     "opp_id, opp_name, cust_id, cust_name_raw, region, opp_grade, opp_status, deadline, budget_amt, cat_id, verify_status, stage, stage_enter_date, owner_role",
     "01杨炒面（评级入库）；02杨炒粉（客户主体核实）", "14"],
    ["S3", "客户接触", "3",
     "已与采购单位/代理机构建立首次联系（电话、政采平台留言、购标登记等），last_advance_date 有推进记录",
     "需求规格/型号/标包/配送范围获确认并留痕 → S4 需求确认；联系不上或确认无意向 → 回 S2 观察或转排除",
     "opp_id, opp_name, cust_id, last_advance_date, next_action, action_deadline, owner_role, risk_desc, stage, stage_enter_date",
     "03杨炒饼", "14"],
    ["S4", "需求确认", "4",
     "需求清单、型号、数量、标包、配送范围已确认留痕；cat_id 归类明确；purchase_method 已知",
     "核价/核库存/核品牌授权完成、具备报价条件 → S5 报价；需求型号持续未确认 → 挂阻塞类「需求型号未确认」",
     "opp_id, cat_id, purchase_method, next_action（需求确认记录）, risk_desc, next_action, action_deadline, stage, stage_enter_date",
     "02杨炒粉（需求核实）；03杨炒饼（需求对接）", "14"],
    ["S5", "报价", "5",
     "供货价/库存/品牌授权齐备；报价获内部授权留痕；对外 QUOTE 口径形成（QUOTE 口径不计销售额）",
     "投标文件/报价正式提交并取得回执 → 进入 S6 成交候选；报价未获授权 → 挂阻塞类「报价未获授权」",
     "opp_id, purchase_method, project_no, agency_name, risk_desc（授权与资质记录）, next_action, action_deadline, stage, stage_enter_date",
     "03杨炒饼（报价策略与授权）；04杨炒蛋（供货价与库存核验）", "14"],
    ["S6", "成交", "6",
     "中标/成交结果公示，project_no 可对应；成交口径（DEAL/CONTRACT）金额事实落库",
     "合同/订单签订并写入 fact_order（opp_id 关联）→ S7 交付；流标/废标/未中标 → 单列存档，不混算转化率",
     "opp_id, project_no, agency_name, evidence_level, 关联 order_id（fact_order.opp_id）, stage, stage_enter_date",
     "03杨炒饼（中标跟进）；04杨炒蛋（接单交接）", "14"],
    ["S7", "交付", "7",
     "有效订单生成（fact_order，剔除已取消），进入履约流程",
     "签收完成（sign_date）→ S8 复购观察；取消/退货按 KPI-ORD-02 订单取消率、KPI-ORD-03 退货退款率单列",
     "关联 order_id（fact_order.opp_id）, fact_order.deliver_status, fact_order.promise_days, fact_order.sign_date（跨表关联字段）",
     "04杨炒蛋", "14"],
    ["S8", "复购", "8",
     "客户已完成至少 1 次成交交付，进入复购观察周期",
     "窗内同 cust_id 再次成交 → 复购成立；超平均采购间隔阈值 → 转 E 体系客户流失预警",
     "cust_id, dim_customer.first_deal_date, dim_customer.last_deal_date, 复购关联 order_id（跨表关联字段）",
     "02杨炒粉（复购识别）；03杨炒饼（复购方案）", "14"],
]
with open(os.path.join(OUT, "D_漏斗阶段定义与字段映射_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(stage_hdr)
    w.writerows(stage_rows)

# ---------- 2. 商机阶段初始化映射 ----------
map_hdr = ["现有取值（商机等级+商机状态组合）", "映射到 stage", "处置说明", "是否计入有效商机", "标注档位"]
map_rows = [
    # 主台账：台账汇总_20261127.xlsx / sheet「商机主台账」28 条【事实】
    ["A 级 ＋ 有效-优先跟进（主台账 2 条）", "S3 客户接触",
     "台账「下一步行动」「行动期限」已列核价/核资质/购标动作，负责人待 00杨炒饭 派单；但无首次接触记录证据，按已进入接触推进推断落 S3，由 03杨炒饼 复核接触事实后回写 last_advance_date；未记录的接触/需求阶段不得假设已完成",
     "是", "【推断】"],
    ["B 级 ＋ 有效-跟踪核实（主台账 5 条）", "S2 有效商机",
     "评级 B、尚待接触核实；无接触记录，不升入 S3；是否推进由 03杨炒饼 核实后回写阶段",
     "是", "【推断】"],
    ["C 级 ＋ 有效-潜在观察（主台账 2 条）", "S2 有效商机",
     "观察培育，需求与接触均未核实；转 S3 前须补接触证据；现阶段位置待 02杨炒粉/03杨炒饼 核实确认",
     "是", "【待核实】"],
    ["D 级 ＋ 排除（主台账 6 条）", "移出漏斗（EXCLUDED，不映射八阶段）",
     "不进入有效商机，仅留痕供检索/去重/复盘；不得计入任何阶段转化率分母",
     "否", "【事实】"],
    ["E 级 ＋ 过期存档（主台账 13 条）", "移出漏斗（ARCHIVED，不映射八阶段）",
     "过期公告存档，供纸品/电脑类年度采购节奏复盘；不计转化率分母，不计停滞商机预算额",
     "否", "【事实】"],
    # T01：商机台账_广东_20261127.xlsx / sheet「商机台账」32 条（与主台账差 4 条，整体【待核实】，不得自行取舍）
    ["A 级 ＋ 未过期（剩 2/5/12/18/19/21 天）（T01 7 条）", "S3 客户接触",
     "T01 无负责人与接触记录字段，落阶段为推断；须补首次接触证据后回写 last_advance_date；未记录阶段不得假设已完成",
     "是", "【推断】"],
    ["B 级 ＋ 待执行（T01 5 条）", "S2 有效商机",
     "待执行，尚未接触；按有效商机入库观察，补接触证据后再升阶段",
     "是", "【推断】"],
    ["B 级 ＋ 未过期（剩 5 天）（T01 1 条）", "S2 有效商机",
     "响应期内，接触与需求待核实；不升入 S3",
     "是", "【推断】"],
    ["B 级 ＋ 响应期待核实（T01 1 条）", "S2 有效商机",
     "响应期与评级均待核实；先按有效商机占位，核实后调整",
     "是", "【待核实】"],
    ["B 级 ＋ 持续发布（T01 1 条）", "S2 有效商机",
     "公告持续发布，节点与截止日待核；按有效商机占位",
     "是", "【待核实】"],
    ["C 级 ＋ 响应期待核实（T01 1 条）", "S2 有效商机",
     "观察培育，响应期待核实；补接触证据前不升阶段",
     "是", "【待核实】"],
    ["C 级 ＋ 意向阶段（T01 1 条）", "S1 线索",
     "采购意向阶段，尚未形成有效商机；按线索登记，待意向转公告后再评级",
     "否（线索，不计有效商机）", "【待核实】"],
    ["待核实 ＋ 获取文件 10-20 至 10-23（T01 1 条）", "S1 线索",
     "评级未定，按线索登记；评级完成前不计入有效商机",
     "否（暂不计有效商机）", "【待核实】"],
    ["待核实 ＋ 未过期（剩 4 天）（T01 1 条）", "S1 线索",
     "评级未定，按线索登记；评级完成前不计入有效商机",
     "否（暂不计有效商机）", "【待核实】"],
    ["D 级（排除）＋ 响应期待核实（T01 2 条）", "移出漏斗（EXCLUDED，不映射八阶段）",
     "判排除，不进入有效商机；留痕备查",
     "否", "【事实】"],
    ["D 级（范围外）＋ 时间窗外（8 月 / 2025-12）（T01 2 条）", "移出漏斗（EXCLUDED，不映射八阶段）",
     "范围外且时间窗外，不进入跟踪与投标流程；留痕备查",
     "否", "【事实】"],
    ["已过期（截止 2026-11-02/03/06/16/17/24/26）＋ 已过期 N 天/时间窗外（T01 9 条）", "移出漏斗（ARCHIVED，不映射八阶段）",
     "公告已过期，存档供采购节奏复盘；不计转化率分母，不计停滞商机预算额",
     "否", "【事实】"],
]
with open(os.path.join(OUT, "D_商机阶段初始化映射_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(map_hdr)
    w.writerows(map_rows)

# ---------- 3. 漏斗存量表空模板（0 数据行，待接入） ----------
stock_hdr = ["stage_code", "阶段中文名", "商机数", "商机预算额（BUDGET 口径，元，不计销售额）",
             "占上一阶段比", "责任岗位", "最近推进日", "数据状态（待接入：fact_opportunity 阶段存量记录）", "更新时间"]
with open(os.path.join(OUT, "D_漏斗存量表_模板_20261127.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(stock_hdr)

print("D CSV done:", os.listdir(OUT))
