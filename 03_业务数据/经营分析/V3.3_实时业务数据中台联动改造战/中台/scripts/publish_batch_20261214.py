#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-14 岗位深跑批次：七岗各发布一条任务卡 → 三连重建 → 验收。

与 publish_role.py 的区别：一次写七岗（每岗标题/结论不同），只重建一次，
避免七次重建互相抢锁、拖慢看板。

用法：python publish_batch_20261214.py
退出码：0 成功；3 重建/验收失败（已回滚本次任务卡写入）
"""
import datetime as dt
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(HERE)
DB = os.path.join(ROOT, 'data', 'ops.db')
SNAP = os.path.join(ROOT, 'data', 'snapshot.json')
LOCK = os.path.join(ROOT, 'data', '.publish.lock')

import publish_role as PR  # noqa: E402  复用锁与三连重建

TASKS = [
    ('00', '收口 v2.5.0 闸门改造：24 张卡对账 22 张无产物',
     '闸门从「查有没有数字」改为「查产物存在+数字对账」：新增 reconcile_tasks.py 对账今日 24 张任务卡，'
     'FAIL/MISMATCH 22 张（旧闸门全部放过）；产物 reports\\task_reconcile_20261214.md（3,699 B）、'
     'reports\\release_review_v2.4.0_20261214.md。'),
    ('01', '核验 21 条标讯并入 7 条',
     '21 条逐条实抓原文核验：通过 16、需更正 1、无法核验 4、失效 0；入库 7 条，v37_inquiry 755→762 行，'
     'max pub 12-10→12-11；产物 work\\20261214\\01\\staging_tenders.json（21 条）、reports\\01_标讯台账_20261214.md。'),
    ('02', 'A层 10 户客户画像建档',
     '10 户 A 层待建档客户完成画像：可研究 6、信息不足 1、建议放弃 3；历史 16.45 万~120.17 万、7~499 单，'
     '沉默 86~192 天；产物 work\\20261214\\02\\staging_customers.json（10 户）、reports\\02_客户画像_20261214.md。'),
    ('03', '10 张行动卡切入点全补齐',
     '10 张卡（P1 8/P2 2）entry 全部补齐，首触截止 12-15~12-19；4 张缺 SKU 明细按待验证假设处理；'
     '产物 work\\20261214\\03\\staging_cards.json（10 张）、reports\\03_策略稿_20261214.md。'),
    ('04', '12 月在途 92 单交付风险清单',
     '在途 92 单 / 671,156.55 元，与后台对账差额 0；高风险 14 单、中风险 25 单、低风险 53 单；'
     '京东占在途金额 65.2%；产物 reports\\04_交付风险_20261214.md（33,063 B）、'
     'work\\20261214\\04\\staging_delivery.json。'),
    ('05', '标讯回填 762 行并复算三态口径',
     '标讯 755→762 行（max pub 12-11）、10 户画像与 10 卡 entry 落库、audit_log 留痕；'
     'FY 净额=正向+红冲一致，12 月 188 单三态合计对平；产物 reports\\task_reconcile_20261214.md、'
     'data\\inquiry_collect_20261214.json。'),
    ('06', '复盘 4 层断点：上游断供才是主线',
     '定位 4 层断点（采集 mode=ro 只读不入库／任务卡全是盘点／策略两套源不打通／匹配挂 3 条测试单），'
     '出 5 条硬检查清单；17/17 内部完成率不等于销售成功率；产物 reports\\06_复盘_20261214.md（14,379 B）。'),
]


def main():
    if not PR.acquire_lock():
        print('已有发布任务在进行（%s），本次退出' % LOCK, file=sys.stderr)
        return 4
    ts = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    stamp = dt.datetime.now().strftime('%Y%m%d-%H%M')
    ids = []
    con = sqlite3.connect(DB, timeout=30)
    try:
        # 闸门：批量发布同样受 check_quality 约束，不允许绕过（评审待办「绕过路径」的修复）
        blocked = []
        for code, title, result in TASKS:
            probs = PR.check_quality(title, result, '已完成')
            if probs:
                blocked.append('[%s] %s\n    - %s' % (code, title, '\n    - '.join(probs)))
        if blocked:
            print('批量发布被闸门拦下（未写库）：\n' + '\n'.join(blocked), file=sys.stderr)
            PR.release_lock()
            return 2

        for code, title, result in TASKS:
            role = PR.ROLES[code]
            tid = 'TASK-%s-%s' % (code, stamp)
            n = 1
            while con.execute('select 1 from agent_tasks where task_id=?', (tid,)).fetchone():
                n += 1
                tid = 'TASK-%s-%s-%d' % (code, stamp, n)
            con.execute(
                'insert into agent_tasks(task_id, role, title, status, result, related_cust,'
                ' related_card, source, created_at, updated_at) values(?,?,?,?,?,?,?,?,?,?)',
                (tid, role, title, '已完成', result, '', '', '岗位深跑批次·00编排', ts, ts))
            con.execute(
                'insert into audit_log(record_id, table_name, change_type, before_summary,'
                ' after_summary, role, task, changed_at, basis) values(?,?,?,?,?,?,?,?,?)',
                ('ROLE-%s-%s' % (code, stamp), 'agent_tasks', 'PUBLISH',
                 '发布前无本次记录', '%s｜%s' % (title, result), role, title, ts,
                 '岗位深跑批次发布（publish_batch_20261214.py）'))
            ids.append(tid)
        con.commit()
    except Exception as e:
        con.rollback()
        con.close()
        PR.release_lock()
        print('写库失败：%s' % e, file=sys.stderr)
        return 2
    con.close()

    ok, detail = PR.rebuild(sys.executable)
    if not ok:
        PR.undo_db(ids)
        print('重建/验收失败，已回滚本次任务卡：\n%s' % detail, file=sys.stderr)
        PR.release_lock()
        return 3

    meta = {}
    try:
        meta = json.load(open(SNAP, encoding='utf-8')).get('meta', {})
    except Exception:
        pass
    print('发布完成｜7 岗任务卡｜快照 %s｜%s' % (
        meta.get('generated_at', '未知'),
        'HTTP 200' if PR.http_ok() else '服务未启动'))
    print(detail)
    PR.release_lock()
    return 0


if __name__ == '__main__':
    sys.exit(main())