# -*- coding: utf-8 -*-
"""合成炒炒军团 × 夜城中台介绍视频：镜头拼接 + 配音 + 中文字幕烧录。"""
import json, os, re, subprocess, math, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(BASE, "frames")
AU = os.path.join(BASE, "audio")
CL = os.path.join(BASE, "clips")
os.makedirs(CL, exist_ok=True)
FF = r"C:\Users\LEA\DoubaoWork\tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Users\LEA\DoubaoWork\tools\ffmpeg\bin\ffprobe.exe"

MAN = json.load(open(os.path.join(BASE, "tts_manifest.json"), encoding="utf-8"))

def dur_of(p):
    r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())

# ---------- 1. 生成镜头清单（段内多帧均分） ----------
shots = []  # (img, dur, audio_mp3)
for seg in MAN:
    d = seg["duration"]
    n = len(seg["frames"])
    ad = os.path.join(AU, seg["id"] + ".mp3")
    per = d / n
    for f in seg["frames"]:
        shots.append((f, per, ad))

# ---------- 2. 生成 SRT 字幕（段内按句号/分号切句，字数占比分配时长） ----------
def srt_time(t):
    if t < 0: t = 0
    h = int(t // 3600); m = int((t % 3600) // 60); s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def split_sent(text):
    parts = re.split(r"(?<=[。；！？])", text)
    return [p.strip() for p in parts if p.strip()]

srt_lines = []
idx = 1
cursor = 0.0
for seg in MAN:
    d = seg["duration"]
    sents = split_sent(seg["text"])
    weights = [max(1, len(s)) for s in sents]
    tot = sum(weights)
    t = cursor
    for s, w in zip(sents, weights):
        sd = d * w / tot
        srt_lines.append(f"{idx}\n{srt_time(t)} --> {srt_time(t+sd)}\n{s}\n")
        idx += 1
        t += sd
    cursor += d

with open(os.path.join(BASE, "sub.srt"), "w", encoding="utf-8") as f:
    f.write("\n".join(srt_lines))

# ---------- 3. 逐镜头生成无声 mp4 ----------
def is_long(img):
    p = os.path.join(FR, img)
    r = subprocess.run([FP, "-v", "error", "-select_streams", "v:0",
                         "-show_entries", "stream=width,height", "-of", "csv=p=0", p],
                        capture_output=True, text=True).stdout.strip()
    w, h = r.split(",")
    return int(w) >= 1500 and int(h) > 1200

clip_list = []
for i, (img, dur, _ad) in enumerate(shots):
    out = os.path.join(CL, f"clip_{i:03d}.mp4")
    src = os.path.join(FR, img)
    if is_long(img):
        vf = (f"scale=1920:-2,crop=1920:1080:0:"
              f"y='(in_h-1080)*min(t/{dur:.3f}\\,1)',setsar=1,fps=30,format=yuv420p")
    else:
        vf = ("scale=1920:1080:force_original_aspect_ratio=decrease,"
              "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,"
              "fps=30,format=yuv420p")
    cmd = [FF, "-y", "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}",
           "-i", src, "-vf", vf, "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    clip_list.append(out)

# concat 镜头
with open(os.path.join(CL, "list.txt"), "w", encoding="utf-8") as f:
    for c in clip_list:
        f.write(f"file '{c.replace(chr(92), '/')}'\n")

silent = os.path.join(BASE, "video_silent.mp4")
subprocess.run([FF, "-y", "-f", "concat", "-safe", "0", "-i",
                os.path.join(CL, "list.txt"), "-c", "copy", silent],
               check=True, capture_output=True, text=True)

# ---------- 4. 拼接配音（concat filter，避免 mp3 demuxer 兼容问题） ----------
cmd = [FF, "-y"]
for seg in MAN:
    cmd += ["-i", os.path.join(AU, seg["id"] + ".mp3")]
n = len(MAN)
cmd += ["-filter_complex", f"concat=n={n}:v=0:a=1",
        "-c:a", "aac", "-b:a", "192k", os.path.join(BASE, "voice.m4a")]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print("AUDIO ERR:\n", r.stderr[-2000:]); raise SystemExit(1)
voice = os.path.join(BASE, "voice.m4a")

# ---------- 5. 合并 + 字幕烧录 ----------
out = os.path.join(BASE, "炒炒军团_夜城中台介绍_20261210.mp4")
style = ("FontName=Microsoft YaHei,FontSize=22,PrimaryColour=&HFFFFFF,"
         "OutlineColour=&H000000,BorderStyle=1,Outline=2,Shadow=0,"
         "Alignment=2,MarginV=46")
cmd = [FF, "-y", "-i", silent, "-i", voice,
       "-vf", f"subtitles=sub.srt:force_style='{style}'",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
       "-b:a", "192k", "-shortest", out]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    print("FFMPEG ERR:\n", r.stderr[-3000:])
    raise SystemExit(1)

print("OK ->", out)
print("duration =", dur_of(out))
