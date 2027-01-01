# t04_moving_average

**Category:** simple aggregation / window statistics.

**Public API:** `moving_average(values, window) -> list[float]`.

**Contract**

- `values` is an iterable of finite `int`/`float` values; `bool`, strings and other types raise `TypeError`; non-finite values raise `ValueError`.
- `window` must be an `int` (not `bool`) and `1 <= window <= len(values)`; wrong type raises `TypeError`, out-of-range raises `ValueError`.
- Return `len(values) - window + 1` floats: output `i` is `round(sum(values[i:i+window]) / window, 4)` using Python's built-in `sum` on the window slice.
- Validation order: `window` type is checked first, then values are converted/validated left to right, then the window range is checked. Empty input raises `ValueError` (since no valid window exists). Do not mutate the input.
