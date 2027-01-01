#!/usr/bin/env python3
"""Run the SuiteAssay v0.1 seed checks and assert the documented baseline results.

This is a local reproducibility check only. It does NOT run Harbor or Docker
and does NOT validate the seed as a benchmark; see README.md for limitations.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd: list[str], cwd: Path = ROOT) -> str:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        raise SystemExit(f"command failed ({proc.returncode}): {' '.join(cmd)}")
    return proc.stdout + proc.stderr


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")


def main() -> int:
    print("SuiteAssay v0.1 seed checks (local; no Harbor/Docker validation)")

    out = run([sys.executable, "runner.py", "--tests", "validation"])
    expect(
        re.search(r"^TOTAL\s+40\s+40\s+100\.0%\s+10\s+0\s+0\.0%\s*$", out, re.M)
        is not None,
        "validation suite should kill 40/40 mutants with 0/10 false failures",
    )
    print("  validation suite: 40/40 mutants, 0/10 false failures [OK]")

    out = run([sys.executable, "runner.py", "--tests", "tests"])
    expect(
        re.search(r"^TOTAL\s+40\s+16\s+40\.0%\s+10\s+0\s+0\.0%\s*$", out, re.M)
        is not None,
        "weak example suites should kill 16/40 mutants with 0/10 false failures",
    )
    print("  weak example suites: 16/40 mutants, 0/10 false failures [OK]")

    # equivalence_check.py rewrites reports/equivalence-check.json (including a
    # timestamp), so run it on a temporary copy to keep the working tree clean.
    with tempfile.TemporaryDirectory(prefix="suiteassay-check-") as tmp:
        tmp_path = Path(tmp)
        shutil.copytree(ROOT / "tasks", tmp_path / "tasks")
        shutil.copy2(ROOT / "equivalence_check.py", tmp_path / "equivalence_check.py")
        (tmp_path / "reports").mkdir()
        out = run([sys.executable, str(tmp_path / "equivalence_check.py")], cwd=tmp_path)
    expect(
        "TOTAL: 22177 cases, 0 mismatches" in out,
        "equivalence check should report 22,177 cases and 0 mismatches",
    )
    print("  equivalence check: 22,177 cases, 0 mismatches [OK]")

    out = run([sys.executable, "static_audit.py", "--tests", "validation"])
    expect(
        "TOTAL files=5 assertions=31 tautologies=0 flagged_files=0" in out,
        "static audit should report 5 files, 31 assertions, 0 tautologies",
    )
    print("  static audit: 5 files, 31 assertions, 0 tautologies [OK]")

    # Run the Harbor design-draft simulation on a temporary copy so it does not
    # rewrite tracked generated files in the working tree.
    with tempfile.TemporaryDirectory(prefix="suiteassay-check-") as tmp:
        tmp_path = Path(tmp)
        shutil.copytree(ROOT / "tasks", tmp_path / "tasks")
        shutil.copytree(ROOT / "harbor-draft", tmp_path / "harbor-draft")
        out = run(
            [sys.executable, str(tmp_path / "harbor-draft" / "validate_draft.py")],
            cwd=tmp_path,
        )
    oracle_lines = re.findall(r"oracle=.*reward=1\.0 \| nop=0\.0", out)
    weak_lines = re.findall(r"weak=.*reward=0\.0", out)
    expect(len(oracle_lines) == 5, "harbor simulation should show oracle 1.0 / NOP 0.0 on 5 tasks")
    expect(len(weak_lines) == 5, "harbor simulation should show weak reward 0.0 on 5 tasks")
    print("  Harbor design-draft local simulation: oracle 1.0, NOP 0.0, weak 0.0 [OK]")

    print("All seed checks passed. This is a research prototype, not a validated benchmark.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
