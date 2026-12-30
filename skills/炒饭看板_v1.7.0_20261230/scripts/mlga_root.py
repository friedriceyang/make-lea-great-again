#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
炒饭看板 · 中台根目录与解释器解析（跨机器 / 跨 agent 平台通用）

解析优先级（先命中先用）：
1. 命令行 --root
2. 环境变量 MLGA_ROOT
3. 配置文件：<skill>/.mlga_root 或 当前目录/.mlga_root（单行，写中台根路径）
4. 已知默认路径（兼容老机器）

不写入任何业务数据，只做路径判定。
"""
import os
import sys
from pathlib import Path

DEFAULT_ROOT = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_CANDIDATES = [SKILL_DIR / ".mlga_root", Path.cwd() / ".mlga_root"]

# 中台必须具备的文件（缺任一即判定不是中台根）
REQUIRED = [
    "data/ops.db",
    "lib/store.py",
    "scripts/export_snapshot.py",
    "scripts/build_nightcity.py",
    "scripts/build_edit.py",
    "nightcity_edit/src/template.html",
    "scripts/verify_nightcity.py",
    "nightcity/src/template.html",
]


def _normalize(p):
    """规范化路径：去掉 BOM / 零宽字符 / 首尾引号与空白，再转绝对路径。

    Windows PowerShell 5.1 的 Set-Content -Encoding UTF8 会写 BOM，
    不剥离会让路径被 abspath 当成相对路径拼到当前目录前，形成错位路径。"""
    s = str(p)
    for bad in ("\ufeff", "\u200b", "\u200e", "\u200f", "\x00"):
        s = s.replace(bad, "")
    s = s.strip().strip('"').strip("'").strip()
    return os.path.abspath(os.path.expanduser(s))


def _from_config():
    for cfg in CONFIG_CANDIDATES:
        try:
            if cfg.is_file():
                raw = cfg.read_text(encoding="utf-8-sig").splitlines()
                if raw:
                    v = _normalize(raw[0]) if raw[0].strip() else ""
                    if v:
                        return v
        except (OSError, UnicodeDecodeError):
            continue
    return None


def is_mlga_root(path):
    """判断目录是否像中台根（必须文件齐全）。"""
    if not path or not os.path.isdir(path):
        return False
    return all(os.path.isfile(os.path.join(path, rel.replace("/", os.sep))) for rel in REQUIRED)


def missing_in(path):
    """返回缺失的必备文件列表，便于 doctor 报告。"""
    if not path or not os.path.isdir(path):
        return list(REQUIRED)
    return [rel for rel in REQUIRED
            if not os.path.isfile(os.path.join(path, rel.replace("/", os.sep)))]


def resolve_root(cli_root=None, strict=False):
    """按优先级解析中台根。strict=True 时非中台目录返回 None。"""
    for cand in (cli_root, os.environ.get("MLGA_ROOT"), _from_config(), DEFAULT_ROOT):
        if not cand:
            continue
        p = _normalize(cand)
        if is_mlga_root(p):
            return p
        if not strict:
            return p
    return None


def resolve_python(cli_python=None):
    """解析 Python 解释器：参数 → 当前解释器 → 已知路径 → PATH 里的 python/py -3。"""
    import shutil
    for cand in (cli_python, sys.executable,
                 r"C:\Program Files\Python312\python.exe",
                 r"C:\Program Files\Python311\python.exe"):
        if cand and os.path.isfile(cand):
            return cand
    for name in ("python", "python3", "py"):
        hit = shutil.which(name)
        if hit:
            return hit
    return sys.executable


def describe_env():
    """给 doctor 用的一段可读环境摘要。"""
    return {
        "python": sys.executable,
        "python_version": "%d.%d.%d" % sys.version_info[:3],
        "platform": sys.platform,
        "cwd": os.getcwd(),
        "skill_dir": str(SKILL_DIR),
        "MLGA_ROOT": os.environ.get("MLGA_ROOT", ""),
        "config_file": next((str(c) for c in CONFIG_CANDIDATES if c.is_file()), ""),
        "default_root": DEFAULT_ROOT,
    }


if __name__ == "__main__":
    r = resolve_root()
    print("中台根:", r)
    print("像中台:", is_mlga_root(r))
    miss = missing_in(r)
    if miss:
        print("缺失:", miss)
    print("Python:", resolve_python())
    for k, v in describe_env().items():
        print(f"  {k}: {v}")
