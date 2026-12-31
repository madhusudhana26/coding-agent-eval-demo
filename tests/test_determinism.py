import unittest
from pathlib import Path

from coding_agent_eval import harness

TASKS_DIR = Path(__file__).resolve().parents[1] / "tasks"


class DeterminismTests(unittest.TestCase):
    def test_two_full_validations_are_identical(self):
        first = harness.validate_all(TASKS_DIR)
        second = harness.validate_all(TASKS_DIR)
        self.assertEqual(first, second)
        self.assertEqual(first["report_sha256"], second["report_sha256"])


if __name__ == "__main__":
    unittest.main()
