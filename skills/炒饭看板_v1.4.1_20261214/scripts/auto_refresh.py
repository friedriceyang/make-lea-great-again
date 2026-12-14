#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
看板兜底自动刷新：库比快照新就重建，不新就什么都不做。

给「队员忘了发布」和「长时间没人动」兜底，保证看板始终跟得上库里的数据。
计划任务每 10 分钟跑一次即可（autorefresh.ps1 负责装）。

用法：
  python auto_refresh.py            # 检查一次，需要就重建
  python auto_refresh.py --force    # 忽略比较，直接重建
  python auto_refresh.py --dry-run  # 只判断不执行
退出码：0 无需刷新或刷新成功；3 重建失败
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'ops.db')
SNAP = os.path.join(ROOT, 'data', 'snapshot.json')
HTML = os.path.join(ROOT, 'nightcity', 'dist', 'index.html')


def age(p):
    try:
        return os.path.getmtime(p)
    except OSError:
        return 0


def main():
    ap = argparse.ArgumentParser(description='看板兜底自动刷新（库新于快照才重建）')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--python', default=sys.executable)
    ap.add_argument('--quiet', action='store_true')
    args = ap.parse_args()

    db_t, snap_t, html_t = age(DB), age(SNAP), age(HTML)
    if not db_t:
        print('错误: 找不到 %s' % DB, file=sys.stderr)
        return 3

    stale = args.force or snap_t < db_t or html_t < snap_t
    if not stale:
        if not args.quiet:
            print('无需刷新：快照与页面均不比库旧')
        return 0
    if args.dry_run:
        t_db = time.strftime('%m-%d %H:%M', time.localtime(db_t))
        t_snap = time.strftime('%m-%d %H:%M', time.localtime(snap_t))
        t_html = time.strftime('%m-%d %H:%M', time.localtime(html_t))
        print('需要刷新：db=%s snap=%s html=%s' % (t_db, t_snap, t_html))
        return 0

    env = dict(os.environ, MLGA_ROOT=ROOT)
    for s in ('export_snapshot.py', 'build_nightcity.py', 'verify_nightcity.py'):
        p = os.path.join(ROOT, 'scripts', s)
        r = subprocess.run([args.python, p], cwd=ROOT, env=env, capture_output=True,
                           text=True, encoding='utf-8', errors='ignore', timeout=300)
        if r.returncode != 0:
            print('重建失败于 %s:\n%s' % (s, (r.stderr or r.stdout)[-400:]), file=sys.stderr)
            return 3
        if not args.quiet:
            print('%s ok' % s)
    print('自动刷新完成：%s' % time.strftime('%Y-%m-%d %H:%M:%S'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
