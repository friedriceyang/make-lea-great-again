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
    ('00', '编排六岗深跑并回填上屏',
     '六岗并行深跑+05回填：标讯入库14条(最新公告12-10)、A层10户画像、10张卡切入点补齐、12月在途92单风险清单、三层断点复盘；'
     '重建后验收通过，任务卡七岗全部上屏。'),
    ('01', '01标讯核验21条·新增3',
     '21条实抓核验：通过16、需更正1、无法核验4、失效0；今日新增3条；核验通过率16/21=76.2%；库内741行去重0重复；'
     '14条目标品类已入库v37_inquiry。'),
    ('02', 'A层10户客户研究画像',
     '10户A层待建档客户完成深度画像：可研究6户、信息不足1户、建议放弃3户；历史采购16.45万~120.17万、7~499单，'
     '沉默86~192天；2户有复印纸成交记录。'),
    ('03', '10张行动卡策略切入点补齐',
     '10张卡(P1 8/P2 2)entry全部补齐，产品方向锚定历史成交SKU，首触截止12-15~12-19；003/007/008/010缺SKU明细按待验证假设处理；'
     '已同步策略台账20261214。'),
    ('04', '12月在途92单交付风险清单',
     '在途92单/671,156.55元，与后台对账差额0；高风险14单、中风险25单、低风险53单；京东占在途金额65.2%；'
     '授权台账未建表、sku_checks 9条待核验。'),
    ('05', '回填口径核实与看板重算',
     '标讯14条入库(741→755,max pub 11-29→12-10)、10户画像回填、10张卡entry回填、5条交付告警；'
     'FY净额=正向+红冲一致，12月188单/112.54万三态合计对平。'),
    ('06', '1214复盘：三层断点致看板无新数据',
     '今日17条任务卡全为内部盘点/复算/快照，无外部执行证据；标讯21条web_valid+19线索未入库，台账停在11-29；'
     '108条匹配全挂3条隔离测试单；上屏代码修好但上游断供。'),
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