# -*- coding: utf-8 -*-
import subprocess, os
BASE = os.path.dirname(os.path.abspath(__file__))
FF = r"C:\Users\LEA\DoubaoWork\tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Users\LEA\DoubaoWork\tools\ffmpeg\bin\ffprobe.exe"
style = ("FontName=Microsoft YaHei,FontSize=18,PrimaryColour=&HFFFFFF,"
         "OutlineColour=&H000000,BorderStyle=1,Outline=2,Shadow=0,"
         "Alignment=2,MarginV=30")
out = os.path.join(BASE, "炒炒军团_夜城中台介绍_20261210.mp4")
cmd = [FF, "-y", "-i", os.path.join(BASE, "video_silent.mp4"),
       "-i", os.path.join(BASE, "voice.m4a"),
       "-vf", f"subtitles=sub.srt:force_style='{style}'",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
       "-b:a", "192k", "-shortest", out]
r = subprocess.run(cmd, capture_output=True, text=True, cwd=BASE)
if r.returncode != 0:
    print("ERR:\n", r.stderr[-3000:]); raise SystemExit(1)
d = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                    "-of", "csv=p=0", out], capture_output=True, text=True)
print("OK ->", out)
print("duration =", d.stdout.strip())
