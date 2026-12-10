#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""serve.py 线上验收：gzip 解压后必须与原文件逐字节一致，未压缩路径亦一致；prepress 幂等。"""
import gzip
import hashlib
import http.client
import os
import sys
import time

MT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MT)
import serve  # noqa: E402


def fetch(path, want_gz):
    c = http.client.HTTPConnection("127.0.0.1", 8899, timeout=10)
    headers = {"Accept-Encoding": "gzip"} if want_gz else {"Accept-Encoding": "identity"}
    c.request("GET", path, headers=headers)
    r = c.getresponse()
    body = r.read()
    info = (r.status, r.getheader("Content-Encoding"), r.getheader("Content-Type"), len(body))
    c.close()
    return info, body


def check(path, disk_rel):
    disk = open(os.path.join(MT, disk_rel.replace("/", os.sep)), "rb").read()
    dsha = hashlib.sha256(disk).hexdigest()[:12]
    (gs, gce, gct, glen), gbody = fetch(path, True)
    (ns, nce, nct, nlen), nbody = fetch(path, False)
    gplain = gzip.decompress(gbody) if gce == "gzip" else gbody
    gsha = hashlib.sha256(gplain).hexdigest()[:12]
    nsha = hashlib.sha256(nbody).hexdigest()[:12]
    ratio = (glen / nlen * 100) if nlen else 0
    print("%-34s gz:%d CE=%-4s %8d B | raw:%d CE=%-5s %8d B | %.1f%% | gz_body_ok=%s raw_body_ok=%s"
          % (path, gs, gce or "-", glen, ns, nce or "-", nlen, ratio, gsha == dsha, nsha == dsha))
    return gsha == dsha and nsha == dsha


def main():
    ok = True
    for p, f in [("/", "index.html"),
                 ("/nightcity/dist/index.html", "nightcity/dist/index.html"),
                 ("/nightcity/data/snapshot.json", "nightcity/data/snapshot.json"),
                 ("/data/snapshot.json", "data/snapshot.json"),
                 ("/nightcity/data/fy.json", "nightcity/data/fy.json")]:
        ok &= check(p, f)
    # 404 与不存在路径
    (s, _, _, ln), _ = fetch("/__nope__", True)
    print("404 path status=%d len=%d" % (s, ln))
    # prepress 幂等：连跑两次，第二次应为 0 -> 0
    r1 = serve.prepress(MT, verbose=False)
    t0 = time.time()
    r2 = serve.prepress(MT, verbose=False)
    print("prepress run1=%d->%d  run2=%d->%d (%.3fs, 已新鲜的跳过)"
          % (r1[0], r1[1], r2[0], r2[1], time.time() - t0))
    print("RESULT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
