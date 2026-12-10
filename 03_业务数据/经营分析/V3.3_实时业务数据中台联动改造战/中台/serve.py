#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ChaoChao OPS 中台静态服务（标准库实现）

在 http.server 之上增加一层「预压缩传输」：
  - 对白名单内的可压缩静态文件，若存在同名 .gz 且不比原文件旧，且客户端
    接受 gzip，则直接发送 .gz，并补 Content-Encoding: gzip。
  - 任一条件不满足（.gz 缺失/过期/客户端不支持/读盘异常）时，自动回退到
    标准 SimpleHTTPRequestHandler 行为，与原 `python -m http.server` 完全一致。

用法（与原来保持兼容）：
  python serve.py 8899 --bind 0.0.0.0 --directory <中台根目录>
  python serve.py --prepress --directory <中台根目录>     # 只预压缩，不起服务
"""

import gzip
import os
import sys
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

# 只有这些扩展名走 .gz 旁路文件；媒体等二进制不走压缩，避免二次解压开销
COMPRESSIBLE = {".html", ".htm", ".js", ".json", ".css", ".svg", ".txt", ".md", ".map"}

# 预压缩白名单（相对 --directory 的路径）。中台首屏与数据文件都在这里；
# reports/ 下的视频素材不在此列，避免无谓 CPU。
PREPRESS_FILES = [
    "index.html",
    "legacy.html",
    "nightcity/dist/index.html",
    "nightcity/data/snapshot.json",
    "nightcity/data/fy.json",
    "nightcity/data/avatar.b64",
    "data/snapshot.json",
    "data/data.js",
]


def gzip_to_file(src, level=9, force=True):
    """把 src 压缩写入 src + '.gz'；返回 (原大小, 压缩大小)，跳过时返回 (0, 0)。

    force=False 时，若 .gz 严格新于原文件则跳过（同秒一律重压，宁可多压不可发旧数据）。
    """
    dst = src + ".gz"
    if not force and os.path.isfile(dst):
        try:
            if os.path.getmtime(dst) > os.path.getmtime(src):
                return 0, 0
        except OSError:
            pass
    with open(src, "rb") as f:
        raw = f.read()
    body = gzip.compress(raw, level)
    with open(src + ".gz", "wb") as f:
        f.write(body)
    return len(raw), len(body)


def prepress(root, verbose=True, force=False):
    total_raw = total_gz = 0
    for rel in PREPRESS_FILES:
        src = os.path.join(root, rel.replace("/", os.sep))
        if not os.path.isfile(src):
            if verbose:
                print("  skip (missing):", rel)
            continue
        try:
            raw, gz = gzip_to_file(src, force=force)
            if raw == 0 and gz == 0:
                if verbose:
                    print("  skip (fresh):  " + rel)
                continue
            total_raw += raw
            total_gz += gz
            if verbose:
                print("  %-34s %8d -> %7d B (%.1f%%)"
                      % (rel, raw, gz, (gz / raw * 100) if raw else 0))
        except Exception as e:
            print("  compress failed:", rel, e, file=sys.stderr)
    if verbose:
        if total_raw:
            print("prepress total %.1f%% of original (%d -> %d B)"
                  % (total_gz / total_raw * 100, total_raw, total_gz))
        else:
            print("prepress: nothing compressed")
    return total_raw, total_gz


class GzipStaticHandler(SimpleHTTPRequestHandler):
    server_version = "NightCityStatic/1.1"
    protocol_version = "HTTP/1.1"

    _use_gz = False

    # ---------- 选择是否发送 .gz 版本 ----------
    def _select_gz(self):
        """返回 (target_path_without_query, query) 或 None。任一前提不满足即返回 None。

        目录请求（如 `/`）按 http.server 的索引文件语义映射到 index.html，
        否则首屏根路径会漏掉压缩。
        """
        if "gzip" not in (self.headers.get("Accept-Encoding") or "").lower():
            return None
        parts = urlsplit(self.path)
        fs = self.translate_path(parts.path)
        if os.path.isdir(fs):
            idx = os.path.join(fs, "index.html")
            if not os.path.isfile(idx):
                return None
            fs = idx
            target = parts.path.rstrip("/") + "/index.html"
        elif os.path.isfile(fs):
            target = parts.path
        else:
            return None
        if os.path.splitext(fs)[1].lower() not in COMPRESSIBLE:
            return None
        gz = fs + ".gz"
        if not os.path.isfile(gz):
            return None
        # 预压缩产物过期（原文件更新过）就不再使用，保证数据永远是最新的
        try:
            if os.path.getmtime(gz) < os.path.getmtime(fs):
                return None
        except OSError:
            return None
        return target, parts.query

    def do_GET(self):
        self._use_gz = False
        try:
            picked = self._select_gz()
            if picked:
                target, query = picked
                self.path = target + ".gz" + (("?" + query) if query else "")
                self._use_gz = True
        except Exception:
            self._use_gz = False
        return super().do_GET()

    # ---------- 让 .gz 文件用原文件的 MIME 类型 ----------
    def guess_type(self, path):
        if self._use_gz and path.endswith(".gz"):
            return super().guess_type(path[:-3])
        return super().guess_type(path)

    # ---------- 补上压缩相关响应头（Content-Length 由 .gz 实际大小给出） ----------
    def end_headers(self):
        if self._use_gz:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        super().end_headers()


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("port", nargs="?", type=int, default=8899)
    ap.add_argument("--bind", default="0.0.0.0")
    ap.add_argument("--directory", default=None)
    ap.add_argument("--prepress", action="store_true", help="只生成 .gz，不起服务")
    args = ap.parse_args()

    root = os.path.abspath(args.directory or os.getcwd())

    if args.prepress:
        prepress(root)
        return

    # 启动前确保 .gz 是最新的（原文件更新过就重压，未变则跳过，启动不再全量重压）
    prepress(root, verbose=False)

    handler = partial(GzipStaticHandler, directory=root)
    httpd = ThreadingHTTPServer((args.bind, args.port), handler)
    print("NightCity static server on %s:%d  root=%s  (gzip enabled)"
          % (args.bind, args.port, root))
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("stopped")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
