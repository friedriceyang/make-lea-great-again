"""Run from scripts with python -B -m unittest -v test_review_pipeline."""
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import review_pipeline as r

NOW = datetime(2026, 12, 30, 9)


def notice(**fields):
    return dict(dict(inq_id="X", buyer="甲", name="复印纸", deadline="2027-01-10 12:00",
                     acquisition="2026-12-20 至 2027-01-06", source_url="https://example.org/p",
                     expired=False, province="湖北", city="武汉·武昌"), **fields)


def pool(*rows):
    return r.inspect_pool(dict(existing_valid=[], web_collected=list(rows), new_verified_ids=[]), NOW)


def person(name="乙"):
    return dict(name=name, cust_id="A", city="武汉", province="湖北", orders=1, roster_status="薄样本",
                v37=dict(orders=1, cats={}, last_date=""))


def analyze(name="乙", profile_id="A", rows=1, **fields):
    return r.research([person(name)], {name:dict(cust_id="A", items=[])}, pool(notice(**fields)),
                      [dict(name=name, cust_id=profile_id, copy_rows=rows, updated_at="2026-11")], {}, None)


class TestWindows(unittest.TestCase):
    def test_short(self):
        x = r.window(dict(remark="获取采购文件2026-12-10至12-16；投标截止2027-01-01"), NOW)
        self.assertEqual((x["state"], x["end"]), ("已过", "2026-12-16"))

    def test_quote(self):
        self.assertEqual(r.window(dict(acquisition="2026-12-31 09:00-11:00 在线报价"), NOW)["state"], "仅报价时段")

    def test_no_acquisition(self):
        self.assertEqual(r.window(dict(remark="投标截止至2027-01-01"), NOW)["state"], "待核")

    def test_dates(self):
        for end, wanted in (("2026-12-30", "今日截止待核"), ("2026-12-30 09:00", "已过"),
                            ("2026-13-05", "待核"), ("2027-01-01", "区间内待核")):
            self.assertEqual(r.window(dict(acquisition="即日起至"+end), NOW)["state"], wanted)

    def test_expiry(self):
        self.assertFalse(pool(notice(deadline="2026-12-30 09:00"))["X"]["active"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            pool(notice(), notice(inq_id="Y"))
        with self.assertRaises(ValueError):
            pool(notice(), notice())


class TestResearch(unittest.TestCase):
    def test_recall(self):
        self.assertEqual(analyze()["recall"][0]["level"], "回查")
        self.assertFalse(analyze(rows=0)["recall"])
        self.assertFalse(analyze(city="荆州")["recall"])
        self.assertFalse(analyze(city="武汉", province="外省")["recall"])

    def test_internal(self):
        self.assertFalse(analyze("武汉RDC")["cases"])

    def test_id_conflict(self):
        with self.assertRaises(ValueError):
            analyze(profile_id="B")

    def test_name_only(self):
        self.assertFalse(analyze("甲", rows=0)["cases"][0]["investable"])

    def test_not_searched(self):
        x = r.research([person()], {}, {}, [], {}, None)
        self.assertEqual(x["counts"]["未检索"], 1)

    def test_multi(self):
        cases = analyze()["cases"]
        cards = r.strategy(cases+[dict(cases[0], customer="丙")], pool(notice()), NOW)
        self.assertEqual([x["decision"] for x in cards], ["主体分歧"]*2)

    def test_screen(self):
        row = pool(notice(budget=0, qualification="特定资格无；联系人 测试 00000000000"))["X"]
        screened = r.screen(row, [])
        self.assertNotIn("联系人", screened["qualification_excerpt"])
        self.assertIsNone(screened["budget"])
        self.assertFalse(screened["investable"])

    def test_hold(self):
        card = r.strategy(analyze()["cases"], pool(notice(acquisition="即日起至2026-12-28")), NOW)[0]
        self.assertEqual(card["decision"], "暂停")
        self.assertEqual(card["external_action"], "none")

    def test_version(self):
        cases = analyze()["cases"]
        cases[0]["flags"].append("版本冲突")
        self.assertEqual(r.strategy(cases, pool(notice()), NOW)[0]["next_role"], "01")


class TestReview(unittest.TestCase):
    def test_cent(self):
        m = dict(cnt=2, amt=0.30, finished_cnt=1, finished_amt=0.1, intransit_cnt=1,
                 intransit_amt=0.2, canceled_cnt=0, canceled_amt=0)
        d = [dict(name="未署名客户", cnt=2, amt=0.30)]
        self.assertIsNone(r.reconcile(m, d)["win_rate"])
        for key, value in (("finished_amt", 0.11), ("intransit_cnt", 2)):
            with self.assertRaises(ValueError):
                r.reconcile(dict(m, **{key:value}), d)
        with self.assertRaises(ValueError):
            r.reconcile(m, [dict(d[0], amt=0.29)])

    def test_zero(self):
        self.assertIsNone(r.pct(0, 0))

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                r.save([], tmp, r.ROOT)
        with self.assertRaises(ValueError):
            r.save([], r.REPO/"private", r.ROOT)

    @unittest.skipUnless((r.ROOT/"data/snapshot.json").exists(), "完整仓库才做集成复验")
    def test_repository(self):
        a, b, c = r.run(r.ROOT)
        self.assertEqual(a["task_id"], b["task_id"])
        self.assertEqual(len(a["customers"]), sum(a["counts"].values()))
        self.assertEqual(len(a["cases"]), len(b["action_cards"]))
        self.assertEqual(c["due48"], sum(c["due_windows"].values()))
        self.assertEqual(a["active"], sum(c["windows"].values()))
        self.assertEqual(a["active"], len(b["eligibility"]))
        self.assertEqual(a["active"], len({x["inq_id"] for x in b["eligibility"]}))
        self.assertTrue(all(not x["investable"] and x["execution_channel"] == "internal_only"
                            for x in b["action_cards"]))
        self.assertEqual(r.report(a, b, c).count("\n## "), 10)
        with self.assertRaises(ValueError):
            r.run(r.ROOT, "19000101")
        if c["task_id"] == "REVIEW-20261230-96678c0377":
            self.assertEqual(a["comparisons"], 16800)
            self.assertEqual(b["counts"], {"补查线索":1, "暂停":2})
            self.assertEqual(c["financial"]["unknown_cnt"], 70)


if __name__ == "__main__":
    unittest.main()
