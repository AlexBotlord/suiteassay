# t01_clean_numeric_column

**Category:** tabular data cleaning and validation.

**Public API:** `clean_numeric_column(values) -> list[float | None]`.

**Contract**

- `values` is an iterable of items.
- If an item is `None`, output `None`.
- If an item is a `bool`, raise `ValueError` (bools are not numeric data here).
- If an item is an `int` or `float`, output `float(item)`; non-finite values raise `ValueError`.
- Otherwise convert the item to `str`, strip surrounding whitespace, and compare case-insensitively with the missing tokens `{"", "na", "n/a", "null", "nan", "none", "-"}`. Missing tokens output `None`.
- Remove `$` and `,` from the remaining text, then parse as a finite float. The remaining text must be an ordinary decimal float literal (optional sign, digits with optional decimal point, optional exponent); underscores and any whitespace are not allowed. In particular, removing `$` or `,` must not leave spaces inside or at the ends of the numeric text (`"9 $"`, `"$ 5"`, `"1 000"` are invalid). Invalid or non-finite text raises `ValueError`.
- Validation order: items are processed left to right; within an item, type/missing-token checks happen before numeric parsing.
- Return a new list; do not mutate the input.
