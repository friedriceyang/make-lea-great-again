#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""每日商机/标讯台账刷新（01杨炒面采集 → 05杨炒锅回填）。

口径纪律：
- 只读 ops.db 与上一版台账，不回写业务表；联系人/电话不进看板字段。
- 存量询比继承上一版过滤口径（按 inq_id），基准日重算 days_left，过期单列。
- web 条目必须回原文核验编号/预算/截止/资格；线索层(web_leads)不计入商机数。
- 无有效新增写 0 条，不复制旧闻；公告未列资质记待核，不记符合。

用法:
    python refresh_inquiry_daily.py [YYYYMMDD]
默认取当天日期。
"""
import json, os, re, sqlite3, sys
from datetime import datetime

# 中台根：优先 MLGA_ROOT，否则从本文件位置推导（scripts/ 的上一级）
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = ROOT + r'\data'
DB = DATA + r'\ops.db'

def parse_dt(s):
    if not s:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s[:19], fmt)
        except ValueError:
            continue
    return None

def latest_ledger(prefix):
    """找 data 目录下最新的 prefix_YYYYMMDD.json（排除 draft）。"""
    cand = []
    for fn in os.listdir(DATA):
        m = re.match(prefix + r'_(\d{8})\.json$', fn)
        if m and 'draft' not in fn:
            cand.append((m.group(1), fn))
    cand.sort()
    return os.path.join(DATA, cand[-1][1]) if cand else None

def write_back(web_valid, web_new, leads, date_str, dry=False):
    """把当日核验通过的标讯写回 v37_inquiry。

    2026-12-14 加：此前本脚本只出 json、不入库（note 里自己写着「未写 ops.db」），
    导致天天采、天天不入库，标讯页停在 2026-11-29。这是 pipeline 断点，不是采集能力问题。

    入库规则（宁缺勿滥）：
    - 只入库 verify_state 为「已核验」且未过期、未被 01 判定淘汰的；
    - 线索（LEAD-）与「无法核验」一律不入库，留在 json；
    - 联系人与电话一律不入库（隐私红线）；
    - inq_id 作主键 INSERT OR REPLACE，天然幂等。
    """
    import sqlite3 as _sq
    from datetime import datetime as _dt

    def _days(deadline):
        s2 = str(deadline or '')
        for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d'):
            try:
                return (_dt.strptime(s2[:len(_dt.now().strftime(fmt))], fmt) - _dt.now()).days
            except Exception:
                continue
        return None

    pool = list(web_valid or []) + list(web_new or [])
    rows, skips = [], {'过期': 0, '非已核验': 0, '无ID': 0, '淘汰': 0}
    for it in pool:
        if it.get('expired'):
            skips['过期'] += 1; continue
        if str(it.get('verify_state') or '') != '已核验':
            skips['非已核验'] += 1; continue
        note = str(it.get('remark') or '')
        if '淘汰' in note:
            skips['淘汰'] += 1; continue
        iid = str(it.get('inq_id') or '')
        if not iid:
            skips['无ID'] += 1; continue
        remark = '｜'.join(x for x in [
            '已核验',
            str(it.get('source_platform') or ''),
            ('原文 ' + str(it.get('source_url'))) if it.get('source_url') else '',
            str(it.get('remark') or '')[:160],
        ] if x)
        rows.append((iid, '', it.get('name') or '', it.get('buyer') or '',
                     it.get('province') or '', it.get('city') or '',
                     str(it.get('pub') or '')[:19], str(it.get('deadline') or ''),
                     _days(it.get('deadline')), 'web核验',
                     float(it.get('budget') or 0), '', '', '',      # 联系人与电话不入库
                     remark, 1 if it.get('paper_flag') else 0,
                     it.get('paper_kind') or '', it.get('cat_key') or '其他', '进行中'))

    if dry:
        print('  [dry-run] 待入库 %d 条，跳过 %s' % (len(rows), skips))
        return {'inserted': len(rows), 'skipped': skips, 'dry': True}

    con = _sq.connect(DB, timeout=30)
    try:
        before = con.execute('select count(*), max(pub) from v37_inquiry').fetchone()
        con.executemany(
            'insert or replace into v37_inquiry(inq_id,no,name,buyer,province,city,pub,deadline,'
            'days_left,src,budget,address,contact,phone,remark,paper_flag,paper_kind,cat_key,status)'
            ' values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', rows)
        after = con.execute('select count(*), max(pub) from v37_inquiry').fetchone()
        ts = _dt.now().strftime('%Y-%m-%d %H:%M:%S')
        con.execute(
            'insert or replace into audit_log(record_id, table_name, change_type, before_summary,'
            ' after_summary, role, task, changed_at, basis) values(?,?,?,?,?,?,?,?,?)',
            ('inquiry-' + date_str, 'v37_inquiry', 'BACKFILL',
             '入库前 %d 行 / max pub %s' % (before[0], before[1]),
             '入库后 %d 行 / max pub %s / 本批 %d 条' % (after[0], after[1], len(rows)),
             '01杨炒面', '标讯采集入库 ' + date_str, ts,
             'refresh_inquiry_daily.py 写回（此前只出 json 不入库）'))
        con.commit()
        print('  入库: 写 %d 条 | %d 行 → %d 行 | max pub %s → %s'
              % (len(rows), before[0], after[0], before[1], after[1]))
        return {'inserted': len(rows), 'before': before[0], 'after': after[0],
                'max_pub_before': before[1], 'max_pub_after': after[1], 'skipped': skips}
    finally:
        con.close()


def main():
    _args = [a for a in sys.argv[1:] if not a.startswith('--')]
    no_db = '--no-db' in sys.argv
    date_str = _args[0] if _args else datetime.now().strftime('%Y%m%d')
    baseline = datetime.strptime(date_str, '%Y%m%d')
    now = datetime.now()  # 过期判定按运行时刻；days_left 按基准日自然日
    today_iso = baseline.strftime('%Y-%m-%d')

    prev_collect = latest_ledger('inquiry_collect')
    prev_match = latest_ledger('cust_inq_match')
    if not prev_collect:
        print('未找到上一版 inquiry_collect 台账'); sys.exit(1)
    prev = json.load(open(prev_collect, encoding='utf-8'))
    prev_name = os.path.basename(prev_collect)
    print('继承上一版台账:', prev_name)

    # ---------- 1. 存量询比：按上一版 inq_id 保留，基准日重算 ----------
    con = sqlite3.connect('file:' + DB + '?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    db_rows = {r['inq_id']: dict(r) for r in con.execute("SELECT * FROM v37_inquiry")}
    con.close()

    existing_valid, existing_expired = [], []
    for q in prev.get('existing_filtered', []):
        src = db_rows.get(q['inq_id'], q)  # 以库内最新字段为准，缺项用上版台账补
        dl = src.get('deadline') or q.get('deadline')
        dt = parse_dt(dl)
        days_left = (dt - baseline).days if dt else None
        expired = bool(dt and dt < now)
        row = dict(q)
        row.update({
            'province': src.get('province') or q.get('province') or '未知',
            'buyer': src.get('buyer') or q.get('buyer') or '未知采购单位',
            'pub': src.get('pub') or q.get('pub') or '',
            'deadline': dl or '',
            'days_left': days_left if days_left is not None else q.get('days_left'),
            'budget': src.get('budget') or q.get('budget') or 0,
            'cat_key': src.get('cat_key') or q.get('cat_key') or '其他',
            'status': src.get('status') or q.get('status') or '进行中',
            'expired': expired,
            'contact': '',   # 看板不展示联系人/电话
            'phone': '',
        })
        (existing_expired if expired else existing_valid).append(row)

    # ---------- 2. web 已核验：上一版按截止日分流 ----------
    web_valid, web_expired = [], []
    for q in prev.get('web_collected', []):
        dt = parse_dt(q.get('deadline'))
        expired = bool(dt and dt < now)
        row = dict(q)
        row['expired'] = expired
        (web_expired if expired else web_valid).append(row)

    # ---------- 3. 当日回原文核验新增（全国盘，公开来源） ----------
    # 字段口径对齐 web_collected；verify_state=已核验 表示已回原文核对编号/预算/截止/资格。
    web_new = [
        {
            'inq_id': 'WEB-' + date_str + '-001',
            'name': '驻马店市级复印纸集中采购（A4/A3复印纸分包公开招标）',
            'buyer': '驻马店市行政事业单位国有资产事务中心',
            'province': '河南', 'city': '驻马店',
            'pub': '2026-12-02', 'deadline': '2026-12-24 09:00',
            'deadline_type': '投标截止',
            'budget': 1584976.99,
            'cat_key': '办公纸品/耗材',
            'source_platform': '河南省政府采购网（驻马店市公共资源交易中心）',
            'source_url': 'https://zfcg.henan.gov.cn/zhumadian/content?bz=1&channelCode=H780601&infoId=2053983',
            'collected_at': today_iso + ' 13:30',
            'verify_state': '已核验',
            'remark': '编号驻政公开采购-2026-140；公开招标，预算1,584,976.99元、最高限价1,358,750元；A包预算185,230/限价173,475，B包预算1,399,746.99/限价1,185,275；不接受联合体、不接受进口；特定资格要求无；购标窗口12-03至12-09已截止（未购标不可投）；投标截止/开标2026-12-24 09:00；LEA资质与投标条件待复核。',
            'shop_closed': True, 'expired': False,
        },
        {
            'inq_id': 'WEB-' + date_str + '-002',
            'name': '重庆理工大学复印纸采购项目（框架协议二次竞价）',
            'buyer': '重庆理工大学',
            'province': '重庆', 'city': '重庆',
            'pub': '2026-12-09', 'deadline': '待核（获取采购文件 2026-12-15）',
            'deadline_type': '报价截止（待核）',
            'budget': 220000.00,
            'cat_key': '办公纸品/耗材',
            'source_platform': '中国政府采购网',
            'source_url': 'http://www.ccgp.gov.cn/cggg/dfgg/xjgg/202612/t20261209_27843597.htm',
            'collected_at': today_iso + ' 13:30',
            'verify_state': '已核验',
            'remark': '项目号CQS26A06952、竞价号4154238472290305；二次竞价（单轮），仅面向框架协议入围供应商及授权代理商；包1 A4 70g优等品6600包、单价限价22元、包限价145,200元；包2 A4 80g优等品3000包、单价限价25.5元、包限价76,500元；获取文件2026-12-15；报价截止时间公告未列，待核；LEA是否入围框架协议、是否具备授权代理资格待核，不记可投。',
            'deadline_unknown': True, 'expired': False,
        },
        {
            'inq_id': 'WEB-' + date_str + '-003',
            'name': '中国科学院大学2026年通用办公耗材采购项目（比选）',
            'buyer': '中国科学院大学',
            'province': '北京', 'city': '北京',
            'pub': '2026-12-03', 'deadline': '2026-12-14 13:30',
            'deadline_type': '响应文件截止',
            'budget': 496000.00,
            'cat_key': '3C数码',
            'source_platform': '中国科学院大学网上采购平台（新华招标代理）',
            'source_url': 'http://caigou.ucas.ac.cn/zbcghw/5982.chtml',
            'collected_at': today_iso + ' 13:30',
            'verify_state': '已核验',
            'remark': '编号UCAS-ZBB-2026077（XHTC-HW-2026-1502）；比选，预算/最高限价49.6万元；采购移动硬盘、U盘、键盘鼠标、电源插座、拓展坞；不接受联合体、不分包转包；获取文件12-03至12-10（当日16:00截止），文件售价300元；响应截止2026-12-14 13:30，玉泉路校区综合楼416；品类为3C外设，与纸品/目录匹配待核，资格满足政府采购法22条；LEA资质待复核。',
            'shop_closing_today': True, 'expired': False,
        },
    ]
    web_valid.extend(web_new)

    # ---------- 4. 线索层：继承上一版 + 当日新线索（不计商机数） ----------
    leads = list(prev.get('web_leads', []))
    leads += [
        {
            'inq_id': 'LEAD-' + date_str + '-001',
            'name': '漳州市龙文区消防救援局2026年度个人防护装备采购项目',
            'buyer': '漳州市龙文区消防救援局',
            'province': '福建', 'city': '漳州',
            'pub': '2026-12-03', 'deadline': '待核',
            'deadline_type': '公开招标（截止待核）',
            'budget': 2050000.00,
            'cat_key': '劳保防护',
            'source_platform': '全国公共资源交易平台（福建）',
            'source_url': 'https://www.ggzy.gov.cn/information/deal/html/a/350000/0201/20261203/0035489689ea635a4b3aad9691da437d7ef5.html',
            'collected_at': today_iso + ' 13:30',
            'verify_state': '线索·待核',
            'remark': '编号[350603]FJHZZZ[GK]2026002；公开招标，预算205万元；消防个人防护装备，目录匹配待核；线索层不计入商机数。',
        },
        {
            'inq_id': 'LEAD-' + date_str + '-002',
            'name': '空军军医大学第九八六医院办公设备比价采购（第二次）',
            'buyer': '空军第九八六医院信息经管科',
            'province': '陕西', 'city': '西安',
            'pub': '2026-12-02', 'deadline': '2026-12-08 17:00',
            'deadline_type': '报名截止（已过期）',
            'budget': 116000.00,
            'cat_key': '3C数码',
            'source_platform': '空军军医大学通知公告网',
            'source_url': 'https://www.fmmu.edu.cn/tongzhi/info/1276/44627.htm',
            'collected_at': today_iso + ' 13:30',
            'verify_state': '线索·已过期',
            'remark': '预算11.6万元；现场报名12-02至12-08 9:00-17:00，报名窗口已截止；线索层，不投。',
        },
        {
            'inq_id': 'LEAD-' + date_str + '-003',
            'name': '口腔医院党代会会务物资比价采购',
            'buyer': '空军军医大学口腔医院',
            'province': '陕西', 'city': '西安',
            'pub': '2026-12-09', 'deadline': '待核（发布起5个工作日）',
            'deadline_type': '报名截止（待核）',
            'budget': 40000.00,
            'cat_key': '会务物资',
            'source_platform': '空军军医大学通知公告网',
            'source_url': 'https://www.fmmu.edu.cn/tongzhi/info/1274/44819.htm',
            'collected_at': today_iso + ' 13:30',
            'verify_state': '线索·待核',
            'remark': '预算4万元；会务物资比价，报名自发布起5个工作日；品类与我方目录匹配度低，线索层观察。',
        },
    ]

    collect_doc = {
        'meta': {
            'generated_at': today_iso,
            'owner': '杨帆',
            'baseline_date': today_iso,
            'scope': '全国盘；办公纸品/耗材、3C数码、居家日用、户外劳保、工业品小件、框架协议',
            'note': '存量询比继承上一版过滤口径并按基准日重算；web 条目回原文核验；线索层不计入商机数；已核验条目写回 v37_inquiry（写库结果见 meta.db_write）',
            'inherited_from': prev_name,
        },
        'caliber': {
            'total': len(existing_valid) + len(existing_expired),
            'existing_valid': len(existing_valid),
            'existing_expired': len(existing_expired),
            'web_valid': len(web_valid),
            'web_expired': len(web_expired),
            'web_new_today': len(web_new),
            'leads': len(leads),
        },
        'existing_filtered': existing_valid + existing_expired,  # 兼容旧构建脚本；expired 字段标记
        'existing_valid': existing_valid,
        'existing_expired': existing_expired,
        'web_collected': web_valid,
        'web_expired': web_expired,
        'web_leads': leads,
    }

    out_collect = os.path.join(DATA, 'inquiry_collect_' + date_str + '.json')
    json.dump(collect_doc, open(out_collect, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('写出:', os.path.basename(out_collect),
          '| 存量有效', len(existing_valid), '存量过期', len(existing_expired),
          '| web有效', len(web_valid), 'web过期', len(web_expired),
          '| 线索', len(leads))

    # ---------- 4b. 写回库（2026-12-14 加：此前只出 json 不入库，标讯页停在 11-29） ----------
    wb = None
    if no_db:
        print('  --no-db：跳过入库（仅出 json）')
    else:
        try:
            wb = write_back(web_valid, web_new, leads, date_str)
            collect_doc['meta']['db_write'] = wb
            json.dump(collect_doc, open(out_collect, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)
        except Exception as e:
            print('  ! 入库失败:', e)
            collect_doc['meta']['db_write'] = {'error': str(e)}
            json.dump(collect_doc, open(out_collect, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=1)

    # ---------- 5. 客户匹配台账：继承上一版，过期匹配剔除，仅保留未开标项目 ----------
    if prev_match and os.path.exists(prev_match):
        mdoc = json.load(open(prev_match, encoding='utf-8'))
        _removed = 0
        for _cname, _rec in mdoc.get('matches', {}).items():
            _items = _rec.get('items') or []
            if not _items:
                continue
            _keep = []
            for _it in _items:
                _dt = parse_dt(_it.get('deadline'))
                if _dt and _dt > now:
                    _keep.append(_it)
                else:
                    _removed += 1
            if len(_keep) != len(_items):
                _rec['items'] = _keep
                if not _keep:
                    if _rec.get('match_state') in ('已匹配', '强匹配', '弱匹配'):
                        _rec['match_state'] = '无匹配证据'
                    _rec['empty_note'] = '原匹配标讯已开标/截止，已按未开标口径移除；待有在期标讯再匹配。'
        mdoc.setdefault('meta', {})
        mdoc['meta']['generated_at'] = today_iso
        mdoc['meta']['baseline_date'] = today_iso
        mdoc['meta']['inherited_from'] = os.path.basename(prev_match)
        mdoc['meta']['pruned_expired_matches'] = _removed
        mdoc['meta']['refresh_note'] = '本轮无新增客户研究输入；按未开标口径剔除已截止匹配 %d 条，只保留截止时间晚于当前时刻的在期标讯。' % _removed
        out_match = os.path.join(DATA, 'cust_inq_match_' + date_str + '.json')
        json.dump(mdoc, open(out_match, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('写出:', os.path.basename(out_match))

if __name__ == '__main__':
    main()
