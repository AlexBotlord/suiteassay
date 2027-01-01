# t05_trapezoid_integral

**Category:** numerical edge cases (integration).

**Public API:** `trapezoid_integral(xs, ys) -> float`.

**Contract**

- `xs` and `ys` are iterables of finite `int`/`float` values; `bool` and other non-numeric types raise `TypeError`; non-finite values raise `ValueError`.
- Length must be at least 2 and equal for both sequences; otherwise raise `ValueError`.
- `xs` must be strictly increasing; duplicate or decreasing x values raise `ValueError`.
- Validation order: materialize both sequences; check equal length, then minimum length (both `ValueError`); validate every `xs` item (type then finiteness), then every `ys` item (type then finiteness); then check strict monotonicity of `xs`.
- Compute `area` starting from `0.0`, adding terms left to right:
  `area += (xs[i+1] - xs[i]) * (ys[i] + ys[i+1]) / 2.0` for `i = 0 .. n-2`.
  Return `round(area, 6)`.
- Do not mutate input sequences.
