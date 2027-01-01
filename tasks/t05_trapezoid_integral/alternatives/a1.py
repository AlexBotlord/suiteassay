"""Alternative implementation A1: helper validation with explicit loop integration."""
import math


def _finite_floats(values):
    result = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("coordinates must be numeric")
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("coordinates must be finite")
        result.append(number)
    return result


def trapezoid_integral(xs, ys):
    xs = list(xs)
    ys = list(ys)
    if len(xs) != len(ys):
        raise ValueError("xs and ys must have the same length")
    if len(xs) < 2:
        raise ValueError("at least two points are required")
    xvals = _finite_floats(xs)
    yvals = _finite_floats(ys)
    for i in range(len(xvals) - 1):
        if xvals[i + 1] <= xvals[i]:
            raise ValueError("x values must be strictly increasing")
    area = 0.0
    for i in range(len(xvals) - 1):
        area += (xvals[i + 1] - xvals[i]) * (yvals[i] + yvals[i + 1]) / 2.0
    return round(area, 6)
