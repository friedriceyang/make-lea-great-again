# -*- coding: utf-8 -*-
import re, io, sys, os, subprocess, tempfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(base, "index.html"), encoding="utf-8").read()
blocks = re.findall(r"<script>(.*?)</script>", html, re.S)
print("inline script blocks:", len(blocks))
js = "\n;\n".join(blocks)
tmp = os.path.join(tempfile.gettempdir(), "mlga_inline_check.js")
open(tmp, "w", encoding="utf-8").write(js)
r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
print("node check rc:", r.returncode)
if r.stderr:
    print(r.stderr)
