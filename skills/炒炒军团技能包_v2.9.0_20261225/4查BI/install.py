# -*- coding: utf-8 -*-
"""4查BI 一键安装：把 skills/4查BI 复制到智能体技能目录，并把 <SCRIPTS> 替换为本包 scripts 的绝对路径。
用法: python install.py            自动探测 DoubaoWork / Doubao 的 .user_skills
      python install.py <技能目录>  手动指定
"""
import os, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(ROOT, "scripts")
NAME = "4查BI"


def candidates():
    home = os.path.expanduser("~")
    out = []
    for brand in ("DoubaoWork", "Doubao"):
        base = os.path.join(home, "AppData", "Local", brand, "User Data", "Default",
                            ".doubaowork" if brand == "DoubaoWork" else ".doubao",
                            "agent_mode", "workspace", ".user_skills")
        if os.path.isdir(base):
            out.append(base)
    return out


def install(target):
    src = os.path.join(ROOT, "skills", NAME)
    dst = os.path.join(target, NAME)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    skill_md = os.path.join(dst, "SKILL.md")
    text = open(skill_md, encoding="utf-8").read().replace("<SCRIPTS>", SCRIPTS)
    open(skill_md, "w", encoding="utf-8").write(text)
    print("已安装:", dst)


def main():
    if len(sys.argv) > 1:
        targets = [sys.argv[1]]
    else:
        targets = candidates()
    if not targets:
        print("找不到技能目录，请手动指定: python install.py <目录>")
        return
    for t in targets:
        install(t)
    print("依赖检查: pip install playwright && python -m playwright install chromium")
    print("装完重启客户端，说「查询BI最新数据」即可。")


if __name__ == "__main__":
    main()
