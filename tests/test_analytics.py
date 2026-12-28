import sqlite3
import tempfile
import unittest
from pathlib import Path
import build


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        build.build_database(build.generate(), self.db)

    def tearDown(self):
        self.db.close()

    def test_fixed_seed(self):
        self.assertEqual(build.generate(20), build.generate(20))
        self.assertNotEqual(build.generate(20), build.generate(20, 43))

    def test_totals_and_monthly_reconciliation(self):
        report = build.report(self.db)
        m = report["metrics"]
        self.assertEqual(m["total"], 1200)
        self.assertEqual(m["open"] + m["resolved"], m["total"])
        self.assertEqual(sum(x["total"] for x in report["monthly"]), m["total"])
        self.assertEqual(sum(x["breaches"] for x in report["monthly"]), m["breaches"])
        self.assertEqual(sum(x["total"] for x in report["services"]), m["total"])
        self.assertLessEqual(m["overdue_open"], m["open"])

    def test_filters_partition_totals(self):
        overall = build.report(self.db)["metrics"]
        self.assertEqual(sum(build.report(self.db, service=s)["metrics"]["total"] for s in build.SERVICES),
                         overall["total"])
        self.assertEqual(sum(build.report(self.db, priority=p)["metrics"]["breaches"] for p in build.PRIORITIES),
                         overall["breaches"])
        self.assertEqual(build.report(self.db, "invalid")["metrics"]["total"], 0)

    def test_sla_boundary_and_open_ticket(self):
        db = sqlite3.connect(":memory:")
        rows = [
            ("A","Orders","P1","Access","2026-11-30 22:00:00","2026-11-30 23:00:00",60),
            ("B","Orders","P1","Access","2026-11-30 20:00:00",None,60),
            ("C","Orders","P1","Access","2026-11-30 23:45:00",None,60),
        ]
        build.build_database(rows, db)
        m = build.report(db)["metrics"]
        self.assertEqual(m["breaches"], 1)
        self.assertEqual(m["overdue_open"], 1)
        self.assertEqual(m["mttr_minutes"], 60)
        self.assertEqual(m["open"], 2)
        db.close()

    def test_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            build.build(target)
            self.assertTrue((target / "data/incidents.db").is_file())
            self.assertTrue((target / "data/incidents.csv").is_file())
            self.assertNotIn("__REPORT_JSON__", (target / "dashboard.html").read_text())


if __name__ == "__main__":
    unittest.main()
