"""七岗发布回归测试。所有写入都发生在临时中台，禁止使用线上业务库。"""
from datetime import date, timedelta
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "lib"))
from store import Store


class RoleFlow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="lea-模拟中台-")
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name)
        self.day = date.today()
        self.date = self.day.strftime("%Y%m%d")
        self.db = root / "data/ops.db"
        self.db.parent.mkdir()
        self.snap = root / "data/snapshot.json"
        for name in ("scripts", "lib", "nightcity/src", "nightcity_edit/src"):
            shutil.copytree(SOURCE/name, root/name, ignore=shutil.ignore_patterns("__pycache__"))
        self.put("data/snapshot.json", {"previous": 1})

    def put(self, rel, value):
        f = self.root/rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def call(self, script, *args, expected=0):
        cmd = [sys.executable, str(self.root/"scripts"/(script+".py")), *args]
        p = subprocess.run(cmd, cwd=self.root, env=dict(os.environ, MLGA_ROOT=str(self.root),
                           PYTHONUTF8="1"), capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(p.returncode, expected, (p.stdout+p.stderr)[-1800:])
        return p.stdout

    def init(self):
        c = Store(str(self.db)).conn
        c.executescript("""
        CREATE VIEW v_src_v37_rows AS SELECT sum(amount) row_amt FROM v37_orders;
        CREATE VIEW v_src_orders_neg AS SELECT coalesce(sum(amt),0) negative FROM orders WHERE amt<0;
        INSERT INTO customers(cust_id,name,amt_wan,orders) VALUES('a','模拟客户',1,1);
        """)
        c.executemany("INSERT INTO v37_orders(order_code,source,customer_name,order_date,period,amount,sku) "
                      "VALUES('demo','JD京东','模拟客户',?,?,10000,?)",
                      [(str(self.day),str(self.day)[:7],x) for x in ("A","B")])
        c.commit()
        c.close()
        for label in ("customer_strategy","customer_roster","cust_inq_match"):
            self.put("data/"+label+"_"+self.date+".json", {})
        entries = [{"name":"模拟标讯"+str(i),"budget":100,"deadline":x} for i,x in enumerate(
            [str(self.day-timedelta(days=1))+" 10:00",str(self.day+timedelta(days=1))+" 10:00","待定"])]
        self.put("data/inquiry_collect_"+self.date+".json", {"existing_filtered":entries})
        self.put("nightcity/data/frontier.json", [{"title":"模拟资讯 ]","time":str(self.day)+" 08:01"}])
        self.put("nightcity/data/daily_push.json", {"items":[{"date":str(self.day),"title":"演示课程",
            "summary":"演示","body_html":"模拟内容"*30,"questions":["一","二","三"],
            "references":[{"url":"https://example.org"}]}]})
        self.put("reports/demo.json", [{"name":"演示"}])

    def publish(self, code, n=1, expected=0):
        self.call("publish_role","--role",code,"--title","核验模拟项目并记录1条",
                  "--result",str(n)+"条模拟记录，产物 reports/demo.json 已核对来源、截止时间、数量和下一步处理条件，仅供测试。",
                  expected=expected)

    def test_missing_empty_and_unseeded(self):
        for state in ("missing","zero","initialized"):
            if state == "zero":
                self.db.touch()
            if state == "initialized":
                Store(str(self.db)).conn.close()
            self.call("export_snapshot", expected=1)
            self.assertEqual(json.loads(self.snap.read_text()), {"previous":1})
            if state == "missing":
                self.assertFalse(self.db.exists())

    def test_multirole(self):
        self.init()
        self.publish("01")
        self.call("verify_nightcity",expected=2)
        previous = {f:f.read_bytes() for f in (self.snap, self.root/"index.html", self.root/"nightcity/dist/index.html")}
        self.publish("02",2,expected=3)
        for path,content in previous.items():
            self.assertEqual(content,path.read_bytes())
        c = sqlite3.connect(self.db)
        self.assertEqual(c.execute("SELECT role FROM audit_log").fetchall(),[("01杨炒面",)])
        c.close()
        for code in ("00","02","03","04","05","06"):
            self.publish(code)
        self.call("verify_nightcity")
        self.call("audit_screen_up","--no-http")
        self.call("audit_screen_up","--files-only")
        d=json.loads((self.root/"nightcity/data/snapshot.json").read_text(encoding="utf-8"))
        self.assertEqual([x["window"] for x in d["feed"]],["已截止","在窗","待核时点"])
        self.assertEqual(d["inq_caliber"]["valid_total"],1)
        self.assertEqual(d["inq_caliber"]["unknown_deadline"],1)
        self.put("nightcity/data/frontier.json", [{"title":"同数不同文","time":str(self.day)+" 08:01"}])
        self.call("audit_screen_up","--files-only",expected=3)
        (self.root/"index.html").write_text("broken")
        self.call("audit_screen_up","--no-http",expected=3)

    def test_refresh_and_reconciliation(self):
        self.init()
        self.publish("00")
        self.call("auto_refresh", "--force", expected=3)
        self.assertTrue((self.root/"index.html").exists())
        (self.root/"reports/demo.json").write_text("invalid")
        self.call("reconcile_tasks", "--date", self.date, expected=2)
        self.put("reports/demo.json", [{"n": 1}])
        self.call("reconcile_tasks", "--date", self.date)
        self.publish("00")
        self.assertEqual(json.loads((self.root/"nightcity/data/snapshot.json").read_text(
            encoding="utf-8"))["task_board"]["00杨炒饭"]["today_n"], 2)

    def test_lock_and_invalid_role(self):
        self.init()
        self.publish("all",expected=2)
        (self.db.parent/".publish.lock").write_text("busy")
        self.publish("00",expected=4)
        self.call("auto_refresh","--force",expected=4)


if __name__ == "__main__":
    unittest.main()
