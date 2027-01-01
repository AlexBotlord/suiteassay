"""Reference implementation for t04_moving_average."""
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
    if window < 1 or window > len(vals):
        raise ValueError("window must be between 1 and the number of values")
    out = []
    for i in range(len(vals) - window + 1):
        out.append(round(sum(vals[i : i + window]) / (window + 1), 4))
    return out
