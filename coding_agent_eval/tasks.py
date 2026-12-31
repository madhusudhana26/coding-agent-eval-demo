"""Task loading and schema validation.

A task directory looks like::

    tasks/T1-<name>/
        issue.md              problem statement given to the "agent"
        repo/                 the buggy baseline repository
        hidden_tests/         verifier tests, never shown to the agent
        patches/gold/         known-good patch (file overlay)
        patches/<defect>/     deliberately defective patches
"""
from __future__ import annotations

from pathlib import Path


class TaskError(ValueError):
    """Raised when a task directory violates the task schema."""


def load_task(task_dir):
    task_dir = Path(task_dir)
    if not task_dir.is_dir():
        raise TaskError(f"task directory not found: {task_dir}")
    issue = task_dir / "issue.md"
    repo = task_dir / "repo"
    hidden = task_dir / "hidden_tests"
    patches = task_dir / "patches"
    if not issue.is_file():
        raise TaskError(f"{task_dir.name}: issue.md must be a file")
    for required in (repo, hidden, patches):
        if not required.is_dir():
            raise TaskError(f"{task_dir.name}: missing {required.name}/")
    repo_files = [p for p in repo.rglob("*") if p.is_file()]
    if not repo_files:
        raise TaskError(f"{task_dir.name}: repo/ contains no files")
    test_files = sorted(p for p in hidden.glob("*.py") if p.name.startswith("test"))
    if not test_files:
        raise TaskError(f"{task_dir.name}: hidden_tests/ contains no test files")
    gold = patches / "gold"
    if not gold.is_dir() or not list(gold.rglob("*.py")):
        raise TaskError(f"{task_dir.name}: patches/gold/ with at least one file is required")
    defectives = {}
    for candidate in sorted(patches.iterdir()):
        if candidate.is_dir() and candidate.name != "gold":
            defectives[candidate.name] = candidate
    return {
        "task_id": task_dir.name,
        "path": task_dir,
        "issue": issue,
        "repo": repo,
        "hidden_tests": test_files,
        "gold": gold,
        "defectives": defectives,
    }


def load_tasks(tasks_root):
    tasks_root = Path(tasks_root)
    tasks = []
    for task_dir in sorted(tasks_root.iterdir()):
        if task_dir.is_dir():
            tasks.append(load_task(task_dir))
    if not tasks:
        raise TaskError(f"no task directories found under {tasks_root}")
    return tasks


def find_task(tasks, task_id):
    for task in tasks:
        if task["task_id"] == task_id:
            return task
    raise TaskError(f"task not found: {task_id}")
