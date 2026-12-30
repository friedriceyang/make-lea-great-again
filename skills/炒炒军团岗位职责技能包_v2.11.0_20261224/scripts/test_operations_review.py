"""四岗规则、异常隔离与七岗集成测试。"""
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

import operations_review as op


class AcquisitionTests(unittest.TestCase):
    def test_date_precision(self):
        for x in ("待核", "2026-12-30", "2026-13-30 12:00", None):
            self.assertIsNone(op.parse_deadline(x))

    def test_localized_timestamps(self):
        x = dict(project_no="ABC-001", deadline="2027-01-07 08:45")
        for text in ("08:45", "08时45分", "08点45分", "8：45"):
            self.assertTrue(op.archived_proof(x, "ABC-001 2027年01月07日 "+text))
        self.assertFalse(op.archived_proof(x, "XYZ 2027年01月07日 08:45"))
        self.assertFalse(op.archived_proof(x, "ABC-001 2027年01月07日 08:46"))

    def test_triage(self):
        self.assertEqual(op.classify("家具一体机")[0], "先查清单")
        self.assertEqual(op.classify("档案室改造")[0], "核货物或服务边界")
        self.assertEqual(op.classify("会议室租赁")[0], "其余待筛")


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.day = date(2026,12,28)
        self.sample = dict(order_code="demo",source="A",order_date="2026-12-27",amount=10,status="进行中")

    def test_business_day(self):
        self.assertEqual(op.previous_weekday(self.day),date(2026,12,25))

    def test_repeated_rows(self):
        x = op.sample_orders([self.sample]*2, self.day)
        self.assertEqual((len(x),x[0]["amount"],x[0]["observed_rows"]), (1,"10.00",2))
        self.assertIsNone(x[0]["late"])

    def test_conflict(self):
        for extra in (dict(amount=11),dict(status="已完成")):
            self.assertIsNone(op.sample_orders([self.sample,dict(self.sample,**extra)], self.day)[0]["amount"])

    def test_no_automatic_acceptance(self):
        x = op.sample_orders([dict(self.sample,status="已签收")], self.day)[0]
        self.assertIsNone(x["accepted"])
        self.assertFalse(x["commitment"])

    def test_missing_key(self):
        with self.assertRaises(ValueError):
            op.sample_orders([dict(self.sample,order_code="")], self.day)

    def test_bad_cutoff(self):
        with self.assertRaises(ValueError):
            op.sample_orders([dict(self.sample,order_date="2027-01-01")], self.day)

    def test_different_channels(self):
        self.assertEqual(len(op.sample_orders([self.sample,dict(self.sample,source="B")],self.day)),2)

    def test_cent_or_count(self):
        for row in [dict(amt=11.01,n=1),dict(amt=11,n=2)]:
            with self.assertRaises(ValueError):
                op.check_amounts({"A":row},dict(cnt=1,amt=11))


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.src = dict(web_collected=[dict(inq_id="a")], web_expired=[dict(inq_id="b",expired=True)],
                        new_verified_ids=["a"],rolling_expired_ids=["b"])
        self.log = dict(before=dict(v37_total=5,web_total=3), after=dict(v37_total=6,web_total=4),
                        inserted_count=1,updated_count=1,rolling_expired_confirmed=1,
                        items=[dict(inq_id="a",action="insert"),dict(inq_id="b",action="update")])

    def test_one_insert_one_rolling_close(self):
        self.assertEqual(len(op.validate_flow(self.log,self.src)[0]),2)

    def test_substitution_same_counts(self):
        self.log["items"][1]["inq_id"]="c"
        with self.assertRaises(ValueError):
            op.validate_flow(self.log,self.src)

    def test_duplicate(self):
        self.log["items"].append(self.log["items"][1])
        with self.assertRaises(ValueError):
            op.validate_flow(self.log,self.src)

    def test_no_automatic_merge(self):
        record = dict(inq_id="a",source_url="https://example.org/t",buyer="甲",name="一包",deadline="D")
        extra = dict(record,inq_id="b",remark="原文 https://example.org/t｜二次")
        src = {"a":record}
        self.assertEqual(op.identity_conflicts(src,{"b":extra})[0]["reference"],"a")
        self.assertIsNone(op.identity_conflicts(src,{"b":dict(extra,name="二包")})[0]["reference"])

    def test_not_expired(self):
        self.src["web_expired"][0]["expired"]=False
        with self.assertRaises(ValueError):
            op.validate_flow(self.log,self.src)


class ControlTests(unittest.TestCase):
    def test_schedule(self):
        now = datetime(2026,12,30,8,41)
        self.assertIn("尚未到点",op.milestone("04",now,now))
        self.assertIn("晚于",op.milestone("01",now,now))
        self.assertEqual(op.milestone("06",now,None),"待交付")
        self.assertIn("已到点",op.milestone("01",now,None))

    def test_output_boundary(self):
        with self.assertRaises(ValueError):
            op.save({},op.prior.REPO/"dryrun",op.prior.ROOT)

    @unittest.skipUnless((op.prior.ROOT/"data/snapshot.json").is_file(),"需完整仓库输入")
    def test_real_batch(self):
        r = op.run()
        self.assertEqual(set(r),{f"{x:02}" for x in range(7)})
        self.assertEqual(len({x["batch_id"] for x in r.values()}),1)
        self.assertFalse(r["00"]["db_verified"])
        self.assertEqual(len(r["05"]["review_view"]),r["05"]["inspected"])
        self.assertTrue(all(not x["investable"] for x in r["01"]["handoff"]))
        self.assertEqual(len(r["01"]["candidates"])+len(r["01"]["supplement"])+r["01"]["counts"]["new_verified"],
                         r["01"]["counts"]["new_candidates"])
        if r["00"]["changes"]["original_batch"]=="OPS-20261230-b17ac9a0a65c":
            self.assertEqual(len(r["00"]["resolution"]),16)
            self.assertEqual(len(r["01"]["supplement"]),6)
            self.assertEqual(r["04"]["previous_pull"]["extracted"]["jd"]["gap"],50)
            self.assertEqual(r["00"]["changes"]["funnel"]["after"]["items_m2"],2)
            self.assertEqual(len(r["00"]["changes"]["date_changes"]),5)
            self.assertTrue({"PREVIOUS","ORDERS","SKU","LEDGER","SOURCE"} <=
                            {x["code"] for x in r["00"]["open_items"]})
            self.assertEqual(r["01"]["checked"],22)
            self.assertEqual(len(r["05"]["aliases"]),2)
            self.assertEqual(r["05"]["filtered_overdue"],169)
            self.assertEqual(r["00"]["displayed"],7)
            self.assertEqual(r["00"]["decision"],"待复核")
            self.assertTrue(r["04"]["stale"])
        with tempfile.TemporaryDirectory() as root:
            dest=Path(root)/"output"
            op.save(r,dest,op.prior.ROOT)
            self.assertEqual(len(list(dest.glob("*.json"))),7)
            with self.assertRaises(FileExistsError):
                op.save(r,dest,op.prior.ROOT)


if __name__=="__main__":
    unittest.main()
