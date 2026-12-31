# Coding-Agent Evaluation Demonstrator

A small, self-contained demonstration of **how coding-agent work is evaluated deterministically**: synthetic repositories with realistic issues, hidden verifier tests, known-good and deliberately defective patches, and offline verification that reports exactly which tests each patch breaks.

Independently authored and fully synthetic. It reimplements general benchmark concepts (issue + repo + hidden tests + gold patch) — it contains no task material, instructions, or data from any employer, client, or assessment.

```text
issue.md ──► copy repo/ to a fresh temp workspace
                │
patch/  ──► overlay patch files onto the workspace
                │
hidden_tests/ ──► copied in, never shown to the "agent"
                │
python -m unittest (subprocess, offline) ──► parsed results
                │
gold must PASS · defectives must FAIL for the right reasons
```

## Problem scenario and workflow

**Scenario.** A coding agent receives a realistic issue report ("the final sentence is dropped when the input has no trailing period; also, `avg_word_length` was never implemented") against a small repository. The failures that matter are the plausible-looking ones: a fix that addresses only part of the issue, or fixes the bug while silently breaking a public API other callers depend on.

**What is evaluated.** The *patch* the agent produces — never its explanation. Hidden verifier tests (not shown to the agent) decide pass/fail.

**Workflow — problem to evidence:**

1. **Problem** — `issue.md` states the defect(s) and expected behavior; `repo/` is the buggy baseline the agent sees.
2. **Agent receives the task** — the agent-visible environment is the repository plus the issue; hidden tests are never part of it.
3. **Agent plans and executes** — it emits changed files (a patch). Gold and defective patches stand in for real agents here; any tool that outputs changed files is evaluated the same way (`run --patch <dir>`).
4. **Independent verifier checks the result** — the harness copies the repo into a fresh temporary workspace, overlays the patch, runs the hidden tests in an isolated subprocess, and extracts exactly which tests failed and why.
5. **Evaluation report records the evidence** — per-task JSON with failing test names and assertion messages, content-hashed, byte-identical across runs.

## Quick start

```bash
python -m unittest discover -s tests     # 19 harness tests
python -m coding_agent_eval validate     # gold 3/3, defectives 5/5
python -m coding_agent_eval check-determinism
```

Expected `validate` output:

```text
runs: 8  passed: 3  failed: 5
gold: 3/3 passed (all must pass: OK)
defectives: 5/5 failed (all must fail: OK)
  [PASS] T1-textstats           gold           tests=6
  [FAIL] T1-textstats           partial_fix    tests=6  failing: test_avg_word_length_implemented
  [PASS] T2-inventory           gold           tests=4
  [FAIL] T2-inventory           api_break      tests=4  failing: test_low_stock_returns_sorted_names
  ...
report_sha256: 7fa7ae16...
```

## The tasks

| Task | Repo | Issue | Verifier focus |
|---|---|---|---|
| `T1-textstats` | 2-module text-statistics package | dropped final sentence + unimplemented function | fix a bug **and** deliver a feature without regressions |
| `T2-inventory` | inventory ledger + report | boundary bug (`<=` vs `<`) | fix the rule **without breaking the public API** |
| `T3-csvtools` | CSV transformer | phantom empty rows + partial column renaming | edge-case correctness (empty input, full mapping) |

Each task directory:

```text
tasks/T1-textstats/
├── issue.md            the problem statement given to the "agent"
├── repo/               the buggy baseline repository
├── hidden_tests/       verifier tests (never shown to the agent)
└── patches/
    ├── gold/           known-good fix (file overlay)
    ├── partial_fix/    fixes only part of the issue
    └── wrong_fix/      plausible-looking but incorrect fix
```

## Patches

A patch is a **directory of files overlaid onto the workspace** (overwriting or creating files). This keeps patches reviewable as plain source files and avoids a diff-engine dependency. A real agent's output can be evaluated the same way: write its changed files into a directory and point `run --patch <dir>` at it.

## Verification design

- **Hidden tests only.** Verifier tests are never part of the repo the "agent" sees; they are copied into the workspace at evaluation time.
- **Dual oracle.** Every task ships a gold patch (must pass all hidden tests) and defective patches (must fail). `validate` fails loudly if either invariant breaks — the benchmark verifies itself on every run.
- **Regression coverage.** Defectives include the classic failure mode *fix the bug, break the contract* (`T2/api_break` changes a return type while fixing the boundary bug).
- **Failure analysis.** Failing test names and assertion messages are extracted into the report (`failure_details`), not just pass/fail counts.
- **Determinism.** Test timings and temporary paths are excluded from results; two full validations produce byte-identical reports (SHA-256-gated, checked in CI).

## CLI

```bash
python -m coding_agent_eval validate [--out report.json]
python -m coding_agent_eval run --task T1-textstats --patch gold          # exit 0
python -m coding_agent_eval run --task T2-inventory --patch api_break     # exit 1 + failure details
python -m coding_agent_eval run --task T3-csvtools --patch path/to/dir    # evaluate an external patch directory
python -m coding_agent_eval check-determinism
```

## Architecture

```text
coding_agent_eval/
├── tasks.py     task-directory loading and schema validation
├── harness.py   workspace copy → patch overlay → subprocess test run → output parsing
├── report.py    canonical JSON report + SHA-256 content hash
└── cli.py       validate / run / check-determinism
tasks/           3 synthetic tasks (repo, issue, hidden tests, patches)
tests/           19 tests: schema, harness e2e, determinism, CLI
```

## Limitations and known gaps

- **Patches are file overlays, not unified diffs.** No diff engine (stdlib has none); a v0.1 simplification, documented here.
- **No real agent.** The demonstrator evaluates *patches*; connecting a model or agent loop is out of scope (zero model spend by design). Any external tool that emits changed files can be plugged in via `run --patch <dir>`.
- **Three small tasks, single-language (Python), flat module trees.** No multi-file dependency graphs, build steps, or long-horizon sessions.
- **unittest, not pytest.** Keeps the runtime stdlib-only; hidden tests run in an isolated subprocess with a fixed environment.
- **Windows-tested locally (Python 3.13); Linux 3.10–3.12 via CI.**

## License

MIT — see `LICENSE`.
