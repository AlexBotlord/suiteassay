# SuiteAssay Harbor design draft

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
- `validation-results.json` — full local results (2027-01-02T11:08:27Z).

## Local simulation results (no Harbor/Docker available here)
| Task | Oracle (mutants, alternatives → reward) | NOP reward | Weak suite (mutants, alternatives → reward) |
|---|---|---|---|
| `suiteassay-t01-clean-numeric-column` | 8/8, 2/2 → 1.0 | 0.0 | 3/8, 2/2 → 0.0 |
| `suiteassay-t02-convert-speed` | 8/8, 2/2 → 1.0 | 0.0 | 4/8, 2/2 → 0.0 |
| `suiteassay-t03-summarize-groups` | 8/8, 2/2 → 1.0 | 0.0 | 2/8, 2/2 → 0.0 |
| `suiteassay-t04-moving-average` | 8/8, 2/2 → 1.0 | 0.0 | 4/8, 2/2 → 0.0 |
| `suiteassay-t05-trapezoid-integral` | 8/8, 2/2 → 1.0 | 0.0 | 3/8, 2/2 → 0.0 |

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
