# SuiteAssay roadmap (working document)

**Status: public seed v0.1 is available; this roadmap is a proposed direction, not a promise of dates or funding.** Scope and priorities may change after public feedback, independent review and available resources. Nothing here should be read as a claim that the current seed is a validated benchmark.

See [README.md](README.md) for what is implemented and tested today, and for the honest limitations.

## Current state (v0.1 seed)

- 5 small synthetic Python tasks; 40 semantic mutants; 10 separately written correct alternatives.
- Local runner, static baseline, reference-vs-alternatives equivalence check (22,177 deterministic cases) and a Harbor-layout design draft validated only by local simulation.
- Reproducible local checks via `python3 scripts/check_seed.py`.
- AI-agent peer review documented in [AI-REVIEW.md](AI-REVIEW.md); no independent human audit or real Docker/Harbor execution yet.
- Methodology and proposed (not yet pre-registered) evaluation protocol: [METHODOLOGY.md](METHODOLOGY.md).

## Design principles we intend to keep

1. **Measure test-writing directly.** Grade standalone test suites by whether they kill hidden semantic mutants and pass hidden correct alternatives; report false failures on alternatives as a co-primary guard, not a footnote.
2. **Be explicit about scope.** The seed measures open-book test-writing (reference visible while writing, hidden at grading). Same-author code-and-tests writing is the motivation, not a condition measured by the seed.
3. **Fail closed and make gaming hard.** Hidden scoring candidates, isolation of hidden paths, process timeouts and anti-cheat probes are part of the verifier design; an isolation failure yields no score, not a guess.
4. **Receipts and pre-registration.** Any model evaluation should freeze hypotheses, seeds and scoring rules before paid runs, and publish per-run receipts and hashes so results can be recomputed.
5. **Publish negative and null results.** If the benchmark cannot be responsibly validated, or iterative repair does not transfer to hidden mutants, that result is published with the same care.
6. **Stay non-commercial and open.** Code MIT, synthetic task data CC0, reports CC BY 4.0 where applicable; no paid tier or store promotion in the project.

## Proposed sequence (contingent on resources and feedback)

### Phase 0 — public seed (done, v0.1)

Publish the small seed, exact local checks, limitations and review notes. Invite reproducibility reports and task/method proposals through GitHub Issues.

### Phase 1 — validation and hardening

- Run real Docker/Harbor execution and test the root/privilege-drop sandbox and fail-closed branch.
- Commission or obtain independent human review of task specifications, mutant/alternative pairs and ambiguity risks (not full-corpus validation).
- Add anti-cheat probes and verify them against the real verifier.
- Expand the task corpus toward 12 tasks / 144 mutants (96 hidden + 48 development) / 24 alternatives, with clearer domain coverage (numeric/data processing, parsing/validation, graph/geometry, stateful APIs).
- Freeze a pre-registration protocol and a first public report on the seed and its failure modes.

### Phase 2 — methodology study

- Expand toward 24 tasks / 288 mutants (192 hidden + 96 development) / 48 alternatives.
- Compare one-shot test generation with a feedback/repair loop that sees only development mutants; grade only on hidden mutants and hidden correct alternatives.
- Measure kill rate, false-failure rate, development-to-hidden transfer gap, cost per killed mutant and runtime, with confidence intervals.
- Publish an interim report, negative results and a replication kit; invite external replication.

### Phase 3 — v1.0 and adoption

- Reach 40 tasks / 480 mutants (320 hidden + 160 development) / 80 hidden alternatives, subject to validation and independent review.
- Freeze a versioned dataset and report; issue DOIs, a benchmark card and a static public results snapshot.
- Invite external replications, task contributions and methodological criticism. Do not launch a leaderboard until the verifier, isolation and evaluation protocol have been independently checked.

## Explicit non-goals for now

- No claim of being first, no scale-leadership claim over larger existing benchmarks, and no claim of human review that has not occurred.
- No public leaderboard on the unvalidated seed.
- No paid product, no commercial promotion and no hidden network access in the seed harness.
- No automatic assumption that additional funding is available; milestones depend on actual resources and reviewer/community feedback.

## Getting involved

- **Reproducibility reports and bugs:** open an issue using the reproducibility-report template.
- **Task or methodology proposals:** use the task-proposal template; accepted task data is released under CC0 1.0 and code under MIT.
- **Code or documentation changes:** run `python3 scripts/check_seed.py` and follow [CONTRIBUTING.md](CONTRIBUTING.md) and the pull-request template; disclose AI assistance and keep claims tied to actual validation.
