"""Alternative implementation A2: list comprehension over slices."""


def _as_float(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("values must be numeric")
    number = float(value)
    if number != number or number in (float("inf"), float("-inf")):
        raise ValueError("values must be finite")
    return number


def moving_average(values, window):
    if isinstance(window, bool) or not isinstance(window, int):
        raise TypeError("window must be an integer")
    vals = [_as_float(value) for value in values]
    if window < 1 or window > len(vals):
        raise ValueError("invalid window")
    return [
        round(sum(vals[i : i + window]) / window, 4)
        for i in range(len(vals) - window + 1)
    ]
