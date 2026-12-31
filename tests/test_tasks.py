import unittest
from pathlib import Path

from coding_agent_eval import tasks as taskmod

TASKS_DIR = Path(__file__).resolve().parents[1] / "tasks"


class TaskLoadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tasks = taskmod.load_tasks(TASKS_DIR)

    def test_three_tasks_load(self):
        self.assertEqual(len(self.tasks), 3)

    def test_task_ids_sorted_and_unique(self):
        ids = [task["task_id"] for task in self.tasks]
        self.assertEqual(ids, sorted(ids))
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_task_has_gold_and_defectives(self):
        for task in self.tasks:
            self.assertTrue(list(task["gold"].rglob("*.py")), task["task_id"])
            self.assertTrue(task["defectives"], f"{task['task_id']} has no defective patches")

    def test_find_task(self):
        task = taskmod.find_task(self.tasks, "T1-textstats")
        self.assertEqual(task["task_id"], "T1-textstats")

    def test_find_task_unknown_raises(self):
        with self.assertRaises(taskmod.TaskError):
            taskmod.find_task(self.tasks, "T99-missing")

    def test_hidden_tests_are_python(self):
        for task in self.tasks:
            for test_file in task["hidden_tests"]:
                self.assertTrue(test_file.name.endswith(".py"))
                self.assertTrue(test_file.name.startswith("test"))


if __name__ == "__main__":
    unittest.main()
