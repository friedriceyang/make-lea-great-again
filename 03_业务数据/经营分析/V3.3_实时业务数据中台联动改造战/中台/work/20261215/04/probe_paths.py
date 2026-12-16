# -*- coding: utf-8 -*-
import json
CFG = r"D:\MLGA\extracted_package\user_skills\g3-sale-order-export\config\account.json"
with open(CFG, "r", encoding="utf-8") as f:
    cfg = json.load(f)
for k in ("site", "login_path", "order_path", "note"):
    print(k, "=", cfg.get(k))
