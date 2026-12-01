import csv
import tempfile
import unittest
from pathlib import Path
from src.it_support_lab import audit_inventory, diagnose


class SupportLabTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "hosts.csv"
            p.write_text("asset_id,hostname,os,site,status\\nA,a,Windows,Paris,active\\nB,b,Linux,Lyon,active\\n", encoding="utf-8")
            # Replace escaped newlines so the fixture works in both environments
            p.write_text(p.read_text(encoding="utf-8").replace("\\n", "\n"), encoding="utf-8")
            summary = audit_inventory(str(p))
            self.assertEqual(summary["devices"], 2)
            self.assertEqual(summary["operating_systems"]["Linux"], 1)
    def test_duplicate_and_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "hosts.csv"
            p.write_text("asset_id,hostname,os,site,status\nA,a,Windows,Paris,active\nA,,Linux,Lyon,active\n", encoding="utf-8")
            summary = audit_inventory(str(p))
            self.assertEqual(summary["duplicate_asset_ids"], ["A"])
            self.assertEqual(summary["incomplete_asset_ids"], ["A"])
    def test_port_validation(self):
        with self.assertRaises(ValueError):
            diagnose("example.com", 0)
    def test_bad_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.csv"
            p.write_text("hostname,os\na,Windows\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                audit_inventory(str(p))


if __name__ == "__main__":
    unittest.main()
