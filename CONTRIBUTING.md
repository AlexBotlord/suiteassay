# Contributing to SuiteAssay

SuiteAssay is an early research seed (v0.1), not a validated benchmark or a finished product. Contributions that improve the honesty, reproducibility and usefulness of the seed are welcome.

## Current scope

- Python 3.12, standard library only; the seed runs offline.
- Each task has a specification, a reference implementation, semantic mutants and multiple correct alternative implementations.
- The primary metric is mutant kill rate; the co-primary guard is false-failure rate on correct alternatives.
- The seed is **open-book**: the reference implementation is visible while writing tests and hidden at grading. Same-author code-and-tests writing is the motivation, not the condition measured here.
- Results and limitations are documented in [README.md](README.md), [AI-REVIEW.md](AI-REVIEW.md) and `harbor-draft/README.md`. Do not describe the seed as a validated benchmark or claim human review that has not happened.

## Useful contributions

- Reproducible bug reports and ambiguities in specifications, mutants or alternatives.
- Independent replications of the seed checks (local or in a real Docker/Harbor environment).
- Task proposals for future versions (clear specification, semantic mutants, independently written correct alternatives).
- Documentation fixes, accessibility improvements and small tooling contributions.
- Critical review of methodology, measurements and threats to validity.

## Before opening a pull request

Run the one-command seed check from the repository root:

```bash
python3 scripts/check_seed.py
```

Or run the individual checks:

```bash
python3 runner.py --tests validation        # expect 40/40 mutants, 0/10 false failures
python3 runner.py --tests tests             # expect 16/40 mutants, 0/10 false failures
python3 equivalence_check.py                # expect 22,177 cases, 0 mismatches
python3 static_audit.py --tests validation  # expect 0 tautologies / 0 flagged files
python3 harbor-draft/validate_draft.py      # local simulation only; no Docker/Harbor
```

Keep changes focused, explain what you changed and why, and include exact commands/results for any claim. If a change alters expected numbers, update the documentation and the documented check expectations in the same pull request.

## Evidence and disclosure rules

- Report actual results, including negative or failed results. Do not cherry-pick or inflate claims.
- Disclose AI assistance and its role in contributed code, tests or documentation; do not present AI output as human review.
- Do not submit other people's private data, credentials, tokens or unpublished personal information.
- Do not add paid product promotions or affiliate links. Keep the project non-commercial and open.
- Do not add hidden network calls, telemetry or code that bypasses the offline/sandbox limitations.
- If you find a security or sandbox weakness, describe it carefully in an issue without posting active exploit payloads against third-party systems; avoid testing systems you do not own.

## Licensing

By contributing code, you agree it is provided under the repository's MIT License. By contributing task data, specifications, mutants or alternatives, you agree it is provided under CC0 1.0. Only contribute material you have the right to release under those terms.
