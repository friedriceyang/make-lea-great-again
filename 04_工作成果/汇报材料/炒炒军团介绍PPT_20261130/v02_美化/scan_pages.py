# -*- coding: utf-8 -*-
import re, os, glob

SRC = r"D:\makeleagreatagain\04_汇报材料\炒炒军团介绍PPT_20261130"
files = sorted(glob.glob(os.path.join(SRC, "page-*.xml")), key=lambda p: int(re.search(r"page-(\d+)", p).group(1)))
for f in files:
    n = re.search(r"page-(\d+)", f).group(1)
    x = open(f, encoding="utf-8").read()
    styles = re.findall(r"<style><fill><fillColor color=\"([^\"]+)\"", x)
    types = re.findall(r"<shape type=\"([^\"]+)\"", x)
    fills = re.findall(r"<fill><fillColor color=\"([^\"]+)\"", x)
    has_table = "<table" in x
    has_line = "<line" in x
    from collections import Counter
    tc = Counter(types)
    print(f"--- p{n} | bg={styles} | table={has_table} line={has_line} | shapes={dict(tc)}")
    print("    fills:", dict(Counter(fills)))
