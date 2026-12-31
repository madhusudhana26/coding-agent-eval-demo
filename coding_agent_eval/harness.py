"""Patch-and-verify harness.

Pipeline per evaluation run:

1. Copy the task's baseline ``repo/`` into a fresh temporary workspace.
2. Overlay the candidate patch (a directory of files) onto the workspace.
3. Copy the hidden verifier tests into the workspace root.
4. Run ``python -m unittest discover`` in the workspace (subprocess, offline).
5. Parse the runner output into structured results (counts, failing test
   names, assertion messages) — timings and temp paths are excluded so the
   report is byte-for-byte reproducible.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TEST_TIMEOUT_SECONDS = 60

_RAN_RE = re.compile(r"^Ran (\d+) tests?", re.MULTILINE)
_FAIL_HEADER_RE = re.compile(r"^(FAIL|ERROR): (\S+)(?: \(([^)]+)\))?", re.MULTILINE)
_SUMMARY_RE = re.compile(r"^FAILED \(failures=(\d+)(?:, errors=(\d+))?\)", re.MULTILINE)


class HarnessError(RuntimeError):
    """Raised when the harness itself fails (not a graded test failure)."""


def _child_env():
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def apply_patch(workspace, patch_dir):
    """Overlay every file under *patch_dir* onto *workspace* (overwrite/create)."""
    patch_dir = Path(patch_dir)
    written = []
    for source in sorted(patch_dir.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(patch_dir)
        target = Path(workspace) / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        written.append(relative.as_posix())
    if not written:
        raise HarnessError(f"patch directory contains no files: {patch_dir}")
    return written


def _parse_unittest_output(stdout):
    tests_run = 0
    match = _RAN_RE.search(stdout)
    if match:
        tests_run = int(match.group(1))
    failing_tests = []
    for kind, name, _class in _FAIL_HEADER_RE.findall(stdout):
        failing_tests.append(name)
    failures = errors = 0
    summary = _SUMMARY_RE.search(stdout)
    if summary:
        failures = int(summary.group(1))
        errors = int(summary.group(2) or 0)
    outcome = "PASS" if (tests_run > 0 and not failing_tests and "FAILED" not in stdout) else "FAIL"
    details = _extract_failure_details(stdout)
    return {
        "tests_run": tests_run,
        "failures": failures,
        "errors": errors,
        "failing_tests": failing_tests,
        "outcome": outcome,
        "failure_details": details,
    }


def _extract_failure_details(stdout):
    blocks = stdout.split("=" * 70)
    details = []
    for block in blocks:
        lines = [line for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        header = _FAIL_HEADER_RE.match(lines[0])
        if not header:
            continue
        message = lines[-1]
        message = re.sub(r"^AssertionError:\s*", "", message)
        details.append({"test": header.group(2), "kind": header.group(1), "message": message[:200]})
    return details


def run_hidden_tests(workspace):
    workspace = str(workspace)
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-p", "test_hidden_*.py", "-v"],
        cwd=workspace,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=_child_env(),
        timeout=TEST_TIMEOUT_SECONDS,
    )
    return _parse_unittest_output(proc.stdout + "\n" + proc.stderr)


def evaluate_patch(task, patch_dir, patch_name):
    workspace = tempfile.mkdtemp(prefix="cae-")
    try:
        shutil.copytree(task["repo"], workspace, dirs_exist_ok=True)
        written = apply_patch(workspace, patch_dir)
        module_safe_id = task["task_id"].replace("-", "_")
        for test_file in task["hidden_tests"]:
            target = Path(workspace) / f"test_hidden_{module_safe_id}.py"
            shutil.copy2(test_file, target)
        result = run_hidden_tests(workspace)
    finally:
        shutil.rmtree(workspace, ignore_errors=True)
    return {
        "task_id": task["task_id"],
        "patch": patch_name,
        "applied_files": written,
        "tests_run": result["tests_run"],
        "failures": result["failures"],
        "errors": result["errors"],
        "failing_tests": result["failing_tests"],
        "outcome": result["outcome"],
        "failure_details": result["failure_details"],
    }


def validate_all(tasks_root, tasks=None):
    from . import tasks as taskmod
    from .report import add_hash, build_report

    if tasks is None:
        tasks = taskmod.load_tasks(tasks_root)
    results = []
    gold_total = gold_passed = 0
    defective_total = defective_failed = 0
    for task in tasks:
        gold_result = evaluate_patch(task, task["gold"], "gold")
        results.append(gold_result)
        gold_total += 1
        gold_passed += 1 if gold_result["outcome"] == "PASS" else 0
        for name, patch_dir in task["defectives"].items():
            defective_result = evaluate_patch(task, patch_dir, name)
            results.append(defective_result)
            defective_total += 1
            defective_failed += 1 if defective_result["outcome"] == "FAIL" else 0
    checks = {
        "gold_all_pass": gold_passed == gold_total,
        "defectives_all_fail": defective_failed == defective_total,
        "gold_runs": gold_total,
        "gold_passed": gold_passed,
        "defective_runs": defective_total,
        "defective_failed": defective_failed,
    }
    report = build_report("validate", results, checks)
    return add_hash(report)


def check_determinism(tasks_root):
    first = validate_all(tasks_root)
    second = validate_all(tasks_root)
    return {
        "deterministic": first == second,
        "first_sha256": first["report_sha256"],
        "second_sha256": second["report_sha256"],
    }
