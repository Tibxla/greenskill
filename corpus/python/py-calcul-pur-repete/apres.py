from functools import cache
from math import isqrt


@cache
def layouts(area):
    """Compte les agencements rectangulaires, à une rotation près."""
    return sum(area % width == 0 for width in range(1, isqrt(area) + 1))


print(sum(layouts(area) for _ in range(4) for area in range(40_000, 82_000)))
