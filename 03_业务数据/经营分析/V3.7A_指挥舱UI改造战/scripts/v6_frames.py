# -*- coding: utf-8 -*-
import cv2, os, numpy as np
from PIL import Image
src = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7A_指挥舱UI改造战\ref_video\ref.mp4"
out = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.7A_指挥舱UI改造战\ref_video"
cap = cv2.VideoCapture(src)
n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print("frames", n, "fps", round(fps,2), "size", w, h)
N = 8
for i in range(N):
    idx = int(n * i / (N-1))
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, frame = cap.read()
    if ok:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        Image.fromarray(frame).save(os.path.join(out, f"frame_{i}.jpg"), quality=85)
        print("saved", i)
cap.release()
