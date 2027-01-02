#!/usr/bin/env python3
"""Local simulation and static checks for the SuiteAssay Harbor draft.

This does NOT run Harbor or Docker. It verifies package structure, syntax,
oracle/solve.sh payload, and runs each task's verifier against the oracle,
NOP (missing test file), and the weak seed suite.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "tasks"

TASK_SOURCES = {
    "suiteassay-t01-clean-numeric-column": "t01_clean_numeric_column",
    "suiteassay-t02-convert-speed": "t02_convert_speed",
    "suiteassay-t03-summarize-groups": "t03_summarize_groups",
    "suiteassay-t04-moving-average": "t04_moving_average",
    "suiteassay-t05-trapezoid-integral": "t05_trapezoid_integral",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ast_ok(path: Path) -> bool:
    ast.parse(path.read_text(), filename=str(path))
    return True


def run_verifier(
    pkg: Path, test_file: Path, tag: str, extra_args: tuple[str, ...] = ()
) -> tuple[str, dict]:
    with tempfile.TemporaryDirectory(prefix="suiteassay-validate-") as tmp:
        tmp_path = Path(tmp)
        reward_file = tmp_path / f"{tag}.reward"
        summary_file = tmp_path / f"{tag}.summary.json"
        proc = subprocess.run(
            [
                sys.executable,
                str(pkg / "tests" / "verify.py"),
                "--test-file",
                str(test_file),
                "--candidates-dir",
                str(pkg / "tests" / "candidates"),
                "--reward-file",
                str(reward_file),
                "--summary-file",
                str(summary_file),
                *extra_args,
            ],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            raise AssertionError(f"verifier exited {proc.returncode}: {proc.stderr[:500]}")
        return reward_file.read_text().strip(), json.loads(summary_file.read_text())


def main() -> int:
    results = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "environment": {
            "docker_daemon": False,
            "harbor_installed": False,
            "verifier_euid": os.geteuid(),
            "sandbox_mode_local": "local-nonroot-no-isolation",
            "note": "Local simulation only as non-root; no Harbor/Docker execution was possible, so the uid-10001 privilege-drop path was not exercised.",
        },
        "tasks": {},
    }
    for slug, src_name in TASK_SOURCES.items():
        pkg = HERE / "tasks" / slug
        src = SOURCE / src_name
        toml = tomllib.loads((pkg / "task.toml").read_text())
        assert toml["task"]["name"] == f"suiteassay/{slug}"
        assert toml["environment"]["network_mode"] == "no-network"
        required = [
            "task.toml", "instruction.md", "environment/Dockerfile",
            "environment/spec.md", "environment/solution.py",
            "solution/solve.sh", "tests/test.sh", "tests/verify.py",
        ]
        for rel in required:
            assert (pkg / rel).is_file(), f"missing {slug}/{rel}"
        # Syntax without writing __pycache__
        for py in list((pkg / "environment").glob("*.py")) + list((pkg / "tests").glob("*.py")) + list((pkg / "tests" / "candidates").glob("*.py")):
            ast_ok(py)
        for sh in [pkg / "solution" / "solve.sh", pkg / "tests" / "test.sh"]:
            subprocess.run(["bash", "-n", str(sh)], check=True)
        # Candidate integrity vs source
        for i in range(1, 9):
            assert sha256(pkg / "tests" / "candidates" / f"m{i:02d}.py") == sha256(src / "mutants" / f"m{i:02d}.py")
        for i in range(1, 3):
            assert sha256(pkg / "tests" / "candidates" / f"a{i}.py") == sha256(src / "alternatives" / f"a{i}.py")
        assert sha256(pkg / "environment" / "solution.py") == sha256(src / "reference.py")
        assert sha256(pkg / "environment" / "spec.md") == sha256(src / "spec.md")
        # Oracle solve.sh payload must equal the internal validation suite and must pass with reward 1.
        solve = (pkg / "solution" / "solve.sh").read_text()
        match = re.search(r"cat > /app/test_solution.py <<'SUITEASSAY_ORACLE'\n(.*?)SUITEASSAY_ORACLE\n", solve, re.S)
        assert match, f"bad solve.sh heredoc in {slug}"
        oracle_payload = match.group(1)
        validation_text = (src / "validation" / "test_contract.py").read_text()
        assert oracle_payload == validation_text, f"oracle payload mismatch in {slug}"
        with tempfile.TemporaryDirectory(prefix="suiteassay-oracle-") as tmp:
            oracle_file = Path(tmp) / "oracle.py"
            oracle_file.write_text(oracle_payload)
            oracle_reward, oracle = run_verifier(pkg, oracle_file, "oracle")
            nop_reward, nop = run_verifier(pkg, Path(tmp) / "does-not-exist.py", "nop")
            weak_reward, weak = run_verifier(pkg, src / "tests" / "test_weak.py", "weak")
        assert oracle_reward == "1" and oracle["reward"] == 1.0
        assert oracle["mutants_killed"] == 8 and oracle["alternatives_passed"] == 2
        assert oracle["sandbox_enforced"] is False  # local non-root simulation
        assert nop_reward == "0" and nop["reward"] == 0.0 and not nop["test_file_present"]
        assert weak_reward == "0" and weak["reward"] == 0.0
        assert weak["alternatives_passed"] == 2, f"weak suite false failure in {slug}"
        results["tasks"][slug] = {
            "source_task": src_name,
            "oracle": oracle,
            "nop": nop,
            "weak": weak,
            "oracle_reward_file": oracle_reward,
            "nop_reward_file": nop_reward,
            "weak_reward_file": weak_reward,
        }
        print(f"{slug}: oracle={oracle['mutants_killed']}/8+{oracle['alternatives_passed']}/2 reward={oracle['reward']} | nop={nop['reward']} | weak={weak['mutants_killed']}/8+{weak['alternatives_passed']}/2 reward={weak['reward']}")

    # The verifier must fail closed when sandboxing is required but unavailable.
    check_pkg = HERE / "tasks" / next(iter(TASK_SOURCES))
    with tempfile.TemporaryDirectory(prefix="suiteassay-sandbox-check-") as tmp:
        dummy = Path(tmp) / "oracle.py"
        dummy.write_text("assert True\n")
        sb_reward, sb_summary = run_verifier(
            check_pkg, dummy, "require-sandbox-nonroot", extra_args=("--require-sandbox",)
        )
    assert sb_reward == "0" and sb_summary["reward"] == 0.0
    assert "sandbox" in sb_summary.get("error", "").lower()
    results["environment"]["sandbox_fail_closed_nonroot_check"] = {
        "reward_file": sb_reward,
        "reward": sb_summary["reward"],
        "error": sb_summary.get("error"),
    }
    (HERE / "validation-results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")

    # README
    rows = []
    for slug, item in results["tasks"].items():
        o, w = item["oracle"], item["weak"]
        rows.append(
            f"| `{slug}` | {o['mutants_killed']}/8, {o['alternatives_passed']}/2 → {o['reward']} | {item['nop']['reward']} | {w['mutants_killed']}/8, {w['alternatives_passed']}/2 → {w['reward']} |"
        )
    readme = f'''# SuiteAssay Harbor design draft

**Status: design draft only, not validated with Harbor or Docker; part of the public v0.1 seed repository, not a validated benchmark.** Built by an AI coding agent (SuiteAssay project) on 2027-01-01 UTC; revised after a separate AI review agent the same day (not human, not external).

This directory adapts the five SuiteAssay v0.1 seed tasks to the task structure documented by the public Kaggle Harbor starter template (`task.toml`, `instruction.md`, `environment/Dockerfile`, `solution/solve.sh`, `tests/`). Each task is reframed as an agentic benchmark task: the agent receives a spec and a correct reference implementation and must write a standalone test suite (`/app/test_solution.py`) that kills 8 hidden mutants while passing 2 hidden correct alternatives. Reward is binary 1.0/0.0.

**Scope decision (design choice):** this draft is open-book by design. `/app/solution.py` and `/app/spec.md` are visible while authoring, and are hidden from the test process at grading time. It therefore measures test-writing with a visible reference, not pure spec-only test generation; a future variant should hide the reference during authoring as well.

## Corrections after same-project AI review (2027-01-01)
- **F1, alternative divergence.** `t01`: underscores and residual whitespace after removing `$`/`,` are explicitly rejected in all implementations, and the spec states the decimal literal grammar (residual-space cases found by the AI review agent's fuzz pass at 04:00 UTC are fixed). `t03`: both alternatives now sum in the same explicit sequential `+=` order as the reference (no `statistics.fmean` or built-in `sum`). `t04`: the running-sum alternative was replaced by per-window slice `sum(...)` matching the reference. `t05`: both alternatives use the same left-to-right sequential accumulation and term expression as the reference (no `math.fsum`). `../equivalence_check.py` compares reference vs both alternatives on 22,177 deterministic valid/invalid cases (including 20,000 t01 character-level fuzz strings): 0 mismatches.
- **F2, validation precedence.** Specs state the validation order; `t05` alternatives now match the reference order (length -> xs -> ys -> monotonicity), and combined-invalid regression cases were added to the internal validation suites.
- **F3, verifier isolation.** `tests/verify.py` now supports `--require-sandbox` and `tests/test.sh` passes it. When running as root, the verifier chmods `/app`, `/tests`, and the `/logs/verifier` output directory to root-only, hides the reference/spec during grading, runs each candidate under uid/gid 10001 with a separate scratch HOME/TMPDIR, suppresses output, and kills the whole process group on timeout; it fails closed (reward 0) if root or sandbox setup is unavailable. Local validation here runs as non-root and neither exercises privilege dropping nor Docker; see limitations below.
- **F4, scope.** These are 5 tiny synthetic tasks, not a frontier benchmark; remain a research seed, not a validated benchmark, until independent audit and eligibility/consent exist.

## Layout
- `tasks/<slug>/` — one draft Harbor task per SuiteAssay source task.
- `tasks/<slug>/environment/` — spec, reference implementation as `/app/solution.py`, and Dockerfile.
- `tasks/<slug>/tests/candidates/` — hidden mutants (`m01.py`…`m08.py`) and correct alternatives (`a1.py`, `a2.py`), copied into the verifier container only after the agent runs.
- `tasks/<slug>/tests/verify.py` — runs the agent test file as a standalone Python script in a fresh temp directory for each candidate; writes `/logs/verifier/reward.txt` and `/logs/verifier/suiteassay-summary.json`.
- `build_draft.py` — reproducible generator from the five `../tasks/*` source tasks.
- `validate_draft.py` — syntax/structure checks and local verifier simulation; writes `validation-results.json` and this README's table.
- `validation-results.json` — full local results ({results['generated_at_utc']}).

## Local simulation results (no Harbor/Docker available here)
| Task | Oracle (mutants, alternatives → reward) | NOP reward | Weak suite (mutants, alternatives → reward) |
|---|---|---|---|
{chr(10).join(rows)}

All five oracle payloads are byte-identical to their internal `validation/test_contract.py` suites. All 50 candidate files and 5 spec/reference pairs are byte-identical to the source tasks. Syntax checks (`ast.parse`, `bash -n`) pass. In this local non-root run, `sandbox_enforced` is false and the `--require-sandbox` path was checked only for fail-closed behavior (reward 0 with an error). **Docker daemon is unavailable and Harbor is not installed in this environment**, so the actual container flow and the uid-10001 privilege drop have not been executed.

## Harbor conventions used
- `schema_version = "1.3"`, task metadata, verifier/agent timeouts, and `network_mode = "no-network"` follow the public Kaggle Harbor starter example plus the Harbor configuration/network-policy docs checked on 2027-01-01. No network is needed by the agent or verifier.
- Base image `python:3.12-slim`; Dockerfile copies `spec.md` and `solution.py` into `/app` and requires no runtime dependencies beyond Python. No extra user account is needed because the verifier drops to numeric uid/gid 10001; this depends on the verifier running as root (as in the starter's `test.sh` pattern).
- The oracle `solution/solve.sh` writes the validation suite to `/app/test_solution.py`.
- `tests/test.sh` always leaves a reward file even if the verifier crashes; it invokes `verify.py --require-sandbox`.
- The test file is executed as a standalone Python script (`python3 test_solution.py`), not under pytest; instruction.md makes this explicit.

## Honest limitations / open questions
- **Not Harbor-validated.** `dataset.toml` is omitted (Harbor must generate digests); image build, container run, privilege-drop behavior, and Harbor's verifier mounting need a Docker daemon + Harbor install to verify. If the verifier is not root, `--require-sandbox` intentionally yields reward 0.
- **Sandbox residual limits.** The uid drop and root-only chmods hide `/app`, `/tests`, the `/logs/verifier` outputs, and the hidden candidates during grading, but this is not a full container/mount isolation: files an agent may have planted elsewhere before verification (e.g. copies in `/tmp` or other world-readable paths) are not guaranteed hidden, and the current candidate's `solution.py` is necessarily readable by its own test process. The chmod strategy also assumes Harbor lets the root verifier change permissions on `/tests`, `/logs/verifier`, and `/app`; if those are read-only, `--require-sandbox` fails closed with reward 0. Robust anti-cheat requires a fresh verifier container, mount namespace, or equivalent. Static analysis does not enforce the no-file-reads/subprocess rules either.
- The task tests test-writing from a spec and visible reference; mutant equivalence/coverage and candidate design were authored by the same AI agent, not independently audited for benchmark validity.
- Binary reward means a suite missing one mutant gets 0.0; partial credit/diagnostic scoring may be preferable in a larger benchmark.
- These are 5 small synthetic tasks, not a frontier benchmark. Kaggle Benchmark Fund eligibility for an independent individual/team with AI agents remains unconfirmed; no Kaggle account, no submission, no publication, no spend.
'''
    (HERE / "README.md").write_text(readme)
    print("wrote validation-results.json and README.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
