#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
炒饭看板 · 中台四步重建 + 验收编排

按顺序执行：预检 → 导快照 → 构建夜城 → 恢复可编辑首页 → 验收。
本脚本只编排既有业务脚本，不回写业务表、不提交 Git、不启动服务。

用法:
    python dashboard_refresh.py --root <中台根> --stage all
    python dashboard_refresh.py --root <中台根> --stage export
    python dashboard_refresh.py --root <中台根> --dry-run

退出码:
    0  全部阶段通过
    1  关键文件缺失或某阶段失败
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlga_root  # 根目录与解释器解析：--root/--python → MLGA_ROOT → .mlga_root → 默认

DEFAULT_ROOT = mlga_root.DEFAULT_ROOT
DEFAULT_PY = mlga_root.resolve_python()

STAGES = ["precheck", "export", "build", "edit", "verify"]

SCRIPTS = {
    "export": r"scripts\export_snapshot.py",
    "build": r"scripts\build_nightcity.py",
    "edit": os.path.join("scripts", "build_edit.py"),
    "verify": r"scripts\verify_nightcity.py",
}

ARTIFACTS = [
    r"data\snapshot.json",
    r"nightcity\data\snapshot.json",
    r"nightcity\dist\index.html",
    r"index.html",
]


def _run(cmd, label, dry_run):
    print("\n[%s] %s" % (label, " ".join(cmd)))
    if dry_run:
        print("  (dry-run，不执行)")
        return 0, ""
    proc = subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    out = proc.stdout or ""
    if out:
        for line in out.strip().splitlines():
            print("  | " + line)
    if proc.returncode != 0:
        print("  !! 阶段失败，退出码 %d" % proc.returncode, file=sys.stderr)
        if proc.stderr:
            print("  stderr:", proc.stderr.strip()[:500], file=sys.stderr)
        return proc.returncode, out
    return 0, out


def _privacy_check(out):
    """解析 verify 输出的隐私扫描项。宽正则会被公告编号/URL 数字误报，
    命中只作人工甄别提示；真实 contact/phone 键与联系人姓名/电话字段必须为零。"""
    def _num(pat):
        m = re.search(pat, out)
        return int(m.group(1)) if m else 0
    def _yes(pat):
        m = re.search(pat, out)
        return bool(m and m.group(1).strip().lower() == "true")
    phones = _num(r"phone-like matches:\s*(\d+)")
    fields = {
        "contact": _yes(r'field "contact" present:\s*(\w+)'),
        "phone": _yes(r'field "phone" present:\s*(\w+)'),
        "联系人": _yes(r"field 联系人 present:\s*(\w+)"),
        "联系电话": _yes(r"field 联系电话 present:\s*(\w+)"),
    }
    if phones or any(fields.values()):
        print("  隐私项待人工甄别: 宽正则命中 %d 个疑似号；字段标记 %s"
              % (phones, [k for k, v in fields.items() if v]))
        print("  甄别口径: 公告编号/URL 路径数字常误报；脚注与说明文案中的“联系人”不是字段。")
        print("  处置: 确认真实联系人姓名/电话或 contact/phone 键后剥离重建；不得带隐私上屏。")


def _sizes(root):
    out = []
    for rel in ARTIFACTS:
        p = os.path.join(root, rel.replace(chr(92), os.sep))
        out.append((rel, os.path.getsize(p) if os.path.isfile(p) else -1))
    return out


def main():
    ap = argparse.ArgumentParser(description="中台看板三连重建与验收编排")
    ap.add_argument("--root", default=None,
                    help="中台根目录（缺省按 MLGA_ROOT → .mlga_root → 默认路径解析）")
    ap.add_argument("--python", default=DEFAULT_PY, help="Python 解释器路径（缺省自动探测）")
    ap.add_argument("--stage", choices=STAGES + ["all"], default="all")
    ap.add_argument("--date", help="业务日期 YYYYMMDD（仅留痕用）")
    ap.add_argument("--dry-run", action="store_true", help="只打印计划，不执行子进程")
    args = ap.parse_args()

    root = mlga_root.resolve_root(args.root)
    if args.root:
        print("中台根解析为: %s" % root)

    if not mlga_root.is_mlga_root(root):
        print("错误: 目标目录不是完整中台根: %s" % root, file=sys.stderr)
        for f in mlga_root.missing_in(root):
            print("  缺失: %s" % f, file=sys.stderr)
        print("处置: 用 --root 指定正确中台根，或设 MLGA_ROOT / 写 .mlga_root", file=sys.stderr)
        return 1

    if not os.path.isfile(args.python):
        print("提示: 解释器不存在 %s，回退 %s" % (args.python, sys.executable))
        args.python = sys.executable

    root = os.path.abspath(root)
    os.environ["MLGA_ROOT"] = root
    stages = STAGES if args.stage == "all" else [args.stage]

    for stage in stages:
        if stage == "precheck":
            here = os.path.dirname(os.path.abspath(__file__))
            cmd = [args.python, os.path.join(here, "audit_freshness.py"), "--root", root]
            rc, _ = _run(cmd, "预检（只读）", args.dry_run)
            # 退出码 2 = 存在陈旧岗：给警告但不阻断重建；1 = 库/文件缺失，中断
            if rc not in (0, 2):
                return 1
            if rc == 2:
                print("  提示: 存在超过阈值未写入的岗位，重建前请人工确认新鲜度。")
            continue

        if args.stage == "all" and not args.dry_run:
            # 完整刷新与岗位发布共用锁和失败恢复逻辑。
            import publish_role
            if not publish_role.acquire_lock():
                print("检测到发布锁，稍后重试", file=sys.stderr)
                return 4
            try:
                ok, detail = publish_role.guarded_rebuild(args.python)
            finally:
                publish_role.release_lock()
            print(detail)
            if not ok:
                return 1
            break
        rel = SCRIPTS[stage]
        cmd = [args.python, os.path.join(root, rel.replace(chr(92), os.sep))]
        rc, out = _run(cmd, stage, args.dry_run)
        if rc != 0:
            return 1
        if stage == "verify" and not args.dry_run:
            _privacy_check(out)

    print("\n== 产物清单 ==")
    for rel, size in _sizes(root):
        print("  %-34s %s" % (rel, ("%d B" % size) if size >= 0 else "缺失"))

    print("\n后续手动步骤:")
    print("  1) 起服务: python <中台根>\\serve.py 8899 --bind 0.0.0.0 --directory <中台根>")
    print("  2) 浏览器实读关键数字，回台账逐项核对")
    print("  3) 归档 reports 下 md/html，验收通过后按 redlines.md 纪律提交 Git")
    return 0


if __name__ == "__main__":
    sys.exit(main())
