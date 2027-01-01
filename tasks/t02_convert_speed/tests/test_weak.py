from solution import to_kmh

assert to_kmh([1, 10], "mph") == [1.609, 16.093]
assert to_kmh([10], "m/s") == [36.0]
