
import tempfile
import unittest
from pathlib import Path

from scripts.inspect_experiment_evidence import (
    inspect_experiment_evidence,
)


class TestExperimentEvidence(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_detects_random_seed(self):
        source = self.root / "train.py"
        source.write_text(
            "torch.manual_seed(42)\n",
            encoding="utf-8"
        )

        results = inspect_experiment_evidence(self.root)

        self.assertEqual(
            results["findings"]["random_seed"]["status"],
            "evidence_found"
        )

    def test_detects_dataset_split(self):
        source = self.root / "experiment.py"
        source.write_text(
            "train_test_split(X, y)\n",
            encoding="utf-8"
        )

        results = inspect_experiment_evidence(self.root)

        self.assertEqual(
            results["findings"]["dataset_split"]["status"],
            "evidence_found"
        )

    def test_reports_missing_evidence(self):
        source = self.root / "empty.py"
        source.write_text(
            "print('Hello research')\n",
            encoding="utf-8"
        )

        results = inspect_experiment_evidence(self.root)

        self.assertEqual(
            results["findings"]["random_seed"]["status"],
            "not_found"
        )

    def test_records_evidence_location(self):
        source = self.root / "model.py"
        source.write_text(
            "torch.manual_seed(42)\n",
            encoding="utf-8"
        )

        results = inspect_experiment_evidence(self.root)

        matches = results["findings"]["random_seed"]["matches"]

        self.assertEqual(matches[0]["file"], "model.py")


if __name__ == "__main__":
    unittest.main()
