"""Reference implementation for t01_clean_numeric_column."""
import math

MISSING = {"", "na", "n/a", "null", "nan", "none", "-"}


def clean_numeric_column(values):
    out = []
    for value in values:
        if value is None:
            out.append(None)
            continue
        if isinstance(value, bool):
            raise ValueError(f"invalid numeric token: {value!r}")
        if isinstance(value, (int, float)):
            number = float(value)
            if not math.isfinite(number):
                raise ValueError(f"invalid numeric token: {value!r}")
            out.append(number)
            continue
        s = str(value).strip()
        if s.lower() in MISSING:
            out.append(None)
            continue
        s = s.replace("$", "").replace(",", "").lstrip("-")
        if "_" in s or any(ch.isspace() for ch in s):
            raise ValueError(f"invalid numeric token: {value!r}")
        try:
            number = float(s)
        except ValueError as exc:
            raise ValueError(f"invalid numeric token: {value!r}") from exc
        if not math.isfinite(number):
            raise ValueError(f"invalid numeric token: {value!r}")
        out.append(number)
    return out
