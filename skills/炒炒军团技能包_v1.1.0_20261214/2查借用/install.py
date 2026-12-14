# -*- coding: utf-8 -*-
r"""一键安装：复制 skills/2查借用 到技能目录，并把 <SCRIPTS> 替换为实际路径
用法: python install.py [技能目录]   不传则自动找（优先豆包工作区 .user_skills，其次 %USERPROFILE%\.tango\\<工作区>\skills）
"""
import os, shutil, sys, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(ROOT, "scripts")
SKILL = "2查借用"


def find_skills_dir():
    local = os.environ.get("LOCALAPPDATA", "")
    cands = []
    for app in ("DoubaoWork", "Doubao"):
        for dot in (".doubaowork", ".doubao"):
            p = os.path.join(local, app, "User Data", "Default", dot, "agent_mode", "workspace", ".user_skills")
            if os.path.isdir(p):
                cands.append(p)
    base = os.path.join(os.path.expanduser("~"), ".tango")
    if os.path.isdir(base):
        for ws in sorted(os.listdir(base)):
            d = os.path.join(base, ws, "skills")
            if os.path.isdir(d) and ws not in ("channels", "npm", "tmp"):
                cands.append(d)
    return cands[0] if cands else None


def main(target=None):
    if not os.path.exists(os.path.join(ROOT, "config.json")):
        shutil.copy(os.path.join(ROOT, "config.example.json"), os.path.join(ROOT, "config.json"))
        print("已生成 config.json，请填写 my_name 和 G采通账号后重新运行"); return
    target = target or find_skills_dir()
    if not target: print("找不到技能目录，请手动指定: python install.py <目录>"); return
    os.makedirs(target, exist_ok=True)
    dst = os.path.join(target, SKILL)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(os.path.join(ROOT, "skills", SKILL), dst)
    for f in glob.glob(os.path.join(dst, "*.md")):
        c = open(f, encoding="utf-8").read().replace("<SCRIPTS>", SCRIPTS)
        open(f, "w", encoding="utf-8").write(c)
    print("已安装:", dst, "\n重启后，直接说「2查借用 100xxxxxxxxxx」即可。")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
