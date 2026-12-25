
import unittest
import tempfile
from pathlib import Path

from scripts.audit_repository import inspect_repository


class TestRepositoryAudit(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_detects_readme(self):
        (self.root / "README.md").write_text("# Research Project")

        results = inspect_repository(self.root)

        self.assertEqual(
            results["documentation"]["status"],
            "present"
        )

    def test_detects_missing_dependencies(self):
        results = inspect_repository(self.root)

        self.assertEqual(
            results["dependencies"]["status"],
            "missing"
        )

    def test_detects_multiple_artifacts(self):
        (self.root / "README.md").write_text("# Project")
        (self.root / "requirements.txt").write_text("numpy")

        results = inspect_repository(self.root)

        self.assertEqual(
            results["documentation"]["status"],
            "present"
        )

        self.assertEqual(
            results["dependencies"]["status"],
            "present"
        )

    def test_detects_tests_directory(self):
        (self.root / "tests").mkdir()

        results = inspect_repository(self.root)

        self.assertEqual(
            results["testing"]["status"],
            "present"
        )


if __name__ == "__main__":
    unittest.main()
