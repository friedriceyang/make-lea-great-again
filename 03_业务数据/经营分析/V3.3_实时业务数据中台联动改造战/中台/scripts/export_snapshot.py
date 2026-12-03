# -*- coding: utf-8 -*-
"""中台快照导出入口：任何岗位写入 SQLite 后执行本脚本，刷新 data/snapshot.json 与 data/data.js。"""
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"..","lib"))
from store import Store
s=Store(); snap=s.export_snapshot()
print("快照已导出：客户",len(snap["customers"]),"订单",len(snap["orders"]) if "orders" in snap else "-",
      "商机",len(snap["opportunities"]),"行动卡",len(snap["cards"]),"任务",len(snap["tasks"]),
      "告警",len(snap["alerts"]),"审批",len(snap["approvals"]))
