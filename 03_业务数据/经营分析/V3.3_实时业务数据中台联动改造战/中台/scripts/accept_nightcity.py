#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nightcity 新看板无头验收：10 标签切换 + 月份节点弹窗 + 省份点击；收集 console 报错、横向滚动。"""
import io, sys, os, json
from playwright.sync_api import sync_playwright

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
URL = 'http://127.0.0.1:8899/nightcity/dist/index.html'
SHOT = r'D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\nightcity\verify'
os.makedirs(SHOT, exist_ok=True)

TABS = [['ov', '经营总览'], ['perf', '业绩视图'], ['cust', '客户视图'],
        ['opp', '商机视图'], ['agent', 'Agent监控'], ['risk', '风险与决策'], ['goods', '商品情报'],
        ['main', '主营分析'], ['match', '标讯匹配']]

errors, warnings, page_errors = [], [], []
report = []

CHROME = r'C:\Users\LEA\AppData\Local\ms-playwright\chromium-1255\chrome-win64\chrome.exe'
with sync_playwright() as p:
    br = p.chromium.launch(headless=True, executable_path=CHROME)
    pg = br.new_page(viewport={'width': 1440, 'height': 900})
    pg.on('console', lambda m: (errors.append(m.text) if m.type == 'error'
           else warnings.append(m.text) if m.type == 'warning' else None))
    pg.on('pageerror', lambda e: page_errors.append(str(e)))
    pg.goto(URL, wait_until='networkidle')
    pg.wait_for_timeout(800)

    for key, label in TABS:
        pg.click(f'.tab[data-k="{key}"]')
        pg.wait_for_timeout(350)
        sw = pg.evaluate('document.documentElement.scrollWidth')
        iw = pg.evaluate('window.innerWidth')
        text_len = pg.evaluate('document.getElementById("view").innerText.length')
        rows = pg.eval_on_selector_all('#view table tr', 'els=>els.length')
        report.append({'tab': key, 'label': label, 'scrollWidth': sw, 'innerWidth': iw,
                        'hscroll': sw > iw, 'text': text_len, 'table_rows': rows})
        pg.screenshot(path=os.path.join(SHOT, f'{key}.png'))

    # 月份节点弹窗（回总览页）
    pg.click('.tab[data-k="ov"]')
    pg.wait_for_timeout(500)
    nodes = pg.eval_on_selector_all('.node', 'els=>els.length')
    report.append({'stage_nodes': nodes})
    if nodes:
        pg.click('.node.data >> nth=0')
        pg.wait_for_timeout(300)
        mdl_open = pg.evaluate("document.getElementById('mdl').classList.contains('open')")
        mtitle = pg.text_content('#mT')
        mrows = pg.eval_on_selector_all('#mB table tr', 'e=>e.length')
        report.append({'modal_open': mdl_open, 'modal_title': mtitle, 'modal_rows': mrows})
        pg.screenshot(path=os.path.join(SHOT, 'month_modal.png'))
        pg.click('#mX')
        pg.wait_for_timeout(200)

    # 客户档案弹窗：清单首行点击 → 六板块渲染
    pg.click('.tab[data-k="cust"]')
    pg.wait_for_timeout(300)
    cust_rows = pg.eval_on_selector_all('#ctab .cust-row', 'els=>els.length')
    report.append({'cust_rows': cust_rows})
    if cust_rows:
        pg.click('#ctab .cust-row >> nth=0')
        pg.wait_for_timeout(200)
        cmdl_open = pg.evaluate("document.getElementById('custMdl').classList.contains('open')")
        ctitle = pg.text_content('#cT')
        blks = pg.eval_on_selector_all('#cB .blk', 'e=>e.length')
        report.append({'cust_modal_open': cmdl_open, 'cust_title': ctitle, 'cust_blks': blks})
        pg.screenshot(path=os.path.join(SHOT, 'cust_modal.png'))
        pg.click('#cX')
        pg.wait_for_timeout(150)

    # 省份点击：先回总览页等地图渲染，再找有成交的 path，JS 派发 click（避免被 svg 容器拦截命中）
    pg.click('.tab[data-k="ov"]')
    pg.wait_for_timeout(400)
    clicked = pg.evaluate("""()=>{const ps=[...document.querySelectorAll('#msvg path[data-n]')];const hit=ps.find(p=>p.classList.contains('has'));if(hit){hit.dispatchEvent(new MouseEvent('click',{bubbles:true}));return hit.dataset.n}return null}""")
    pg.wait_for_timeout(300)
    side = pg.text_content('#mside') if clicked else ''
    report.append({'province_clicked': clicked, 'side_text_len': len(side or '')})
    # 地图归省：注脚口径说明 + 推断标记（辽宁含推断户：沈阳牧泽 / 沈阳天章乐活）
    leg = pg.text_content('#mleg')
    report.append({'map_leg_has_unmatched': '未上图' in leg,
                   'map_leg_has_infer_note': '名称地名推断' in leg})
    ln = pg.evaluate("""()=>{const t=[...document.querySelectorAll('#msvg path[data-n]')].find(p=>p.dataset.n==='辽宁');if(t){t.dispatchEvent(new MouseEvent('click',{bubbles:true}));return true}return false}""")
    pg.wait_for_timeout(200)
    ln_marks = pg.eval_on_selector_all('#mside .pr span[style*="--o"]', 'e=>e.length')
    report.append({'liaoning_clicked': ln, 'infer_marks_in_liaoning': ln_marks})
    pg.screenshot(path=os.path.join(SHOT, 'province.png'))

    # KPI 下钻：总览点「成交客户 / 集中度」卡片 → 应切入客户视图
    pg.click('.tab[data-k="ov"]')
    pg.wait_for_timeout(300)
    kpi_go = pg.eval_on_selector_all('.kpi-go[data-go]', 'els=>els.map(e=>e.dataset.go)')
    pg.click('.kpi-go[data-go="cust"]')
    pg.wait_for_timeout(250)
    on_cust = pg.evaluate("!!document.querySelector('.tab[data-k=\"cust\"].on')")
    cust_rows_after = pg.eval_on_selector_all('#ctab .cust-row', 'els=>els.length')
    report.append({'kpi_go_targets': kpi_go, 'kpi_drill_cust_active': on_cust,
                    'cust_rows_after_drill': cust_rows_after})

    # 风险与决策：结构化告警 + 审批中心卡片渲染
    pg.click('.tab[data-k="risk"]')
    pg.wait_for_timeout(300)
    rk_total = pg.eval_on_selector_all('#view .rk', 'els=>els.length')
    rk_appr = pg.eval_on_selector_all('#view .rk.appr', 'els=>els.length')
    rk_alert = pg.eval_on_selector_all('#view .rk:not(.appr)', 'els=>els.length')
    report.append({'risk_cards': rk_total, 'risk_approvals': rk_appr, 'risk_alerts': rk_alert})
    pg.screenshot(path=os.path.join(SHOT, 'risk.png'))

    # Agent 监控：七岗卡片 + 工作记录行渲染
    pg.click('.tab[data-k="agent"]')
    pg.wait_for_timeout(300)
    agent_cards = pg.eval_on_selector_all('#view .role', 'els=>els.length')
    agent_logs = pg.eval_on_selector_all('#view .al:not(.dim)', 'els=>els.length')
    online_lamp = pg.evaluate("document.body.innerText.includes('七岗在线')")
    report.append({'agent_cards': agent_cards, 'agent_log_rows': agent_logs,
                    'fake_online_label': online_lamp})
    pg.screenshot(path=os.path.join(SHOT, 'agent.png'))

    # 商机线索清单：表行数与搜索过滤
    pg.click('.tab[data-k="opp"]')
    pg.wait_for_timeout(300)
    opp_rows = pg.eval_on_selector_all('#otab tr', 'els=>els.length')
    pg.fill('#oq', 'zzz-no-such-term-xyz')
    pg.wait_for_timeout(150)
    opp_filtered = pg.eval_on_selector_all('#otab tr', 'els=>els.length')
    report.append({'opp_rows': opp_rows, 'opp_filtered': opp_filtered})

    # 主营品类体系：明细表行数
    pg.click('.tab[data-k="main"]')
    pg.wait_for_timeout(300)
    cat_rows = pg.eval_on_selector_all('.view table tbody tr', 'els=>els.length')
    report.append({'cat_rows': cat_rows})

    # 标讯匹配理由明细：行数与状态标签
    pg.click('.tab[data-k="match"]')
    pg.wait_for_timeout(300)
    reason_rows = pg.eval_on_selector_all('#mreason tbody tr', 'els=>els.length')
    report.append({'match_reason_rows': reason_rows})

    # 商品情报字段框架：8 个待接入维度
    pg.click('.tab[data-k="goods"]')
    pg.wait_for_timeout(300)
    framework_rows = pg.eval_on_selector_all('.view table tbody tr', 'els=>els.length')
    report.append({'goods_framework_rows': framework_rows})

    # 390 窄屏复测总览
    br2 = p.chromium.launch(headless=True, executable_path=CHROME)
    pg2 = br2.new_page(viewport={'width': 390, 'height': 844})
    errs2 = []
    pg2.on('pageerror', lambda e: errs2.append(str(e)))
    pg2.goto(URL, wait_until='networkidle')
    pg2.wait_for_timeout(600)
    sw2 = pg2.evaluate('document.documentElement.scrollWidth')
    report.append({'mobile390': {'scrollWidth': sw2, 'hscroll': sw2 > 390, 'pageerrors': errs2}})
    pg2.screenshot(path=os.path.join(SHOT, 'mobile390.png'))
    br2.close()
    br.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
print('\nconsole errors:', len(errors))
for e in errors: print('  E:', e[:200])
print('pageerrors:', len(page_errors))
for e in page_errors: print('  PE:', e[:200])
print('warnings:', len(warnings))
for w in warnings[:5]: print('  W:', w[:160])
