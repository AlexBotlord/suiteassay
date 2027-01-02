#!/usr/bin/env python3
"""Exact differential checks: reference vs both correct alternatives.

Compares outputs (including types) on deterministic valid inputs and compares
exception types on invalid inputs. This is a regression guard against the
alternative-divergence findings from the 2027-01-01 AI review: differences in
floating-point accumulation order (t03/t04/t05), underscore parsing (t01), and
validation precedence (t05).

This script is internal seed tooling; it does not replace an independent
cross-family verifier or human audit.
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent

TASKS = [
    ("t01_clean_numeric_column", "clean_numeric_column"),
    ("t02_convert_speed", "to_kmh"),
    ("t03_summarize_groups", "summarize_groups"),
    ("t04_moving_average", "moving_average"),
    ("t05_trapezoid_integral", "trapezoid_integral"),
]


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def call(fn, args, kwargs):
    try:
        return ("ok", fn(*args, **kwargs))
    except Exception as exc:  # noqa: BLE001 - intentionally compare exception class
        return ("err", type(exc).__name__)


def same_value(left, right) -> bool:
    if type(left) is not type(right):
        return False
    if isinstance(left, float):
        if math.isnan(left) or math.isnan(right):
            return math.isnan(left) and math.isnan(right)
        # Compare exact IEEE-754 value, including sign of zero.
        return struct.pack(">d", left) == struct.pack(">d", right)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_value(a, b) for a, b in zip(left, right))
    if isinstance(left, dict):
        if left.keys() != right.keys():
            return False
        return all(same_value(left[key], right[key]) for key in left)
    return left == right


def same_outcome(left, right) -> bool:
    if left[0] != right[0]:
        return False
    if left[0] == "err":
        return left[1] == right[1]
    return same_value(left[1], right[1])


def make_cases():
    # t01: cleaning table tokens, underscores, missing tokens
    rng = random.Random(101)
    valid_tokens = [
        None, "", " NA ", "n/a", "null", "NaN", "None", "-", "1", "-3", " 2.5 ",
        "1e2", "+4.0", "$1,000", "1,234.5", "  -2,000.25  ", 1, 2.5, -3,
        ".5", "1.", "0", "-0.0", "1.e2", ".5e-2", "00012.500", "+.25",
    ]
    invalid_single = [
        "abc", "$", "1,2,3.4.5", "inf", "-inf", "+inf", "Infinity", "1e999",
        "1_000", "$1_000.5", "+1_0", "1__0", "1 234", True, float("nan"),
        float("inf"),
        # residual whitespace after removing $ and , must be rejected
        "9 $", "$ 5", "13. $", ",-$5 $", "1 000", "$1 000", "1, 000",
        "1 ,000", "1e 2", "1,\t000", "\u00a05",
    ]
    cases_t01 = [(([valid_tokens],), {})]
    cases_t01 += [(([token],), {}) for token in invalid_single]
    for _ in range(400):
        values = [rng.choice(valid_tokens[:22]) for _ in range(rng.randint(0, 8))]
        cases_t01.append(((values,), {}))
    # Deterministic broad fuzz over numeric/currency/whitespace characters.
    alphabet = "0123456789+-.,eE$_ \t"
    for _ in range(20000):
        token = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 9)))
        cases_t01.append((([token],), {}))

    # t02: speed conversion
    rng = random.Random(202)
    units = ["mph", "m/s", "knots", "km/h", " MPH ", "m/s ", "KNOTS", "KM/H"]
    positive_values = [0, 1, 1.1, 12.3456, 1e6, 1e-6, 0.0004, 2.5, 100]
    cases_t02 = []
    for _ in range(400):
        values = [rng.choice(positive_values) for _ in range(rng.randint(0, 5))]
        cases_t02.append(((values, rng.choice(units)), {}))
    invalid_t02 = [
        (([1], "furlongs"), {}),
        (([1], None), {}),
        (([1], "mp h"), {}),
        (([-1], "mph"), {}),
        (([float("inf")], "mph"), {}),
        (([float("nan")], "mph"), {}),
        (([True], "mph"), {}),
        ((["1"], "mph"), {}),
        (([[1]], "mph"), {}),
        (([True], "furlongs"), {}),  # unit validated before values
        (([-1], "furlongs"), {}),
    ]
    cases_t02 += invalid_t02

    # t03: grouped summaries, including large/small cancellation patterns
    rng = random.Random(303)
    numeric_pool = [
        None, 0, 1, -1, 1.5, -2.3, 1e16, -1e16, 1e-7, 123456789.123,
        0.1, 0.2, 0.3, 1e8, -1e8,
    ]
    cases_t03 = []
    for _ in range(500):
        rows = []
        for _ in range(rng.randint(0, 10)):
            if rng.random() < 0.6:
                value = rng.choice(numeric_pool)
            else:
                value = rng.uniform(-1e6, 1e6)
            rows.append({"g": rng.choice(["a", "b", "c", "d"]), "v": value})
        cases_t03.append(((rows, "g", "v"), {}))
    cases_t03 += [
        (([], "g", "v"), {}),
        (([{"g": "x", "v": None}], "g", "v"), {}),
        (([{"g": "big", "v": 1.0}, {"g": "big", "v": 1e16}, {"g": "big", "v": 1e-7}], "g", "v"), {}),
        (([{"g": "big", "v": 1e16}, {"g": "big", "v": 1.0}, {"g": "big", "v": -1e16}], "g", "v"), {}),
        (([{"g": "x", "v": 0.1}, {"g": "x", "v": 0.2}, {"g": "x", "v": 0.3}], "g", "v"), {}),
        (([{"g": "x", "v": 1} for _ in range(10)], "g", "v"), {}),
        (([{"g": "x", "v": True}], "g", "v"), {}),
        (([{"g": "x", "v": "1"}], "g", "v"), {}),
        (([{"g": "x", "v": 1}, {"g": "y", "v": True}], "g", "v"), {}),
    ]

    # t04: moving average, including cancellation-sensitive slices
    rng = random.Random(404)
    value_pool = [
        0, 1, 2.5, -3.7, 1e8, -1e8, 1e16, -1e16, 1e-7, 860969282.7560651,
        -213655677.53731, -633390389.5443014, -287650585.57325006,
        486251870.5375726,
    ]
    cases_t04 = []
    for _ in range(400):
        n = rng.randint(1, 8)
        window = rng.randint(1, n)
        values = [rng.choice(value_pool) if rng.random() < 0.7 else rng.uniform(-1e6, 1e6) for _ in range(n)]
        cases_t04.append(((values, window), {}))
    cases_t04 += [
        (([], 1), {}),
        (([1, 2], 0), {}),
        (([1, 2], -1), {}),
        (([1, 2], 3), {}),
        (([1, 2], True), {}),
        (([1, 2], 2.0), {}),
        (([1, 2], "2"), {}),
        (([True, 2], 1), {}),
        (([float("nan"), 2], 1), {}),
        (([1, float("inf")], 1), {}),
        (([True], 0), {}),  # values validated before window range
        ((["x"], 0), {}),
        (([1, 2, 3], 2), {}),
        (([860969282.7560651, -213655677.53731, -633390389.5443014, -287650585.57325006, 486251870.5375726], 1), {}),
    ]

    # t05: trapezoid integral, including large-magnitude rounding boundaries
    rng = random.Random(505)
    y_pool = [0, 1, -1, 1e8, -1e8, 1e16, -1e16, 1e-7, 0.1, 123456789.123]
    cases_t05 = []
    for _ in range(400):
        n = rng.randint(2, 8)
        x = rng.choice([-10.0, -1.0, 0.0, 0.5])
        xs = []
        ys = []
        for _ in range(n):
            x += rng.choice([0.5, 1.0, 2.3, 10.7, 0.001])
            xs.append(x)
            ys.append(rng.choice(y_pool) if rng.random() < 0.7 else rng.uniform(-1e8, 1e8))
        cases_t05.append(((xs, ys), {}))
    cases_t05 += [
        (([0], [0]), {}),
        (([], []), {}),
        (([0, 1], [0]), {}),
        (([0, 1], [0, 1, 2]), {}),
        (([0, 0, 1], [1, 2, 3]), {}),
        (([0, 2, 1], [1, 2, 3]), {}),
        (([0, 1], [0, float("nan")]), {}),
        (([0, float("inf")], [0, 1]), {}),
        (([0, 1], [0, True]), {}),
        ((["0", 1], [0, 1]), {}),
        (([True, 1], [1]), {}),       # length error precedes element type
        (([True, 1], [1, 2]), {}),    # type error after length checks
        (([float("nan"), 1], [0, True]), {}),  # xs validated before ys
        (([0, 1], [True, 2]), {}),
        (
            (
                [9.395665404872226, 11.142387364280419, 16.726401032183226, 25.92935759298456, 32.25898570374743, 34.293890300446265],
                [-778950672.4465513, -385506975.9829781, 1818309.3214017153, -182985430.9482273, -470996381.1133051, -858643010.2131288],
            ),
            {},
        ),
    ]

    return {
        "t01_clean_numeric_column": cases_t01,
        "t02_convert_speed": cases_t02,
        "t03_summarize_groups": cases_t03,
        "t04_moving_average": cases_t04,
        "t05_trapezoid_integral": cases_t05,
    }


def main() -> int:
    all_cases = make_cases()
    report = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "python": sys.version.split()[0],
        "tasks": {},
        "total_cases": 0,
        "total_mismatches": 0,
    }
    for task, api_name in TASKS:
        base = ROOT / "tasks" / task
        mods = {
            "reference": load_module(base / "reference.py", f"{task}_reference"),
            "a1": load_module(base / "alternatives" / "a1.py", f"{task}_a1"),
            "a2": load_module(base / "alternatives" / "a2.py", f"{task}_a2"),
        }
        cases = all_cases[task]
        mismatches = []
        for index, (args, kwargs) in enumerate(cases):
            ref = call(getattr(mods["reference"], api_name), args, kwargs)
            for label in ("a1", "a2"):
                other = call(getattr(mods[label], api_name), args, kwargs)
                if not same_outcome(ref, other):
                    mismatches.append(
                        {
                            "case": index,
                            "alternative": label,
                            "args_repr": repr(args)[:500],
                            "reference": repr(ref)[:500],
                            "alternative_result": repr(other)[:500],
                        }
                    )
                    break
        report["tasks"][task] = {
            "cases": len(cases),
            "mismatches": mismatches,
            "ok": not mismatches,
        }
        report["total_cases"] += len(cases)
        report["total_mismatches"] += len(mismatches)
        status = "PASS" if not mismatches else f"FAIL ({len(mismatches)} mismatches)"
        print(f"{task}: {len(cases)} cases, {status}")
        for item in mismatches[:5]:
            print("  mismatch:", item["alternative"], item["case"], item["args_repr"])
            print("    ref:", item["reference"])
            print("    alt:", item["alternative_result"])
    out = ROOT / "reports" / "equivalence-check.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"TOTAL: {report['total_cases']} cases, {report['total_mismatches']} mismatches")
    return 0 if report["total_mismatches"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
