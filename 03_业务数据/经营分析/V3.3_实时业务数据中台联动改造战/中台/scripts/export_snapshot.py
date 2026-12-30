# -*- coding: utf-8 -*-
"""导出已有中台库。缺库、空库不建表，不覆盖上次产物。"""
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))
from store import Store, DB_PATH


class ExportStore(Store):
    """复用 Store 的导出逻辑，跳过写入端的建表和迁移。"""
    def __init__(self, connection):
        self.db_path = DB_PATH
        self.conn = connection
        self.conn.row_factory = sqlite3.Row


def main():
    db = Path(DB_PATH)
    try:
        if not db.is_file() or not db.stat().st_size:
            raise ValueError("缺少非空 data/ops.db，请在带库环境导出")
        with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True)) as conn:
            conn.execute("BEGIN")
            if not any(conn.execute("SELECT 1 FROM "+t+" LIMIT 1").fetchone()
                       for t in ("customers", "orders", "v37_orders", "opportunities")):
                raise ValueError("业务表为空，保留上次快照。请核查数据源")
            snap = ExportStore(conn).export_snapshot()
    except (sqlite3.Error, OSError, ValueError) as exc:
        print("快照导出失败", exc, file=sys.stderr)
        return 1
    print("快照已导出", "客户", len(snap["customers"]), "商机", len(snap["opportunities"]),
          "行动卡", len(snap["cards"]), "任务", len(snap["tasks"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
