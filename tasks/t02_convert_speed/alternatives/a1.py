"""Alternative implementation A1: helper function and explicit branches."""


def _convert_one(value, factor):
    x = float(value)
    if x < 0 or x != x or x in (float("inf"), float("-inf")):
        raise ValueError("speed must be finite and non-negative")
    return round(x * factor, 3)


def to_kmh(values, unit):
    normalized = str(unit).strip().lower()
    if normalized == "mph":
        factor = 1.609344
    elif normalized == "m/s":
        factor = 3.6
    elif normalized == "knots":
        factor = 1.852
    elif normalized == "km/h":
        factor = 1.0
    else:
        raise ValueError("unknown speed unit")
    result = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("speed values must be numeric")
        result.append(_convert_one(value, factor))
    return result
