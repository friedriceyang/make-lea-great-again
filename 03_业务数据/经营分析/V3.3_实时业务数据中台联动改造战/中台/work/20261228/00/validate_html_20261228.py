# -*- coding: utf-8 -*-
import os, re
from html.parser import HTMLParser

REP = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台\reports"
FILES = ["01_标讯台账_20261228.html", "03_准入包_20261228.html", "晨间扫描_20261228.html", "商机更新_20261228.html", "上屏复查_20261228.html", "前沿资讯大屏更新_20261228.html"]
VOID = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}

class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack=[]; self.err=[]
    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
    def handle_endtag(self, tag):
        if tag in VOID: return
        if not self.stack or self.stack[-1] != tag:
            self.err.append("close %s but stack top %s" % (tag, self.stack[-1] if self.stack else None))
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag: self.stack.pop()
                if self.stack: self.stack.pop()
        else:
            self.stack.pop()

ok = True
for fn in FILES:
    p = os.path.join(REP, fn)
    s = open(p, encoding="utf-8").read()
    parser = P(); parser.feed(s)
    body = s.split("<body", 1)[-1]
    residue = []
    if "**" in body: residue.append("**")
    if "|---" in body: residue.append("|---")
    if re.search(r"<td>\s*</td>", body): residue.append("empty-td")
    status = "PASS" if (not parser.err and not parser.stack and not residue) else "FAIL"
    if status == "FAIL": ok = False
    print(status, fn, "size=%d" % len(s), "unclosed=%s" % parser.stack[:5], "err=%s" % parser.err[:3], "residue=%s" % residue)
raise SystemExit(0 if ok else 1)