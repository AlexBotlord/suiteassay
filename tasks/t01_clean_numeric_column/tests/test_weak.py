from solution import clean_numeric_column

assert clean_numeric_column(["1", "2.5"]) == [1.0, 2.5]
assert clean_numeric_column(["-3"]) == [-3.0]
assert clean_numeric_column(["1,000"]) == [1000.0]
