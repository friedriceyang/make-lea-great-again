#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
队员自助发布：谁干完活谁发布，不再等 00 统一重建。

每岗收工后跑这一条，就会：
  1) 把本次工作写进 agent_tasks（看板「Agent 监控」模块直接读这张表）
  2) 在 audit_log 留一条带 role 的发布记录（驱动各岗新鲜度）
  3) 自动跑三连重建：export_snapshot → build_nightcity → verify_nightcity
  4) 回报看板 HTTP 状态与数据截止时间

用法（在任意目录执行，路径自动推导）：
  python publish_role.py --role 01 --title "全国盘标讯采集" --result "新增 3 条，过期 4 条"
  python publish_role.py --role 05 --title "商机台账回填" --result "回填 62 条" --stage full
  python publish_role.py --role all --title "全员巡检" --result "六岗无阻断"

参数：
  --role    00/01/02/03/04/05/06 或 all（也可写岗位全称）
  --title   本次工作标题（必填，一行）
  --result  结果摘要（建议一行）
  --status  默认「已完成」，可选 进行中/跟踪中/阻断
  --only-db 只写库不重建（网络/算力紧张时用）
  --quiet   只输出一行结果
退出码：0 成功；2 写库失败；3 重建失败；4 已有发布在进行（锁未释放）
"""
import argparse
import datetime as dt
import json
import os
import re
import sqlite3
import subprocess
import sys
import time

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'ops.db')
SNAP = os.path.join(ROOT, 'data', 'snapshot.json')
LOCK = os.path.join(ROOT, 'data', '.publish.lock')

ROLES = {
    '00': '00杨炒饭', '01': '01杨炒面', '02': '02杨炒粉', '03': '03杨炒饼',
    '04': '04杨炒蛋', '05': '05杨炒锅', '06': '06杨炒勺',
}
ALIAS = {
    '杨炒饭': '00', '杨炒面': '01', '杨炒粉': '02', '杨炒饼': '03',
    '杨炒蛋': '04', '杨炒锅': '05', '杨炒勺': '06',
}


def norm_role(v):
    v = (v or '').strip()
    if v.lower() == 'all':
        return 'all'
    if v[:2] in ROLES:
        return v[:2]
    for k, code in ALIAS.items():
        if k in v:
            return code
    return None


def now():
    return dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def acquire_lock():
    if os.path.isfile(LOCK):
        try:
            age = time.time() - os.path.getmtime(LOCK)
            if age < 600:      # 10 分钟内视为有人正在发布
                return False
        except OSError:
            pass
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    with open(LOCK, 'w', encoding='utf-8') as f:
        f.write('%d %s\n' % (os.getpid(), now()))
    return True


def release_lock():
    try:
        os.remove(LOCK)
    except OSError:
        pass


def write_db(codes, title, result, status):
    """写 agent_tasks + audit_log；返回写入的任务号列表。"""
    ts = now()
    stamp = dt.datetime.now().strftime('%Y%m%d-%H%M')
    c = sqlite3.connect(DB, timeout=15)
    ids = []
    try:
        for code in codes:
            role = ROLES[code]
            tid = 'TASK-%s-%s' % (code, stamp)
            # 同一分钟内重复发布时补序号，避免主键冲突
            n = 1
            while c.execute('select 1 from agent_tasks where task_id=?', (tid,)).fetchone():
                n += 1
                tid = 'TASK-%s-%s-%d' % (code, stamp, n)
            c.execute(
                'insert into agent_tasks(task_id, role, title, status, result, related_cust,'
                ' related_card, source, created_at, updated_at)'
                ' values(?,?,?,?,?,?,?,?,?,?)',
                (tid, role, title, status, result, '', '', '队员自助发布', ts, ts))
            c.execute(
                'insert into audit_log(record_id, table_name, change_type, before_summary,'
                ' after_summary, role, task, changed_at, basis)'
                ' values(?,?,?,?,?,?,?,?,?)',
                ('ROLE-%s-%s' % (code, stamp), 'agent_tasks', 'PUBLISH',
                 '发布前无本次记录', '%s｜%s' % (title, result), role, title, ts,
                 '队员收工自助发布（publish_role.py）'))
            ids.append(tid)
        c.commit()
    finally:
        c.close()
    return ids


def undo_db(ids):
    """补偿事务：重建失败时回滚本次写入，避免库里留下"已完成"的假记录。"""
    if not ids:
        return
    c = sqlite3.connect(DB, timeout=15)
    try:
        for tid in ids:
            c.execute('delete from agent_tasks where task_id=?', (tid,))
            c.execute("delete from audit_log where record_id like ?",
                      ('ROLE-%-' + tid.split('-', 2)[-1] + '%',))
        c.commit()
    finally:
        c.close()


def rebuild(python):
    """三连重建：导出快照 → 构建看板 → 四道闸验收。"""
    env = dict(os.environ)
    env['MLGA_ROOT'] = ROOT
    steps = ['export_snapshot.py', 'build_nightcity.py', 'verify_nightcity.py']
    out = []
    for s in steps:
        p = os.path.join(ROOT, 'scripts', s)
        if not os.path.isfile(p):
            return False, '缺少脚本 %s' % p
        r = subprocess.run([python, p], cwd=ROOT, env=env, capture_output=True,
                           text=True, encoding='utf-8', errors='ignore', timeout=300)
        tail = (r.stdout or '').strip().splitlines()[-2:]
        out.append('%s → rc=%d %s' % (s, r.returncode, ' / '.join(tail)))
        if r.returncode != 0:
            return False, '\n'.join(out + [(r.stderr or '')[-400:]])
    return True, '\n'.join(out)


def http_ok(port=8899):
    import socket
    try:
        s = socket.create_connection(('127.0.0.1', port), timeout=3)
        s.close()
        return True
    except OSError:
        return False


PATH_RE = re.compile(r'(?:[A-Za-z]:[\\/][^\s，。；、）)\]"\']+|(?:[\w\u4e00-\u9fa5_.\-]+[\\/]){1,}[\w\u4e00-\u9fa5_.\-]+\.(?:md|json|csv|tsv|xlsx|docx|pptx|txt|html|png|jpg|py|sql))')
QTY_RE = re.compile(r'(\d[\d,]*)\s*(条|单|户|张|行|项|份|个|批)')


def resolve_artifact(token):
    """把 result 里写的路径解析成真实文件。绝对路径、中台根相对、仓库根相对都试。"""
    t = token.strip().strip('"').strip("'").replace('/', os.sep)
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


def check_quality(title, result, status):
    """深度作业标准 v2.5.0：从「查有没有数字」升级为「查产物在不在、数字对不对得上」。

    v2.4.0 是黑名单 + any(c.isdigit())：写「完成 999999 条」也能过，这是 lint 不是 test。
    v2.5.0 换白名单 + 可核验产物：result 必须指向真实存在、非空的产物文件；
    声明的数量由 reconcile_tasks.py 在 05 回填时与文件实数对账，对不上标 FAIL。
    文件不会撒谎，词会。依据：土豆姐评审 2026-12-14（黑名单会被 gaming）。
    """
    bad, warn = [], []
    t = (title or '').strip()
    r = (result or '').strip()

    if len(t) < 8:
        bad.append('标题过短（%d 字，至少 8 字）：写清对象+动作+数量' % len(t))
    if not any(c.isdigit() for c in t):
        bad.append('标题无数量：写成「核验 21 条并入 14 条」这种，别写「标讯巡检」')

    if status in ('已完成', '进行中'):
        if not r:
            bad.append('result 为空：已完成的任务必须写数量 + 产物路径 + 证据')
        else:
            if len(r) < 40:
                bad.append('result 过短（%d 字，至少 40 字）' % len(r))
            if not QTY_RE.search(r):
                bad.append('result 无数量声明（形如「21 条」「92 单」）：对账时无从复算')
            # 白名单：必须有真实存在的产物
            tokens = PATH_RE.findall(r)
            hit = [r for r in (resolve_artifact(x) for x in tokens) if r]
            if not hit:
                bad.append('result 里没有可核验产物：至少给一个真实存在的文件路径'
                           '（reports/*.md、work/*/*.json、data/*.json），路径必须存在且非空')
            else:
                # 只验「路径存在」不够：随手写个 README.md 也能过。产物必须落在当日目录，
                # 否则等于用旧文件冒充今天的交付物。这是 v1.5.0 自审补的第二道。
                # 判据用文件 mtime，不用文件名里的日期：文件名可以改，改动时间改不了。
                today = dt.datetime.now().strftime('%Y%m%d')
                try:
                    fresh_hit = [h for h in hit
                                 if dt.datetime.fromtimestamp(os.path.getmtime(h)).strftime('%Y%m%d') == today]
                except OSError:
                    fresh_hit = hit   # 取不到 mtime 就不拦，别让护栏自己崩''',1)
                if not fresh_hit:
                    bad.append('产物不是今天生成的：引用文件均为旧文件（mtime 非 %s）。'
                               '今天的卡必须指向今天动过的产物（reports/*_%s.md、work/%s/*）'
                               % (today, today, today))
    return bad


def main():
    ap = argparse.ArgumentParser(description='队员自助发布：写库 + 三连重建 + 验收')
    ap.add_argument('--role', required=True, help='00-06 或 all，也可写岗位名')
    ap.add_argument('--title', required=True, help='本次工作标题')
    ap.add_argument('--result', default='', help='结果摘要')
    ap.add_argument('--status', default='已完成', help='已完成/进行中/跟踪中/阻断')
    ap.add_argument('--python', default=sys.executable)
    ap.add_argument('--quiet', action='store_true')
    args = ap.parse_args()

    code = norm_role(args.role)
    if not code:
        print('错误: 无法识别岗位 %r，可用 00-06 / all' % args.role, file=sys.stderr)
        return 2
    codes = list(ROLES) if code == 'all' else [code]

    # 深度作业标准闸门：不合格直接拒发（exit 2），不允许「发个巡检糊弄过去」
    probs = check_quality(args.title, args.result, args.status)
    if probs:
        print('发布被拒（深度作业标准 v2.4.0）：', file=sys.stderr)
        for i, p in enumerate(probs, 1):
            print('  %d) %s' % (i, p), file=sys.stderr)
        print('\n示例 · 不合格: --title "标讯巡检" --result "已完成"', file=sys.stderr)
        print('示例 · 合格  : --title "核验21条公告并入库3条" --result "通过16/需更正1/无法核验4；库内741→755行"', file=sys.stderr)
        return 2

    if not acquire_lock():
        print('已有发布任务正在进行（锁 %s），本次跳过' % LOCK, file=sys.stderr)
        return 4
    try:
        ids = write_db(codes, args.title, args.result, args.status)
        if not args.quiet:
            print('已写库: %s' % ', '.join(ids))

        ok, detail = rebuild(args.python)
        if not ok:
            undo_db(ids)
            print('重建失败，已回滚本次写入（%s）:\n%s' % (', '.join(ids), detail),
                  file=sys.stderr)
            return 3

        meta = {}
        try:
            meta = json.load(open(SNAP, encoding='utf-8')).get('meta', {})
        except Exception:
            pass
        live = 'HTTP 200' if http_ok() else '服务未启动（8899 未监听）'
        line = '发布完成 | %s | %s | 快照 %s | %s' % (
            ', '.join(ROLES[c] for c in codes), args.title,
            meta.get('generated_at', '未知'), live)
        print(line if args.quiet else '\n' + line + '\n' + detail)
        return 0
    finally:
        release_lock()


if __name__ == '__main__':
    sys.exit(main())
