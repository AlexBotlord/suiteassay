"""Reference implementation for t03_summarize_groups."""


def summarize_groups(rows, group_key, value_key):
    groups = {}
    for row in rows:
        group = row[group_key]
        value = row[value_key]
        bucket = groups.setdefault(
            group,
            {"count": 0, "valid": 0, "sum": 0.0, "min": None, "max": None},
        )
        bucket["count"] += 1
        if value is None:
            value = 0.0
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("value must be numeric or None")
        number = float(value)
        bucket["valid"] += 1
        bucket["sum"] += number
        bucket["min"] = number if bucket["min"] is None else min(bucket["min"], number)
        bucket["max"] = number if bucket["max"] is None else max(bucket["max"], number)
    result = {}
    for group, bucket in groups.items():
        if bucket["valid"]:
            result[group] = {
                "count": bucket["count"],
                "valid": bucket["valid"],
                "mean": round(bucket["sum"] / bucket["valid"], 2),
                "min": bucket["min"],
                "max": bucket["max"],
            }
        else:
            result[group] = {
                "count": bucket["count"],
                "valid": 0,
                "mean": None,
                "min": None,
                "max": None,
            }
    return result
