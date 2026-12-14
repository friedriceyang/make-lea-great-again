#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本评审输入包生成器（土豆姐 reviewer 的前置取证）

用途：每次版本号变更（vX.Y.Z）时先跑这一条，把「这一版到底改了什么」抓成可评审的事实，
      再交给土豆姐按 references/release-review.md 的 5 问出结论。
      评审不替代 G1–G4 验收闸：闸门判「数据对不对、能不能上屏」，评审判「机制该不该这么改」。

用法：
  python release_review.py --since 72623db
  python release_review.py --since v1.4.0 --version v1.5.0 --out reports/release_review_v1.5.0.md
  python release_review.py --since HEAD~1 --stdout

退出码：0 正常出包；2 缺少必要参数或 git 调用失败
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime

ROOT = os.environ.get('MLGA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _toplevel():
    """仓库根：交给 git 自己找，不靠层数硬推（中台嵌在 03_业务数据/…/ 里，层数会变）。"""
    try:
        r = subprocess.run(['git', '-C', ROOT, 'rev-parse', '--show-toplevel'],
                           capture_output=True, text=True, encoding='utf-8',
                           errors='ignore', timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ''
    except Exception:
        return ''


REPO = _toplevel() or ROOT

# 危险开关：出现即需在评审中交代理由
DANGER = ('only-db', 'only_db', 'force', 'skip', 'no-verify', 'no_verify',
          'bypass', 'ignore-check', 'unsafe')
# 断言写法：中台 verify 用 ok(...)，其它脚本用 assert
ASSERT_RE = re.compile(r'^\s*(?:ok\(|assert\s)')
COMMENT_RE = re.compile(r'^\s*#')


def git(*args, cwd=None):
    r = subprocess.run(['git', '-c', 'core.quotepath=false'] + list(args),
                       cwd=cwd or ROOT, capture_output=True,
                       text=True, encoding='utf-8', errors='ignore', timeout=60)
    if r.returncode != 0:
        raise RuntimeError('git %s 失败: %s' % (' '.join(args), (r.stderr or '').strip()[:200]))
    return r.stdout


def rev_exists(rev):
    try:
        git('rev-parse', '--verify', rev + '^{commit}')
        return True
    except RuntimeError:
        return False


def collect_files(since):
    """这一版改了哪些文件，按增删改分组。"""
    raw = git('diff', '--name-status', '%s..HEAD' % since)
    added, modified, deleted, renamed = [], [], [], []
    for line in raw.splitlines():
        parts = line.split('\t')
        if len(parts) < 2:
            continue
        st, path = parts[0], parts[-1]
        if st.startswith('A'):
            added.append(path)
        elif st.startswith('D'):
            deleted.append(path)
        elif st.startswith('R'):
            renamed.append((parts[1], parts[2]))
        else:
            modified.append(path)
    return {'added': added, 'modified': modified, 'deleted': deleted, 'renamed': renamed}


def count_asserts(path, rev=None):
    """统计某文件在 HEAD 或指定 rev 的断言条数。"""
    try:
        if rev:
            content = git('show', '%s:%s' % (rev, path))
        else:
            full = os.path.join(REPO, path)
            if not os.path.isfile(full):
                return None
            content = open(full, encoding='utf-8', errors='ignore').read()
    except (RuntimeError, FileNotFoundError):
        return None
    return sum(1 for ln in content.splitlines()
               if ASSERT_RE.search(ln) and not COMMENT_RE.match(ln))


def collect_assert_delta(since, files):
    """断言条数变化：只比对本版动过的、且含断言的脚本。"""
    out = []
    candidates = [p for p in (files['added'] + files['modified'])
                  if p.endswith('.py') and ('verify' in p or 'publish' in p or 'build' in p)]
    for p in candidates:
        before = count_asserts(p, since) or 0
        after = count_asserts(p) or 0
        if before != after:
            out.append({'file': p, 'before': before, 'after': after,
                        'delta': after - before})
    return out


def collect_new_flags(since):
    """扫描本版新增的可选参数与危险开关（后门检查）。"""
    diff = git('diff', '-U0', '%s..HEAD' % since)
    flags, dangers = [], []
    cur_file = None
    for line in diff.splitlines():
        if line.startswith('+++ b/'):
            cur_file = line[6:].strip()
            continue
        if not line.startswith('+') or line.startswith('+++'):
            continue
        code = line[1:]
        for m in re.finditer(r'add_argument\(\s*[\'"](-{1,2}[\w-]+)[\'"]', code):
            flags.append({'file': cur_file, 'flag': m.group(1)})
        for d in DANGER:
            if re.search(r'[\'"]-{1,2}%s[\'"]' % re.escape(d), code) or \
               re.search(r'if\s+args\.%s\b' % d.replace('-', '_'), code):
                dangers.append({'file': cur_file, 'pattern': d})
                break
    return flags, dangers


def collect_removed_logic(since):
    """这一版删掉的非空行数（删了什么，要交代）。"""
    diff = git('diff', '--numstat', '%s..HEAD' % since)
    total_del = 0
    hot = []
    for line in diff.splitlines():
        parts = line.split('\t')
        if len(parts) < 3:
            continue
        try:
            add, dele = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        total_del += dele
        if dele >= 10:
            hot.append({'file': parts[2], 'deleted': dele, 'added': add})
    hot.sort(key=lambda x: -x['deleted'])
    return total_del, hot[:10]


def collect_prev_todos():
    """读上一版评审留痕里未勾选的待办。"""
    rep = os.path.join(ROOT, 'reports')
    if not os.path.isdir(rep):
        return None, []
    arts = sorted([f for f in os.listdir(rep) if f.startswith('release_review_') and f.endswith('.md')])
    if not arts:
        return None, []
    latest = arts[-1]
    txt = open(os.path.join(rep, latest), encoding='utf-8', errors='ignore').read()
    todos = [ln.strip()[6:].strip() for ln in txt.splitlines()
             if ln.strip().startswith('- [ ]')]
    return latest, todos


def build_report(since, version):
    files = collect_files(since)
    asserts = collect_assert_delta(since, files)
    flags, dangers = collect_new_flags(since)
    del_total, del_hot = collect_removed_logic(since)
    prev_art, prev_todos = collect_prev_todos()
    subj = git('log', '--pretty=%h %s', '%s..HEAD' % since).strip().splitlines()

    now = datetime.now().strftime('%Y-%m-%d %H:%M')
    L = []
    L.append('# 版本评审输入包 · %s' % (version or '（未命名版本）'))
    L.append('')
    L.append('> 生成时间 %s ｜ 对比基线 `%s` ｜ 提交 %d 笔' % (now, since, len(subj)))
    L.append('> 本文件只提供事实，不含结论。结论由复审按 `references/release-review.md` 五问给出。')
    L.append('')

    L.append('## 一、本版改了什么')
    L.append('')
    L.append('| 类型 | 数量 | 文件 |')
    L.append('|---|---:|---|')
    for k, label in (('added', '新增'), ('modified', '修改'), ('deleted', '删除'), ('renamed', '改名')):
        v = files[k]
        if not v:
            continue
        names = ', '.join(('→ '.join(x) if isinstance(x, tuple) else x) for x in v[:6])
        L.append('| %s | %d | %s%s |' % (label, len(v), names, ' 等' if len(v) > 6 else ''))
    L.append('')
    if subj:
        L.append('提交：')
        for s in subj[:12]:
            L.append('- `%s`' % s)
        L.append('')

    L.append('## 二、问 1 的取证：纪律有没有落成断言')
    L.append('')
    if asserts:
        L.append('| 文件 | 改前 | 改后 | 增减 |')
        L.append('|---|---:|---:|---:|')
        for a in asserts:
            L.append('| %s | %d | %d | %+d |' % (a['file'], a['before'], a['after'], a['delta']))
        net = sum(a['delta'] for a in asserts)
        L.append('')
        L.append('**净变化：%+d 条断言**。%s' % (
            net, '—— 只加了文字没加断言，按五问第 1 条应打回。' if net <= 0 else ''))
    else:
        L.append('本版未改动含断言的脚本。若本版声称"加固了纪律"，需说明落在哪里。')
    L.append('')

    L.append('## 三、问 2 的取证：有没有新开后门')
    L.append('')
    if dangers:
        L.append('**发现危险开关 %d 处**，必须在评审中逐条交代理由：' % len(dangers))
        L.append('')
        L.append('| 文件 | 开关 |')
        L.append('|---|---|')
        for d in dangers:
            L.append('| %s | `%s` |' % (d['file'], d['pattern']))
        L.append('')
        L.append('> 判据：一条命令就能跳过的护栏，按"没有"处理。')
    else:
        L.append('未发现 `only-db` / `force` / `skip` / `bypass` 类旁路。')
    L.append('')
    if flags:
        L.append('新增可选参数共 %d 个（正常参数，仅供核对）：' % len(flags))
        L.append('')
        for f in flags[:15]:
            L.append('- `%s`  ← %s' % (f['flag'], f['file']))
        L.append('')

    L.append('## 四、问 4 的取证：新护栏绕得过去吗')
    L.append('')
    L.append('需要人工回答：跳过本版新增检查的最短路径是什么？几步？')
    L.append('')
    L.append('- 若答案是"改一行配置 / 加一个参数 / 注释掉一条断言"，按五问第 4 条视为没有护栏。')
    L.append('')

    L.append('## 五、问 5 的取证：删了什么')
    L.append('')
    L.append('本版共删除 **%d 行**。删除量最大的文件：' % del_total)
    L.append('')
    if del_hot:
        L.append('| 文件 | 删除 | 新增 |')
        L.append('|---|---:|---:|')
        for h in del_hot:
            L.append('| %s | %d | %d |' % (h['file'], h['deleted'], h['added']))
    else:
        L.append('无单文件删除超过 10 行的改动。')
    L.append('')
    if files['deleted']:
        L.append('整文件删除：')
        for p in files['deleted'][:20]:
            L.append('- `%s`' % p)
        L.append('')
        L.append('需交代：谁依赖它？删了之后引用是否已清理？')
        L.append('')

    L.append('## 六、问 3 的取证：上一版待办清了吗')
    L.append('')
    if prev_art is None:
        L.append('未找到历史评审留痕（首次评审）。')
    else:
        L.append('上一版评审：`%s`' % prev_art)
        if prev_todos:
            L.append('')
            L.append('未勾选待办 %d 条：' % len(prev_todos))
            for t in prev_todos:
                L.append('- [ ] %s' % t)
        else:
            L.append('')
            L.append('无未勾选待办。')
    L.append('')

    L.append('## 七、待复审结论')
    L.append('')
    L.append('按 `references/release-review.md` 五问逐条回答后，在下方给出唯一结论：')
    L.append('')
    L.append('- [ ] **放行** —— 可推、可上屏')
    L.append('- [ ] **带条件放行** —— 可推，但必须挂下列待办进下一版')
    L.append('- [ ] **打回** —— 机制欠债过重，改完再审；打回状态不得推 GitHub、不得上屏')
    L.append('')
    L.append('结论：')
    L.append('')
    L.append('必须补的动作（带条件放行/打回时填，每条写成可勾选项）：')
    L.append('')
    L.append('- [ ] ')
    L.append('')
    L.append('---')
    L.append('')
    L.append('## 附：机器验收结果（G1–G4，与评审互补）')
    L.append('')
    L.append('```')
    L.append('python "%s\\scripts\\verify_nightcity.py"' % ROOT)
    L.append('```')
    L.append('')
    L.append('把最后一行（`验收通过：N 项全 PASS` 或 `exit 2`）填在这里：')
    L.append('')
    L.append('```')
    L.append('（待填）')
    L.append('```')
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser(description='生成版本评审输入包（供复审按五问出结论）')
    ap.add_argument('--since', required=True, help='对比基线：commit / tag，如 72623db 或 v1.4.0')
    ap.add_argument('--version', default='', help='本版版本号，如 v1.5.0')
    ap.add_argument('--out', default='', help='写到指定文件；不给则打印到 stdout')
    ap.add_argument('--json', default='', help='额外输出一份结构化 JSON，便于脚本消费')
    args = ap.parse_args()

    if not rev_exists(args.since):
        print('错误: 基线 %r 不存在（git rev 无法解析）' % args.since, file=sys.stderr)
        return 2
    try:
        md = build_report(args.since, args.version)
    except RuntimeError as e:
        print('错误: %s' % e, file=sys.stderr)
        return 2

    if args.out:
        dst = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8', newline='\n').write(md)
        print('已生成评审输入包：%s（%d 字符）' % (dst, len(md)))
    else:
        sys.stdout.write(md)

    if args.json:
        files = collect_files(args.since)
        asserts = collect_assert_delta(args.since, files)
        flags, dangers = collect_new_flags(args.since)
        del_total, _ = collect_removed_logic(args.since)
        payload = {
            'version': args.version, 'since': args.since,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'files': {k: (v if k != 'renamed' else [list(x) for x in v]) for k, v in files.items()},
            'assert_delta': asserts,
            'assert_net': sum(a['delta'] for a in asserts),
            'new_flags': flags, 'danger_switches': dangers,
            'deleted_lines': del_total,
        }
        dst = args.json if os.path.isabs(args.json) else os.path.join(ROOT, args.json)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        json.dump(payload, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print('已生成 JSON：%s' % dst)
    return 0


if __name__ == '__main__':
    sys.exit(main())