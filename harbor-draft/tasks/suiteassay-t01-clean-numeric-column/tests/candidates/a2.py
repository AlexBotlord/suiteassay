"""Alternative implementation A2: explicit normalization helpers."""
import math


def _normalize_text(text):
    return text.strip().lower()


def _parse_text(text, missing):
    normalized = _normalize_text(text)
    if normalized in missing:
        return None
    cleaned = normalized.replace("$", "").replace(",", "")
    if not cleaned:
        raise ValueError("empty numeric token")
    if "_" in cleaned:
        raise ValueError("underscores are not allowed")
    if any(ch.isspace() for ch in cleaned):
        raise ValueError("whitespace is not allowed inside a numeric token")
    number = float(cleaned)
    if not math.isfinite(number):
        raise ValueError("non-finite numeric token")
    return number


def clean_numeric_column(values):
    missing = {"", "na", "n/a", "null", "nan", "none", "-"}
    result = []
    for value in values:
        if value is None:
            result.append(None)
        elif isinstance(value, bool):
            raise ValueError("bools are not numeric data")
        elif isinstance(value, (int, float)):
            number = float(value)
            if not math.isfinite(number):
                raise ValueError("non-finite numeric value")
            result.append(number)
        else:
            try:
                result.append(_parse_text(str(value), missing))
            except ValueError as exc:
                raise ValueError(f"cannot parse numeric token: {value!r}") from exc
    return result
