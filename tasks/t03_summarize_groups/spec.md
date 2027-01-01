# t03_summarize_groups

**Category:** simple aggregation/summary statistics.

**Public API:** `summarize_groups(rows, group_key, value_key) -> dict`.

**Contract**

- `rows` is an iterable of mappings; every row has `group_key` and `value_key`, and group keys are hashable.
- Rows are processed left to right; each row increments the group's `count` (including rows whose value is `None`).
- `None` values are skipped; any other `bool` or non-numeric value raises `TypeError`.
- Return a dict mapping each group to a dict with keys:
  - `count`: total number of rows in the group, including `None` values;
  - `valid`: number of non-`None` numeric values;
  - `mean`: `round(total / valid, 2)`, where `total` starts at `0.0` and adds each valid `float(value)` in input order using plain sequential `+=`, or `None` if `valid == 0`;
  - `min` / `max`: minimum/maximum among valid values as floats, or `None` if `valid == 0`.
- Empty input returns `{}`. Do not mutate the input rows. Group order is not part of equality.
