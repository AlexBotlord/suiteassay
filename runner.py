#!/usr/bin/env python3
"""SuiteAssay v0.1 prototype runner.

Runs a Python test script against a candidate implementation placed in an
isolated temporary directory as `solution.py`. Exit status 0 means the
candidate passed the test suite.

Usage:
    python runner.py                      # score the example weak suite
    python runner.py --tests validation   # internal validation suite
    python runner.py --json                # machine-readable output
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS_DIR = ROOT / "tasks"
TIMEOUT_SECONDS = 5.0


def run_test_file(candidate: Path, test_file: Path) -> tuple[str, str]:
    """Return (status, combined_output). status in pass/fail/timeout."""
    with tempfile.TemporaryDirectory(prefix="suiteassay_") as tmp:
        tmp_path = Path(tmp)
        shutil.copyfile(candidate, tmp_path / "solution.py")
        shutil.copyfile(test_file, tmp_path / test_file.name)
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            proc = subprocess.run(
                [sys.executable, test_file.name],
                cwd=tmp_path,
                env=env,
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS,
            )
        except subprocess.TimeoutExpired as exc:
            return "timeout", f"TIMEOUT after {TIMEOUT_SECONDS}s: {exc}"
        output = (proc.stdout or "") + (proc.stderr or "")
        return ("pass" if proc.returncode == 0 else "fail"), output.strip()


def score_task(task_dir: Path, tests_rel: str) -> dict:
    test_dir = task_dir / tests_rel
    test_files = sorted(test_dir.glob("test_*.py")) if test_dir.exists() else []
    if not test_files:
        raise FileNotFoundError(f"no test_*.py in {test_dir}")

    def run_suite(candidate: Path) -> tuple[str, str]:
        statuses = []
        output_parts = []
        for test_file in test_files:
            status, out = run_test_file(candidate, test_file)
            statuses.append(status)
            if out:
                output_parts.append(f"[{test_file.name}] {out}")
        if "timeout" in statuses:
            status = "timeout"
        elif "fail" in statuses:
            status = "fail"
        else:
            status = "pass"
        return status, "\n".join(output_parts)

    reference = task_dir / "reference.py"
    ref_status, ref_out = run_suite(reference)
    if ref_status != "pass":
        raise RuntimeError(f"reference failed for {task_dir.name}: {ref_out}")

    mutants = sorted((task_dir / "mutants").glob("*.py"))
    alternatives = sorted((task_dir / "alternatives").glob("*.py"))
    mutant_rows = []
    for path in mutants:
        status, _ = run_suite(path)
        mutant_rows.append({"name": path.stem, "status": status, "killed": status != "pass"})
    alt_rows = []
    for path in alternatives:
        status, out = run_suite(path)
        alt_rows.append({"name": path.stem, "status": status, "false_failure": status != "pass", "output": out})

    killed = sum(1 for row in mutant_rows if row["killed"])
    false_failures = sum(1 for row in alt_rows if row["false_failure"])
    return {
        "task": task_dir.name,
        "reference": ref_status,
        "mutants_total": len(mutant_rows),
        "mutants_killed": killed,
        "kill_rate": (killed / len(mutant_rows)) if mutant_rows else None,
        "alternatives_total": len(alt_rows),
        "false_failures": false_failures,
        "false_failure_rate": (false_failures / len(alt_rows)) if alt_rows else None,
        "mutants": mutant_rows,
        "alternatives": alt_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tests", default="tests", help="test directory inside each task (default: tests)")
    parser.add_argument("--task", help="only score one task directory name")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    task_dirs = sorted(p for p in TASKS_DIR.iterdir() if p.is_dir())
    if args.task:
        task_dirs = [p for p in task_dirs if p.name == args.task]
    if not task_dirs:
        print("no tasks found", file=sys.stderr)
        return 2

    results = [score_task(task_dir, args.tests) for task_dir in task_dirs]
    if args.json:
        print(json.dumps({"tests": args.tests, "tasks": results}, indent=2, ensure_ascii=False))
        return 0

    print(f"SuiteAssay v0.1 prototype — suite: {args.tests}")
    print("task                               mutants  killed  kill_rate  alts  false_fail  ff_rate")
    total_m = total_k = total_a = total_ff = 0
    for r in results:
        total_m += r["mutants_total"]
        total_k += r["mutants_killed"]
        total_a += r["alternatives_total"]
        total_ff += r["false_failures"]
        print(
            f"{r['task']:<34} {r['mutants_total']:>7}  {r['mutants_killed']:>6}  "
            f"{r['kill_rate']*100:>8.1f}%  {r['alternatives_total']:>4}  {r['false_failures']:>10}  "
            f"{r['false_failure_rate']*100:>6.1f}%"
        )
        for alt in r["alternatives"]:
            if alt["false_failure"]:
                print(f"  false failure: {alt['name']} ({alt['status']})")
    if results:
        print("-" * 84)
        print(
            f"{'TOTAL':<34} {total_m:>7}  {total_k:>6}  {(total_k/total_m*100 if total_m else 0):>8.1f}%  "
            f"{total_a:>4}  {total_ff:>10}  {(total_ff/total_a*100 if total_a else 0):>6.1f}%"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
