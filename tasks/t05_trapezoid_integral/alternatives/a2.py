"""Alternative implementation A2: zip pairs with explicit coordinate checks."""
import math


def _coordinate(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("coordinates must be numeric")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("coordinates must be finite")
    return number


def trapezoid_integral(xs, ys):
    xs = list(xs)
    ys = list(ys)
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("invalid input lengths")
    xvals = [_coordinate(x) for x in xs]
    yvals = [_coordinate(y) for y in ys]
    for left, right in zip(xvals, xvals[1:]):
        if right <= left:
            raise ValueError("x values must be strictly increasing")
    area = 0.0
    for x0, x1, y0, y1 in zip(xvals, xvals[1:], yvals, yvals[1:]):
        area += (x1 - x0) * (y0 + y1) / 2.0
    return round(area, 6)
