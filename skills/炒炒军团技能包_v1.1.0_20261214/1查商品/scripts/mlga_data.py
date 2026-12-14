#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
炒炒军团 · 共享资料库定位器（各技能统一调用，禁止写死路径）

解析顺序（先命中先用）：
1. 环境变量 MLGA_DATA（指向资料库根）
2. 配置文件：<仓库>/.mlga_data、~/.mlga_data（单行文本）
3. 内置默认：<仓库>/11_资料库
4. 常见候选目录扫描（D:/MLGA/资料库、C:/Users/<user>/Documents/资料库 等）
5. 交互选择：终端可交互时提示粘贴路径 / 直接拖入文件；非交互环境抛 DataNotFound，
   提示用 --data-root 或 MLGA_DATA 指定，绝不擅自编造假数据。

用法：
    import mlga_data
    mlga_data.price_mj()        # 军网价格体系表路径
    mlga_data.shops_xlsx()      # 店铺账户密码表（私有，不入库）
    mlga_data.out_dir("1查商品") # 产物目录（默认 <技能包>/output）
    mlga_data.prune_old(path, 7) # 删除 N 天前的产物

自检： python mlga_data.py --check
"""
import glob
import os
import sys
import time

DEFAULT_REPO = r"D:\makeleagreatagain"
DATA_DIRNAME = "11_资料库"

# 各资料的标准文件名（用通配匹配，容忍版本后缀与"（11月）"这类标注）
PATTERNS = {
    "price_mj": ("01_价格体系", ["天章纸品军网价格体系表*.xlsx"]),
    "price_std": ("01_价格体系", ["26财年天章标准产品库价格体系*.xlsx"]),
    "shops": ("02_店铺与账号", ["*店铺账户密码*.xlsx", "*店铺账户*.xlsx"]),
    "brand_expiry": ("03_商品资产", ["品牌品线到期.json"]),
    "report_all": ("04_订单与报备", ["*京东报备明细表*.xlsx", "*报备明细*.xlsx"]),
    "bi_presets": ("05_BI配置", ["annotate_presets.json"]),
}


class DataNotFound(RuntimeError):
    pass


# ---------------- 根目录解析 ----------------

def _clean(p):
    s = str(p)
    for bad in ("\ufeff", "\u200b", "\u200e", "\u200f", "\x00"):
        s = s.replace(bad, "")
    return s.strip().strip('"').strip("'").strip()


def _config_files():
    home = os.path.expanduser("~")
    return [os.path.join(DEFAULT_REPO, ".mlga_data"),
            os.path.join(home, ".mlga_data")]


def _read_config():
    for f in _config_files():
        try:
            if os.path.isfile(f):
                for line in open(f, encoding="utf-8-sig"):
                    v = _clean(line)
                    if v and not v.startswith("#"):
                        return os.path.abspath(os.path.expanduser(v))
        except OSError:
            continue
    return None


def _candidates():
    home = os.path.expanduser("~")
    yield os.path.join(DEFAULT_REPO, DATA_DIRNAME)
    yield os.path.join(r"D:\MLGA", "资料库")
    yield os.path.join(home, "Documents", "资料库")
    yield os.path.join(home, "资料库")
    yield os.path.join(r"D:\makeleagreatagain\11_资料库")


def _is_lib_root(p):
    """资料库根判定：有 01_价格体系 或 lib 子目录即认可（允许只建了一部分）。"""
    if not p or not os.path.isdir(p):
        return False
    return any(os.path.isdir(os.path.join(p, d))
               for d in ("01_价格体系", "02_店铺与账号", "03_商品资产", "lib"))


def data_root(cli=None, prompt=None):
    """资料库根。cli=命令行传入；prompt=交互提问的文案（None 用默认）。"""
    for cand in (cli, os.environ.get("MLGA_DATA"), _read_config()):
        if cand:
            p = os.path.abspath(os.path.expanduser(_clean(cand)))
            if _is_lib_root(p):
                return p
    for cand in _candidates():
        if _is_lib_root(cand):
            return cand
    # 走到这里说明没配：交互环境问用户，非交互直接抛错
    if os.environ.get("MLGA_NO_PROMPT") == "1" or not sys.stdin.isatty():
        raise DataNotFound(
            "找不到资料库。请设置环境变量 MLGA_DATA 指向资料库根"
            "（当前默认 %s），或用 --data-root 传入。"
            % os.path.join(DEFAULT_REPO, DATA_DIRNAME))
    print("未找到共享资料库。请把 11_资料库 文件夹拖进这个窗口，或粘贴其完整路径：")
    entered = _clean(input("> "))
    p = os.path.abspath(os.path.expanduser(entered))
    if not _is_lib_root(p):
        raise DataNotFound("这个路径不是资料库根：%s" % p)
    _remember(p)
    return p


def _remember(root):
    """把选定的根写回配置文件，下次不再问。"""
    try:
        path = os.path.join(DEFAULT_REPO, ".mlga_data")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(root + "\n")
        print("已记住资料库位置：%s" % path)
    except OSError:
        pass


# ---------------- 单个资料定位 ----------------

def _find(root, group, patterns):
    d = os.path.join(root, group)
    if not os.path.isdir(d):
        return None
    for pat in patterns:
        hits = [f for f in glob.glob(os.path.join(d, pat))
                if os.path.isfile(f) and not f.lower().endswith((".bak", ".tmp"))]
        if hits:
            return max(hits, key=os.path.getmtime)   # 同名多版本取最新
    return None


def find_quiet(key, cli=None):
    """静默定位：只查已有配置与候选目录，缺失返回 None，绝不触发交互提问。
    技能脚本在 import 阶段一律用这个，避免无终端环境被卡住。"""
    root = None
    for cand in (cli, os.environ.get("MLGA_DATA"), _read_config()):
        if cand:
            p = os.path.abspath(os.path.expanduser(_clean(cand)))
            if _is_lib_root(p):
                root = p
                break
    if not root:
        for cand in _candidates():
            if _is_lib_root(cand):
                root = cand
                break
    if not root:
        return None
    group, pats = PATTERNS[key]
    return _find(root, group, pats)


def lookup(key, cli=None, prompt=None):
    """按 key 取资料；缺失时可交互让用户拖入文件。"""
    group, pats = PATTERNS[key]
    root = data_root(cli=cli)
    hit = _find(root, group, pats)
    if hit:
        return hit
    if os.environ.get("MLGA_NO_PROMPT") == "1" or not sys.stdin.isatty():
        raise DataNotFound(
            "资料库缺少 %s（%s/%s）。请把文件放入该目录，或用 --%s 指定路径。"
            % (key, group, " 或 ".join(pats), key.replace("_", "-")))
    print("资料库缺少 %s。请把该文件拖进窗口（或粘贴完整路径）：" % key)
    entered = _clean(input("> "))
    p = os.path.abspath(os.path.expanduser(entered))
    if not os.path.isfile(p):
        raise DataNotFound("不是文件：%s" % p)
    dst = os.path.join(root, group, os.path.basename(p))
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        import shutil
        shutil.copy2(p, dst)
        print("已收录到资料库：%s" % dst)
    except OSError as e:
        print("收录失败（改用临时路径）：%s" % e)
        return p
    return dst


def price_mj(cli=None): return lookup("price_mj", cli)
def price_std(cli=None): return lookup("price_std", cli)
def shops_xlsx(cli=None): return lookup("shops", cli)
def brand_expiry(cli=None): return lookup("brand_expiry", cli)
def report_all(cli=None): return lookup("report_all", cli)
def bi_presets(cli=None): return lookup("bi_presets", cli)


def price_dir(cli=None):
    return os.path.dirname(price_mj(cli))


# ---------------- 产物目录与清理 ----------------

def skill_root(start=None):
    """技能包根：默认取调用脚本的上一级（scripts/ 的父目录）。"""
    start = start or sys.argv[0]
    return os.path.dirname(os.path.dirname(os.path.abspath(start)))


def out_dir(name=None, cli=None, fallback=None):
    """产物目录：--out 优先 → 环境 MLGA_OUT → <资料库>/07_产物/<技能> → 技能包/output。"""
    if cli:
        return os.path.abspath(os.path.expanduser(_clean(cli)))
    env = os.environ.get("MLGA_OUT")
    if env:
        return os.path.abspath(os.path.expanduser(_clean(env)))
    if name:
        try:
            p = os.path.join(data_root(), "07_产物", name)
            return p
        except DataNotFound:
            pass
    return fallback or os.path.join(skill_root(), "output")


def prune_old(target, days=7, dry_run=False):
    """删除 target 目录下 mtime 早于 days 天的文件（只删文件，不删目录）。"""
    if not target or not os.path.isdir(target):
        return 0, 0
    cutoff = time.time() - days * 86400
    n = size = 0
    for r, _, files in os.walk(target):
        for f in files:
            p = os.path.join(r, f)
            try:
                st = os.stat(p)
            except OSError:
                continue
            if st.st_mtime < cutoff:
                n += 1
                size += st.st_size
                if not dry_run:
                    try:
                        os.remove(p)
                    except OSError:
                        pass
    return n, size


# ---------------- 自检 ----------------

def check():
    print("== 资料库自检 ==")
    try:
        root = data_root()
        print("资料库根 :", root)
    except DataNotFound as e:
        print("资料库根 : 未解析 —", e)
        return 1
    ok = True
    for key in PATTERNS:
        try:
            p = lookup(key, cli=None)
            # lookup 在无交互时会抛错；这里直接 _find 避免触发提问
            p = _find(root, PATTERNS[key][0], PATTERNS[key][1])
            print("  %-14s %s" % (key, p or "缺失"))
            ok = ok and bool(p)
        except DataNotFound as e:
            print("  %-14s 缺失（%s）" % (key, e))
            ok = False
    return 0 if ok else 2


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    print("用法: python mlga_data.py --check")
