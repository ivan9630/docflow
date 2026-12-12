import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path
from crm_quality import run, validate, kpis

ROOT=Path(__file__).parent
AS_OF=date(2026,12,12)


class PipelineTests(unittest.TestCase):
    def setUp(self):
        with (ROOT/"crm_orders_demo.csv").open() as f:
            self.data=list(csv.DictReader(f))

    def test_quality_counts_and_traceability(self):
        clean, issues=validate(self.data,AS_OF)
        self.assertEqual(len(clean),7)
        self.assertEqual(len({i["source_line"] for i in issues}),3)
        self.assertIn("duplicate_order_id",{i["issue"] for i in issues})

    def test_late_deliveries_and_backlog(self):
        clean,_=validate(self.data,AS_OF)
        table={(r["month"],r["region"]):r for r in kpis(clean)}
        self.assertEqual(table["2026-11","Nord"]["on_time_rate"],"0.5000")
        self.assertEqual(table["2026-11","Nord"]["delivered_amount_eur"],"325.70")
        self.assertEqual(table["2026-11","Sud"]["overdue_open"],1)
        self.assertEqual(table["2026-11","Sud"]["on_time_rate"],"")

    def test_non_numeric_and_non_finite_amounts(self):
        for val in ("NaN","Infinity","oops"):
            good, issues=validate([{**self.data[0],"amount_eur":val}],AS_OF)
            self.assertEqual(good,[])
            self.assertIn("invalid_amount",{i["issue"] for i in issues})

    def test_end_to_end_exports(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            self.assertEqual(run(ROOT/"crm_orders_demo.csv",out,AS_OF),(7,3))
            with (out/"orders_clean.csv").open(encoding="utf-8-sig") as f:
                self.assertEqual(len(list(csv.DictReader(f))),7)
            self.assertTrue((out/"quality_issues.csv").is_file())
            self.assertTrue((out/"kpis_month_region.csv").is_file())

    def test_bad_header(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            bad=root/"bad.csv"
            bad.write_text("wrong_header\na\n")
            with self.assertRaisesRegex(ValueError,"Colonnes attendues"):
                run(bad,root/"out",AS_OF)


if __name__=="__main__":
    unittest.main()
