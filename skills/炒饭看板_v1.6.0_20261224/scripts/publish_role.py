#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
队员自助发布：谁干完活谁发布，不再等 00 统一重建。

按岗提交一张任务卡。使用 --role 00 至 06、--title、--result 和可选 --status。
填写结果时给出数量、当天真实产物路径与证据。单次失败只撤回本次写入。
依次导出快照、构建夜城、恢复可编辑首页、验收。HTTP 探测只作提示。
退出码 0 重建通过，2 输入或写库失败，3 构建失败，4 已有任务持锁。
"""
from pathlib import Path
import http.client
import tempfile
import shutil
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
    if v in ROLES or v in ROLES.values():
        return v[:2]
    for k, code in ALIAS.items():
        if k == v:
            return code
    return None


def now():
    return dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def acquire_lock():
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    try:
        with open(LOCK, 'x', encoding='utf-8') as out:
            out.write('%d %s\n' % (os.getpid(), now()))
    except FileExistsError:
        return False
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
    c = sqlite3.connect(Path(DB).resolve().as_uri() + '?mode=rw', uri=True, timeout=15)
    ids = []
    try:
        c.execute('BEGIN IMMEDIATE')
        for code in codes:
            role = ROLES[code]
            tid = 'TASK-%s-%s' % (code, stamp)
            # 同一分钟内重复发布时补序号，避免主键冲突
            n = 1
            while (c.execute('select 1 from agent_tasks where task_id=?', (tid,)).fetchone()
                   or c.execute('select 1 from audit_log where record_id=?', ('ROLE-' + tid[5:],)).fetchone()):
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
                ('ROLE-' + tid[5:], 'agent_tasks', 'PUBLISH',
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
    c = sqlite3.connect(Path(DB).resolve().as_uri() + '?mode=rw', uri=True, timeout=15)
    try:
        for tid in ids:
            c.execute('delete from agent_tasks where task_id=?', (tid,))
            c.execute("delete from audit_log where record_id=? and change_type='PUBLISH' "
                      "and table_name='agent_tasks'", ('ROLE-' + tid[5:],))
        c.commit()
    finally:
        c.close()


def rebuild(python, task_id=None):
    """四步重建：导出快照 → 构建夜城 → 恢复可编辑首页 → 验收。"""
    env = dict(os.environ)
    env['MLGA_ROOT'] = ROOT
    env['PYTHONUTF8'] = '1'
    steps = ['export_snapshot.py', 'build_nightcity.py', 'build_edit.py', 'verify_nightcity.py']
    out = []
    for s in steps:
        p = os.path.join(ROOT, 'scripts', s)
        if not os.path.isfile(p):
            return False, '缺少脚本 %s' % p
        cmd = [python, p]
        if s == 'verify_nightcity.py' and task_id:
            cmd.extend(['--published-task', task_id])
        r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True,
                           text=True, encoding='utf-8', errors='ignore', timeout=300)
        lines = (r.stdout or '').strip().splitlines()
        tail = [line for line in lines[:-2] if line.startswith('待人工核验')] + lines[-2:]
        out.append('%s → rc=%d %s' % (s, r.returncode, ' / '.join(tail)))
        if r.returncode != 0:
            return False, '\n'.join(out + [(r.stderr or '')[-400:]])
    return True, '\n'.join(out)


def http_ok(port=8899):
    connection = http.client.HTTPConnection('127.0.0.1', port, timeout=3)
    try:
        connection.request('GET', '/')
        return connection.getresponse().status == 200
    except (OSError, http.client.HTTPException):
        return False
    finally:
        connection.close()


def guarded_rebuild(python, task_id=None):
    """调用方持有发布锁。失败时还原两个版本、根首页和快照。"""
    names = ['data/snapshot.json', 'data/data.js', 'index.html', 'index_old.html',
             'reports/中台V3.4_20261215.html']
    for edition in ('nightcity', 'nightcity_edit'):
        names.extend(edition+'/'+part for part in ('data/fy.json', 'data/snapshot.json', 'dist/index.html'))
    names += [p+'.gz' for p in names]
    with tempfile.TemporaryDirectory(prefix='lea-rebuild-') as tmp:
        files = [(Path(ROOT)/name, Path(tmp)/str(i)) for i, name in enumerate(names)]
        for target, backup in files:
            if target.exists():
                shutil.copy2(target, backup)
        try:
            ok, detail = rebuild(python, task_id)
            if ok and 'id="btnEdit"' not in (Path(ROOT)/'index.html').read_text(encoding='utf-8'):
                ok, detail = False, '根首页缺少编辑入口'
        except (OSError, subprocess.SubprocessError, UnicodeError) as exc:
            ok, detail = False, str(exc)
        if not ok:
            for target, backup in files:
                if backup.exists():
                    shutil.copy2(backup, target)
                elif target.is_file():
                    target.unlink()
        return ok, detail


PATH_RE = re.compile(r'(?:[A-Za-z]:[\\/][^\s，。；、）)\]"\']+|(?:[\w\u4e00-\u9fa5_.\-]+[\\/]){1,}[\w\u4e00-\u9fa5_.\-]+\.(?:md|json|csv|tsv|xlsx|docx|pptx|txt|html|png|jpg|py|sql))')
QTY_RE = re.compile(r'(\d[\d,]*)\s*(条|单|户|张|行|项|份|个|批)')


def resolve_artifact(token):
    """把 result 里写的路径解析成真实文件。绝对路径、中台根相对、仓库根相对都试。"""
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

    if status not in ('已完成', '进行中', '跟踪中', '阻断'):
        bad.append('状态须为已完成、进行中、跟踪中或阻断')
    elif status == '阻断':
        if not r:
            bad.append('请记录阻断原因、解除人和解除条件')
    else:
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
                    fresh_hit = []
                if not fresh_hit:
                    bad.append('产物不是今天生成的：引用文件均为旧文件（mtime 非 %s）。'
                               '今天的卡必须指向今天动过的产物（reports/*_%s.md、work/%s/*）'
                               % (today, today, today))
    return bad


def main():
    ap = argparse.ArgumentParser(description='队员自助发布：写库 + 四步重建 + 验收')
    ap.add_argument('--role', required=True, help='00-06，也可写对应岗位名')
    ap.add_argument('--title', required=True, help='本次工作标题')
    ap.add_argument('--result', default='', help='结果摘要')
    ap.add_argument('--status', default='已完成', help='已完成/进行中/跟踪中/阻断')
    ap.add_argument('--python', default=sys.executable)
    ap.add_argument('--quiet', action='store_true')
    args = ap.parse_args()

    code = norm_role(args.role)
    if not code:
        print('错误: 无法识别岗位 %r，请按实际责任岗逐一发布 00-06' % args.role, file=sys.stderr)
        return 2
    codes = [code]

    # 深度作业标准闸门：不合格直接拒发（exit 2），不允许「发个巡检糊弄过去」
    probs = check_quality(args.title, args.result, args.status)
    if probs:
        print('发布被拒', *probs, sep='\n', file=sys.stderr)
        return 2

    if not os.path.isfile(DB) or not os.path.getsize(DB):
        print("缺少非空业务库，未发布", file=sys.stderr)
        return 2
    if not acquire_lock():
        print('检测到发布锁 %s，请核实进程。仅在确认原进程已退出后清理遗留锁' % LOCK, file=sys.stderr)
        return 4
    try:
        try:
            ids = write_db(codes, args.title, args.result, args.status)
        except sqlite3.Error as exc:
            print('写库失败', exc, file=sys.stderr)
            return 2
        if not args.quiet:
            print('已写库: %s' % ', '.join(ids))

        try:
            ok, detail = guarded_rebuild(args.python, ids[0])
        except Exception:
            undo_db(ids)
            raise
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
        live = 'HTTP 200' if http_ok() else 'HTTP 未确认 200，请实读页面'
        line = '本岗发布完成，七岗总验收另跑 | %s | %s | 快照 %s | %s' % (
            ', '.join(ROLES[c] for c in codes), args.title,
            meta.get('generated_at', '未知'), live)
        if args.quiet and '待人工核验' in detail:
            line += ' | 待人工核验'
        print(line if args.quiet else '\n' + line + '\n' + detail)
        return 0
    finally:
        release_lock()


if __name__ == '__main__':
    sys.exit(main())
