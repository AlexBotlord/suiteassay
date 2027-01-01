# Methodology (v0.1 seed and proposed evaluation protocol)

**Status: public seed methodology draft, 1 January 2027.** This document describes what the v0.1 seed currently implements, and the protocol we intend to freeze before any paid model evaluation. The seed is a research prototype, not a validated benchmark. The proposed protocol below has **not** been pre-registered or run yet.

See [README.md](README.md) for current results and limitations, and [ROADMAP.md](ROADMAP.md) for the proposed sequence of work.

## 1. Scope and terminology

- **Measured condition:** **open-book test-writing**. The agent receives a specification and a correct reference implementation while authoring tests; at grading, the reference and all scoring candidates are hidden and the test suite is run against hidden candidates.
- **Motivation, not measured condition:** same-author code-and-tests writing. The motivating risk is that an agent writing both code and tests may share the same wrong assumptions. The v0.1 seed does not measure autonomous code-plus-test writing; any such condition would be a separate experiment and reported separately.
- **Not claimed:** novelty, "first" status, or scale leadership. Prior benchmarks and tools already cover mutation-based evaluation of AI-written tests; see README related work.

## 2. Task construction

Each task is a small, deterministic Python function or module with:

1. **Specification** (`spec.md`): public contract, including validation order, return types/shapes, edge cases and error behavior.
2. **Reference implementation** (`reference.py`): a correct implementation of the spec, visible to the test author in the open-book condition.
3. **Semantic mutants** (`mutants/m01.py`…): implementations that differ from the contract in an observable behavior; the test suite should reject (kill) each mutant.
4. **Correct alternatives** (`alternatives/a1.py`, `a2.py`): separately written implementations with different internals but the same observable contract; the test suite must pass both.
5. **Weak example suite** (`tests/test_weak.py`): a deliberately incomplete suite used as a baseline sanity check, not a target to imitate.
6. **Internal validation suite** (`validation/test_contract.py`): an internal oracle used to verify task wiring; it is not a hidden test-writing benchmark.

### Validity checks for v0.1

- **Reference/alternative equivalence:** deterministic differential tests (`equivalence_check.py`) compare reference and both alternatives on 22,177 generated valid and invalid inputs, including 20,000 character-level fuzz strings for `t01`; current result: 0 mismatches.
- **Validation precedence:** specs state validation order; combined-invalid cases are included where behavior depends on order.
- **Semantic difference:** mutants are intended to be observably wrong; equivalence checks reduce accidental divergence of alternatives, but do not prove semantic non-equivalence independently.
- **Limits:** task data, mutants, alternatives and validation suites were authored by the same AI agent; no independent human audit yet. Open-book access makes differential testing against the visible reference possible by design.

## 3. Grading

- The test file is a standalone Python script using only the standard library; top-level assertions (or explicit `AssertionError`) are expected. Exit code 0 means the suite passes a candidate; any exception means failure.
- At grading, the candidate implementation is placed as `solution.py` in a fresh working directory with the test file. The test process must not rely on the reference, spec, hidden candidates or network access.
- **Primary metric:** hidden mutant kill rate — fraction of hidden scoring mutants on which the suite fails.
- **Co-primary guard:** false-failure rate on hidden correct alternatives — fraction of alternatives on which the suite fails, evaluated per alternative. A suite that kills more mutants but rejects a correct alternative is not treated as strictly better.
- **v0.1 local runner:** `runner.py` scores a suite as above; `static_audit.py` is only a minimal heuristic baseline (assertion count, tautologies, assertion-free tests), not a quality proof.
- **v0.1 Harbor-layout draft:** binary reward 1.0 only if all 8 mutants are killed and both alternatives pass; otherwise 0.0. Local simulation gives oracle 1.0, NOP 0.0, weak 0.0. Real Docker/Harbor execution has not been run.

## 4. Proposed evaluation protocol (not yet pre-registered)

Before paid model runs, freeze a protocol commit containing hypotheses, task versions, split assignments, prompts, model conditions, seeds, scoring code, stop/kill rules and analysis code.

- **Conditions (proposed):** at minimum one-shot test generation vs iterative feedback/repair that receives feedback only on a development set of mutants for the same task. Grading uses only hidden scoring mutants and hidden alternatives.
- **Development/hidden split (proposed for expanded corpus):** 8 scoring mutants and 4 development mutants per task, plus 2 hidden correct alternatives. The v0.1 seed has 8 mutants per task total and does not yet implement the development split as a separate condition.
- **H1:** iterative feedback/repair improves hidden mutant kill rate over one-shot generation on the same tasks.
- **H2:** false-failure rate on hidden correct alternatives remains within a pre-declared acceptable bound. Both hypotheses can fail; null/negative results are reported.
- **Secondary measures:** development-to-hidden transfer gap (if a development split exists), cost per killed mutant, runtime, operational/invalid run rates, and descriptive coverage only.
- **Receipts:** per run, record provider/model/version, settings, seed, truncation flags, cost, task/test/mutant hashes, verdicts and artifacts; publish logs sufficient to recompute reported aggregates without exposing secrets or private data.
- **Statistics:** task-level/cluster bootstrap 95% confidence intervals; paired comparisons on the same tasks; report operational failures and invalid runs as data; do not generalize from a small synthetic Python corpus to all software.

## 5. Sandboxing and anti-cheat

- **Fail closed:** if isolation cannot be established, the verifier must emit no positive score. The Harbor design draft supports `--require-sandbox` and exits with reward 0 on non-root local runs.
- **Root/container design (not yet validated in Docker/Harbor):** when running as root, the draft chmods hidden paths (`/app`, `/tests`, verifier outputs) to root-only, copies the candidate and test file into a per-candidate work directory, drops to uid/gid 10001 with a separate scratch HOME/TMPDIR, suppresses candidate output and kills the process group on timeout.
- **Residual limits:** this is not full container/mount isolation; files planted in other world-readable locations may not be hidden, and the current candidate's `solution.py` is necessarily readable by its own test process. A fresh verifier container or equivalent isolation is required for robust anti-cheat. Static rules against file reads/subprocesses are not enforced by the local runner.
- **Recording changes:** any anti-cheat probe, sandbox test or mutant/alternative replacement after a protocol freeze is documented and versioned; hidden scoring sets are not used for tuning prompts or repairing suites.

## 6. Data, licensing and AI roles

- Code and harness: MIT; synthetic task data: CC0 1.0; reports: CC BY 4.0 where applicable.
- AI agents do not receive funds and do not sign agreements. Any human review is reported as such only when actually performed by named humans; AI-agent review is disclosed as AI-agent review.
- Negative, null and failed results are published with the same care as positive results.

## 7. Open questions before v1.0

- Real Docker/Harbor execution and root/privilege-drop sandbox behavior.
- Independent human review of specifications, mutants and alternatives (stratified spot-audit, not full-corpus validation).
- Development/hidden split design and whether iterative feedback transfers or overfits.
- Equivalent or near-equivalent mutants; contamination and model drift; cross-family verifier checks.
- Whether the corpus is hard and representative enough to justify a public leaderboard; no leaderboard is planned before independent validation.
