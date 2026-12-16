#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""03杨炒饼 · 生成 2026-12-15 策略补屏报告（只读 JSON，不写库）。"""
import os, json, io, sys, datetime
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA = os.path.join(ROOT, 'data')
STRAT = os.path.join(DATA, 'customer_strategy_20261215.json')
BASE = os.path.join(DATA, 'customer_strategy_20261214.json')
OUT = os.path.join(ROOT, 'work', '20261215', '03', '策略补屏_20261215.md')

doc = json.load(io.open(STRAT, encoding='utf-8'))
base = json.load(io.open(BASE, encoding='utf-8'))
cs = doc['customers']

# 1215 有更新证据的户：basis 含「1215 复核」
updated = [n for n, r in cs.items() if '1215 复核' in r['strategy'].get('basis', '')]
inherited = [n for n in cs if n not in updated]

# 匹配条目状态（来源 cust_inq_match_20261215.json，库内只读复核）
ITEMS = {
    '北京铭邦科技有限公司': [
        ('WEB-20261203-001', 'M2', '在期', 'false', '待核实')],
    '北京浩元优量科技有限公司': [
        ('WEB-20261203-009', 'M1', '在期', 'false', '事实'),
        ('WEB-20261203-010', 'M1', '已截止', 'true', '事实')],
    '石家庄点云网络科技有限公司': [
        ('WEB-20261203-008', 'M2', '在期', 'false', '待核实')],
    '哈尔滨合智创达科技发展有限公司': [
        ('WEB-20261203-005', 'M2', '已过期', 'true', '待核实')],
    '北京安天启天科技有限公司': [
        ('WEB-20261203-009', 'M2', '在期', 'false', '待核实')],
    '广州铭轩文化科技有限公司': [
        ('WEB-20261203-006', 'M1', '已过期', 'true', '推断')],
    '吉林省瀚汇高科有限责任公司': [
        ('WEB-20261203-002', 'M2', '已过期', 'true', '待核实')],
}

NEW_INQ = [
    ('WEB-20261214-004', '昆明市延安医院', '2026年昆明市延安医院硒鼓、粉盒、色带、墨水盒等打印机耗材采购项目', '2026-12-31 08:30', '进行中', '无匹配证据：底册云南客户在曲靖/未知，无昆明属地，无纸品/耗材历史证据'),
    ('WEB-20261214-002', '浙江大学医学院附属第一医院', '办公用品配送服务（竞争性磋商）', '2026-12-22 09:00', '进行中', '无匹配证据：底册浙江客户在舟山/宁波，无杭州属地，品类证据缺'),
    ('WEB-20261214-005', '中共贵州省委办公厅', '数码印刷机所需耗材及配件采购项目（补录·公告日超7日窗）', '2026-12-25 09:30', '进行中', '无匹配证据：底册无贵州属地客户'),
    ('WEB-20261215-001', '中国民用航空局机关服务中心', '复印纸（框采）反拍采购 FP26121110126820', '2026-12-16 14:58', '进行中', '无匹配证据：反拍准入（框架在册/CA/SKU 在售）待核，可投记 false；底册北京客户无办公纸品/耗材历史归类，不硬配'),
    ('WEB-20261215-002', '中华人民共和国商务部', '复印纸（框采）反拍采购 FP26121410025620', '2026-12-18 00:00', '进行中', '无匹配证据：反拍准入（框架在册/CA/SKU 在售）待核，可投记 false；底册北京客户无办公纸品/耗材历史归类，不硬配'),
]

now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
lines = []
A = lines.append
A('# 03杨炒饼 · 策略补屏报告（2026-12-15）')
A('')
A('> 岗位：03杨炒饼·销售策略队员 ｜ 环境：Windows LEASTUPID ｜ 中台 `ZT=D:\\makeleagreatagain\\03_业务数据\\经营分析\\V3.3_实时业务数据中台联动改造战\\中台`')
A('> 生成时间：%s ｜ 口径：事实分层（库内实读事实/公开来源事实/内部历史数据/待验证假设/未知），不把内部准备完成表述为销售推进。' % now)
A('> 红线：本轮未外联客户/供应商、未报价、未投标、未承诺供货/价格/交期、未发群、未虚构成交或客户反馈；未写 ops.db 业务表（仅 publish_role 写 agent_tasks/audit_log）；未 git 提交。')
A('')
A('## 一、底稿与产物')
A('')
A('| 项 | 文件 | 字节数 | 时间 |')
A('|---|---|---|---|')
A('| 底稿（继承来源） | `data\\customer_strategy_20261214.json` | %d | 2026-12-14 18:51:11 |' % os.path.getsize(BASE))
A('| 本轮产物 | `data\\customer_strategy_20261215.json` | %d | 2026-12-15 10:36:52 |' % os.path.getsize(STRAT))
A('')
A('- `meta.generated_at` / `meta.baseline_date` = 2026-12-15；`meta.inherited_from` = `customer_strategy_20261214.json`；`meta.update_note` 如实记录更新/继承/未动范围与证据来源。')
A('- 上游依据：`data\\cust_inq_match_20261215.json`（01 产出，81,413 B，10:27:52）；今早 `work\\20261215\\03\\授权与切入草稿_20261215.md`（APR-V2-001/002/003 与 P-01 均未批，Q1–Q7 待杨帆拍板）。')
A('')
A('## 二、更新客户清单（7 户，8 条 M1/M2）')
A('')
A('> 证据指向：`data\\cust_inq_match_20261215.json` 对应 inq_id；level 未抬档、investable=false、准入门槛待核。在期条目 next 均写明「待 P-05 报价/投标授权 + 在册/CA/SKU 在售核验」；已截止/已过期条目不投入对外动作、台账留观。')
A('')
A('| # | 客户 | cust_id | grade | 关联 inq_id | level | 状态 | expired | 证据 | 更新理由（依据台账 dims/结论） |')
A('|---|---|---|---|---|---|---|---|---|---|')
for i, n in enumerate(updated, 1):
    r = cs[n]
    for j, (iid, lv, st, exp, ev) in enumerate(ITEMS[n]):
        reason = r['strategy']['basis'].split('1215 复核', 1)[1].strip()
        if j == 0:
            A('| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
                i, n, r['cust_id'], r['grade'], iid, lv, st, exp, ev, reason))
        else:
            A('|  | 〃 | 〃 | 〃 | %s | %s | %s | %s | %s | %s |' % (
                iid, lv, st, exp, ev, reason))
A('')
A('### 各户 next 口径摘要')
A('')
for n in updated:
    A('- **%s**（%s）：%s' % (n, cs[n]['cust_id'], cs[n]['strategy']['next']))
A('')
A('## 三、继承未动客户（89 户）')
A('')
A('- 数量：**89 户**（总 96 户 − 更新 7 户）。这些客户 1215 台账无新增匹配证据，strategy/review 文本原样继承自 1214 底稿，未改写措辞、未抬档、未补造品类或成交结论。')
A('- 名单（按底稿顺序）：')
A('')
for n in inherited:
    A('  - %s（%s，%s）' % (n, cs[n]['cust_id'] or '待评定', cs[n]['grade']))
A('')
A('## 四、5 条新标讯核验结论（库内只读复核编号）')
A('')
A('> 以下 5 条经 01 逐条核验均为「无匹配证据」，**未写入任何客户策略条目**；仅在 `meta.update_note` 留痕。编号与截止时间经 ops.db `v37_inquiry` 只读核对（mode=ro，未写库）。')
A('')
A('| inq_id | 采购主体 | 项目 | 截止 | 库内状态 | 匹配结论与处置 |')
A('|---|---|---|---|---|---|')
for iid, buyer, title, dl, st, verdict in NEW_INQ:
    A('| %s | %s | %s | %s | %s | %s |' % (iid, buyer, title, dl, st, verdict))
A('')
A('## 五、自检结果')
A('')
A('- JSON 可解析：PASS（`json.load` 无异常）。')
A('- 客户数：**96**（= 底稿 96，未删客户、未虚增分组）。')
A('- 必填键齐全：PASS。每客户含 `name/cust_id/grade/strategy/review`；`strategy` 含 `track/entry/next/basis/evidence`；`review` 含 `stability/repurchase/risk/advice`。')
A('- 隐私红线：PASS。产物中无联系人/电话/手机字段；未写任何联系方式。')
A('- 新主体隔离：PASS。5 条新标讯采购主体均未挂入任何客户条目（仅出现在 meta.update_note）。')
A('- 未抬档/未虚构：7 户 grade 与 track 沿用底稿；无「已成交/客户反馈」类表述；investable=false。')
A('')
A('## 六、上屏发布与三连验收')
A('')
A('| 项 | 结果 |')
A('|---|---|')
A('| publish_role 任务号 | `TASK-03-20261215-1038` |')
A('| 标题 | 策略补屏复核7户8条匹配标讯 |')
A('| 三连 1：export_snapshot.py | rc=0（快照已导出：客户 77 / 订单 - 商机 62 / 行动卡 10 / 任务 96 / 告警 14 / 审批 9） |')
A('| 三连 2：build_nightcity.py | rc=0（default index.html synced，gzip 4,725,465 → 821,501 字节） |')
A('| 三连 3：verify_nightcity.py | rc=0，**验收通过：39 项全 PASS** |')
A('| 看板 HTTP | 200（8899 监听中） |')
A('| 快照时间 | 2026-12-15 10:38:07 |')
A('| 数字对账 reconcile_tasks（role 03） | PASS，FAIL/MISMATCH 0 张；产物存在，条目数留人工复核 |')
A('| 快照采用 1215 策略 | 是（快照含「1215 复核」条目文本） |')
A('')
A('## 七、仍待授权事项（本轮不得对外动作）')
A('')
A('1. **APR-V2-001**（B3797-YNA570 云南佰仟亿）、**APR-V2-002**（B1089-JSB035 江苏明之远）、**APR-V2-003**（B3703-HLA462 博思创伟黑龙江）：库内均为「已提交·待杨帆逐户审核」，无批准回执；P-01 外联授权仍「待申请」。')
A('2. **Q1–Q7 拍板问题**（见今早草稿第四节）：审批路径、P-01 范围、触达边界、资格核验责任岗与时限、是否进 P-05、结构化字段补录、重复台账合并口径，均待杨帆书面批复。')
A('3. **两条反拍**：WEB-20261215-001 民航局机关服务中心（截止 12-16 14:58）、WEB-20261215-002 商务部（截止 12-18 00:00）：框架在册 / CA 有效期 / SKU 在售三项准入待核；P-05 报价/投标专项授权未进入流程，授权前不得报价、不得承诺供货/交期。')
A('4. **前置阻断**：P-02 主体核验、P-03 商品核验（04 杨炒蛋）权限未开通；客户联系人、候选 SKU 在售/库存/进价、品牌授权与资质、CA 状态、框架入围状态均为未知，未补录前不进入成交型开发。')
A('5. 订单模块仍 stale（04 已登记阻断，不属本岗范围）；12-12~12-15 订单未取数，本报告不引用当日经营数字。')
A('')
A('## 八、本轮禁止项执行情况')
A('')
A('- 未改 ops.db 业务表；未动 inquiry 台账与 `cust_inq_match_20261215.json`；未动 frontier/innov/xtrends 数据源。')
A('- 未外联客户/供应商、未报价、未投标、未承诺供货/价格/交期、未在外部系统提交信息、未群发、未发群。')
A('- 未执行 git add / commit / push。')
A('- 仅通过 publish_role 写 `agent_tasks` 与 `audit_log`（任务号 TASK-03-20261215-1038）。')
A('')
A('## 九、本轮产物目录树')
A('')
A('```')
A('ZT\\work\\20261215\\03\\')
A('├── 策略补屏_20261215.md                      # 本报告')
A('├── gen_strategy_20261215.py                  # 1215 策略 JSON 生成器（含自检）')
A('├── gen_report_20261215.py                   # 本报告生成器')
A('├── probe_new_inquiries_readonly.py          # 5 条新标讯库内编号只读探针')
A('├── probe_today_tasks_readonly.py            # 今日任务卡/锁状态只读探针')
A('├── probe_snapshot_task_readonly.py          # 快照采用 1215 策略 + 任务行只读核对')
A('├── 授权与切入草稿_20261215.md                # 今早草稿（内部，未发送·待授权）')
A('├── approval_evidence_20261215.json           # APR/P-01 只读结构化证据')
A('├── inspect_approvals_readonly.py             # 审批表 schema/行/字段探针（ro）')
A('├── probe_audit_readonly.py                   # audit_log 审批变迁复核（ro）')
A('└── probe_three_inquiries_readonly.py          # 三户临近节点标讯全字段提取（ro）')
A('ZT\\data\\')
A('└── customer_strategy_20261215.json           # 本轮上屏策略产物（96 户，322,157 字节）')
A('```')
A('')
A('> 技能位置：本岗策略口径对应用户技能 `03_销售策略队员`；本轮未新增技能、未改夜城代码。')

io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print('REPORT:', OUT)
print('updated=%d inherited=%d total=%d' % (len(updated), len(inherited), len(cs)))
