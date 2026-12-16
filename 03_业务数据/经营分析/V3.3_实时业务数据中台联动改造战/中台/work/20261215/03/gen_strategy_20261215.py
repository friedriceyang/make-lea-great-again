#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
03杨炒饼 · 2026-12-15 策略补屏生成器
- 底稿：data/customer_strategy_20261214.json
- 输出：data/customer_strategy_20261215.json
- 规则：仅对 1215 匹配台账有新证据的 7 户（8 条 M1/M2）复核状态并回填准入/可投口径；
  其余 89 户原样继承；5 条新标讯无底册匹配客户，不写入任何客户策略。
- 不写联系人/电话，不抬档，不虚构成交或反馈；不写 ops.db 业务表。
"""
import io, json, os, sys, datetime as dt

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA = os.path.join(ROOT, 'data')
BASE = os.path.join(DATA, 'customer_strategy_20261214.json')
OUT = os.path.join(DATA, 'customer_strategy_20261215.json')
MATCH = 'cust_inq_match_20261215.json'

# ---- 7 户更新明细（证据全部来自 1215 匹配台账；level 未抬档、investable=false）----
UPDATES = {
    "北京铭邦科技有限公司": {
        "entry_extra": "1215 复核：关联标讯与核实口径见 next/basis（来源 %s，条目 WEB-20261203-001）。" % MATCH,
        "next": ("在期观察：先在台账与 v37 核对该客户历史成交是否含复印纸/纸品 SKU，并核验主体是否满足"
                 "税务系统复印纸入围集采资格（采集清单明细见 %s 条目 WEB-20261203-001，投标截止 2026-12-23 09:00）；"
                 "两项核实与 P-05 报价/投标授权、在册/CA/SKU 在售核验通过前，不联系客户、不报价、不承诺供货/价格/交期。"
                 % MATCH),
        "basis_extra": ("1215 复核（%s，WEB-20261203-001）：M2 弱匹配，状态=在期，expired=false；geo 命中（台账属地北京）、"
                        "category 推断（办公标签相邻）、history 弱（v37 去重 0，无纸品历史品类证据）；准入门槛待核，"
                        "investable=false；匹配等级未抬档。" % MATCH),
        "evidence": "待核实",
    },
    "北京浩元优量科技有限公司": {
        "entry_extra": "1215 复核：关联标讯与核实口径见 next/basis（来源 %s，条目 WEB-20261203-009、WEB-20261203-010）。" % MATCH,
        "next": ("009 国家消防救援局个人防护装备标讯在期：先核对 v37 户外 30 单 SKU 是否覆盖森林灭火防护头盔/防护服套装/"
                 "作战防护靴子类，并对照各包 2 份同类销售业绩证明门槛核验可举证材料（WEB-20261203-009，投标截止 2026-12-17 09:00）；"
                 "子类明细与业绩材料、P-05 报价/投标授权及在册/CA/SKU 在售核验核齐前，不接触客户、不做投标配合与成交承诺。"
                 "010 国家邮政局发展研究中心视频会议设备标讯已截止（expired=true，WEB-20261203-010，截止 2026-12-15 09:00），"
                 "不投入对外动作，台账留观。"),
        "basis_extra": ("1215 复核（%s）：WEB-20261203-009=M1 在期/expired=false/证据事实/geo+category+history 三命中/门槛待核/investable=false；"
                        "WEB-20261203-010=M1 已截止/expired=true/证据事实/geo+category+history 三命中/门槛待核/investable=false；"
                        "两条目匹配等级均未抬档。" % MATCH),
        "evidence": "事实",
    },
    "石家庄点云网络科技有限公司": {
        "entry_extra": "1215 复核：关联标讯与核实口径见 next/basis（来源 %s，条目 WEB-20261203-008）。" % MATCH,
        "next": ("在期观察：调取 v37 唯一户外单 SKU 与用途，核对是否对应安全帽/多功能防护服/防护手套/防护鞋/耳罩/强光手电等劳保子类，"
                 "并核验劳保装备供应资质及 1 包面向小微企业的资格条件（WEB-20261203-008，投标截止 2026-12-17 10:00）；"
                 "样本与资质、P-05 报价/投标授权及在册/CA/SKU 在售核验核实前，不接触客户、不报价、不承诺供货。"),
        "basis_extra": ("1215 复核（%s，WEB-20261203-008）：M2 弱匹配，状态=在期，expired=false；geo 命中（河北/石家庄）、"
                        "category 推断（v37 户外 1 单与劳保相邻）、history 弱（v37 去重 1 单/0.13 万元，样本薄）；准入门槛待核，"
                        "investable=false；匹配等级未抬档。" % MATCH),
        "evidence": "待核实",
    },
    "哈尔滨合智创达科技发展有限公司": {
        "entry_extra": "1215 复核：关联标讯状态与口径见 next/basis（来源 %s，条目 WEB-20261203-005）。" % MATCH,
        "next": ("该标讯已过期（expired=true，WEB-20261203-005，截止 2026-12-08 09:00，黑龙江省公安厅办公用品耗材询价），"
                 "不投入对外动作；台账留观，后续若出现同省同品类标讯再复核。"),
        "basis_extra": ("1215 复核（%s，WEB-20261203-005）：M2 弱匹配，状态=已过期，expired=true；geo 命中（黑龙江/哈尔滨）、"
                        "category 推断（办公标签相邻）、history 弱（v37 去重 0，样本薄）；准入门槛待核，investable=false；"
                        "匹配等级未抬档。" % MATCH),
        "evidence": "待核实",
    },
    "北京安天启天科技有限公司": {
        "entry_extra": "1215 复核：关联标讯与核实口径见 next/basis（来源 %s，条目 WEB-20261203-009）。" % MATCH,
        "next": ("在期观察：核对 v37 户外 1 单 SKU 是否属防护装备子类，对照 009 各包 2 份同类销售业绩证明门槛核验可举证业绩"
                 "（WEB-20261203-009，投标截止 2026-12-17 09:00）；防护资质、授权与目录匹配度、P-05 报价/投标授权及"
                 "在册/CA/SKU 在售核验未核前仅作观察型匹配，不接触客户、不报价、不承诺供货。"),
        "basis_extra": ("1215 复核（%s，WEB-20261203-009）：M2 弱匹配，状态=在期，expired=false；geo 命中（北京）、"
                        "category 推断（户外 1 单与个人防护相邻）、history 弱（v37 去重 4 单/4.36 万元，户外仅 1 单）；"
                        "准入门槛待核，investable=false；匹配等级未抬档。" % MATCH),
        "evidence": "待核实",
    },
    "广州铭轩文化科技有限公司": {
        "entry_extra": "1215 复核：关联标讯状态与口径见 next/basis（来源 %s，条目 WEB-20261203-006）。" % MATCH,
        "next": ("该标讯已过期（expired=true，WEB-20261203-006，截止 2026-12-08 09:30，中华人民共和国黄埔海关饭堂清洁用品配送），"
                 "不投入对外动作；台账留观，同时先澄清底册近期沉默与最近成交时点，后续同类标讯再复核。"),
        "basis_extra": ("1215 复核（%s，WEB-20261203-006）：M1 已过期，expired=true；geo 命中（广东/广州）、category 推断"
                        "（v37 居家 1 单与清洁日杂相邻）、history 命中（台账 14 单/复购 13，v37 去重 7 单/1.31 万元）；"
                        "准入门槛待核，investable=false；匹配等级未抬档。" % MATCH),
        "evidence": "推断",
    },
    "吉林省瀚汇高科有限责任公司": {
        "entry_extra": "1215 复核：关联标讯状态与口径见 next/basis（来源 %s，条目 WEB-20261203-002）。" % MATCH,
        "next": ("该标讯已过期（expired=true，WEB-20261203-002，截止 2026-12-10 09:30，舒兰市 2027 年复印纸批量集中采购），"
                 "不投入对外动作；台账留观，后续需先补录登记城市与主体资质，同类标讯再复核。"),
        "basis_extra": ("1215 复核（%s，WEB-20261203-002）：M2 弱匹配，状态=已过期，expired=true；geo 仅省级命中（吉林，城市未知）、"
                        "category 推断（办公标签相邻）、history 弱（台账 1 单/复购 0，v37 去重 0）；准入门槛待核，investable=false；"
                        "匹配等级未抬档。" % MATCH),
        "evidence": "待核实",
    },
}

# 5 条新标讯（库内实读编号，1215 台账均记「无匹配证据」）
NEW_INQUIRIES = [
    ("WEB-20261214-004", "昆明市延安医院", "打印机耗材采购项目", "2026-12-31 08:30"),
    ("WEB-20261214-002", "浙江大学医学院附属第一医院", "办公用品配送服务（竞争性磋商）", "2026-12-22 09:00"),
    ("WEB-20261214-005", "中共贵州省委办公厅", "数码印刷机所需耗材及配件采购项目", "2026-12-25 09:30"),
    ("WEB-20261215-001", "中国民用航空局机关服务中心", "复印纸（框采）反拍采购 FP26121110126820", "2026-12-16 14:58"),
    ("WEB-20261215-002", "中华人民共和国商务部", "复印纸（框采）反拍采购 FP26121410025620", "2026-12-18 00:00"),
]

def main():
    with io.open(BASE, encoding='utf-8') as f:
        doc = json.load(f)

    customers = doc['customers']
    assert len(customers) == 96, '底稿客户数=%d，预期 96' % len(customers)

    # 安全断言：5 条新标讯主体名不得出现在底稿策略文本中（无既有客户被误配）
    blob = json.dumps(customers, ensure_ascii=False)
    for _, buyer, _, _ in NEW_INQUIRIES:
        assert buyer not in blob, '底稿已含新标讯主体 %s，需人工复核' % buyer

    updated, inherited = [], []
    for name, rec in customers.items():
        if name in UPDATES:
            u = UPDATES[name]
            s = rec.setdefault('strategy', {})
            s['entry'] = (s.get('entry', '').rstrip() + ' ' + u['entry_extra']).strip()
            s['next'] = u['next']
            s['basis'] = (s.get('basis', '').rstrip() + ' ' + u['basis_extra']).strip()
            s['evidence'] = u['evidence']
            updated.append(name)
        else:
            inherited.append(name)

    doc['meta']['generated_at'] = '2026-12-15'
    doc['meta']['baseline_date'] = '2026-12-15'
    doc['meta']['inherited_from'] = 'customer_strategy_20261214.json'
    doc['meta']['based_on'] = 'customer_strategy_20261214.json'
    doc['meta']['note'] = (
        '1215 补屏：7 户（8 条 M1/M2）按 1215 匹配台账复核在期/已截止/已过期状态并回填准入与可投口径；'
        '其余 89 户沿用 1214 底稿，不重算、不造数；5 条新标讯无底册匹配客户，未写入任何客户策略。')
    doc['meta']['update_note'] = (
        '本轮（2026-12-15）更新客户 %d 户：%s。证据来源 %s（条目 WEB-20261203-001/002/005/008/009/010/006）；'
        '各条目状态：在期 4、已截止 1、已过期 3；准入门槛待核，investable=false，匹配等级未抬档。'
        '原样继承未动客户 %d 户（清单见 work/20261215/03/策略补屏_20261215.md）。'
        '5 条新标讯经 01 核验无底册匹配客户：%s；其中两条反拍（民航局、商务部）准入（在册/CA/SKU 在售）待核、'
        '可投记 false，待 P-05 报价授权前不得报价、不承诺供货/交期。本轮未外联客户/供应商、未报价、未投标、'
        '未虚构成交或客户反馈；未写 ops.db 业务表。'
        % (len(updated), '、'.join(updated), MATCH, len(inherited),
           '；'.join('%s %s（%s，截止 %s）' % (a, b, c, d) for a, b, c, d in NEW_INQUIRIES)))

    with io.open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)

    print('OUT:', OUT)
    print('updated=%d inherited=%d total=%d' % (len(updated), len(inherited), len(customers)))

    # ---- 自检 ----
    with io.open(OUT, encoding='utf-8') as f:
        chk = json.load(f)
    cs = chk['customers']
    assert len(cs) == 96, '输出客户数=%d' % len(cs)
    strat_keys = ('track', 'entry', 'next', 'basis', 'evidence')
    rev_keys = ('stability', 'repurchase', 'risk', 'advice')
    fails = []
    for n, rec in cs.items():
        for k in ('name', 'cust_id', 'grade', 'strategy', 'review'):
            if k not in rec:
                fails.append('%s 缺键 %s' % (n, k))
        s = rec.get('strategy', {})
        for k in strat_keys:
            if k not in s:
                fails.append('%s.strategy 缺键 %s' % (n, k))
        r = rec.get('review', {})
        for k in rev_keys:
            if k not in r:
                fails.append('%s.review 缺键 %s' % (n, k))
    if fails:
        print('SELF-CHECK FAIL:')
        for x in fails:
            print(' -', x)
        sys.exit(1)
    print('SELF-CHECK PASS: JSON 可解析，客户数=96，必填键齐全（strategy: track/entry/next/basis/evidence；review: stability/repurchase/risk/advice）')

if __name__ == '__main__':
    main()
