"""Alternative implementation A1: regex-based parser."""
import math
import re

_MISSING = {"", "na", "n/a", "null", "nan", "none", "-"}
_NUMBER = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


def _one(value):
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("invalid numeric token")
    if isinstance(value, (int, float)):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("invalid numeric token")
        return number
    text = str(value).strip()
    if text.lower() in _MISSING:
        return None
    text = text.replace("$", "").replace(",", "")
    if any(ch.isspace() for ch in text):
        raise ValueError("invalid numeric token")
    if not _NUMBER.match(text):
        raise ValueError("invalid numeric token")
    number = float(text)
    if not math.isfinite(number):
        raise ValueError("invalid numeric token")
    return number


def clean_numeric_column(values):
    return [_one(value) for value in values]
