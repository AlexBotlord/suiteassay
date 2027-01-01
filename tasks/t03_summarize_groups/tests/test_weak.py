from solution import summarize_groups

rows = [
    {"g": "x", "v": 1},
    {"g": "x", "v": 2},
    {"g": "x", "v": 3},
]
assert summarize_groups(rows, "g", "v") == {
    "x": {"count": 3, "valid": 3, "mean": 2.0, "min": 1.0, "max": 3.0}
}
