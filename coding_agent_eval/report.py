"""Deterministic report building and hashing."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HARNESS_NAME = "coding-agent-eval-demo"
VERSION = "0.1.0"


def build_report(kind, results, checks):
    return {
        "harness": HARNESS_NAME,
        "version": VERSION,
        "kind": kind,
        "results": results,
        "totals": {
            "runs": len(results),
            "passed": sum(1 for r in results if r["outcome"] == "PASS"),
            "failed": sum(1 for r in results if r["outcome"] == "FAIL"),
        },
        "checks": checks,
    }


def add_hash(report):
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":"))
    report = dict(report)
    report["report_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return report


def write_report(report, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def print_summary(report):
    checks = report.get("checks", {})
    totals = report.get("totals", {})
    print(f"harness: {report['harness']} v{report['version']} ({report['kind']})")
    print(f"runs: {totals.get('runs', 0)}  passed: {totals.get('passed', 0)}  failed: {totals.get('failed', 0)}")
    if "gold_all_pass" in checks:
        print(
            f"gold: {checks['gold_passed']}/{checks['gold_runs']} passed "
            f"(all must pass: {'OK' if checks['gold_all_pass'] else 'VIOLATION'})"
        )
        print(
            f"defectives: {checks['defective_failed']}/{checks['defective_runs']} failed "
            f"(all must fail: {'OK' if checks['defectives_all_fail'] else 'VIOLATION'})"
        )
    for result in report.get("results", []):
        marker = "PASS" if result["outcome"] == "PASS" else "FAIL"
        failing = ", ".join(result.get("failing_tests", []))[:70]
        detail = f"  failing: {failing}" if failing else ""
        print(
            f"  [{marker}] {result['task_id']:<22} {result['patch']:<14} "
            f"tests={result['tests_run']}{detail}"
        )
    if "report_sha256" in report:
        print(f"report_sha256: {report['report_sha256']}")
