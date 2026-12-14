# -*- coding: utf-8 -*-
"""在副本上重建写前基线备份：移除本次入库的确定性新增，live ops.db 不触碰。"""
import sqlite3, os, shutil, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = r"D:\makeleagreatagain\03_业务数据\经营分析\V3.3_实时业务数据中台联动改造战\中台"
LIVE = os.path.join(BASE, "data", "ops.db")
BACKUP = os.path.join(BASE, "backup", "ops_pre_中台补数20261202.db")
SCRATCH = os.path.join(BASE, "backup", "_scratch_pre.db")

# 1) 从当前 live 复制副本
shutil.copy2(LIVE, SCRATCH)
c = sqlite3.connect(SCRATCH)

# 2) 确认本次新增可被精确识别
v_mine = c.execute("SELECT COUNT(*) FROM v37_orders WHERE batch_note LIKE '杨帆单人补齐批次20261202%'").fetchone()[0]
be_mine = c.execute("SELECT COUNT(*) FROM backend_monthly WHERE source LIKE '%·杨帆补齐20261202'").fetchone()[0]
al_mine = c.execute("SELECT COUNT(*) FROM audit_log WHERE task='中台补数20261202'").fetchone()[0]
print("副本中本次新增: v37", v_mine, "backend", be_mine, "audit", al_mine)
assert v_mine == 74, v_mine
assert be_mine == 6, be_mine

# 3) 移除新增
c.execute("DELETE FROM v37_orders WHERE batch_note LIKE '杨帆单人补齐批次20261202%'")
c.execute("DELETE FROM backend_monthly WHERE source LIKE '%·杨帆补齐20261202'")
c.execute("DELETE FROM audit_log WHERE task='中台补数20261202'")
c.commit()

# 4) 回退本次新增列（SQLite 3.35+ DROP COLUMN）
for col in ("status", "status_code", "batch_note"):
    cols = [r[1] for r in c.execute("PRAGMA table_info(v37_orders)")]
    if col in cols:
        c.execute(f"ALTER TABLE v37_orders DROP COLUMN {col}")
c.commit()

# 5) 核对基线
for t, exp in [("v37_orders", 2451), ("orders", 2221), ("backend_monthly", 27), ("audit_log", 472)]:
    n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(t, n, "期望", exp, "OK" if n == exp else "MISMATCH")
    assert n == exp, (t, n, exp)
cols = [r[1] for r in c.execute("PRAGMA table_info(v37_orders)")]
print("v37_orders 列:", cols)
c.close()

# 6) 替换为正式写前备份
shutil.copy2(SCRATCH, BACKUP)
os.remove(SCRATCH)
print("写前基线备份已落地:", BACKUP, "size:", os.path.getsize(BACKUP))

# 7) 复核 live 库未被改动
c = sqlite3.connect(LIVE)
for t, exp in [("v37_orders", 2525), ("orders", 2221), ("backend_monthly", 33), ("audit_log", 476)]:
    n = c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print("live", t, n, "期望", exp, "OK" if n == exp else "MISMATCH")
c.close()
