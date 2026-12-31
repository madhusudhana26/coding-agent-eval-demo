import unittest
from pathlib import Path

from coding_agent_eval import harness, tasks as taskmod

TASKS_DIR = Path(__file__).resolve().parents[1] / "tasks"


class HarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = taskmod.load_tasks(TASKS_DIR)
        cls.t1 = taskmod.find_task(cls.tasks, "T1-textstats")
        cls.t2 = taskmod.find_task(cls.tasks, "T2-inventory")
        cls.t3 = taskmod.find_task(cls.tasks, "T3-csvtools")

    def test_gold_patches_pass_all_tasks(self):
        for task in self.tasks:
            result = harness.evaluate_patch(task, task["gold"], "gold")
            self.assertEqual(result["outcome"], "PASS", task["task_id"])
            self.assertEqual(result["failing_tests"], [])
            self.assertTrue(result["tests_run"] > 0)

    def test_defective_patches_fail_all_tasks(self):
        for task in self.tasks:
            for name, patch_dir in task["defectives"].items():
                result = harness.evaluate_patch(task, patch_dir, name)
                self.assertEqual(result["outcome"], "FAIL", f"{task['task_id']}/{name}")
                self.assertTrue(result["failing_tests"], f"{task['task_id']}/{name} must name failing tests")

    def test_failure_details_carry_messages(self):
        result = harness.evaluate_patch(self.t1, self.t1["defectives"]["partial_fix"], "partial_fix")
        messages = " ".join(detail["message"] for detail in result["failure_details"])
        self.assertIn("NotImplementedError", messages)

    def test_applied_files_recorded(self):
        result = harness.evaluate_patch(self.t1, self.t1["gold"], "gold")
        self.assertIn("textstats/splitting.py", result["applied_files"])
        self.assertIn("textstats/stats.py", result["applied_files"])

    def test_validate_all_checks_hold(self):
        report = harness.validate_all(TASKS_DIR)
        checks = report["checks"]
        self.assertTrue(checks["gold_all_pass"])
        self.assertTrue(checks["defectives_all_fail"])
        self.assertEqual(checks["gold_runs"], 3)
        self.assertEqual(checks["defective_runs"], 5)
        self.assertIn("report_sha256", report)

    def test_report_excludes_timings_and_temp_paths(self):
        report = harness.validate_all(TASKS_DIR)
        self.assertNotIn("Ran", str(report))
        self.assertNotIn("tmp", str(report))
        self.assertNotIn("temp", str(report))
        self.assertNotIn("timestamp", str(report))


if __name__ == "__main__":
    unittest.main()
