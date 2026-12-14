# -*- coding: utf-8 -*-
import subprocess, json, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PRES = "OP5rsOlQ7lKIiIdkVrRcfuZlnqg"
PAGES = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化\pages"

MAP = [
    ("page-01.xml", "pZZ"),
    ("page-02.xml", "pZE"),
    ("page-03.xml", "pZP"),
    ("page-04.xml", "pZK"),
    ("page-05.xml", "pZN"),
    ("page-06.xml", "pZQ"),
    ("page-07.xml", "pZU"),
    ("page-08.xml", "pZd"),
    ("page-09.xml", "pZx"),
    ("page-10.xml", "pZf"),
    ("page-11.xml", "pZw"),
    ("page-12.xml", "pZq"),
    ("page-13.xml", "pZk"),
    ("page-14.xml", "pZc"),
    ("page-15.xml", "pZC"),
    ("page-16.xml", "pZa"),
    ("page-17.xml", "pZj"),
]

only = sys.argv[1:] if len(sys.argv) > 1 else None

for fname, sid in MAP:
    if only and fname not in only:
        continue
    cmd = ["lark-cli", "slides", "+update-slide", "--no-lint",
           "--presentation", PRES, "--slide-id", sid,
           "--content", "@" + fname]
    p = subprocess.run(cmd, cwd=PAGES, capture_output=True, text=True, encoding="utf-8")
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    ok = False
    rev = None
    try:
        j = json.loads(out)
        ok = bool(j.get("ok"))
        rev = (j.get("data") or {}).get("revision_id")
    except Exception:
        j = None
    print(f"{fname} -> {sid} | ok={ok} rev={rev}")
    if not ok:
        print("STDOUT:", out[:1500])
        print("STDERR:", err[:1500])
        sys.exit(1)
print("ALL PUSHED")
