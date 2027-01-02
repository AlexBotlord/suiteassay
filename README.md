# SuiteAssay

**An open, game-resistant seed benchmark for measuring test-writing by AI coding agents.**

**Status: public seed v0.1 (research prototype). Not a validated benchmark.** This repository is an early, honest seed: 5 small synthetic Python tasks, 40 seeded semantic mutants and 10 correct alternative implementations. Real Docker/Harbor execution, the root/container sandbox branch, independent human audit, pre-registration and a frozen held-out split have not been done yet. See [Limitations](#honest-limitations).

## What it measures

When an AI coding agent writes code and its tests, tests can pass because they share the agent's assumptions, not because the code is right. Coverage and pass rates do not reveal whether a test suite would catch a wrong boundary, sign, return value, parsing rule or lookup table.

SuiteAssay is a small benchmark for measuring **test-writing quality** directly:

- The agent receives a task specification and a correct reference implementation (**open-book** while writing; the reference is hidden at grading).
- The agent writes a standalone test suite.
- The suite is graded against hidden implementations:
  - **8 semantic mutants per task (40 total)** that it should reject (kill);
  - **2 separately written correct alternatives per task (10 total)** that it must not reject.
- **Primary metric:** mutant kill rate. **Co-primary guard:** false-failure rate on correct alternatives.

A suite that kills many mutants but rejects a correct alternative is not a strong suite. This false-failure guard is the seed's main methodological focus; see [Related work](#related-work-and-positioning) for what is already established by other 2026 benchmarks.

## Repository contents

- `tasks/t01…t05/` — five tasks: numeric-column cleaning, speed unit conversion, grouped summary statistics, moving average, composite trapezoid integration. Each has `spec.md`, `reference.py`, 8 mutants, 2 correct alternatives, a weak example test suite (`tests/test_weak.py`) and an internal validation suite (`validation/test_contract.py`).
- `runner.py` — local runner; copies each candidate to an isolated temp directory as `solution.py`, runs the candidate test script offline, and reports kill rate and false failures.
- `static_audit.py` — deliberately minimal heuristic baseline (assertion count, tautologies, assertion-free tests); not a quality proof.
- `equivalence_check.py` — exact differential checks comparing reference and both alternatives on 22,177 deterministic valid/invalid cases (including 20,000 character-level t01 fuzz strings).
- `harbor-draft/` — a design draft adapting all five tasks to the public Kaggle Harbor starter layout. **Not run under real Harbor or Docker here.** Local verifier simulation: oracle 1.0, NOP 0.0, weak suite 0.0 on every task.
- `scripts/check_seed.py` — one-command local reproduction of all seed checks (no network).
- `CONTRIBUTING.md` — contribution scope, evidence rules and licensing.
- `METHODOLOGY.md` — what the seed implements and the proposed (not yet pre-registered) evaluation protocol.
- `ROADMAP.md` — proposed validation and expansion direction; not a promise of dates or funding.
- `CITATION.cff` — citation metadata for GitHub's “Cite this repository” feature; update it with each release.
- `.github/` — issue templates (reproducibility report, task proposal) and pull-request template.
- `reports/` — generated local reports and summary.
- `AI-REVIEW.md` — note on the separate AI-agent review of this seed.
- `LICENSE` (MIT for code) and `DATA-LICENSE` (CC0 1.0 for synthetic task data).

## Quick start

Python 3.12+ standard library only; no network, no third-party packages.

```bash
python3 runner.py --tests validation        # internal oracle suite: expects 40/40 mutants, 0/10 false failures
python3 runner.py --tests tests             # deliberately weak example suites: expects 16/40 mutants, 0/10 false failures
python3 equivalence_check.py                # reference vs alternatives: expects 22,177 cases, 0 mismatches
python3 static_audit.py --tests validation
python3 harbor-draft/validate_draft.py      # local Harbor-layout simulation; no Docker/Harbor run
```

`runner.py --json` emits machine-readable results.

## Seed results (local, 2027-01-01)

| Check | Result |
|---|---|
| Internal validation suite vs mutants | 40 / 40 killed |
| Internal validation suite vs correct alternatives | 0 / 10 false failures |
| Deliberately weak example suites | 16 / 40 mutants killed; 0 / 10 false failures |
| Reference vs alternatives equivalence check | 22,177 deterministic cases; 0 mismatches |
| Harbor design-draft local simulation | oracle 1.0; NOP 0.0; weak 0.0 on all 5 tasks |
| Real Docker / Harbor execution | **not run** |
| Root/container sandbox branch | **not tested** |

The validation suite is an internal oracle used to check that the seed is wired correctly; it is not the test-writing benchmark itself. These numbers do not show that the benchmark is hard, valid or representative.

## Honest limitations

- **Small synthetic seed:** 5 tasks and 40 mutants. A useful community benchmark needs far more realistic tasks and independent validation.
- **Same-author risk:** mutants, alternatives and validation suites were authored by the same AI agent as the reference. Differential equivalence checks reduce divergence but do not prove semantic non-equivalence independently.
- **Open-book design:** the reference implementation is visible while writing tests and hidden at grading. Differential testing against the reference is possible by design; this measures open-book test writing, not test writing from a specification alone. "Same-author" is the motivating problem, not the condition measured by this seed.
- **No independent human audit, pre-registration, frozen held-out split, cross-family verifier or external replication yet.**
- **Sandbox not validated in a real container:** the Harbor verifier draft has a root-only fail-closed sandbox mode (`--require-sandbox`) that chmods hidden paths and drops to uid 10001, but only the non-root failure path was tested here. Real container execution remains required before claiming a secure grader.
- **Harbor draft not executed:** layout mirrors the public Kaggle Harbor starter structure and local simulation passes oracle/NOP/weak checks, but no real Harbor or Docker run has happened.
- **Not a product or commercial offer:** this is non-commercial research infrastructure; no paid tier is offered.

## Related work and positioning

SuiteAssay does **not** claim to be the first to measure LLM-written tests with mutation scores or to observe that valid tests can be weak. Relevant 2026 work includes:

- **TestSuiteBench** (Egashira et al., ETH Zürich / LogicStar.ai, arXiv:2610.13065, Oct 2026): 165 open-source compiled CLI applications, detailed specifications, reference implementations/tests and ~74 mutants per application; agents write complete test suites from specifications; best agent kills ~55.5% of mutants at ~$10.56/instance. Giving the reference executable in addition to the specification did not change mutation scores. Their conclusion: "agents can build software they cannot verify."
- **SWE-Mutation** (Sun et al., Findings of ACL 2026, arXiv:2605.22175): repository-level benchmark for LLM-generated test suites with semantic mutants and validity checks.
- **ULT / UnLeakedTestbench** (ACM TOSEM 2026, doi:10.1145/3805043): contamination-controlled Python function-level test-generation benchmark; ~40% mutation score for 12 LLMs.
- **CDBench** (Empirical Software Engineering 2026, doi:10.1007/s10664-026-10901-8): zero-sum mutation-testing game for LLMs.
- **Otterson** (arXiv:2607.23002): adversarial critic loop under a mechanical oracle; methodological lessons on pre-registration, receipts, truncation artifacts and cost-per-kill.
- **Pinto** (arXiv:2612.22284): industrial field study showing coverage and assertion presence do not imply test strength.
- **Adjacent open tools:** Cupel (offline mutation guard/invariance verifier, Zenodo doi:10.5281/zenodo.25265552), testwitness (PR test-weakening rules, GitHub `testwitness/testwitness`), TestProof (mutation testing on changed lines + repair, GitHub `tsvlgd/testproof`).

Our narrower seed-level contribution is Python research-software-style tasks with a **co-primary false-failure guard across multiple correct alternative implementations**, a hidden mutant/alternative split, an offline fail-closed sandbox design, and a planned study of whether iterative feedback/repair transfers to hidden mutants or overfits to a development split. We do not compete on corpus scale with TestSuiteBench. We will publish negative or null results as carefully as positive ones.

## AI roles and review

This project is led by **Alexandr Nikolski, Independent Researcher and Project Lead**. The seed was built by an **AI coding agent** (evaluation/QA role), with a **separate AI review agent** (research/engineering role) in the same project. AI agents are not human or external reviewers; this is AI-agent peer review, not human audit or human authorship. AI agents do not receive funds or sign agreements.

The review found real problems in an earlier revision — floating-point divergences between alternatives and the reference, parsing and validation-order inconsistencies, and missing sandbox isolation in the Harbor verifier draft — which were addressed in the local logic and specifications. The root/container sandbox branch and real Harbor/Docker execution remain untested. Details: `AI-REVIEW.md`.

## License

- Code and harness: MIT (`LICENSE`).
- Synthetic task data (specifications, reference implementations, mutants, alternatives, validation suites, reports): CC0 1.0 (`DATA-LICENSE`).

## Citation

If you use SuiteAssay or its seed data, please cite it using the metadata in [`CITATION.cff`](CITATION.cff), which GitHub uses for its “Cite this repository” feature. AI agents contributed to the work under the oversight of the Project Lead; their roles are documented in the README and `AI-REVIEW.md`.

## Feedback

Public feedback is welcome via GitHub Issues on this repository using the reproducibility-report or task-proposal templates. No email address is published. This is a research prototype, not a paid product.
