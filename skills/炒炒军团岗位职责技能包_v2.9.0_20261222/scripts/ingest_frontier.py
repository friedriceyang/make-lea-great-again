#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
前沿资讯回写器（01杨炒面 → 看板）

把 reports/热点_YYYYMMDD.json（六类：m/pp/c/y/o/g）合并进
nightcity/data/frontier.json，供 build_nightcity 打包上屏。

只写 frontier.json（先备份），不碰 ops.db、不改 index.html。

用法:
    python ingest_frontier.py                 # 全量扫描 reports/热点_*.json
    python ingest_frontier.py --from 20261211 --to 20261215
    python ingest_frontier.py --dry-run
    python ingest_frontier.py --keep-days 90 --max 200
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(BASE, "reports")
FRONTIER = os.path.join(BASE, "nightcity", "data", "frontier.json")

VALID_CATS = {"m", "pp", "c", "y", "o", "g"}
TRACKING = re.compile(r"^(utm_[a-z]+|spm|from|share_\w+|ref|sid)$", re.I)


def norm_url(u):
    """去协议/末尾斜杠/追踪参数，用于跨源去重。"""
    if not u:
        return ""
    u = str(u).strip()
    u = re.sub(r"^https?://", "", u, flags=re.I)
    u = u.split("#")[0]
    if "?" in u:
        head, qs = u.split("?", 1)
        keep = []
        for kv in qs.split("&"):
            k = kv.split("=", 1)[0]
            if k and not TRACKING.match(k):
                keep.append(kv)
        u = head + ("?" + "&".join(keep) if keep else "")
    return u.rstrip("/").lower()


def dedupe_key(item):
    k = norm_url(item.get("url"))
    if k:
        return k
    return "t:" + re.sub(r"\s+", "", str(item.get("title", "")))[:80].lower()


def parse_time(s):
    s = str(s or "").strip()
    for f in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    return datetime(1970, 1, 1)


def parse_date_key(path):
    m = re.search(r"热点_(\d{8})\.json$", os.path.basename(path))
    return m.group(1) if m else ""


def load_hot_items(path):
    data = json.load(open(path, encoding="utf-8"))
    items = data.get("items", []) if isinstance(data, dict) else data
    day = parse_date_key(path)
    out = []
    for it in items:
        cat = str(it.get("cat", "")).strip()
        if cat not in VALID_CATS:
            print("  ! 跳过未知分类 %r: %s" % (cat, str(it.get("title"))[:40]))
            continue
        t = str(it.get("time") or "").strip()
        if not re.match(r"^\d{4}-\d{2}-\d{2}", t):
            t = "%s-%s-%s" % (day[:4], day[4:6], day[6:]) if len(day) == 8 else t
        out.append({
            "title": str(it.get("title", "")).strip(),
            "cat": cat,
            "source": str(it.get("source", "")).strip(),
            "url": str(it.get("url", "")).strip(),
            "time": t,
            "summary": str(it.get("summary", "")).strip(),
            "content": str(it.get("content", "") or ""),
        })
    return out


def main():
    ap = argparse.ArgumentParser(description="热点 JSON → frontier.json 回写")
    ap.add_argument("--from", dest="d_from", default=None, help="起始日 YYYYMMDD")
    ap.add_argument("--to", dest="d_to", default=None, help="截止日 YYYYMMDD")
    ap.add_argument("--keep-days", type=int, default=90, help="只保留最近 N 天（默认 90）")
    ap.add_argument("--max", type=int, default=200, help="总条数上限（默认 200）")
    ap.add_argument("--dry-run", action="store_true", help="只报告不写入")
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(REPORTS, "热点_*.json")))
    files = [f for f in files if parse_date_key(f)]
    if args.d_from:
        files = [f for f in files if parse_date_key(f) >= args.d_from]
    if args.d_to:
        files = [f for f in files if parse_date_key(f) <= args.d_to]
    if not files:
        print("未找到匹配的热点 JSON（reports/热点_YYYYMMDD.json）")
        return 1
    print("扫描 %d 个热点文件: %s" % (len(files), ", ".join(os.path.basename(f) for f in files)))

    existing = []
    if os.path.exists(FRONTIER):
        existing = json.load(open(FRONTIER, encoding="utf-8"))
        if isinstance(existing, dict):
            existing = existing.get("items", [])
    print("frontier.json 现有 %d 条，最新 %s" % (
        len(existing), max((x.get("time", "") for x in existing), default="")))

    index = {}
    order = []
    for it in existing:
        k = dedupe_key(it)
        if k not in index:
            order.append(k)
        index[k] = it

    added = updated = 0
    for f in files:
        items = load_hot_items(f)
        day_added = 0
        for it in items:
            k = dedupe_key(it)
            if k in index:
                old = index[k]
                if (it["summary"] or "") != (old.get("summary") or "") or it["time"] != old.get("time"):
                    merged = dict(old)
                    merged.update({kk: vv for kk, vv in it.items() if vv})
                    merged.setdefault("content", old.get("content", "") or "")
                    index[k] = merged
                    updated += 1
                continue
            order.append(k)
            index[k] = it
            added += 1
            day_added += 1
        print("  %s: %d 条，新增 %d" % (os.path.basename(f), len(items), day_added))

    merged_items = [index[k] for k in order]
    merged_items.sort(key=lambda x: parse_time(x.get("time")), reverse=True)

    cutoff = datetime.now() - timedelta(days=args.keep_days)
    kept, dropped_old = [], 0
    for it in merged_items:
        if parse_time(it.get("time")) < cutoff:
            dropped_old += 1
            continue
        kept.append(it)
    if len(kept) > args.max:
        dropped_old += len(kept) - args.max
        kept = kept[:args.max]

    print("\n合计: 新增 %d ｜ 更新 %d ｜ 过期清理 %d ｜ 结果 %d 条" % (
        added, updated, dropped_old, len(kept)))
    print("首条: [%s] %s · %s · %s" % (
        kept[0]["cat"], kept[0]["title"][:50], kept[0]["source"], kept[0]["time"]) if kept else "空")
    print("末条: [%s] %s · %s" % (
        kept[-1]["cat"], kept[-1]["title"][:40], kept[-1]["time"]) if kept else "")

    if args.dry_run:
        print("\n--dry-run：未写入")
        return 0
    if added == 0 and updated == 0:
        print("\n无变化，不重写 frontier.json")
        return 0

    if os.path.exists(FRONTIER):
        bak = FRONTIER + ".bak_" + datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(FRONTIER, bak)
        print("备份: %s" % os.path.basename(bak))
    with open(FRONTIER, "w", encoding="utf-8") as fh:
        json.dump(kept, fh, ensure_ascii=False, indent=1)
    print("写入: %s（%d B）" % (FRONTIER, os.path.getsize(FRONTIER)))
    return 0


if __name__ == "__main__":
    sys.exit(main())