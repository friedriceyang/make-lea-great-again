# -*- coding: utf-8 -*-
import importlib.util, time
PKG = r"D:\makeleagreatagain\skills\炒炒军团岗位职责技能包_v2.11.0_20261224\scripts\pull_orders_cookie.py"
CFG = r"C:\Users\LEA\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.user_skills\g3-sale-order-export\config\account.json"
spec = importlib.util.spec_from_file_location("pull_orders_cookie", PKG)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
c = mod.G3OrderClient(CFG, salesperson_id=110, page_size=25); c.login()
for pg in range(53, 58):
    t, r = c._jd_page(pg)
    print("p25", pg, t, len(r), r[0].get("jdOrderId") if r else None, r[-1].get("jdOrderId") if r else None)
    time.sleep(0.3)