# -*- coding: utf-8 -*-
"""20261211 标讯池：承接 20261201 全量池。

本文件由 make_bids_chain.py 自动生成（勿手改；人工补核条目请写在
bids_auto_20261211.py 之外的新文件，避免被自动覆盖）。

当日新增条目一律由 `cand2bids.py` 从 `候选_当日_20261211.csv` 自动入池
（gen_wf2 §0a 调用），历史 `bids_auto_*.py` 亦按标题去重自动并入。

口径不变：
  - 采集源三道筛（公告类型 / 行业 / 区域）→ 自动入池 → 全量打标评级
  - 盲区类照入池照评级（如实呈现 C），仅标「处置建议＝盲区·不投」
  - 省外标一律移交全国线（10-29 用户口径），本省池不收录省外
  - 行业主体判定唯一口径 finjudge.is_fin()（10-30 建）
  - 评级唯一算法 levelreason.rate_lea()，人工结论只走 manual_grade 覆盖层
"""
from bids_20261201 import BIDS as _OLD
try:
    import nonproc as NP  # 2026-11-11 上游 B0：续存复检，拦住混入的非采购条目
    BIDS = [b for b in _OLD if not NP.is_nonproc(b.get("title", ""), b.get("atype", ""))]
except Exception:
    BIDS = list(_OLD)
