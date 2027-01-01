# t02_convert_speed

**Category:** unit conversion.

**Public API:** `to_kmh(values, unit) -> list[float]`.

**Contract**

- `unit` is a string, case-insensitive and stripped of surrounding whitespace: `"mph"`, `"m/s"`, `"knots"` or `"km/h"`. Unknown units raise `ValueError`.
- Accepted conversion factors to km/h: `mph = 1.609344`, `m/s = 3.6`, `knots = 1.852`, `km/h = 1.0`.
- `values` is an iterable of finite non-negative `int`/`float` values; `bool` is rejected with `TypeError`. Negative or non-numeric or non-finite values raise `ValueError`/`TypeError` as appropriate (negative/non-finite: `ValueError`; wrong type: `TypeError`).
- Return a list of `float`, each computed as `round(value * factor, 3)`.
- Validation order: the unit is validated before any value; values are processed left to right, checking type (`TypeError`) before finiteness/negativity (`ValueError`).
