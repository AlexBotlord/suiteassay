"""Alternative implementation A1: per-group lists with sequential summation."""


def summarize_groups(rows, group_key, value_key):
    grouped = {}
    for row in rows:
        grouped.setdefault(row[group_key], []).append(row[value_key])
    out = {}
    for group, raw_values in grouped.items():
        numeric = []
        for value in raw_values:
            if value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError("value must be numeric or None")
            numeric.append(float(value))
        if numeric:
            total = 0.0
            for number in numeric:
                total += number
            out[group] = {
                "count": len(raw_values),
                "valid": len(numeric),
                "mean": round(total / len(numeric), 2),
                "min": min(numeric),
                "max": max(numeric),
            }
        else:
            out[group] = {
                "count": len(raw_values),
                "valid": 0,
                "mean": None,
                "min": None,
                "max": None,
            }
    return out
