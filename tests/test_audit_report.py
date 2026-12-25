
import tempfile
import unittest
from pathlib import Path

from scripts.generate_audit_report import generate_report


class TestIntegratedAudit(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_generates_complete_report(self):
        (self.root / "README.md").write_text(
            "# Sample Research Project",
            encoding="utf-8"
        )

        (self.root / "requirements.txt").write_text(
            "numpy==2.0.0",
            encoding="utf-8"
        )

        (self.root / "train.py").write_text(
            "torch.manual_seed(42)\n",
            encoding="utf-8"
        )

        report = generate_report(self.root)

        self.assertEqual(
            report["audit_type"],
            "Preliminary reproducibility audit"
        )

        self.assertIn("structural_audit", report)
        self.assertIn("experiment_evidence_audit", report)

    def test_report_identifies_missing_artifacts(self):
        report = generate_report(self.root)

        self.assertGreater(
            report["structural_audit"]["summary"]["missing"],
            0
        )

    def test_report_preserves_evidence_location(self):
        (self.root / "train.py").write_text(
            "torch.manual_seed(42)\n",
            encoding="utf-8"
        )

        report = generate_report(self.root)

        matches = report[
            "experiment_evidence_audit"
        ]["findings"]["random_seed"]["matches"]

        self.assertTrue(
            any(item["file"] == "train.py" for item in matches)
        )


if __name__ == "__main__":
    unittest.main()
