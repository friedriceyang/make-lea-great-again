# -*- coding: utf-8 -*-
import subprocess, json, os, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

PRES = "OP5rsOlQ7lKIiIdkVrRcfuZlnqg"
ROOT = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130\v02_美化"
RB = os.path.join(ROOT, "readback")
os.makedirs(RB, exist_ok=True)

TARGETS = [
    ("pZZ", "rb-01.xml", ["炒炒军团", "AI 多岗销售作战小队", "15, 38, 52", "45, 212, 191"]),
    ("pZx", "rb-09.xml", ["1251.88", "2486", "85", "78.8", "1003.06", "53.87", "244, 246, 248"]),
    ("pZw", "rb-11.xml", ["1003.06", "129.05", "53.87", "52.90", "9.37", "3.63", "待验证"]),
]

for sid, fname, needles in TARGETS:
    cmd = ["lark-cli", "slides", "+xml-get", "--presentation", PRES,
           "--slide-id", sid, "--output", "./" + fname, "--json"]
    p = subprocess.run(cmd, cwd=RB, capture_output=True, text=True, encoding="utf-8")
    out = (p.stdout or "").strip()
    try:
        j = json.loads(out)
        ok = bool(j.get("ok"))
        rev = (j.get("data") or {}).get("revision_id")
    except Exception:
        ok, rev = False, None
    path = os.path.join(RB, fname)
    txt = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    missing = [n for n in needles if n not in txt]
    print(f"{sid} {fname} | ok={ok} rev={rev} bytes={len(txt)} missing={missing}")
