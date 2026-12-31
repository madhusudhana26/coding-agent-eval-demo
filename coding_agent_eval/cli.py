"""Command-line interface: validate, run, check-determinism."""
from __future__ import annotations

import argparse
from pathlib import Path

from . import harness
from . import tasks as taskmod
from .report import print_summary, write_report

DEFAULT_TASKS_DIR = Path(__file__).resolve().parents[1] / "tasks"


def _cmd_validate(args):
    report = harness.validate_all(args.tasks_dir)
    print_summary(report)
    if args.out:
        write_report(report, args.out)
        print(f"report written: {args.out}")
    checks = report["checks"]
    return 0 if checks["gold_all_pass"] and checks["defectives_all_fail"] else 1


def _resolve_patch(task, name_or_path):
    candidate = Path(name_or_path)
    if candidate.is_dir():
        return candidate, candidate.name
    if name_or_path == "gold":
        return task["gold"], "gold"
    if name_or_path in task["defectives"]:
        return task["defectives"][name_or_path], name_or_path
    return None, name_or_path


def _cmd_run(args):
    tasks = taskmod.load_tasks(args.tasks_dir)
    task = taskmod.find_task(tasks, args.task)
    patch_dir, patch_name = _resolve_patch(task, args.patch)
    if patch_dir is None:
        print(f"patch not found: {args.patch}")
        return 2
    result = harness.evaluate_patch(task, patch_dir, patch_name)
    print_summary(
        {
            "harness": "coding-agent-eval-demo",
            "version": "0.1.0",
            "kind": "single-run",
            "results": [result],
            "totals": {
                "runs": 1,
                "passed": 1 if result["outcome"] == "PASS" else 0,
                "failed": 0 if result["outcome"] == "PASS" else 1,
            },
        }
    )
    for detail in result["failure_details"]:
        print(f"  {detail['kind']}: {detail['test']}: {detail['message']}")
    return 0 if result["outcome"] == "PASS" else 1


def _cmd_check_determinism(args):
    outcome = harness.check_determinism(args.tasks_dir)
    print(
        f"deterministic: {'YES' if outcome['deterministic'] else 'NO'}  "
        f"first={outcome['first_sha256']}  second={outcome['second_sha256']}"
    )
    return 0 if outcome["deterministic"] else 1


def build_parser():
    parser = argparse.ArgumentParser(
        prog="coding_agent_eval",
        description="Synthetic coding-agent evaluation with deterministic patch verification.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="run gold + defective patches on all tasks")
    validate.add_argument("--tasks-dir", default=str(DEFAULT_TASKS_DIR))
    validate.add_argument("--out", default=None, help="optional report JSON path")
    validate.set_defaults(func=_cmd_validate)

    run = sub.add_parser("run", help="evaluate one patch against one task")
    run.add_argument("--task", required=True)
    run.add_argument("--patch", required=True, help="'gold', a defective name, or a patch directory path")
    run.add_argument("--tasks-dir", default=str(DEFAULT_TASKS_DIR))
    run.set_defaults(func=_cmd_run)

    determinism = sub.add_parser("check-determinism", help="run validation twice and compare hashes")
    determinism.add_argument("--tasks-dir", default=str(DEFAULT_TASKS_DIR))
    determinism.set_defaults(func=_cmd_check_determinism)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except harness.HarnessError as exc:
        print(f"harness error: {exc}")
        return 3
    except taskmod.TaskError as exc:
        print(f"task error: {exc}")
        return 2
