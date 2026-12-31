import importlib.util
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import repair_evidence as repair
from pull_orders_cookie import G3OrderClient, G3Error
from review_pipeline import ROOT


class PageCoverage(unittest.TestCase):
    def setUp(self):
        self.client = G3OrderClient.__new__(G3OrderClient)
        self.client.page_size = 100

    def read(self, broken=(), permanent=()):
        def query(page):
            size = self.client.page_size
            if (size==100 and page in broken) or (size==50 and page in permanent):
                return 4854,[]
            start = (page-1)*size
            return 4854,list(range(start,min(start+size,4854)))
        return self.client._paginate(query)

    def test_half_pages(self):
        total,count,rows=self.read([14,17,49])
        self.assertEqual(rows,list(range(4854)))
        self.assertEqual(total,count)
        self.assertEqual(self.client.page_size,100)

    def test_missing_second_half(self):
        with self.assertRaises(G3Error) as e:
            self.read([14],[28])
        self.assertIn("28",str(e.exception))
        self.assertEqual(self.client.page_size,100)

    def test_missing_total(self):
        with self.assertRaises(G3Error):
            self.client._paginate(lambda p:(None,[]))

    def test_repeat(self):
        with self.assertRaises(G3Error):
            self.client._paginate(lambda p:(200,list(range(100))))

    def test_drift(self):
        with self.assertRaises(G3Error):
            self.client._paginate(lambda p:(199+p,list(range(100))))

    def test_explicit_empty(self):
        self.assertEqual(self.client._paginate(lambda p:(0,[])),(0,0,[]))


class EvidenceTests(unittest.TestCase):
    def test_boundaries(self):
        c={k:[] for k in ("existing_filtered","existing_expired","existing_valid","web_expired")}
        c["web_collected"]=[dict(inq_id=str(i),deadline="2027-01-"+stamp,expired=False)
                             for i,stamp in enumerate(["01 09:00","03 09:00","03 09:00:01","03"])]
        repair.repair_clock(c,datetime(2027,1,1,9))
        self.assertEqual([x["due48"] for x in c["web_collected"]],[False,True,False,False])
        self.assertFalse(repair.repair_clock(c,datetime(2027,1,1,9)))

    def test_funnel_grain(self):
        d={"matches":{"A":{"items":[dict(inq_id="x",level="M2"),dict(inq_id="y",level="M2")]},
                      "B":{"items":[dict(inq_id="z",level="M1")]}}}
        f=repair.rebuild_funnel(d,{k:dict(active=k!="z") for k in "xyz"})
        self.assertEqual((f["weak_m2"],f["items_m2"],f["no_evidence"]),(1,2,1))

    def test_wrong_stamp_kept(self):
        x=dict(generated_at="2026-12-29 08:00",role="04")
        self.assertFalse(repair.linked("04",x,{},"20261230","2026-12-30"))

    def test_version_conflict(self):
        x=dict(url="https://example.org",title_key="再公告",project_no="X",buyer="甲",deadline="2027-01-08 08:00",
               qualification="待核",acquisition="2026-12-31 至 2027-01-01",kind="同项目补充来源",finding="未核包号")
        y=dict(x,name="再公告",deadline="2027-01-07 09:00")
        self.assertEqual(repair.notice_review([x],[dict(x,title="再公告")],[y],datetime(2026,12,30)),[])

    def test_feed_does_not_overwrite(self):
        path=ROOT/"scripts/fetch_innov.py"
        spec=importlib.util.spec_from_file_location("innov",path)
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"innov.json"
            out.write_text("old")
            with self.assertRaises(ValueError):
                mod.store_checked({"items":[],"missing_zh":[]},out)
            self.assertEqual(out.read_text(),"old")
            self.assertEqual(json.loads(out.with_suffix(".pending.json").read_bytes())["items"],[])


if __name__=="__main__":
    unittest.main()
