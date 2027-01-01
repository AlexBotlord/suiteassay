"""Alternative implementation A1: explicit window slices re-summed per output."""
import math


def moving_average(values, window):
    if isinstance(window, bool) or not isinstance(window, int):
        raise TypeError("window must be an integer")
    vals = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("values must be numeric")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("values must be finite")
        vals.append(number)
    if not (1 <= window <= len(vals)):
        raise ValueError("invalid window")
    result = []
    for end in range(window, len(vals) + 1):
        window_values = vals[end - window : end]
        result.append(round(sum(window_values) / window, 4))
    return result
