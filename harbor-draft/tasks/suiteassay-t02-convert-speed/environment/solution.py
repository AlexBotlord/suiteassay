"""Reference implementation for t02_convert_speed."""
import math

FACTORS = {"mph": 1.609344, "m/s": 3.6, "knots": 1.852, "km/h": 1.0}


def to_kmh(values, unit):
    key = str(unit).strip().lower()
    if key not in FACTORS:
        raise ValueError(f"unknown speed unit: {unit!r}")
    factor = FACTORS[key]
    out = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("speed values must be numeric")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("speed values must be finite")
        if number < 0:
            raise ValueError("speed cannot be negative")
        out.append(round(number * factor, 3))
    return out
