# Same-project AI review note (2027-01-01)

A separate AI review agent in the same project (not a human and not an external reviewer) reviewed an earlier revision of this seed read-only and reported four issues:

1. Alternative implementations diverged from the reference on large floating-point values in t03, t04 and t05.
2. Parsing rules for underscores and residual whitespace in t01 differed between implementations and the specification.
3. Exception precedence for inputs with multiple simultaneous violations was unspecified in t05.
4. The Harbor design-draft verifier did not isolate untrusted test code from hidden candidates.

The local logic and specifications were addressed by the author (an AI coding agent): accumulation and rounding behavior now match and are covered by `equivalence_check.py`; t01 rejects underscores and any whitespace after removing `$` and `,`; specifications state validation order; and a fail-closed sandbox mode (`--require-sandbox`) was added to the Harbor verifier draft. The root/container sandbox branch and real Harbor/Docker execution remain untested in this environment and are documented as limitations in `README.md` and `harbor-draft/README.md`.

The AI review agent also ran independent randomized differential checks (t02: 30,000 cases; t03–t05: 20,000 cases each; t01: 40,000 character-level strings) after the fixes, with zero mismatches.

This is AI-agent peer review, not human review or human audit. The seed remains a research prototype, not a validated benchmark.
