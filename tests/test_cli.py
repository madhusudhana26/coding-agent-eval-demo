import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from coding_agent_eval.cli import main

TASKS_DIR = Path(__file__).resolve().parents[1] / "tasks"


def capture(argv):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class CliTests(unittest.TestCase):
    def test_validate_exits_zero(self):
        code, output = capture(["validate"])
        self.assertEqual(code, 0)
        self.assertIn("gold: 3/3", output)
        self.assertIn("defectives: 5/5", output)

    def test_validate_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            code, _ = capture(["validate", "--out", str(out)])
            self.assertEqual(code, 0)
            report = json.loads(out.read_text(encoding="utf-8"))
            self.assertTrue(report["checks"]["gold_all_pass"])

    def test_run_gold_exits_zero(self):
        code, output = capture(["run", "--task", "T1-textstats", "--patch", "gold"])
        self.assertEqual(code, 0)
        self.assertIn("PASS", output)

    def test_run_defective_exits_one_with_details(self):
        code, output = capture(["run", "--task", "T1-textstats", "--patch", "partial_fix"])
        self.assertEqual(code, 1)
        self.assertIn("FAIL", output)
        self.assertIn("avg_word_length", output)

    def test_run_unknown_patch_exits_two(self):
        code, _ = capture(["run", "--task", "T1-textstats", "--patch", "nope"])
        self.assertEqual(code, 2)

    def test_check_determinism_exits_zero(self):
        code, output = capture(["check-determinism"])
        self.assertEqual(code, 0)
        self.assertIn("deterministic: YES", output)


if __name__ == "__main__":
    unittest.main()
