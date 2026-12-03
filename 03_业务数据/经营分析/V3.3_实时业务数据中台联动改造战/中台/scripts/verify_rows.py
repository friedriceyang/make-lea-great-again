# -*- coding: utf-8 -*-
import sqlite3, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db = os.path.join(base, "data", "ops.db")
c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
for t in ["orders", "v37_orders", "customers", "opportunities", "action_cards",
          "action_pool", "agent_tasks", "alerts", "approvals", "backend_monthly"]:
    n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(t, n)
