# -*- coding: utf-8 -*-
import json, io, sys, re, datetime
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'D:/makeleagreatagain/03_业务数据/经营分析/V3.3_实时业务数据中台联动改造战/中台'
WORK = BASE + '/work/20261214/01'
R = json.load(io.open(WORK+'/staging_tenders.json', encoding='utf-8'))
d = json.load(io.open(BASE+'/data/inquiry_collect_20261214.json', encoding='utf-8'))

by = {x['inq_id']: x for x in R}
new3 = [x for x in R if x['inq_id'] in ('WEB-20261214-001','WEB-20261214-002','WEB-20261214-003')]

# 最近截止 5 条（days_left 数值升序）
num = [x for x in R if x['days_left'] is not None]
num.sort(key=lambda x: x['days_left'])
near5 = num[:5]

abn = [x for x in R if x['verify_state'] in ('需更正','无法核验','已失效')]
passed = [x for x in R if x['verify_state']=='核验通过']

def money(v):
    try:
        v=float(v)
        if v==0: return '0元（入围/框架，无预算金额）'
        if v>=10000: return f'{v:,.2f}元（约{v/10000:.2f}万元）'
        return f'{v:,.2f}元'
    except: return str(v)

def line(x, idx=''):
    dl = x['deadline']
    dlshow = dl if dl else '待核'
    return (f"| {idx}{x['inq_id']} | {x['name']} | {x['buyer']} | {x.get('province','')}{x.get('city','')} | "
            f"{x['pub']} | {dlshow} | {x['days_left']} | {money(x['budget'])} | {x['cat_key']} | {x['verify_state']} |")

L=[]
L.append('# 01 标讯台账 2026-12-14（01杨炒面·商机获客队员）')
L.append('')
L.append('> 基准日：2026-12-14（周一）｜ 采集源：inquiry_collect_20261214.json ｜ 核验方式：逐条回 source_url 实抓原文（HTTP 状态 + 标题 + 截止时间）')
L.append('> 数据分级：已证实事实＝本次实抓/SQL 复核；公开来源事实＝公告原文表述；内部历史数据＝存量台账；待验证假设＝备注中待核项；未知＝公告未披露。本岗不写 ops.db / index.html / data.js，不跑 build_nightcity.py / publish_role.py，回填与发布由 00 统一做。')
L.append('')

# ① 口径分母
L.append('## ① 口径分母')
L.append('')
c=d['caliber']
L.append('| 口径项 | 数量 | 说明 |')
L.append('|---|---:|---|')
L.append(f"| web_valid（今日有效在跟） | {c['web_valid']} | 本次逐条实抓核验的 21 条 web_collected |")
L.append(f"| web_expired（已过期） | {c['web_expired']} | 截止日已过，单列历史参考，不列入可投清单 |")
L.append(f"| leads（线索层） | {c['leads']} | 线索不计商机数，不进正式可投表 |")
L.append(f"| web_new_today（今日新增） | {c['web_new_today']} | 2026-12-14 当日采集入库的新标讯 |")
L.append(f"| existing_valid（存量有效） | {c['existing_valid']} | 存量 170 条中仅 1 条未过截止日 |")
L.append(f"| existing_expired（存量过期） | {c['existing_expired']} | 存量 170 条中 169 条已过截止日 |")
L.append('')
L.append('存量有效 1 条（SQL/台账核对）：`V37-I63043`｜2026年11月05日预购比价单｜广州南沙环球中心项目（项目组）｜截止 2026-12-31 23:59:59｜预算 2,200.00 元｜品类：二三类物资（台账 cat_key=其他）。')
L.append('')

# ② 今日新增 3 条
L.append('## ② 今日新增 3 条（web_new_today=3）')
L.append('')
for i,x in enumerate(new3,1):
    L.append(f"### {i}. {x['inq_id']}　{x['name']}")
    L.append('')
    L.append(f"- 采购单位：{x['buyer']}　｜　地区：{x.get('province','')}{x.get('city','')}")
    L.append(f"- 发布时间：{x['pub']}　｜　截止：{x['deadline']}（days_left={x['days_left']}）　｜　预算：{money(x['budget'])}")
    L.append(f"- 品类：{x['cat_key']}　｜　纸制品：{'是' if x['paper_flag']==1 else '否'}（{x['paper_kind']}）")
    L.append(f"- 核验状态：{x['verify_state']}　｜　HTTP {x['raw_http_status']}")
    L.append(f"- 来源：{x['source_platform']}")
    L.append(f"- 链接：{x['source_url']}")
    L.append(f"- 证据摘录：{x['evidence_snippet']}")
    L.append(f"- 备注：{x['note']}")
    L.append('')

# ③ 最近截止 5 条
L.append('## ③ 最近截止 5 条（按 days_left 升序）')
L.append('')
L.append('| 序号 | 项目 | 采购单位 | 地区 | 发布 | 截止 | 剩余天数 | 预算 | 品类 | 核验 |')
L.append('|---:|---|---|---|---|---|---:|---|---|---|')
for i,x in enumerate(near5,1):
    L.append(line(x, f'{i}.').replace('|','|',1) if False else
             f"| {i} | {x['name']} | {x['buyer']} | {x.get('province','')}{x.get('city','')} | {x['pub']} | {x['deadline']} | {x['days_left']} | {money(x['budget'])} | {x['cat_key']} | {x['verify_state']} |")
L.append('')
L.append('> 注：第 1、2 条截止日均为今日（2026-12-14），是否参与需 LEA 立即决策；其余为公开招标/磋商正常节奏。')
L.append('')

# ④ 核验异常与更正清单
L.append('## ④ 核验异常与更正清单')
L.append('')
L.append(f"本次实抓 21 条：核验通过 {len(passed)} 条、需更正 {sum(1 for x in R if x['verify_state']=='需更正')} 条、无法核验 {sum(1 for x in R if x['verify_state']=='无法核验')} 条、已失效 0 条。")
L.append('')
L.append('| inq_id | 状态 | 问题与处置 | 链接 |')
L.append('|---|---|---|---|')
for x in abn:
    L.append(f"| {x['inq_id']} | {x['verify_state']} | {x['note']} | {x['source_url']} |")
L.append('')

# ⑤ 淘汰/非目标品类清单
L.append('## ⑤ 淘汰 / 非目标品类清单')
L.append('')
L.append('| inq_id | 品类 | 处置 | 淘汰/边缘理由 |')
L.append('|---|---|---|---|')
drop = [x for x in R if x['inq_id'] in ('WEB-20261203-008','WEB-20261203-009','WEB-20261203-010','WEB-20261213-004')]
reason = {
 'WEB-20261203-008':'淘汰：专业应急执法防护装备（安全帽/防护服/手套/防护鞋/耳罩/手电），非我方办公物资目录；另含3C包，目录与同类业绩门槛待核。',
 'WEB-20261203-009':'淘汰：专业森林消防个人防护装备（头盔/防护服套装/防护靴），非办公物资目录；各包须2份同类销售业绩证明，匹配度低。',
 'WEB-20261203-010':'边缘：专业视频会议/通信集成设备（会议终端/录播/MCU/摄像机/会议平台），非通用办公外设，目录匹配度待 LEA 评标复核。',
 'WEB-20261213-004':'边缘/淘汰候选：包1清洁用品、包2日用品及办公用品，清洁日用品非我方办公纸品/耗材核心；获取文件窗口已关闭。',
}
for x in drop:
    L.append(f"| {x['inq_id']} | {x['cat_key']} | {'淘汰' if x['inq_id'] in ('WEB-20261203-008','WEB-20261203-009') else '边缘'} | {reason[x['inq_id']]} |")
L.append('')
L.append('其他提示：`WEB-20261212-002`（江门）含饮用水包 704,723.92 元、卫生用纸包 1,246,343.31 元，非我方重点品类，仅 70g 复印纸包 945,952.00 元属我方范围。')
L.append('')

# ⑥ 下一步与 LEA 决策点
L.append('## ⑥ 下一步与需 LEA 决策的点')
L.append('')
L.append('1. **今日截止（须立即决策）**：`WEB-20261210-003`（国科大通用办公耗材，12-14 13:30 截止）、`WEB-20261213-006`（博罗县人民医院办公用品配送，12-14 14:40 截止，报名窗口已关闭，须先与招标办确认能否参与）。')
L.append('2. **需更正复核**：`WEB-20261203-001`（税务系统复印纸入围）台账截止 2026-12-23 09:00 系 12-07 更正公告顺延，本次公开检索未复核到更正公告原文，需 LEA 补挂更正公告链接并确认截止日。')
L.append('3. **无法核验 4 条待浏览器/附件复核**：')
L.append('   - `WEB-20261210-001`（驻马店复印纸）：截止时间载于附件「采购需求.doc」，需下载招标文件核对 12-24 09:00；')
L.append('   - `WEB-20261210-002`（重庆理工大学）：报价截止时间公告未列，需获取竞价文件后补核；')
L.append('   - `WEB-20261213-005`（青海大学附属医院）：政采云 SPA 前端渲染，需浏览器登录后核对正文与 12-22 09:00；')
L.append('   - `WEB-20261213-007`（贸促会反拍）：央采商城详情经接口加载，需浏览器渲染核对项目名称/预算/截止。')
L.append('4. **资质门槛未核前不记可投**：中小企业/小微口径、厂家唯一授权或代理商身份、CA 数字证书与电子签章、框架协议入围资格——以下项目均标注「待核」：北大第一医院耗材、湖南复印纸框架协议、浙大一院办公用品、保定一中心医院复印纸、隆昌人民医院耗材等。')
L.append('5. **回填与发布**：本岗仅产出 staging_tenders.json 与本台账；回填中台 v37_inquiry、看板重建与群推送由 00 杨炒饭统一执行。')
L.append('')

# 库内锚点核验（SQL 只读）
L.append('## 附：库内锚点与去重核验（只读 SQL）')
L.append('')
L.append('- 库表 `v37_inquiry`：741 行（只读打开 `mode=ro`）。')
L.append('- `MAX(pub)` = 2026-11-29 09:31:01；`pub ≥ 2026-12-07` 近 7 日新增 0 条；`deadline ≥ 2026-12-14` 共 11 条。')
L.append('- 去重比对：21 条按 `(name, buyer)` 与库内 741 行逐条比对，**重复 0 条**；名称放宽（仅 name）匹配亦为 0 条。')
L.append('- 隔离测试记录：`tenders` 表仅 3 条【隔离测试】公告；`tender_matches` 108 条、distinct tender_id=3，全部指向这 3 条测试公告，**不能作为真实匹配证据**。')
L.append('')

# 发布卡
L.append('## 发布卡')
L.append('')
L.append('title: 01标讯核验21条·新增3')
L.append('result: 21条实抓核验：通过16、需更正1、无法核验4、失效0；今日新增3条；核验通过率16/21=76.2%；库内741行去重0重复，存量有效仅1条。')
L.append('status: 已完成')
L.append('evidence: |')
L.append('  - SELECT COUNT(*) FROM v37_inquiry; -- 741 行')
L.append('  - SELECT MAX(pub) FROM v37_inquiry; -- 2026-11-29 09:31:01')
L.append('  - SELECT COUNT(*) FROM v37_inquiry WHERE deadline>=\'2026-12-14\'; -- 11')
L.append('  - http://www.ccgp.gov.cn/cggg/zygg/gkzb/202612/t20261201_27790859.htm')
L.append('  - http://www.ccgp.gov.cn/cggg/dfgg/gkzb/202612/t20261210_27855029.htm')
L.append('')

io.open(WORK+'/01_标讯台账_20261214.md','w',encoding='utf-8').write('\n'.join(L))
print('saved md, 行数=', len(L))
print('通过', len(passed), '需更正', sum(1 for x in R if x['verify_state']=='需更正'), '无法核验', sum(1 for x in R if x['verify_state']=='无法核验'))
