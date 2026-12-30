"""任务卡数字对账（v2.5.0，2026-12-14 加）。

为什么有这个脚本：
    发布闸门 v2.4.0 只查 result 里「有没有数字」，写「完成 999999 条」也能过。
    这是 lint，不是 test——它区分不了「对」和「错」。
    真正能把对错分开的检查是：任务卡声明 N 条 → 到它指向的产物文件里数一遍 → 不等就是 FAIL。

它做什么：
    1. 取当日 agent_tasks（可按 --role 过滤）；
    2. 从 result 里解析产物路径，逐个确认「文件存在、非空」；
    3. 从 result 里解析第一个数量声明（如「21 条」「92 单」）；
    4. 产物若是 JSON 数组（或含 items/rows/data 数组），数实际条目数并与声明比对；
    5. 输出对账表 + 退出码（有 FAIL 即 2），可被 verify_nightcity.py 复用。

明确不做的事：
    - 不猜业务口径。声明「92 单」而文件里是 92 个客户，不会替你判定谁对，只标 MISMATCH 让人看。
    - 不修改任何任务卡。它只判，不改。
"""
from pathlib import Path
import csv
import argparse
import datetime as dt
import json
import os
import re
import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'ops.db')

PATH_RE = re.compile(r'(?:[A-Za-z]:[\\/][^\s，。；、）)\]"\']+|(?:[\w\u4e00-\u9fa5_.\-]+[\\/]){1,}[\w\u4e00-\u9fa5_.\-]+\.(?:md|json|csv|tsv|xlsx|docx|pptx|txt|html|png|jpg|py|sql))')
QTY_RE = re.compile(r'(\d[\d,]*)\s*(条|单|户|张|行|项|份|个|批)')


def resolve(token):
    t = token.strip().strip('"').strip("'").replace('/', os.sep).replace(chr(92), os.sep)
    cands = [t]
    if not os.path.isabs(t):
        cands += [os.path.join(ROOT, t),
                  os.path.join(os.path.dirname(ROOT), t),
                  os.path.join(os.path.dirname(os.path.dirname(ROOT)), t)]
    for c in cands:
        try:
            if os.path.isfile(c) and os.path.getsize(c) > 0:
                return c
        except OSError:
            continue
    return None


def count_items(path):
    """能确定条目数就返回 (n, 口径说明)，确定不了返回 (None, 原因)。"""
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == '.json':
            d = json.loads(Path(path).read_text(encoding='utf-8-sig'))
            if isinstance(d, list):
                return len(d), 'JSON 数组元素'
            if isinstance(d, dict):
                for k in ('items', 'rows', 'records', 'data', 'tenders', 'customers', 'cards'):
                    v = d.get(k)
                    if isinstance(v, list):
                        return len(v), 'JSON .%s 元素' % k
                return None, 'JSON 为对象且无已知列表键'
            return None, 'JSON 顶层类型 %s' % type(d).__name__
        if ext in ('.csv', '.tsv'):
            with open(path, encoding='utf-8-sig', newline='') as stream:
                reader = csv.reader(stream, delimiter=',' if ext == '.csv' else '\t', strict=True)
                next(reader, None)
                return sum(1 for row in reader if any(row)), '表格记录数'
        if ext in ('.md', '.txt'):
            # md 的「条目数」不存在唯一口径（多表、表头、跨表），不猜，留给人工。
            return None, 'Markdown 无唯一条目口径，只验存在'
    except Exception as e:
        return None, '解析失败 %s' % e
    return None, '不支持的格式 %s' % ext


def reconcile(date_str=None, role=None, all_cards=False):
    date_str = date_str or dt.date.today().strftime('%Y%m%d')
    con = sqlite3.connect(Path(DB).resolve().as_uri()+'?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    sql = "select task_id, role, title, status, result from agent_tasks where strftime('%Y%m%d', coalesce(nullif(updated_at,''),created_at))=?"
    args = [date_str]
    if role:
        sql += " and role like ?"
        args.append(role + '%')
    rows = [dict(r) for r in con.execute(sql + " order by coalesce(nullif(updated_at,''),created_at) desc, rowid desc", args)]
    con.close()

    # 默认只看每岗当日最新一张：历史卡是既成事实，每天复检只会把红灯永久点亮，
    # 逼出「为消红条补写产物」的 gaming。要看全量用 --all。
    if not all_cards:
        keep, seen = [], set()
        for r in rows:
            key = r['role'][:2]
            if key in seen:
                continue
            seen.add(key)
            keep.append(r)
        rows = sorted(keep, key=lambda x: x['task_id'])

    out = []
    for r in rows:
        res = r.get('result') or ''
        art = [(t, resolve(t)) for t in PATH_RE.findall(res)]
        good = [a for a in art if a[1]]
        qty = QTY_RE.search(res)
        declared = int(qty.group(1).replace(',', '')) if qty else None
        unit = qty.group(2) if qty else ''

        verdict, detail = 'PASS', ''
        if r['status'] in ('已完成', '进行中', '跟踪中'):
            if not res:
                verdict, detail = 'FAIL', 'result 为空'
            elif not good:
                verdict, detail = 'FAIL', '无可核验产物（路径不存在或未给出）'
            elif declared is not None:
                counted = None
                for tok, real in good:
                    n, why = count_items(real)
                    if why.startswith('解析失败'):
                        verdict, detail = 'FAIL', why
                        break
                    if n is not None:
                        counted, cunit = n, why
                        break
                if verdict == 'FAIL':
                    pass
                elif counted is None:
                    verdict, detail = 'WARN', '产物存在，条目数无法自动复算（留人工）'
                elif counted == declared:
                    verdict, detail = 'PASS', '声明 %d %s = 实测 %d（%s）' % (declared, unit, counted, cunit)
                else:
                    verdict = 'MISMATCH'
                    detail = '声明 %d %s ≠ 实测 %d（%s）' % (declared, unit, counted, cunit)
            else:
                verdict, detail = 'WARN', '产物存在但未声明数量，无从复算'

        elif r['status'] != '阻断':
            verdict, detail = 'WARN', '状态未识别，需人工核查'
        else:
            verdict, detail = 'WARN', '已记录阻断，业务尚未完成'
        out.append({
            'task_id': r['task_id'], 'role': r['role'], 'title': r['title'],
            'status': r['status'], 'declared': declared, 'unit': unit,
            'artifacts': [a[1] or a[0] for a in art], 'verdict': verdict, 'detail': detail,
        })
    return out


def write_report(items, date_str):
    rep_dir = os.path.join(ROOT, 'reports')
    os.makedirs(rep_dir, exist_ok=True)
    path = os.path.join(rep_dir, 'task_reconcile_%s.md' % date_str)
    n_fail = sum(1 for i in items if i['verdict'] in ('FAIL', 'MISMATCH'))
    lines = ['# 任务卡对账 %s' % date_str, '',
             '生成时间 %s ｜ 任务卡 %d 张 ｜ FAIL/MISMATCH %d 张'
             % (dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), len(items), n_fail), '',
             '口径：声明数量取 result 里第一个「N 条/单/户/张/行/项/份」，实测数量取产物文件的可数条目。'
             '两者不等标 MISMATCH，不自动判谁错。', '',
             '| 任务 | 岗 | 结论 | 说明 |', '|---|---|---|---|']
    for i in items:
        lines.append('| %s %s | %s | **%s** | %s |'
                     % (i['task_id'], i['title'][:22], i['role'], i['verdict'], i['detail']))
    open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    return path, n_fail


def main():
    ap = argparse.ArgumentParser(description='任务卡数字对账（声明数量 vs 产物实测）')
    ap.add_argument('--date', default=None, help='YYYYMMDD，默认今天')
    ap.add_argument('--role', default=None, help='如 04，只看某岗')
    ap.add_argument('--quiet', action='store_true')
    ap.add_argument('--all', action='store_true', help='对账当日全部任务卡（默认只看每岗最新一张）')
    a = ap.parse_args()
    date_str = a.date or dt.date.today().strftime('%Y%m%d')

    items = reconcile(date_str, a.role, a.all)
    if not items:
        print('无任务卡（%s）' % date_str)
        return 0
    path, n_fail = write_report(items, date_str)

    if not a.quiet:
        print('| 任务 | 岗 | 结论 | 说明 |')
        print('|---|---|---|---|')
        for i in items:
            print('| %s | %s | %s | %s |' % (i['title'][:26], i['role'], i['verdict'], i['detail']))
    print('\n对账报告:', path)
    print('合计 %d 张，FAIL/MISMATCH %d 张' % (len(items), n_fail))
    return 2 if n_fail else 0


if __name__ == '__main__':
    sys.exit(main())
