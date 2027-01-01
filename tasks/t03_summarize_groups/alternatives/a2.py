"""Alternative implementation A2: defaultdict of lists with sequential summation."""
from collections import defaultdict


def _as_number(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value must be numeric or None")
    return float(value)


def _summarize(values):
    count = len(values)
    numbers = [number for value in values if (number := _as_number(value)) is not None]
    if not numbers:
        return {"count": count, "valid": 0, "mean": None, "min": None, "max": None}
    total = 0.0
    for number in numbers:
        total += number
    return {
        "count": count,
        "valid": len(numbers),
        "mean": round(total / len(numbers), 2),
        "min": min(numbers),
        "max": max(numbers),
    }


def summarize_groups(rows, group_key, value_key):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row[group_key]].append(row[value_key])
    return {group: _summarize(values) for group, values in buckets.items()}
