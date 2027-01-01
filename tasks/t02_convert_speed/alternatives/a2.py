"""Alternative implementation A2: table-driven with casefold and math.isfinite."""
import math

_TABLE = {
    "mph": 1.609344,
    "m/s": 3.6,
    "knots": 1.852,
    "km/h": 1.0,
}


def to_kmh(values, unit):
    try:
        factor = _TABLE[str(unit).strip().casefold()]
    except KeyError as exc:
        raise ValueError("unknown speed unit") from exc
    converted = []
    for item in values:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError("speed values must be numeric")
        number = float(item)
        if not math.isfinite(number) or number < 0:
            raise ValueError("speed must be finite and non-negative")
        converted.append(float(round(number * factor, 3)))
    return converted
